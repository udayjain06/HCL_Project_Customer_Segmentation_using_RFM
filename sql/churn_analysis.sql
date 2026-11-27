-- =============================================================================
-- Customer Retention & Churn Intelligence Dashboard
-- Oracle SQL: Recency, Active vs. Inactive, At-Risk & Monthly Trend Queries
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Recency Analysis & Inactivity Bucket Distribution
-- Computes recency directly from CUSTOMER_TRANSACTIONS snapshot date using TRUNC()
-- Demonstrates: CTE, DATE arithmetic, CASE, GROUP BY, Window Percentage
-- -----------------------------------------------------------------------------
WITH snapshot_ref AS (
    SELECT TRUNC(MAX(invoice_date)) AS snapshot_date
    FROM CUSTOMER_TRANSACTIONS
),
customer_recency AS (
    SELECT
        t.customer_id,
        TRUNC(MAX(t.invoice_date))                          AS last_purchase_date,
        (s.snapshot_date - TRUNC(MAX(t.invoice_date)))      AS recency_days,
        COUNT(DISTINCT t.invoice_no)                        AS frequency,
        ROUND(SUM(t.revenue), 2)                            AS monetary
    FROM CUSTOMER_TRANSACTIONS t
    CROSS JOIN snapshot_ref s
    GROUP BY
        t.customer_id,
        s.snapshot_date
)
SELECT
    CASE
        WHEN recency_days <= 30 THEN '0-30 Days (Highly Active)'
        WHEN recency_days BETWEEN 31 AND 59 THEN '31-59 Days (Active)'
        WHEN recency_days BETWEEN 60 AND 90 THEN '60-90 Days (At Risk)'
        WHEN recency_days BETWEEN 91 AND 180 THEN '91-180 Days (Inactive)'
        ELSE '> 180 Days (Deeply Inactive)'
    END                                                     AS recency_bucket,
    COUNT(*)                                                AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)      AS customer_share_pct,
    ROUND(SUM(monetary), 2)                                 AS bucket_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct
FROM customer_recency
GROUP BY
    CASE
        WHEN recency_days <= 30 THEN '0-30 Days (Highly Active)'
        WHEN recency_days BETWEEN 31 AND 59 THEN '31-59 Days (Active)'
        WHEN recency_days BETWEEN 60 AND 90 THEN '60-90 Days (At Risk)'
        WHEN recency_days BETWEEN 91 AND 180 THEN '91-180 Days (Inactive)'
        ELSE '> 180 Days (Deeply Inactive)'
    END
ORDER BY
    MIN(recency_days) ASC;

-- -----------------------------------------------------------------------------
-- Query 2: Active vs. At-Risk vs. Inactive Customers Summary
-- Demonstrates: CASE, GROUP BY, Window Share %, Retention & Churn KPIs
-- -----------------------------------------------------------------------------
SELECT
    churn_status,
    COUNT(*)                                                    AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)          AS customer_share_pct,
    ROUND(SUM(monetary), 2)                                     AS total_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(recency), 1)                                      AS avg_recency_days,
    ROUND(AVG(frequency), 2)                                    AS avg_frequency,
    ROUND(AVG(monetary), 2)                                     AS avg_customer_revenue
FROM CUSTOMER_SEGMENTS
GROUP BY
    churn_status
ORDER BY
    CASE churn_status
        WHEN 'Active' THEN 1
        WHEN 'At Risk' THEN 2
        ELSE 3
    END;

-- -----------------------------------------------------------------------------
-- Query 3: At-Risk Customer Identification (60-90 Days Inactive, Prioritized by Value)
-- Demonstrates: WHERE, JOIN, Subquery/CTE, RANK() OVER
-- -----------------------------------------------------------------------------
WITH at_risk_prioritized AS (
    SELECT
        s.customer_id,
        s.country,
        s.customer_segment,
        s.recency                               AS days_since_last_purchase,
        s.frequency                             AS total_orders,
        ROUND(s.monetary, 2)                    AS historical_revenue,
        s.rfm_score,
        r.last_purchase_date,
        RANK() OVER (ORDER BY s.monetary DESC, s.frequency DESC) AS winback_priority_rank
    FROM CUSTOMER_SEGMENTS s
    INNER JOIN CUSTOMER_RFM r
        ON s.customer_id = r.customer_id
    WHERE
        s.recency BETWEEN 60 AND 90
)
SELECT
    winback_priority_rank,
    customer_id,
    country,
    customer_segment,
    days_since_last_purchase,
    total_orders,
    historical_revenue,
    rfm_score,
    TO_CHAR(last_purchase_date, 'YYYY-MM-DD') AS last_purchase_date
FROM at_risk_prioritized
WHERE
    winback_priority_rank <= 50
ORDER BY
    winback_priority_rank ASC;

-- -----------------------------------------------------------------------------
-- Query 4: Churn Risk Matrix Across RFM Segments
-- Demonstrates: Conditional aggregation (SUM(CASE ...)), GROUP BY
-- -----------------------------------------------------------------------------
SELECT
    customer_segment,
    COUNT(*)                                                                AS total_customers,
    SUM(CASE WHEN churn_status = 'Active'   THEN 1 ELSE 0 END)              AS active_customers,
    SUM(CASE WHEN churn_status = 'At Risk'  THEN 1 ELSE 0 END)              AS at_risk_customers,
    SUM(CASE WHEN churn_status = 'Inactive' THEN 1 ELSE 0 END)              AS inactive_customers,
    ROUND(
        SUM(CASE WHEN churn_status = 'Inactive' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0),
        2
    )                                                                       AS segment_churn_rate_pct,
    ROUND(SUM(CASE WHEN churn_status = 'Inactive' THEN monetary ELSE 0 END), 2) AS inactive_revenue
FROM CUSTOMER_SEGMENTS
GROUP BY
    customer_segment
ORDER BY
    total_customers DESC;

-- -----------------------------------------------------------------------------
-- Query 5: Monthly Customer Acquisition, Retention & Revenue Trends
-- Demonstrates: CTEs, TO_CHAR, Window MIN() OVER, Month-over-Month Growth
-- -----------------------------------------------------------------------------
WITH customer_first_month AS (
    SELECT
        customer_id,
        TO_CHAR(MIN(invoice_date), 'YYYY-MM') AS cohort_month
    FROM CUSTOMER_TRANSACTIONS
    GROUP BY
        customer_id
),
monthly_metrics AS (
    SELECT
        TO_CHAR(t.invoice_date, 'YYYY-MM')                          AS year_month,
        COUNT(DISTINCT t.customer_id)                               AS active_customers,
        COUNT(DISTINCT CASE
            WHEN TO_CHAR(t.invoice_date, 'YYYY-MM') = c.cohort_month
            THEN t.customer_id
        END)                                                        AS new_customers,
        COUNT(DISTINCT t.invoice_no)                                AS total_orders,
        SUM(t.quantity)                                             AS total_units_sold,
        ROUND(SUM(t.revenue), 2)                                    AS total_revenue
    FROM CUSTOMER_TRANSACTIONS t
    INNER JOIN customer_first_month c
        ON t.customer_id = c.customer_id
    GROUP BY
        TO_CHAR(t.invoice_date, 'YYYY-MM')
)
SELECT
    year_month,
    active_customers,
    new_customers,
    (active_customers - new_customers)                              AS returning_customers,
    ROUND(
        (active_customers - new_customers) * 100.0
        / NULLIF(active_customers, 0),
        2
    )                                                               AS monthly_retention_share_pct,
    total_orders,
    total_units_sold,
    total_revenue,
    ROUND(total_revenue / NULLIF(total_orders, 0), 2)               AS avg_order_value,
    ROUND(total_revenue * 100.0 / SUM(total_revenue) OVER (), 2)    AS revenue_contribution_pct
FROM monthly_metrics
ORDER BY
    year_month ASC;
