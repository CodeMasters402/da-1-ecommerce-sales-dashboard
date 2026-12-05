"""Smoke-test every Streamlit page with AppTest (no browser needed).

Run:  python tests/smoke_dashboard.py
Exits non-zero if any page raises. Prints the widgets rendered per page.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

sys.path.insert(0, str(DASHBOARD_DIR))

from streamlit.testing.v1 import AppTest  # noqa: E402


def main() -> int:
    scripts = [
        DASHBOARD_DIR / "app.py",
        DASHBOARD_DIR / "pages" / "1_Executive_Overview.py",
        DASHBOARD_DIR / "pages" / "2_Products_Sellers.py",
        DASHBOARD_DIR / "pages" / "3_Delivery_Satisfaction.py",
        DASHBOARD_DIR / "pages" / "4_Customers.py",
    ]
    failed = 0
    for script in scripts:
        at = AppTest.from_file(str(script), default_timeout=120)
        at.run()
        if at.exception:
            print(f"FAIL {script.name}: {at.exception[0].stack_trace[:2000]}")
            failed += 1
        else:
            def count(attr):
                try:
                    return len(getattr(at, attr))
                except Exception:
                    return 0

            n_charts = count("plotly_chart") + count("chart")
            n_widgets = len(at.metric) + n_charts + len(at.dataframe) + len(at.markdown)
            print(f"OK   {script.name}: {len(at.metric)} metrics, "
                  f"{n_charts} charts, {len(at.dataframe)} tables, "
                  f"{n_widgets} widgets total, no exceptions")
    print(f"\n{len(scripts) - failed}/{len(scripts)} pages OK")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
