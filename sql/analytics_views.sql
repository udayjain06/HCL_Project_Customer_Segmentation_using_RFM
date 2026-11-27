-- Oracle 12c+ analytical views. Run after sql/schema.sql.

CREATE OR REPLACE VIEW VW_RFM_CUSTOMER_360 AS
SELECT
    r.customer_id,
    r.country,
    r.snapshot_date,
    r.first_purchase_date,
    r.last_purchase_date,
    r.recency,
    r.frequency,
    r.monetary,
    r.r_score,
    r.f_score,
    r.m_score,
    r.rfm_score,
    r.rfm_total,
    s.customer_segment,
    s.revenue_share_pct,
    s.churn_status,
    s.inactivity_bucket
FROM CUSTOMER_RFM r
JOIN CUSTOMER_SEGMENTS s
    ON s.customer_id = r.customer_id;

CREATE OR REPLACE VIEW VW_RFM_SEGMENT_SUMMARY AS
SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100 / NULLIF(SUM(COUNT(*)) OVER (), 0), 2) AS customer_share_pct,
    ROUND(SUM(monetary), 2) AS segment_revenue,
    ROUND(SUM(monetary) * 100 / NULLIF(SUM(SUM(monetary)) OVER (), 0), 2) AS revenue_share_pct,
    ROUND(AVG(recency), 1) AS average_recency_days,
    ROUND(AVG(frequency), 2) AS average_frequency
FROM CUSTOMER_SEGMENTS
GROUP BY customer_segment;

CREATE OR REPLACE VIEW VW_MONTHLY_SALES_SUMMARY AS
SELECT
    TRUNC(invoice_date, 'MM') AS month_start_date,
    TO_CHAR(TRUNC(invoice_date, 'MM'), 'YYYY-MM') AS year_month,
    COUNT(DISTINCT customer_id) AS active_customers,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(revenue), 2) AS total_revenue
FROM CUSTOMER_TRANSACTIONS
GROUP BY
    TRUNC(invoice_date, 'MM'),
    TO_CHAR(TRUNC(invoice_date, 'MM'), 'YYYY-MM');
