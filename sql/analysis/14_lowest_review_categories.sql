-- 14_lowest_review_categories.sql
-- Business question: Which product categories get the worst reviews — and is it
-- a quality problem or just a few unhappy buyers?
-- Reviews are averaged per order first so multi-review orders are not
-- double-counted. Only categories with at least 30 reviewed orders are shown.

WITH order_reviews AS (
    SELECT order_id, AVG(review_score) AS avg_review_score
    FROM olist_order_reviews_dataset
    GROUP BY 1
)
SELECT
    p.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS reviewed_orders,
    ROUND(AVG(r.avg_review_score), 2) AS avg_review_score,
    ROUND(100.0 * COUNT(*) FILTER (WHERE r.avg_review_score <= 2) / COUNT(*), 1) AS pct_reviews_1_or_2_star,
    ROUND(AVG(oi.price), 2) AS avg_item_price
FROM olist_order_items_dataset oi
JOIN olist_orders_dataset o ON o.order_id = oi.order_id
JOIN olist_products_dataset p ON p.product_id = oi.product_id
JOIN order_reviews r ON r.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
HAVING COUNT(DISTINCT oi.order_id) >= 30
ORDER BY avg_review_score ASC
LIMIT 10;
