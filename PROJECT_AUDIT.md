# Final Project Audit — Customer Segmentation using RFM

**Project:** HCL Data Analyst Project 1 — Retail and E-commerce
**Audit date:** 2026-11-27
**Dataset:** UCI Online Retail (`data/raw/Online_Retail.xlsx`)
**Local verification:** Python 3.13.12, pytest 9.2.0; `pytest -v` — 5 passed, 2 environment warnings.
**Git target:** `https://github.com/udayjain06/HCL_Project_Customer_Segmentation_using_RFM.git`, branch `main`.

## Requirement-by-requirement status

| Requirement | Status | Evidence |
|---|---|---|
| Dataset acquisition and attribution | PASS | UCI workbook present (23,715,344 bytes), 541,909 data rows and 8 columns; redistribution attribution and CC BY 4.0 source citation are in README. |
| Data cleaning | PASS | Cleaned export has 392,692 rows. Quality cascade reconciles 541,909 − 5,268 − 135,037 − 8,872 − 40 = 392,692; raw anomaly counts are recorded in `data/processed/data_quality_report.csv`. |
| RFM metrics and scoring | PASS | 4,338 customer rows; snapshot `2011-12-09`; cleaned and RFM monetary totals both GBP 8,887,208.89. Controlled fixtures verify direction and score range; ties are deterministic. |
| Customer segmentation | PASS | Five observed segments cover 4,338 unique customers; segment revenue totals GBP 8,887,208.89. Unit tests check exhaustive 125 score combinations. |
| 20-customer manual check | PASS | `documentation/customer_hand_check.csv` has 20 selected records and 20 `PASS` results, reconciled to RFM and segment exports. |
| One-order customer test | PASS | Controlled fixture asserts a customer with one distinct invoice has Frequency = 1. |
| Refund/cancellation handling test | PASS | Controlled fixture includes a `C` invoice and negative quantity; both are excluded and counted in the cleaning audit. |
| Tied RFM score test | PASS | Tie-heavy fixture checks deterministic quintile results after input row shuffling. |
| Empty segment input test | PASS | Empty customer input returns a valid empty segment result without an error. |
| Oracle schema (tables, keys, types, constraints, indexes) | PASS | `sql/schema.sql` defines three tables with primary/foreign keys, checks, Oracle data types and indexes; live DDL was not executed. |
| Oracle CSV data loading | PARTIALLY COMPLETED | Three SQL*Loader controls and exact run/load order are in `sql/`; Oracle client/database execution is unavailable. |
| Oracle analytical queries | PARTIALLY COMPLETED | Twelve Oracle 12c+ queries cover customer totals, frequency, one-order buyers, RFM, segments, top customers, recency, inactivity, churn matrix and monthly trends; not executed in Oracle. |
| Oracle analytical views | PARTIALLY COMPLETED | `sql/analytics_views.sql` defines customer 360, segment summary and monthly sales views; Oracle compilation/runtime is not executed. |
| Oracle live execution and result reconciliation | NOT EXECUTED | No Oracle CLI/configuration or local listener was available; `documentation/oracle_execution_report.md` records the checks and limits. |
| Oracle execution report | PASS | `documentation/oracle_execution_report.md` records NOT EXECUTED status, environment evidence, Python reference values, and exact next steps without inventing load results. |
| Power BI DAX measures | PARTIALLY COMPLETED | Measures and Python comparison targets are documented in `powerbi/dax_measures.md`; DAX has not been evaluated in Desktop. |
| Power BI Desktop availability | PARTIALLY COMPLETED | `PBIDesktop.exe` was not found on PATH or in common install paths; Store-app inventory was denied, so package presence could not be fully confirmed. |
| Actual three-page PBIX report | NOT EXECUTED | No `.pbix` exists in the project and Desktop was unavailable; no fake report was created. |
| Dashboard slicers and cross-filtering | PARTIALLY COMPLETED | Month, Country and Customer Segment model/slicer design is documented; interactions are not executable until a PBIX exists. |
| Dashboard drill-down and drill-through | PARTIALLY COMPLETED | Hierarchy and drill-through setup steps are documented; Desktop interaction is not executed. |
| ERD / Power BI star schema | PASS | `documentation/data_model.md` contains Oracle ERD and Power BI star-schema diagrams with grains and relationships. |
| Data-quality report | PASS | CSV audit cascade and explanatory report exist; final row arithmetic reconciles. |
| Business insights | PASS | Segment, country, churn-proxy and monthly findings are documented in `documentation/business_insights.md` and linked from README. |
| README and project documentation | PASS | README includes source, attribution, objectives, methods, metrics, install/run instructions, Oracle/Power BI limits, testing, insights, charts and future scope; nine supporting documents are present. |
| Automated tests | PASS | Current `pytest -v`: 5 passed. Warnings are pytest cache write denial under `D:\HCL_Project` and an AnyIO deprecation warning; neither changes the test result. |
| Demo video | PASS | `media/customer_rfm_project_walkthrough.mp4` exists (3,148,689 bytes), opens at 12 fps and 27.33 seconds, and shows all six slides. |
| Secret/cache hygiene | PASS | No credentials found in tracked source; `.gitignore` excludes `.env`, Python/pytest caches, virtual environments, and loader logs. Dataset and derived outputs are retained. |
| GitHub upload and remote verification | PASS | Task changes were pushed without force; GitHub API returned the Oracle report, updated Power BI specification, and audit from main. The original remote README commit remains in history. |


## Current task acceptance

| Task | Status | Evidence |
|---|---|---|
| Power BI Desktop available | PARTIALLY COMPLETED | Executable lookup and common install-path checks found no Desktop; Store-app inventory was denied, so availability could not be fully confirmed. |
| Genuine PBIX created | NOT EXECUTED | No PBIX exists; the required authoring application is unavailable. |
| Three dashboard pages | NOT EXECUTED | Existing design is a specification, not a Desktop report. |
| KPI calculations validated | PARTIALLY COMPLETED | DAX measures and Python targets are documented; measures were not evaluated in Desktop. |
| Slicers and drill-through | NOT EXECUTED | Model and interaction specifications exist; no PBIX exists to test them. |
| Oracle connection | NOT EXECUTED | No client/configuration was found; localhost port 1521 did not accept a connection. |
| Oracle schema executed | NOT EXECUTED | No live Oracle database was available. |
| Data loaded | NOT EXECUTED | SQL*Loader was unavailable; loaded/rejected totals are N/A, not zero. |
| Analytical queries executed | NOT EXECUTED | Twelve query sections are prepared but were not run. |
| Three views verified | NOT EXECUTED | Views were not compiled or queried in Oracle. |
| Oracle/Python reconciliation | NOT EXECUTED | Python reference results exist; no Oracle results exist. |
| Final tests | PASS | pytest -v returned 5 passed with 2 environment warnings; reference customer and revenue measures reconcile to the Python exports. |
| GitHub updated | PASS | Commit 8cd88f1 was pushed and the Oracle report, Power BI design, and current acceptance table were fetched from remote main. |


## Verified dataset metrics

| Metric | Verified value |
|---|---:|
| Raw workbook rows | 541,909 |
| Raw workbook columns | 8 |
| Cleaned transactions | 392,692 |
| Distinct valid customers | 4,338 |
| Distinct cleaned invoices | 18,532 |
| Cleaned revenue | GBP 8,887,208.89 |
| Segment coverage | 4,338 / 4,338 |
| 20-customer check | 20 / 20 passed |

## Environment limits

- Oracle execution was not possible: client commands and connection settings were absent and the local listener probe failed. Windows service/package inventory was restricted. See `documentation/oracle_execution_report.md`.
- No Power BI Desktop executable was found on PATH or at standard locations; Store-app inventory was restricted. The project has dashboard design and DAX references but no genuine PBIX.
- The existing monthly export has no historical customer-status-by-month rows, so it cannot support a true monthly inactivity trend without deriving that dataset.
- The task-specific Power BI/Oracle documentation was pushed to GitHub main; the original remote README commit remains in merge history.
