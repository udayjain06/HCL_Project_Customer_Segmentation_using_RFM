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
| Oracle live execution and result reconciliation | NOT EXECUTED | `sqlplus`, SQLcl and an Oracle database are unavailable. Expected counts and totals are in `sql/load_data.md`. |
| Power BI DAX measures | PARTIALLY COMPLETED | Measures and Python comparison targets are documented in `powerbi/dax_measures.md`; DAX has not been evaluated in Desktop. |
| Actual three-page PBIX report | NOT EXECUTED | No Power BI Desktop executable is installed; no `.pbix` was fabricated. |
| Dashboard slicers and cross-filtering | PARTIALLY COMPLETED | Month, Country and Customer Segment model/slicer design is documented; interactions are not executable until a PBIX exists. |
| Dashboard drill-down and drill-through | PARTIALLY COMPLETED | Hierarchy and drill-through setup steps are documented; Desktop interaction is not executed. |
| ERD / Power BI star schema | PASS | `documentation/data_model.md` contains Oracle ERD and Power BI star-schema diagrams with grains and relationships. |
| Data-quality report | PASS | CSV audit cascade and explanatory report exist; final row arithmetic reconciles. |
| Business insights | PASS | Segment, country, churn-proxy and monthly findings are documented in `documentation/business_insights.md` and linked from README. |
| README and project documentation | PASS | README includes source, attribution, objectives, methods, metrics, install/run instructions, Oracle/Power BI limits, testing, insights, charts and future scope; nine supporting documents are present. |
| Automated tests | PASS | Current `pytest -v`: 5 passed. Warnings are pytest cache write denial under `D:\HCL_Project` and an AnyIO deprecation warning; neither changes the test result. |
| Demo video | PASS | `media/customer_rfm_project_walkthrough.mp4` exists (3,148,689 bytes), opens at 12 fps and 27.33 seconds, and shows all six slides. |
| Secret/cache hygiene | PASS | No credentials found in tracked source; `.gitignore` excludes `.env`, Python/pytest caches, virtual environments, and loader logs. Dataset and derived outputs are retained. |
| GitHub upload and remote verification | NOT EXECUTED | Remote `origin/main` was fetched and inspected (`4b59999`, initial README only). Local main (`23efa18`) is preserved by backup ref `backup/pre-publish-main-23efa18`; safe merge and push remain to be completed. |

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

- Oracle SQL is reviewed but not executed because Oracle Database and SQL*Plus/SQLcl are not installed.
- Power BI preparation is complete; actual report assembly and DAX interaction validation require Power BI Desktop.
- GitHub publication is still pending until local work is merged with fetched `origin/main`, committed, pushed without force, and verified remotely.
