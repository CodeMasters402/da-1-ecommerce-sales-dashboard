-- 01_total_revenue_orders_customers_aov.sql
-- Business question: How much money did Olist make, how many orders were placed,
-- how big is the customer base, and what is the average order value?
-- Definition: revenue = SUM(item price) for DELIVERED orders only (cancelled /
-- unavailable orders never generated revenue). Customers are counted by
-- customer_unique_id (one person can have several customer_id rows).

WITH delivered AS (
    SELECT o.order_id, o.customer_id, oi.price
    FROM olist_orders_dataset o
    JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
)
SELECT
    (SELECT COUNT(*) FROM olist_orders_dataset)          AS total_orders_all_statuses,
    (SELECT COUNT(DISTINCT order_id) FROM delivered)     AS delivered_orders,
    (SELECT COUNT(DISTINCT c.customer_unique_id)
     FROM delivered d
     JOIN olist_customers_dataset c ON c.customer_id = d.customer_id) AS customers,
    ROUND(SUM(price), 2)                                  AS total_revenue,
    ROUND(SUM(price) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND(AVG(price), 2)                                  AS average_item_price
FROM delivered;
