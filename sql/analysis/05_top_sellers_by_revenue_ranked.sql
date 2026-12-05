-- 05_top_sellers_by_revenue_ranked.sql
-- Business question: Who are the top 10 sellers by revenue, and how far ahead
-- is the leader? Ranked with RANK() so ties share a rank.

WITH seller_revenue AS (
    SELECT
        oi.seller_id,
        s.seller_state,
        COUNT(DISTINCT oi.order_id) AS orders,
        COUNT(*) AS items_sold,
        ROUND(SUM(oi.price), 2) AS revenue
    FROM olist_order_items_dataset oi
    JOIN olist_orders_dataset o ON o.order_id = oi.order_id
    JOIN olist_sellers_dataset s ON s.seller_id = oi.seller_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1, 2
)
SELECT
    RANK() OVER (ORDER BY revenue DESC) AS revenue_rank,
    seller_id,
    seller_state,
    orders,
    items_sold,
    revenue,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS revenue_share_pct
FROM seller_revenue
ORDER BY revenue DESC
LIMIT 10;
