-- 10_payment_method_share.sql
-- Business question: How do customers pay — credit card, boleto, voucher, debit —
-- and where does the money come from?
-- Share is shown both by payment value and by number of orders using the method
-- (one order can use more than one method, so the order shares can exceed 100 percent).

WITH delivered_payments AS (
    SELECT p.payment_type, p.payment_value, p.order_id
    FROM olist_order_payments_dataset p
    JOIN olist_orders_dataset o ON o.order_id = p.order_id
    WHERE o.order_status = 'delivered'
),
totals AS (
    SELECT COUNT(DISTINCT order_id) AS delivered_orders,
           SUM(payment_value) AS total_value
    FROM delivered_payments
)
SELECT
    dp.payment_type,
    COUNT(*) AS payment_rows,
    COUNT(DISTINCT dp.order_id) AS orders_using_method,
    ROUND(100.0 * COUNT(DISTINCT dp.order_id) / t.delivered_orders, 2) AS pct_of_orders,
    ROUND(SUM(dp.payment_value), 2) AS total_value,
    ROUND(100.0 * SUM(dp.payment_value) / t.total_value, 2) AS pct_of_value,
    ROUND(AVG(dp.payment_value), 2) AS avg_payment_value
FROM delivered_payments dp
CROSS JOIN totals t
GROUP BY 1, t.delivered_orders, t.total_value
ORDER BY total_value DESC;
