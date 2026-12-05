-- 07_repeat_customer_rate.sql
-- Business question: Do customers come back, or is Olist mostly one-time buyers?
-- A repeat customer has more than one DELIVERED order (counted by
-- customer_unique_id, so one person = one customer).

WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS n_orders
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE n_orders = 1) AS one_time_customers,
    COUNT(*) FILTER (WHERE n_orders > 1) AS repeat_customers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE n_orders > 1) / COUNT(*), 2) AS repeat_rate_pct,
    ROUND(AVG(n_orders), 2) AS avg_orders_per_customer,
    MAX(n_orders) AS max_orders_by_one_customer
FROM customer_orders;
