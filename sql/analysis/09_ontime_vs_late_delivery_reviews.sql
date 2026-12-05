-- 09_ontime_vs_late_delivery_reviews.sql
-- Business question: How often are deliveries late, and does lateness hurt
-- review scores? Uses the cleaned is_late flag (delivered after the estimated
-- date). Reviews are averaged per order first so multi-review orders are not
-- double-counted.

WITH order_reviews AS (
    SELECT order_id, AVG(review_score) AS avg_review_score
    FROM olist_order_reviews_dataset
    GROUP BY 1
)
SELECT
    CASE WHEN o.is_late THEN 'late' ELSE 'on_time' END AS delivery_status,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(r.avg_review_score), 2) AS avg_review_score,
    COUNT(r.order_id) AS orders_with_a_review
FROM olist_orders_dataset o
LEFT JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.is_late IS NOT NULL
GROUP BY 1
ORDER BY 1;
