"""Screenshot every dashboard page with headless Chromium (Playwright).

Usage:
    python tests/screenshot_dashboard.py [--base-url http://localhost:8501]

Waits for each page to render (charts included), then saves a full-page
screenshot to images/. Run the Streamlit server first:
    streamlit run dashboard/app.py --server.port 8501 --server.headless true
"""

import argparse
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_ROOT / "images"

# (url path, output file, extra wait seconds for charts)
PAGES = [
    ("", "00-home.png", 6),
    ("Executive_Overview", "01-executive-overview.png", 6),
    ("Products_Sellers", "02-products-sellers.png", 6),
    ("Delivery_Satisfaction", "03-delivery-satisfaction.png", 6),
    ("Customers", "04-customers.png", 8),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://localhost:8501")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    seen: dict[str, str] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 2000})
        for path, outfile, wait in PAGES:
            if outfile in seen:
                continue
            url = f"{args.base_url}/{path}" if path else args.base_url
            page.goto(url, wait_until="networkidle", timeout=120000)
            page.wait_for_timeout(wait * 1000)
            page.screenshot(path=str(IMAGES_DIR / outfile), full_page=True)
            print(f"saved {outfile} from {url}")
            seen[outfile] = url
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
