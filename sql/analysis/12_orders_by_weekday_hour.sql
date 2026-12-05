-- 12_orders_by_weekday_hour.sql
-- Business question: When do customers shop — which days of the week and hours
-- of the day are busiest? Useful for staffing and marketing timing.
-- DOW: 0 = Sunday ... 6 = Saturday (PostgreSQL EXTRACT(DOW)).

SELECT
    EXTRACT(DOW FROM o.order_purchase_timestamp) AS day_of_week_num,
    TO_CHAR(o.order_purchase_timestamp, 'Day') AS day_of_week,
    EXTRACT(HOUR FROM o.order_purchase_timestamp) AS hour_of_day,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM olist_orders_dataset o
WHERE o.order_status = 'delivered'
GROUP BY 1, 2, 3
ORDER BY 1, 3;
