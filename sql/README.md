# SQL — analysis queries and views

## Conventions

- **Revenue = SUM(item price) for DELIVERED orders only.** Cancelled, unavailable
  and shipped-but-not-delivered orders never generated revenue, so they are
  excluded from every revenue figure. Total order counts (all statuses) are
  shown separately in query 01.
- **Customers are counted by `customer_unique_id`**, not `customer_id` — one
  person can have several `customer_id` rows in Olist.
- **Delivery queries depend on `clean_data.py`** (`delivery_days`, `is_late`,
  `order_month`, `order_year` columns). All other queries run on the loaded
  tables as-is.
- Every query file starts with a comment stating its business question.

## The 15 analysis queries (`sql/analysis/`)

| # | File | Question |
|---|------|----------|
| 1 | `01_total_revenue_orders_customers_aov.sql` | Total revenue, orders, customers, average order value |
| 2 | `02_monthly_revenue_mom_growth.sql` | Monthly revenue + month-over-month growth % (LAG) |
| 3 | `03_running_total_revenue.sql` | Running total of revenue by month |
| 4 | `04_top_categories_by_revenue.sql` | Top 10 product categories by revenue |
| 5 | `05_top_sellers_by_revenue_ranked.sql` | Top 10 sellers by revenue, RANK() |
| 6 | `06_revenue_orders_by_state.sql` | Revenue and orders by customer state |
| 7 | `07_repeat_customer_rate.sql` | Repeat customer rate |
| 8 | `08_avg_delivery_days_by_state.sql` | Average delivery days by state |
| 9 | `09_ontime_vs_late_delivery_reviews.sql` | On-time vs late delivery % and review-score effect |
| 10 | `10_payment_method_share.sql` | Payment method share (credit card, boleto, voucher, debit) |
| 11 | `11_avg_installments_by_order_value_band.sql` | Average installments by order value band |
| 12 | `12_orders_by_weekday_hour.sql` | Orders by day of week and hour |
| 13 | `13_rfm_customer_segments.sql` | Customer segments using RFM |
| 14 | `14_lowest_review_categories.sql` | Categories with the lowest review scores |
| 15 | `15_cohort_retention.sql` | Cohort retention (month 1–3) |

## Views (`sql/views/`)

| View | Purpose |
|------|---------|
| `vw_monthly_revenue` | Monthly revenue, orders, MoM growth, running total |
| `vw_category_performance` | Revenue, orders, price and review score per category |
| `vw_state_performance` | Revenue, orders, customers, delivery days, on-time % per state |
| `vw_customer_rfm` | Per-customer recency, frequency, monetary + segment |

## Running them

```bash
# from the project root, with .env configured and data loaded
psql "$DATABASE_URL" -f sql/analysis/01_total_revenue_orders_customers_aov.sql
# or run all 15 and save the results:
for f in sql/analysis/*.sql; do
  echo "=== $f ==="; psql "$DATABASE_URL" -f "$f"
done
```

Results are saved in `results/` (one CSV per query, produced by `src/run_queries.py`).
