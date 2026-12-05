-- vw_customer_rfm.sql
-- One row per customer: recency (days since last delivered order), frequency
-- (delivered orders), monetary (total spend) and RFM segment.
-- Powers the Customers page. Reference date = latest purchase in the data.

CREATE OR REPLACE VIEW vw_customer_rfm AS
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
    customer_unique_id,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
        WHEN f_score >= 4 THEN 'Loyal customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Hibernating'
        ELSE 'Potential loyalists'
    END AS segment
FROM scored;
