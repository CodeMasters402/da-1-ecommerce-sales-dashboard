-- 03_running_total_revenue.sql
-- Business question: What is the cumulative revenue over time — how quickly did
-- Olist reach each revenue milestone?
-- Window SUM() gives the running total month by month.

WITH monthly AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
        ROUND(SUM(oi.price), 2) AS revenue
    FROM olist_orders_dataset o
    JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    month,
    revenue,
    ROUND(SUM(revenue) OVER (
        ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2) AS running_total_revenue,
    ROUND(100.0 * SUM(revenue) OVER (
        ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) / SUM(revenue) OVER (), 2) AS pct_of_total_revenue
FROM monthly
ORDER BY month;
