-- vw_customer_rfm_summary.sql
-- RFM segment counts (same logic as sql/analysis/13_rfm_customer_segments.sql).
-- Powers the Customers page segment chart.

CREATE OR REPLACE VIEW vw_customer_rfm_summary AS
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(AVG(recency_days), 0) AS avg_recency_days
FROM vw_customer_rfm
GROUP BY 1;
