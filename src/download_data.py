"""Download the Olist Brazilian E-Commerce dataset from Kaggle.

Usage:
    python src/download_data.py [--force]

Downloads olistbr/brazilian-ecommerce into data/raw/ and unzips it.
Requires a Kaggle API token at ~/.kaggle/kaggle.json (never commit it).
Skips the download if the 9 expected CSVs are already present, unless --force.
"""

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATASET = "olistbr/brazilian-ecommerce"

EXPECTED_CSVS = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Re-download even if CSVs exist")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    present = [f for f in EXPECTED_CSVS if (RAW_DIR / f).exists()]
    if len(present) == len(EXPECTED_CSVS) and not args.force:
        print(f"All {len(EXPECTED_CSVS)} CSVs already in {RAW_DIR}; skipping download.")
        return 0

    print(f"Downloading {DATASET} into {RAW_DIR} ...")
    result = subprocess.run(
        [sys.executable, "-m", "kaggle", "datasets", "download",
         "-d", DATASET, "-p", str(RAW_DIR), "--unzip"],
        check=False,
    )
    if result.returncode != 0:
        print("Kaggle download failed. Check ~/.kaggle/kaggle.json exists (chmod 600).",
              file=sys.stderr)
        return result.returncode

    missing = [f for f in EXPECTED_CSVS if not (RAW_DIR / f).exists()]
    if missing:
        print(f"WARNING: missing after download: {missing}", file=sys.stderr)
        return 1
    print(f"Downloaded {len(EXPECTED_CSVS)} CSVs to {RAW_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
