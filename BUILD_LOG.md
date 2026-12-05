# DA-1 Build Log — E-commerce Sales Performance Dashboard

Owner: Muhammad Farhan Younas (CodeMasters402). Built by Muse (subagent), 2026-12-05.
Method: feature by feature, test after each major feature, commit + push along the way.
Repo: https://github.com/CodeMasters402/da-1-ecommerce-sales-dashboard

## 2026-12-05 ~03:15 PKT — Setup
- Read PLAN.md + DA-1 brief (PDF pp. 3–5): Olist 9 CSVs, PostgreSQL, 15 SQL queries,
  4-page dashboard (Streamlit instead of Power BI per approved swap), insights report.
- Created project dir + Python 3.12 venv (inside project dir so it survives reboots).
- PostgreSQL install launched via apt (no Docker — containers cannot start on this VM).
- Python deps installing: pandas, sqlalchemy, psycopg2-binary, streamlit, plotly, pytest, kaggle.

## 2026-12-05 ~03:12 PKT — First push (scaffold)
- Commit `80a9b8fd` pushed to GitHub `main`: .gitignore, .env.example,
  requirements.txt, BUILD_LOG.md, src/download_data.py, src/config.py,
  src/load_data.py, src/clean_data.py, sql/create/01_create_tables.sql.
- Dataset downloaded via Kaggle CLI: 9 CSVs in data/raw/ (44.7 MB), headers
  verified against the schema. PostgreSQL 16 installed via apt.

## 2026-12-05 ~03:28 PKT — STOP: no more GitHub pushes tonight
- Farhan's order (via parent agent): do NOT upload anything to GitHub
  tonight — no snapshot-pushes, no pushes, no GitHub writes of any kind.
  Everything from here on is LOCAL ONLY. Local git commits are fine.
  Note: the scaffold commit `80a9b8fd` was already pushed BEFORE this order
  arrived; the remote repo stays exactly as it is until Farhan approves
  pushes in the morning.

## 2026-12-05 ~03:30 PKT — Database live
- The exec that started Postgres + created the DB user was aborted (no
  output). Verified: Postgres WAS running (started 22:28 UTC), but no .env,
  no user, no database existed — the abort happened before those steps.
- Created .env (chmod 600, random password), user `olist_user`, database
  `olist`; connection test passed (PostgreSQL 16.15).

## 2026-12-05 ~03:33 PKT — Data loaded + cleaned
- `src/load_data.py`: 568,960 rows loaded. Counts: customers 99,441;
  geolocation 1,000,163 -> 19,015 (deduped by zip prefix); sellers 3,095;
  products 32,951; orders 99,441; items 112,650; payments 103,886;
  reviews 99,224 -> 98,410 (deduped by review_id).
- `src/clean_data.py`: quality report printed. 610 products missing category
  -> "unknown"; 623 products with untranslated category; delivered orders
  96,478, of which late 7,827 (8.11%); avg delivery days 12.5.

## 2026-12-05 ~03:40 PKT — 15 queries + 6 views, all green
- Fixed query 08: Postgres has no round(double,int)/round(int,int) — cast
  PERCENTILE_CONT to numeric, dropped ROUND on MIN/MAX.
- Fixed query 10: a literal "%" in a SQL comment broke pandas/SQLAlchemy
  execution ("immutabledict is not a sequence"); removed bare "%" from all
  SQL comments (query 10 + view vw_state_performance).
- `src/run_queries.py`: 6 views created (vw_monthly_revenue,
  vw_category_performance, vw_state_performance, vw_customer_rfm,
  vw_customer_rfm_summary, vw_cohort_retention); all 15 queries ran clean,
  15 result CSVs saved in results/.
- Headline numbers: revenue $13,221,498; AOV $137.04; repeat rate 3.0%;
  late orders 2.57 stars vs 4.30 on-time; credit card 77% of orders;
  Nov 2017 peak $987,765 (+52.4% MoM).

## 2026-12-05 ~03:45 PKT — Tests: 14/14 pass
- tests/test_data_load.py (6) + tests/test_queries.py (8): all pass.
- One failure found and fixed during the run: 8 delivered orders have NULL
  delivery_days — verified as a genuine source-data quirk (8 delivered
  orders have no delivery date in Olist), not a pipeline bug. Test now
  asserts exactly 8.

## 2026-12-05 ~03:55 PKT — Dashboard built + verified by eye
- 4 pages under dashboard/ (app.py + db.py shared filters: date range,
  state, category, payment type + Reset). Streamlit 1.68, Plotly 7.2.
- Fixes from verification: date_input session-state warning (dropped the
  value= arg), use_container_width -> width="stretch" (deprecation),
  Revenue KPI "$13,221..." truncated -> "$13.22M", wrong caption on page 2
  ("one seller dominates" -> top seller is 1.72%, no seller dominates).
- Smoke test (tests/smoke_dashboard.py, AppTest): 5/5 pages, no exceptions.
- Screenshots with headless Chromium (Playwright, browsers already cached):
  images/00-home.png + 01..04 pages, all inspected visually — KPIs, line,
  bars, treemap, donut, stacked bars all render correctly.
- Live server left running at http://127.0.0.1:8501 (dies on host reboot;
  restart with `streamlit run dashboard/app.py`).

## 2026-12-05 ~04:00 PKT — Reports + docs done
- reports/insights.md: 5 findings + 3 recommendations, every number traced
  to a results CSV; caveats section (RFM recency-driven, 8 missing delivery
  dates, dedupe counts).
- README.md: summary, business problem, key results, architecture diagram
  (mermaid), tech stack, structure, local setup, Streamlit Cloud deploy
  instructions (hosted Postgres + Secrets), tests, "what I would improve next".
- LINKEDIN_POST.md: ~150-word draft (post only, no LinkedIn Project entry).
- .streamlit/config.toml added (light theme). requirements-dev.txt split out
  (pytest + playwright) so requirements.txt stays lean for Streamlit Cloud.

## Status at end of session (2026-12-05 ~04:05 PKT)
- COMPLETE, all local. Nothing pushed to GitHub after the 03:12 scaffold
  commit (per Farhan's stop order).
- Local git commits: 79bba5a (scaffold+pipeline+queries+dashboard),
  plus the final commit below.
- READY TO PUSH in the morning (after Farhan's approval): everything in
  the project dir except data/, venv/, .env, *.log (all gitignored).
  Suggested: `git add -A && git commit -m "DA-1 complete: ..."` is already
  done locally — the morning step is ONLY the push to GitHub.
- Still open (needs Farhan/owner account, NOT attempted): Streamlit Cloud
  deploy (needs a hosted Postgres + his Streamlit account) and the LinkedIn
  post (draft only, needs his publish).
