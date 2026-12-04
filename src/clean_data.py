"""Clean the loaded Olist data and print a data-quality report.

Usage:
    python src/clean_data.py

Steps (per the brief):
  a. Date columns are already real TIMESTAMPs (converted on load).
  b. Duplicates were removed on load (see load_data.py output).
  c. Missing product categories are filled with "unknown".
  d. Category names are translated Portuguese -> English via the translation table.
  e. Derived columns added to orders: delivery_days, is_late, order_month, order_year.
  f. Prints a data-quality report: row counts, nulls per column, before vs after.

Idempotent: safe to run more than once.
"""

import sys
from pathlib import Path

from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import db_url  # noqa: E402


def null_report(conn, table: str, columns: list) -> dict:
    out = {}
    for col in columns:
        n = conn.execute(
            text(f"SELECT COUNT(*) FROM {table} WHERE {col} IS NULL")
        ).scalar()
        out[col] = n
    return out


def main() -> int:
    engine = create_engine(db_url())
    with engine.begin() as conn:
        # --- (c) + (d) product categories -----------------------------------
        n_missing_cat = conn.execute(
            text("SELECT COUNT(*) FROM olist_products_dataset "
                 "WHERE product_category_name IS NULL")
        ).scalar()
        conn.execute(text(
            "ALTER TABLE olist_products_dataset "
            "ADD COLUMN IF NOT EXISTS product_category_name_english VARCHAR(64)"
        ))
        conn.execute(text(
            "UPDATE olist_products_dataset SET product_category_name = 'unknown' "
            "WHERE product_category_name IS NULL"
        ))
        conn.execute(text(
            "UPDATE olist_products_dataset p "
            "SET product_category_name_english = COALESCE(t.product_category_name_english, 'unknown') "
            "FROM product_category_name_translation t "
            "WHERE p.product_category_name = t.product_category_name"
        ))
        conn.execute(text(
            "UPDATE olist_products_dataset SET product_category_name_english = 'unknown' "
            "WHERE product_category_name_english IS NULL"
        ))

        # --- (e) derived columns on orders ----------------------------------
        conn.execute(text(
            "ALTER TABLE olist_orders_dataset "
            "ADD COLUMN IF NOT EXISTS delivery_days INTEGER, "
            "ADD COLUMN IF NOT EXISTS is_late BOOLEAN, "
            "ADD COLUMN IF NOT EXISTS order_month INTEGER, "
            "ADD COLUMN IF NOT EXISTS order_year INTEGER"
        ))
        conn.execute(text(
            "UPDATE olist_orders_dataset SET "
            "delivery_days = (order_delivered_customer_date::date - order_purchase_timestamp::date), "
            "is_late = (order_delivered_customer_date > order_estimated_delivery_date), "
            "order_month = EXTRACT(MONTH FROM order_purchase_timestamp), "
            "order_year = EXTRACT(YEAR FROM order_purchase_timestamp)"
        ))

    # --- (f) data-quality report --------------------------------------------
    with engine.connect() as conn:
        print("=" * 64)
        print("DATA QUALITY REPORT — Olist (after cleaning)")
        print("=" * 64)
        tables = [
            ("olist_orders_dataset",
             ["order_id", "customer_id", "order_status", "order_purchase_timestamp",
              "order_delivered_customer_date", "order_estimated_delivery_date"]),
            ("olist_order_items_dataset", ["order_id", "product_id", "seller_id", "price"]),
            ("olist_customers_dataset", ["customer_id", "customer_unique_id", "customer_state"]),
            ("olist_products_dataset", ["product_id", "product_category_name",
                                        "product_category_name_english"]),
            ("olist_sellers_dataset", ["seller_id", "seller_state"]),
            ("olist_order_payments_dataset", ["order_id", "payment_type", "payment_value"]),
            ("olist_order_reviews_dataset", ["review_id", "order_id", "review_score"]),
            ("olist_geolocation_dataset", ["geolocation_zip_code_prefix", "geolocation_lat"]),
            ("product_category_name_translation", ["product_category_name"]),
        ]
        for table, cols in tables:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            nulls = null_report(conn, table, cols)
            null_str = ", ".join(f"{c}: {v}" for c, v in nulls.items() if v)
            print(f"\n{table}: {n} rows")
            print(f"  nulls -> {null_str if null_str else 'none in checked columns'}")

        print("\nCleaning outcomes:")
        print(f"  products with missing category filled as 'unknown': {n_missing_cat}")
        n_unknown_en = conn.execute(
            text("SELECT COUNT(*) FROM olist_products_dataset "
                 "WHERE product_category_name_english = 'unknown'")
        ).scalar()
        print(f"  products with untranslated category ('unknown'): {n_unknown_en}")
        late = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset WHERE is_late IS TRUE")
        ).scalar()
        delivered = conn.execute(
            text("SELECT COUNT(*) FROM olist_orders_dataset "
                 "WHERE order_status = 'delivered'")
        ).scalar()
        avg_days = conn.execute(
            text("SELECT ROUND(AVG(delivery_days), 1) FROM olist_orders_dataset "
                 "WHERE delivery_days IS NOT NULL")
        ).scalar()
        print(f"  delivered orders: {delivered}, of which late: {late}")
        print(f"  average delivery days (delivered with dates): {avg_days}")
        print("=" * 64)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
