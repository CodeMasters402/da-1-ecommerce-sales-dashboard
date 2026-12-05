-- vw_state_performance.sql
-- One row per customer state: revenue, orders, customers, average delivery
-- days and on-time delivery share. Powers the Executive Overview and
-- Delivery & Satisfaction pages.

CREATE OR REPLACE VIEW vw_state_performance AS
SELECT
    c.customer_state AS state,
    COUNT(DISTINCT c.customer_unique_id) AS customers,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.price), 2) AS revenue,
    ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * COUNT(*) FILTER (WHERE o.is_late IS FALSE)
        / NULLIF(COUNT(*) FILTER (WHERE o.is_late IS NOT NULL), 0), 1) AS ontime_pct
FROM olist_orders_dataset o
JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1;
