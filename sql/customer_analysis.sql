-- =============================================================================
-- Customer Retention & Churn Intelligence Dashboard
-- Oracle SQL: Customer Revenue, Frequency, Top Customers & Segment Queries
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Customer-Wise Revenue and Order Summary
-- Demonstrates: SELECT, GROUP BY, HAVING, JOIN, ROUND, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    t.customer_id,
    r.country,
    COUNT(DISTINCT t.invoice_no)        AS order_count,
    COUNT(*)                            AS line_item_count,
    SUM(t.quantity)                     AS total_units_purchased,
    ROUND(SUM(t.revenue), 2)            AS total_revenue,
    ROUND(SUM(t.revenue) / NULLIF(COUNT(DISTINCT t.invoice_no), 0), 2) AS avg_order_value
FROM CUSTOMER_TRANSACTIONS t
INNER JOIN CUSTOMER_RFM r
    ON t.customer_id = r.customer_id
GROUP BY
    t.customer_id,
    r.country
HAVING
    SUM(t.revenue) > 0
ORDER BY
    total_revenue DESC;

-- -----------------------------------------------------------------------------
-- Query 2: Customer Purchase Frequency Distribution
-- Demonstrates: Subquery, CASE, GROUP BY, Percentage Share
-- -----------------------------------------------------------------------------
SELECT
    frequency_tier,
    COUNT(*)                                                AS customer_count,
    ROUND(SUM(monetary), 2)                                 AS total_revenue,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)      AS customer_share_pct,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct
FROM (
    SELECT
        customer_id,
        frequency,
        monetary,
        CASE
            WHEN frequency = 1 THEN '1 Order (One-Time)'
            WHEN frequency BETWEEN 2 AND 3 THEN '2-3 Orders (Occasional)'
            WHEN frequency BETWEEN 4 AND 9 THEN '4-9 Orders (Repeat)'
            ELSE '10+ Orders (High-Frequency)'
        END AS frequency_tier
    FROM CUSTOMER_RFM
) freq_buckets
GROUP BY
    frequency_tier
ORDER BY
    total_revenue DESC;

-- -----------------------------------------------------------------------------
-- Query 3: Top 10 Customers by Total Revenue
-- Demonstrates: CTE (WITH), JOIN, RANK() OVER, Analytical Window Functions
-- -----------------------------------------------------------------------------
WITH customer_ranking AS (
    SELECT
        r.customer_id,
        r.country,
        s.customer_segment,
        s.churn_status,
        r.recency,
        r.frequency,
        r.monetary,
        ROUND(r.monetary * 100.0 / NULLIF(SUM(r.monetary) OVER (), 0), 2) AS revenue_contribution_pct,
        RANK() OVER (ORDER BY r.monetary DESC, r.frequency DESC) AS revenue_rank
    FROM CUSTOMER_RFM r
    INNER JOIN CUSTOMER_SEGMENTS s
        ON r.customer_id = s.customer_id
)
SELECT
    revenue_rank,
    customer_id,
    country,
    customer_segment,
    churn_status,
    recency                                 AS days_since_last_purchase,
    frequency                               AS distinct_orders,
    ROUND(monetary, 2)                      AS total_revenue,
    revenue_contribution_pct
FROM customer_ranking
WHERE
    revenue_rank <= 10
ORDER BY
    revenue_rank ASC;

-- -----------------------------------------------------------------------------
-- Query 4: Segment-Wise Revenue, Customer Count & Revenue Contribution %
-- Demonstrates: GROUP BY, Analytical SUM() OVER (), RANK(), CASE ordering
-- -----------------------------------------------------------------------------
SELECT
    customer_segment,
    COUNT(*)                                                    AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)          AS customer_share_pct,
    ROUND(SUM(monetary), 2)                                     AS segment_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS revenue_contribution_pct,
    ROUND(AVG(monetary), 2)                                     AS avg_customer_revenue,
    ROUND(AVG(frequency), 2)                                    AS avg_frequency,
    ROUND(AVG(recency), 1)                                      AS avg_recency_days,
    RANK() OVER (ORDER BY SUM(monetary) DESC)                   AS revenue_rank
FROM CUSTOMER_SEGMENTS
GROUP BY
    customer_segment
ORDER BY
    segment_revenue DESC;

-- -----------------------------------------------------------------------------
-- Query 5: Country-Wise Customer & Revenue Contribution (Top 10 Markets)
-- Demonstrates: CTE, GROUP BY, HAVING, Window Percentage
-- -----------------------------------------------------------------------------
WITH country_summary AS (
    SELECT
        t.country,
        COUNT(DISTINCT t.customer_id)       AS total_customers,
        COUNT(DISTINCT t.invoice_no)        AS total_orders,
        ROUND(SUM(t.revenue), 2)            AS total_revenue,
        ROUND(SUM(t.revenue) * 100.0 / SUM(SUM(t.revenue)) OVER (), 2) AS revenue_share_pct,
        RANK() OVER (ORDER BY SUM(t.revenue) DESC) AS country_rank
    FROM CUSTOMER_TRANSACTIONS t
    GROUP BY
        t.country
    HAVING
        COUNT(DISTINCT t.customer_id) >= 1
)
SELECT
    country_rank,
    country,
    total_customers,
    total_orders,
    total_revenue,
    revenue_share_pct
FROM country_summary
WHERE
    country_rank <= 10
ORDER BY
    country_rank ASC;


-- -----------------------------------------------------------------------------
-- Query 6: One-Order Customers
-- Demonstrates: filtered customer-level analysis and joins
-- -----------------------------------------------------------------------------
SELECT
    r.customer_id,
    r.country,
    r.first_purchase_date,
    r.last_purchase_date,
    r.monetary AS lifetime_revenue,
    s.customer_segment,
    s.churn_status
FROM CUSTOMER_RFM r
JOIN CUSTOMER_SEGMENTS s
    ON s.customer_id = r.customer_id
WHERE r.frequency = 1
ORDER BY r.monetary DESC, r.customer_id;

-- -----------------------------------------------------------------------------
-- Query 7: Customer RFM Scores and Segment Assignment
-- Demonstrates: RFM score inspection across all eligible customers
-- -----------------------------------------------------------------------------
SELECT
    customer_id,
    country,
    recency,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    rfm_score,
    rfm_total,
    customer_segment
FROM VW_RFM_CUSTOMER_360
ORDER BY rfm_total DESC, monetary DESC, customer_id;
