"""Load the 9 Olist CSVs into PostgreSQL.

Usage:
    python src/load_data.py [--create-only] [--skip-create]

- Creates the tables from sql/create/01_create_tables.sql (unless --skip-create).
- Reads each CSV with pandas, converts date columns, drops duplicate rows
  (reporting how many were removed), and loads it with to_sql.
- Load order respects foreign keys.
- Prints row counts per table at the end.

Requires: data/raw/*.csv (run src/download_data.py first) and .env with DB_*.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import PROJECT_ROOT, db_url  # noqa: E402

RAW_DIR = PROJECT_ROOT / "data" / "raw"
CREATE_SQL = PROJECT_ROOT / "sql" / "create" / "01_create_tables.sql"

# (csv file, table name, date columns, dedupe keys or None for full-row dedupe)
TABLES = [
    ("product_category_name_translation.csv", "product_category_name_translation", [], ["product_category_name"]),
    ("olist_customers_dataset.csv", "olist_customers_dataset", [], ["customer_id"]),
    ("olist_geolocation_dataset.csv", "olist_geolocation_dataset", [], ["geolocation_zip_code_prefix"]),
    ("olist_sellers_dataset.csv", "olist_sellers_dataset", [], ["seller_id"]),
    ("olist_products_dataset.csv", "olist_products_dataset", [], ["product_id"]),
    ("olist_orders_dataset.csv", "olist_orders_dataset",
     ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
      "order_delivered_customer_date", "order_estimated_delivery_date"], ["order_id"]),
    ("olist_order_items_dataset.csv", "olist_order_items_dataset",
     ["shipping_limit_date"], ["order_id", "order_item_id"]),
    ("olist_order_payments_dataset.csv", "olist_order_payments_dataset",
     [], ["order_id", "payment_sequential"]),
    ("olist_order_reviews_dataset.csv", "olist_order_reviews_dataset",
     ["review_creation_date", "review_answer_timestamp"], ["review_id"]),
]


def create_tables(engine) -> None:
    sql = CREATE_SQL.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.execute(text(sql))
    print(f"Created tables from {CREATE_SQL.name}")


def load_table(engine, csv_file: str, table: str, date_cols: list, dedupe_keys: list) -> int:
    path = RAW_DIR / csv_file
    if not path.exists():
        raise FileNotFoundError(f"Missing {path} — run src/download_data.py first")
    df = pd.read_csv(path)
    n_raw = len(df)
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    if dedupe_keys:
        before = len(df)
        df = df.drop_duplicates(subset=dedupe_keys, keep="first")
        removed = before - len(df)
    else:
        before = len(df)
        df = df.drop_duplicates(keep="first")
        removed = before - len(df)
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=5000, method="multi")
    print(f"{table}: {n_raw} rows in CSV, {removed} duplicates removed, {len(df)} loaded")
    return len(df)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-only", action="store_true", help="Only create tables")
    parser.add_argument("--skip-create", action="store_true", help="Skip table creation")
    args = parser.parse_args()

    engine = create_engine(db_url())
    if not args.skip_create:
        create_tables(engine)
    if args.create_only:
        return 0
    total = 0
    for csv_file, table, date_cols, dedupe_keys in TABLES:
        total += load_table(engine, csv_file, table, date_cols, dedupe_keys)
    print(f"\nTotal rows loaded: {total}")
    with engine.connect() as conn:
        for _, table, _, _ in TABLES:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            print(f"  {table}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
