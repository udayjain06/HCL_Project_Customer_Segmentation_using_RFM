# Load the CSV Exports into Oracle

These SQL*Loader control files map the three generated CSV exports to the Oracle 12c+ tables in `schema.sql`. They skip the header row, preserve quoted CSV fields, and load rows in foreign-key order. `analytics_views.sql` adds customer, segment, and monthly sales views after the tables exist.

## Prerequisites

- Oracle Database 12c or later and the Oracle SQL*Plus / SQL*Loader client.
- Run commands from the project root so the relative `INFILE` paths resolve.
- Generate the CSVs first with the three commands in the project README.

## Create tables and load

```powershell
Set-Location D:\HCL_Project
sqlplus username@//hostname:1521/service_name @sql/schema.sql
sqlldr username@//hostname:1521/service_name control=sql/customer_rfm.ctl log=customer_rfm_load.log bad=customer_rfm.bad
sqlldr username@//hostname:1521/service_name control=sql/customer_segments.ctl log=customer_segments_load.log bad=customer_segments.bad
sqlldr username@//hostname:1521/service_name control=sql/customer_transactions.ctl log=customer_transactions_load.log bad=customer_transactions.bad
sqlplus username@//hostname:1521/service_name @sql/analytics_views.sql
sqlplus username@//hostname:1521/service_name @sql/customer_analysis.sql
sqlplus username@//hostname:1521/service_name @sql/churn_analysis.sql
```

Review each SQL*Loader log for loaded and rejected row totals and inspect any generated `.bad` file before continuing. The analytical scripts above must run after the views are created because customer analysis Query 7 reads `VW_RFM_CUSTOMER_360`.

Oracle prompts for the password. Do not put credentials in the control files or command history. The controls use `APPEND`; clear the three target tables in child-to-parent order before a full reload (`CUSTOMER_TRANSACTIONS`, `CUSTOMER_SEGMENTS`, `CUSTOMER_RFM`). The DDL is intended for a clean schema; the optional drop statements at its top are commented out.

## Analytical views

`analytics_views.sql` creates `VW_RFM_CUSTOMER_360`, `VW_RFM_SEGMENT_SUMMARY`, and `VW_MONTHLY_SALES_SUMMARY`. Query them after creation to inspect the joined RFM snapshot, segment contribution, and monthly sales.

## Reconcile the load

Run after SQL*Loader reports zero rejected rows:

```sql
SELECT COUNT(*) AS customer_count FROM CUSTOMER_RFM;
SELECT COUNT(*) AS segment_count FROM CUSTOMER_SEGMENTS;
SELECT COUNT(*) AS transaction_lines FROM CUSTOMER_TRANSACTIONS;
SELECT ROUND(SUM(revenue), 2) AS total_revenue FROM CUSTOMER_TRANSACTIONS;
SELECT customer_segment, COUNT(*) AS customers
FROM CUSTOMER_SEGMENTS
GROUP BY customer_segment
ORDER BY customer_segment;
```

Expected values for the supplied UCI snapshot: `4,338` customers, `4,338` segments, `392,692` transaction lines, and `8,887,208.89` GBP total revenue. These are reference targets; Oracle execution is still pending until a database and client are available.
