"""Tests for the 15 analysis queries + 6 dashboard views.

Every query file must run without errors against the loaded Postgres data and
return at least one row; key business invariants are asserted on the results.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from config import PROJECT_ROOT, db_url  # noqa: E402

ANALYSIS_DIR = PROJECT_ROOT / "sql" / "analysis"
VIEWS_DIR = PROJECT_ROOT / "sql" / "views"


@pytest.fixture(scope="module")
def engine():
    return create_engine(db_url())


def query_files():
    return sorted(ANALYSIS_DIR.glob("*.sql"))


def test_all_queries_run(engine):
    """Each of the 15 queries executes and returns rows."""
    files = query_files()
    assert len(files) == 15, f"expected 15 queries, found {len(files)}"
    for path in files:
        df = pd.read_sql_query(path.read_text(encoding="utf-8"), engine)
        assert len(df) > 0, f"{path.name} returned 0 rows"


def test_every_query_states_its_question():
    """Each query file starts with a comment stating the business question."""
    for path in query_files():
        first = path.read_text(encoding="utf-8").splitlines()[1]
        assert first.startswith("-- Business question:"), path.name


def test_monthly_revenue_sums_to_total(engine):
    """Monthly revenue (query 02) sums to the total revenue (query 01)."""
    monthly = pd.read_sql_query(
        (ANALYSIS_DIR / "02_monthly_revenue_mom_growth.sql").read_text(), engine)
    total = pd.read_sql_query(
        (ANALYSIS_DIR / "01_total_revenue_orders_customers_aov.sql").read_text(), engine)
    assert abs(monthly["revenue"].sum() - total["total_revenue"].iloc[0]) < 0.01


def test_repeat_rate_between_0_and_100(engine):
    df = pd.read_sql_query(
        (ANALYSIS_DIR / "07_repeat_customer_rate.sql").read_text(), engine)
    rate = df["repeat_rate_pct"].iloc[0]
    assert 0 <= rate <= 100
    assert df["repeat_customers"].iloc[0] == 2801


def test_payment_shares_sum_to_100(engine):
    """Payment value shares (query 10) sum to ~100%."""
    df = pd.read_sql_query(
        (ANALYSIS_DIR / "10_payment_method_share.sql").read_text(), engine)
    assert abs(df["pct_of_value"].sum() - 100) < 0.5


def test_late_orders_have_lower_reviews(engine):
    """Late deliveries score worse than on-time ones (query 09)."""
    df = pd.read_sql_query(
        (ANALYSIS_DIR / "09_ontime_vs_late_delivery_reviews.sql").read_text(), engine)
    late = df.loc[df["delivery_status"] == "late", "avg_review_score"].iloc[0]
    ontime = df.loc[df["delivery_status"] == "on_time", "avg_review_score"].iloc[0]
    assert late < ontime
    assert late < 3.0 < ontime


def test_views_exist(engine):
    """All 6 dashboard views exist and return rows."""
    views = [p.stem for p in sorted(VIEWS_DIR.glob("*.sql"))]
    assert len(views) == 6, f"expected 6 views, found {len(views)}"
    with engine.connect() as conn:
        for view in views:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {view}")).scalar()
            assert n > 0, f"{view} is empty"


def test_dashboard_files_exist():
    """Streamlit entry point + all 4 pages exist."""
    assert (PROJECT_ROOT / "dashboard" / "app.py").exists()
    pages = sorted((PROJECT_ROOT / "dashboard" / "pages").glob("*.py"))
    assert len(pages) == 4, f"expected 4 pages, found {len(pages)}"
