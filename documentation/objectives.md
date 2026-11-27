# Project Objectives

1. **Build an Auditable Data Cleaning Pipeline:**
   - Detect and quantify exact duplicates, missing `CustomerID`s, invalid dates, cancellation invoices (`C*`), non-positive quantities, and invalid unit prices.
   - Produce a clean transaction dataset (`392,692` rows) without silently discarding records, backed by `data_quality_report.csv`.

2. **Implement RFM (Recency, Frequency, Monetary) Scoring:**
   - Compute Recency (days since last purchase relative to the maximum valid transaction date), Frequency (distinct invoice count), and Monetary value (total spend) for every valid customer (`4,338` customers).
   - Score each dimension consistently from `1` to `5`.

3. **Segment the Customer Base:**
   - Classify every eligible customer into one of five mutually exclusive groups: `Champions`, `Loyal Customers`, `Potential Loyalists`, `At-Risk Customers`, and `Hibernating Customers`.

4. **Quantify Inactivity-Based Churn Risk:**
   - Classify customers as `Active` (`< 60 days`), `At Risk` (`60–90 days`), or `Inactive` (`> 90 days`) using inactivity as an observable churn proxy.
   - Measure revenue concentration across active, at-risk, and inactive customer cohorts.

5. **Deliver Cross-Platform Analytics (Oracle SQL & Power BI):**
   - Provide clean Oracle SQL schema and analytical queries for relational database deployment.
   - Prepare validated Power BI datasets, DAX measures, design specifications, and a visual theme for a 3-page interactive dashboard.

6. **Validate Results Rigorously:**
   - Verify calculations on controlled test fixtures with known ground truth and reconcile totals across all processed CSV outputs.
