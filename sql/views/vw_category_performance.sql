-- vw_category_performance.sql
-- One row per product category: revenue, orders, items, average price and
-- average review score. Powers the Products & Sellers page.

CREATE OR REPLACE VIEW vw_category_performance AS
WITH order_reviews AS (
    SELECT order_id, AVG(review_score) AS avg_review_score
    FROM olist_order_reviews_dataset
    GROUP BY 1
)
SELECT
    p.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS orders,
    COUNT(*) AS items_sold,
    ROUND(SUM(oi.price), 2) AS revenue,
    ROUND(AVG(oi.price), 2) AS avg_item_price,
    ROUND(AVG(r.avg_review_score), 2) AS avg_review_score,
    COUNT(DISTINCT oi.seller_id) AS sellers
FROM olist_order_items_dataset oi
JOIN olist_orders_dataset o ON o.order_id = oi.order_id
JOIN olist_products_dataset p ON p.product_id = oi.product_id
LEFT JOIN order_reviews r ON r.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1;
