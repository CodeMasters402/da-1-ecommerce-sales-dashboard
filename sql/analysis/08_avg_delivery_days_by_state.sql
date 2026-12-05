-- 08_avg_delivery_days_by_state.sql
-- Business question: How long does delivery take in each state, and where is it
-- slowest? Uses the cleaned delivery_days column (see clean_data.py).

SELECT
    c.customer_state AS state,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days,
    MIN(o.delivery_days) AS min_delivery_days,
    MAX(o.delivery_days) AS max_delivery_days,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY o.delivery_days)::numeric, 1) AS median_delivery_days
FROM olist_orders_dataset o
JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.delivery_days IS NOT NULL
GROUP BY 1
ORDER BY avg_delivery_days DESC;
