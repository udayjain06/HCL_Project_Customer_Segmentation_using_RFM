# Oracle Execution Report — Customer Segmentation using RFM

**Audit date:** 2026-11-27
**Status:** NOT EXECUTED

## Environment and connection check

- Oracle Database version: **Not available**.
- SQL*Plus, SQL*Loader, SQLcl, SQL Developer, and `lsnrctl`: no executable was found on PATH.
- Oracle client/database directories were not present in the standard checked locations.
- `ORACLE_HOME`, `ORACLE_SID`, and `TNS_ADMIN` were not set; no `tnsnames.ora`, `sqlnet.ora`, or SQL Developer connection file was found in the inspected user configuration locations.
- A local TCP probe to `127.0.0.1:1521` did not connect.
- Windows service/package inventory was restricted by the managed environment. No credentials or connection settings were available to attempt a remote connection.
- No accessible local Oracle installation was detected; none was installed or configured by this task.

## Execution results

| Check | Status | Result |
|---|---|---|
| Oracle version and connection | NOT EXECUTED | No Oracle client/configuration or reachable local listener was available. |
| Schema DDL | NOT EXECUTED | No tables or constraints were created in a live Oracle database. |
| CSV loading | NOT EXECUTED | No SQL*Loader run occurred; loaded and rejected row counts are unavailable (not zero). |
| Customer analytical SQL | NOT EXECUTED | Seven query sections in `sql/customer_analysis.sql` were not run. |
| Churn analytical SQL | NOT EXECUTED | Five query sections in `sql/churn_analysis.sql` were not run. |
| Analytical views | NOT EXECUTED | `VW_RFM_CUSTOMER_360`, `VW_RFM_SEGMENT_SUMMARY`, and `VW_MONTHLY_SALES_SUMMARY` were not compiled or queried. |
| Oracle/Python reconciliation | NOT EXECUTED | No Oracle result set was available for comparison. |

No Oracle runtime errors or resolutions can be reported because execution was not possible. The SQL and SQL*Loader files remain prepared; this report does not claim that static review proves runtime compatibility.

## Python reference values

The existing local exports provide comparison targets for a future Oracle run:

- Cleaned purchase transactions: **392,692**
- Eligible customers and customer-segment rows: **4,338**
- Distinct cleaned invoices: **18,532**
- Customer segments: **5**
- Cleaned revenue: **GBP 8,887,208.89**
- Independent manual RFM check: **20/20 matched**

These figures describe the supplied Python exports; they are not Oracle execution results.

## Steps to execute when Oracle access is available

1. Use Oracle Database 12c or later with SQL*Plus and SQL*Loader, or SQLcl plus SQL*Loader, and a securely configured account.
2. From `D:\HCL_Project`, follow the ordered commands in `sql/load_data.md`: create the schema, load RFM customers, load segments, load cleaned transactions, create the three views, then run both analytical scripts.
3. Inspect every SQL*Loader log and any `.bad` file. Do not continue until rejected rows are explained; expected reference counts are listed above.
4. Run the reconciliation SQL in `sql/load_data.md`, query each view, and record Oracle version, loaded/rejected counts, query results, and any differences in this report.
5. Update the status to PASS only after the live database returns verified results that reconcile to the Python references.

## Remaining limitation

Live schema creation, data loading, query execution, view compilation, and cross-validation require access to an Oracle database and client tools. Those tools were unavailable in this environment; no database was installed.
