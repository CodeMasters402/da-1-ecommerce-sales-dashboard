-- 13_rfm_customer_segments.sql
-- Business question: Which customers are most valuable, and who is drifting away?
-- RFM = Recency (days since last delivered order), Frequency (delivered orders),
-- Monetary (total spend). Each dimension is scored 1–5 with NTILE, then customers
-- are grouped into segments by rule. Reference date = latest purchase in the data.

WITH reference_date AS (
    SELECT MAX(order_purchase_timestamp)::date AS ref_date
    FROM olist_orders_dataset
    WHERE order_status = 'delivered'
),
rfm AS (
    SELECT
        c.customer_unique_id,
        (SELECT ref_date FROM reference_date) - MAX(o.order_purchase_timestamp)::date AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.price), 2) AS monetary
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
),
scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm
)
SELECT
    CASE
        WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
        WHEN f_score >= 4 THEN 'Loyal customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Hibernating'
        ELSE 'Potential loyalists'
    END AS segment,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(AVG(recency_days), 0) AS avg_recency_days
FROM scored
GROUP BY 1
ORDER BY customers DESC;
