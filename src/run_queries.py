"""Run the dashboard views + all 15 analysis queries and save results as CSVs.

Usage:
    python src/run_queries.py [--views-only] [--queries-only]

- Creates the 4 views in sql/views/ (unless --queries-only).
- Runs every file in sql/analysis/ in name order and writes one CSV per query
  to results/ (unless --views-only).
- Prints a one-line summary (rows + first key figure) per query.

Requires: data loaded and cleaned (src/load_data.py, src/clean_data.py).
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import PROJECT_ROOT, db_url  # noqa: E402

VIEWS_DIR = PROJECT_ROOT / "sql" / "views"
ANALYSIS_DIR = PROJECT_ROOT / "sql" / "analysis"
RESULTS_DIR = PROJECT_ROOT / "results"


def run_views(engine) -> None:
    for path in sorted(VIEWS_DIR.glob("*.sql")):
        with engine.begin() as conn:
            conn.execute(text(path.read_text(encoding="utf-8")))
        print(f"view created: {path.stem}")


def run_queries(engine) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted(ANALYSIS_DIR.glob("*.sql")):
        sql = path.read_text(encoding="utf-8")
        df = pd.read_sql_query(sql, engine)
        out = RESULTS_DIR / f"{path.stem}.csv"
        df.to_csv(out, index=False)
        first = ""
        if not df.empty:
            first = " | ".join(f"{c}={df.iloc[0][c]}" for c in df.columns[:3])
        print(f"{path.name}: {len(df)} rows -> {out.name}  ({first})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--views-only", action="store_true")
    parser.add_argument("--queries-only", action="store_true")
    args = parser.parse_args()

    engine = create_engine(db_url())
    if not args.queries_only:
        run_views(engine)
    if not args.views_only:
        run_queries(engine)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
