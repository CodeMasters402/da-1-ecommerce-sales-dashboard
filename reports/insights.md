# Olist E-commerce — Insights Report

**Dataset:** Olist Brazilian e-commerce, Sep 2016 – Aug 2018 (Kaggle `olistbr/brazilian-ecommerce`)
**Scope:** 99,441 orders, 96,478 delivered, 93,358 customers, 112,650 items, 3,095 sellers
**Revenue definition:** sum of item prices for delivered orders only = **$13,221,498**
**Method:** 15 SQL queries (`sql/analysis/`) + 6 views, run against PostgreSQL 16.
Every number below comes from a saved query result in `results/`.

---

## 5 findings

### 1. Growth stalled after the November 2017 peak
Monthly revenue climbed almost every month through 2017, from $111,798 in
January to a peak of **$987,765 in November 2017 (+52.4% month-over-month,
the Black Friday month)** — then flattened. Every month of 2018 landed
between $826,437 and $977,545, with no new high. The business found its
ceiling at roughly $850k–$980k of monthly revenue and stopped growing.
*Source: `02_monthly_revenue_mom_growth.csv`*

### 2. One state is the business
São Paulo alone produced **$5,067,633 — 38.3% of all revenue** — from
39,156 customers. The top three states (SP, RJ, MG) together are **63.4%**
of revenue. By contrast the slowest-delivery states in the north (RR, AP,
AM) barely register in sales. Olist is a south-east business with a
long tail of tiny states.
*Source: `06_revenue_orders_by_state.csv`*

### 3. Almost nobody comes back
Only **2,801 of 93,358 customers (3.0%) ever placed a second order**; the
average customer places 1.03 orders. Cohort retention confirms it: of the
customers who first bought in January 2017, **0.3% came back the next
month**; the best cohort (November 2017) retained 0.6% in month 1. Every
month's revenue is almost entirely new customers — growth is 100%
acquisition-driven.
*Source: `07_repeat_customer_rate.csv`, `15_cohort_retention.csv`*

### 4. Late delivery is the biggest satisfaction lever
**8.11% of delivered orders (7,826) arrived late.** Late orders average
**2.57 stars vs 4.30 for on-time orders — a 1.73-star gap.** The worst
states are the remote north: Roraima averages **29.3 days** to deliver
(average across Brazil: 12.5 days), Amapá 27.2, Amazonas 26.4, and the
longest single delivery took 196 days. Delivery reliability, not product
quality, is what customers punish in reviews.
*Source: `08_avg_delivery_days_by_state.csv`, `09_ontime_vs_late_delivery_reviews.csv`*

### 5. Credit card and installments drive the big baskets
Credit card is **77.0% of orders and 78.5% of payment value**; boleto is
19.9% of orders. Installments scale with basket size: orders under $100
average **2.0 installments**, orders of $1,000+ average **6.58**. The
top category is health & beauty ($1,233,132, 9.3% of revenue), and no
single seller dominates — the top seller holds just **1.72%** of revenue.
*Source: `04_top_categories_by_revenue.csv`, `05_top_sellers_by_revenue_ranked.csv`,
`10_payment_method_share.csv`, `11_avg_installments_by_order_value_band.csv`*

---

## 3 recommendations

### 1. Fix delivery promises in the north before spending on marketing
Roraima, Amapá and Amazonas wait 26–29 days on average and produce the
worst reviews. Set honest estimated delivery dates for remote states
(under-promising beats a late delivery that costs 1.7 stars) and prioritise
logistics partnerships there. A 1-point cut in the late rate is ~965 fewer
late orders across the dataset, each moving from ~2.57 toward ~4.30 stars.

### 2. Build retention — the cheapest growth available
With a 3.0% repeat rate, even lifting it to 5% would add roughly **1,900
repeat customers** on the current base, without buying a single new one.
Start with post-purchase follow-up emails and a simple loyalty offer for
the 22,429 "Loyal customers" and 14,913 "Champions" identified by the RFM
segmentation — they are the only segments that have bought more than once
at any scale.

### 3. Defend November and grow beyond São Paulo
November 2017 was the best month ever (+52% MoM) and 2018 never matched
it — plan inventory, seller capacity and promotions around Black Friday
as the year's main event. At the same time, RJ and MG already deliver
$1.76M and $1.55M; targeted campaigns there (and in the under-served
south, RS/PR) reduce the 38% dependence on São Paulo.

---

## Caveats (read before quoting these numbers)

- **RFM segments are driven by recency, not frequency.** 97% of customers
  have exactly one order, so the frequency score has almost no spread
  (average 1.0–1.09 orders in every segment). Treat the segments as
  recency/monetary groupings, not true loyalty tiers.
- **8 delivered orders have no delivery date** in the source data, so
  `delivery_days` is NULL for them; they are excluded from delivery-time
  figures (96,470 orders with dates, not 96,478).
- **Geolocation was deduped** from 1,000,163 rows to 19,015 unique zip
  prefixes; reviews were deduped from 99,224 to 98,410 by `review_id`.
- Revenue excludes cancelled/unavailable orders (2,963 orders). Including
  them would overstate revenue, since they never generated payment.
