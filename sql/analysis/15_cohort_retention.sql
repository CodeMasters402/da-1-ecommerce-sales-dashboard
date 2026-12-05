-- 15_cohort_retention.sql
-- Business question: Of the customers who first bought in a given month, how
-- many came back 1, 2 and 3 months later? (Cohort retention.)
-- Cohort = month of a customer's first DELIVERED order. Retention is the share
-- of the cohort with at least one delivered order in the later month.

WITH first_purchase AS (
    SELECT
        c.customer_unique_id,
        DATE_TRUNC('month', MIN(o.order_purchase_timestamp)) AS cohort_month
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
),
activity AS (
    SELECT
        fp.customer_unique_id,
        fp.cohort_month,
        (EXTRACT(YEAR FROM DATE_TRUNC('month', o.order_purchase_timestamp)) * 12
         + EXTRACT(MONTH FROM DATE_TRUNC('month', o.order_purchase_timestamp)))
        - (EXTRACT(YEAR FROM fp.cohort_month) * 12
           + EXTRACT(MONTH FROM fp.cohort_month)) AS month_index
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    JOIN first_purchase fp ON fp.customer_unique_id = c.customer_unique_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1, 2, 3
)
SELECT
    cohort_month,
    COUNT(DISTINCT customer_unique_id) AS cohort_size,
    COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 1) AS active_month_1,
    ROUND(100.0 * COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 1)
        / NULLIF(COUNT(DISTINCT customer_unique_id), 0), 1) AS retention_month_1_pct,
    COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 2) AS active_month_2,
    ROUND(100.0 * COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 2)
        / NULLIF(COUNT(DISTINCT customer_unique_id), 0), 1) AS retention_month_2_pct,
    COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 3) AS active_month_3,
    ROUND(100.0 * COUNT(DISTINCT customer_unique_id) FILTER (WHERE month_index = 3)
        / NULLIF(COUNT(DISTINCT customer_unique_id), 0), 1) AS retention_month_3_pct
FROM activity
GROUP BY 1
ORDER BY 1;
