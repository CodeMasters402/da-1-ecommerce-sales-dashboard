"""Tests for the Olist data load + cleaning.

Run:  pytest tests/ -v
Requires: .env configured and data loaded (src/load_data.py + src/clean_data.py).
"""

import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from config import db_url  # noqa: E402

EXPECTED_COUNTS = {
    "olist_customers_dataset": 99441,
    "olist_geolocation_dataset": 19015,   # deduped by zip prefix (was 1,000,163)
    "olist_sellers_dataset": 3095,
    "olist_products_dataset": 32951,
    "olist_orders_dataset": 99441,
    "olist_order_items_dataset": 112650,
    "olist_order_payments_dataset": 103886,
    "olist_order_reviews_dataset": 98410,  # deduped by review_id (was 99,224)
    "product_category_name_translation": 71,
}


@pytest.fixture(scope="module")
def engine():
    return create_engine(db_url())


def test_row_counts(engine):
    """Every table has the expected number of rows after load + dedupe."""
    with engine.connect() as conn:
        for table, expected in EXPECTED_COUNTS.items():
            n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            assert n == expected, f"{table}: expected {expected}, got {n}"


def test_primary_keys_not_null(engine):
    """No nulls in any primary key."""
    checks = [
        ("olist_customers_dataset", "customer_id"),
        ("olist_orders_dataset", "order_id"),
        ("olist_products_dataset", "product_id"),
        ("olist_sellers_dataset", "seller_id"),
        ("olist_order_reviews_dataset", "review_id"),
    ]
    with engine.connect() as conn:
        for table, pk in checks:
            n = conn.execute(
                text(f"SELECT COUNT(*) FROM {table} WHERE {pk} IS NULL")
            ).scalar()
            assert n == 0, f"{table}.{pk} has {n} nulls"


def test_delivered_orders_count(engine):
    """96,478 orders are delivered (the base for every revenue figure)."""
    with engine.connect() as conn:
        n = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset "
                 "WHERE order_status = 'delivered'")
        ).scalar()
        assert n == 96478


def test_derived_columns_populated(engine):
    """clean_data.py added delivery_days / is_late / order_month / order_year."""
    with engine.connect() as conn:
        # Every delivered order WITH a delivery date has delivery_days.
        n = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset "
                 "WHERE order_status = 'delivered' "
                 "AND order_delivered_customer_date IS NOT NULL "
                 "AND delivery_days IS NULL")
        ).scalar()
        assert n == 0, f"{n} delivered orders missing delivery_days"
        # Data quirk (not a bug): 8 delivered orders have no delivery date
        # in the source data, so delivery_days is NULL for them.
        n_no_date = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset "
                 "WHERE order_status = 'delivered' "
                 "AND order_delivered_customer_date IS NULL")
        ).scalar()
        assert n_no_date == 8
        n_month = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset WHERE order_month IS NULL")
        ).scalar()
        assert n_month == 0
        late = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset WHERE is_late IS TRUE")
        ).scalar()
        assert late == 7827


def test_categories_translated(engine):
    """No null category names; English names filled ('unknown' where unmapped)."""
    with engine.connect() as conn:
        n_null = conn.execute(
            text("SELECT COUNT(*) FROM olist_products_dataset "
                 "WHERE product_category_name IS NULL "
                 "OR product_category_name_english IS NULL")
        ).scalar()
        assert n_null == 0
        n_unknown = conn.execute(
            text("SELECT COUNT(*) FROM olist_products_dataset "
                 "WHERE product_category_name_english = 'unknown'")
        ).scalar()
        assert n_unknown == 623


def test_revenue_sanity(engine):
    """Total delivered revenue is ~$13.2M and average order value ~$137."""
    with engine.connect() as conn:
        revenue, aov = conn.execute(text(
            "SELECT ROUND(SUM(oi.price), 2), "
            "ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) "
            "FROM olist_orders_dataset o "
            "JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id "
            "WHERE o.order_status = 'delivered'"
        )).one()
        assert 13_000_000 < revenue < 13_500_000, revenue
        assert 130 < aov < 145, aov
