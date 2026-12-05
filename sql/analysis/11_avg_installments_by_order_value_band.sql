-- 11_avg_installments_by_order_value_band.sql
-- Business question: Do customers split bigger orders into more installments?
-- Order value = total payment value of the order; installments = the largest
-- installment count on any of the order's payment rows.

WITH order_values AS (
    SELECT
        o.order_id,
        SUM(p.payment_value) AS order_value,
        MAX(p.payment_installments) AS installments
    FROM olist_orders_dataset o
    JOIN olist_order_payments_dataset p ON p.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    CASE
        WHEN order_value < 100 THEN 'under $100'
        WHEN order_value < 250 THEN '$100 – $249'
        WHEN order_value < 500 THEN '$250 – $499'
        WHEN order_value < 1000 THEN '$500 – $999'
        ELSE '$1,000+'
    END AS order_value_band,
    COUNT(*) AS orders,
    ROUND(AVG(installments), 2) AS avg_installments,
    ROUND(AVG(order_value), 2) AS avg_order_value,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM order_values
GROUP BY 1
ORDER BY MIN(order_value);
