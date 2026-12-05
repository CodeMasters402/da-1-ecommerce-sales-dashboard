# E-commerce Sales Performance Dashboard — Olist (Brazil)

A complete data analyst portfolio project: **100,000 real orders** from Olist,
Brazil's largest online marketplace (Sep 2016 – Aug 2018), loaded into
PostgreSQL, analysed with 15 SQL queries, and presented in a 4-page
interactive Streamlit dashboard — plus a written insights report.

## The business problem

Olist connects thousands of small sellers with customers across Brazil, but
its growth had stalled and almost no customer ever came back. This project
answers the questions a marketplace manager would actually ask:

- How much money are we making, and is it still growing?
- Where does the revenue come from — which categories, sellers and states?
- How often are deliveries late, and what does lateness cost in reviews?
- Do customers come back, and who is most valuable?

## Key results

| Metric | Value |
|---|---|
| Total revenue (delivered orders) | **$13,221,498** |
| Delivered orders / total orders | 96,478 / 99,441 |
| Customers | 93,358 |
| Average order value | $137.04 |
| Average review score | 4.08 / 5 |
| On-time delivery | 91.9% |

**Headline findings** (full analysis in [`reports/insights.md`](reports/insights.md)):

1. **Growth stalled after Nov 2017** — revenue peaked at $987,765 (+52% MoM,
   Black Friday), then flatlined at $826k–$978k/month through 2018.
2. **One state is the business** — São Paulo is 38.3% of revenue; SP + RJ +
   MG together are 63.4%.
3. **Almost nobody comes back** — only 3.0% of customers ever ordered twice;
   month-1 cohort retention is under 1%.
4. **Late delivery is the biggest satisfaction lever** — 8.11% of orders
   arrive late and average **2.57 stars vs 4.30** for on-time orders.
5. **Credit card rules** — 77% of orders, 78.5% of payment value; big
   baskets are bought in installments ($1,000+ orders average 6.58).

## Dashboard

![Executive Overview](images/01-executive-overview.png)

Four pages, all with the same sidebar filters (date range, state, category,
payment type) and a Reset button:

1. **Executive Overview** — KPI cards, monthly revenue line, top categories
   and states.
2. **Products & Sellers** — category treemap, top 10 sellers, price vs
   freight scatter, lowest-review categories.
3. **Delivery & Satisfaction** — slowest states, on-time vs late donut,
   review score by delivery status, late-delivery trend.
4. **Customers** — new vs returning by month, RFM segments, cohort
   retention matrix, payment method share.

![Products & Sellers](images/02-products-sellers.png)
![Delivery & Satisfaction](images/03-delivery-satisfaction.png)
![Customers](images/04-customers.png)

## Architecture

```mermaid
flowchart LR
    K[Kaggle: Olist dataset<br/>9 CSVs, 44.7 MB] --> DL[src/download_data.py]
    DL --> RAW[data/raw/]
    RAW --> LOAD[src/load_data.py]
    LOAD --> PG[(PostgreSQL 16<br/>olist database<br/>9 tables, 568,960 rows)]
    PG --> CLEAN[src/clean_data.py]
    CLEAN --> PG
    PG --> SQL[sql/analysis/<br/>15 queries + 6 views]
    SQL --> RES[results/<br/>15 CSVs]
    PG --> APP[Streamlit dashboard<br/>dashboard/app.py + 4 pages]
    SQL --> REP[reports/insights.md]
```

Revenue = sum of item prices for **delivered** orders only. See
[`sql/README.md`](sql/README.md) for the query conventions and
[`reports/insights.md`](reports/insights.md) for the data caveats
(e.g. 8 delivered orders have no delivery date; RFM is recency-driven
because 97% of customers ordered once).

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| Database | PostgreSQL 16 (installed via apt) |
| SQL | 15 analysis queries (joins, CTEs, window functions, `LAG`, `RANK`, `PERCENTILE_CONT`) + 6 views |
| Dashboard | Streamlit 1.68 + Plotly 7.2 |
| Data | pandas 3.1, SQLAlchemy 2.1, psycopg2 |
| Tests | pytest 9.2 |
| Screenshots | Playwright + headless Chromium (dev only) |

## Project structure

```
da-1-ecommerce-sales-dashboard/
├── dashboard/
│   ├── app.py                  # landing page + shared sidebar filters
│   ├── db.py                   # cached queries + filter builder
│   └── pages/
│       ├── 1_Executive_Overview.py
│       ├── 2_Products_Sellers.py
│       ├── 3_Delivery_Satisfaction.py
│       └── 4_Customers.py
├── sql/
│   ├── create/01_create_tables.sql
│   ├── analysis/01_...sql .. 15_...sql   # one business question each
│   └── views/                  # 6 views the dashboard reads
├── src/
│   ├── download_data.py        # Kaggle CLI download (skips if present)
│   ├── config.py               # .env -> SQLAlchemy URL
│   ├── load_data.py            # create tables + load 9 CSVs
│   ├── clean_data.py           # translate, dedupe report, derived columns
│   └── run_queries.py          # create views + run 15 queries -> results/
├── results/                    # one CSV per query
├── reports/insights.md         # 5 findings + 3 recommendations
├── tests/                      # pytest + dashboard smoke test + screenshots
├── images/                     # dashboard screenshots
├── .streamlit/config.toml      # Streamlit Cloud theme
├── requirements.txt            # pinned runtime deps
├── requirements-dev.txt        # pytest + playwright (dev only)
└── BUILD_LOG.md
```

## Setup (local)

```bash
# 1. Clone and enter the repo
git clone https://github.com/CodeMasters402/da-1-ecommerce-sales-dashboard.git
cd da-1-ecommerce-sales-dashboard

# 2. Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. PostgreSQL (Ubuntu/Debian)
sudo apt install postgresql
sudo service postgresql start

# 4. Credentials (never commit .env)
cp .env.example .env        # fill in DB_PASSWORD
# then create the user + database:
sudo -u postgres psql -c "CREATE USER olist_user WITH PASSWORD '<from .env>'"
sudo -u postgres psql -c "CREATE DATABASE olist OWNER olist_user"

# 5. Data — needs a Kaggle API token (~/.kaggle/kaggle.json)
python src/download_data.py     # 9 CSVs into data/raw/ (44.7 MB)
python src/load_data.py         # creates tables, loads, prints row counts
python src/clean_data.py        # translations + derived columns + quality report
python src/run_queries.py       # creates 6 views, runs 15 queries -> results/

# 6. Dashboard
streamlit run dashboard/app.py  # http://localhost:8501

# 7. Tests
pip install -r requirements-dev.txt
pytest tests/test_data_load.py tests/test_queries.py -v
python tests/smoke_dashboard.py   # runs all 5 Streamlit pages headlessly
```

Raw data is **not** committed (`data/` is gitignored) — the download script
fetches it from Kaggle instead.

## Deploy to Streamlit Cloud

1. Push this repo to GitHub (public).
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** →
   pick this repo, branch `main`, main file `dashboard/app.py`.
3. The app needs a database. Two options:
   - **Easiest:** use Streamlit's built-in Postgres? No — Streamlit Cloud
     has no hosted Postgres. Use a free hosted Postgres (e.g. Neon,
     Supabase, or Railway free tier), load the data there with
     `src/load_data.py`, then add the connection as **Secrets** in the app
     settings:
     ```toml
     DB_HOST = "<host>"
     DB_PORT = "5432"
     DB_NAME = "olist"
     DB_USER = "olist_user"
     DB_PASSWORD = "<password>"
     ```
     The dashboard reads credentials from environment variables (via
     `python-dotenv`), so Streamlit secrets work as-is.
   - **Alternative:** point the dashboard at a local Postgres over a tunnel
     — not recommended for a public demo.
4. `requirements.txt` is pinned and `.streamlit/config.toml` sets the theme,
   so no extra configuration is needed. Deploy takes ~2–3 minutes.

## Tests

- **14 pytest tests** (row counts, PK nulls, delivered-order count, derived
  columns, category translation, revenue sanity, all 15 queries run, query
  invariants, 6 views exist, dashboard files exist) — **14 passed**.
- **Dashboard smoke test** (`tests/smoke_dashboard.py`) runs all 5 pages
  with Streamlit's AppTest — **5/5 OK, no exceptions**.
- Screenshots in `images/` were taken with headless Chromium against the
  running app and verified by eye.

## What I would improve next

- **State choropleth maps** instead of bar charts for the state breakdowns
  (needs a Brazil states GeoJSON bundled with the repo).
- **Incremental refresh** — `load_data.py` currently reloads everything;
  a proper upsert on `order_id` would let the pipeline re-run daily.
- **Caching strategy** — the dashboard caches queries for 1 hour; a
  `st.cache_data` invalidation hook after a data refresh would keep it fresh.
- **Freight analysis** — freight value vs delivery time by seller state is
  in the data but not yet in the dashboard.
- **Streamlit Cloud live demo** — blocked only on a hosted Postgres (see
  deploy section above); the app itself is deploy-ready.
