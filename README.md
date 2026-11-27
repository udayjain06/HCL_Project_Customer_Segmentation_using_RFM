# HCL_Project_Customer_Segmentation_using_RFM

**Project Title:** Customer Segmentation using RFM

**Project Number:** 1
**Domain:** Retail & E-Commerce Analytics
**Academic Level:** Second-Year B.Tech CSE Data Analytics Project
**GitHub Repository:** `HCL_Project_Customer_Segmentation_using_RFM`
**Technologies:** Python (`pandas`, `numpy`, `matplotlib`), Oracle SQL, Power BI (DAX + Theme), `pytest`

---

## Project Summary

This project answers: **Which customers drive revenue, how do their purchase patterns differ, and which customer groups need retention attention?** It uses RFM (Recency, Frequency, Monetary) analysis on the **UCI Online Retail** transaction dataset. The analysis covers `541,909` original records from `2010-12-01` through `2011-12-09` and treats inactivity as a churn-risk proxy rather than proof of permanent churn.

### Problem and objectives

Retail transaction logs contain duplicates, cancellations, returns, invalid prices, and purchases without a customer identifier. This project cleans the log, calculates customer-level RFM metrics, assigns each valid customer to one of five segments, and summarizes revenue and inactivity risk for business decisions.

The objectives are to produce an auditable cleaning process, reconcile customer metrics, identify customer value groups, surface at-risk customers, and prepare the same data for Oracle SQL and a Power BI report.

### Dataset source and attribution

Source: [UCI Machine Learning Repository — Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail), donated by Daqing Chen. Citation: Chen, D. (2015), *Online Retail* [Dataset], UCI Machine Learning Repository, DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33). UCI lists the dataset under the Creative Commons Attribution 4.0 International license; attribution is included here. The original workbook is `data/raw/Online_Retail.xlsx`.

The analytical workflow follows an end-to-end data pipeline:
`Raw Dataset → Data Cleaning & Quality Audit → RFM Scoring & Segmentation → Inactivity Churn Intelligence → Oracle SQL Scripts → Power BI Dashboard Preparation → Automated Testing`

---

## Project Structure

```text
HCL_Project/
├── data/
│   ├── raw/
│   │   └── Online_Retail.xlsx               # Original UCI dataset (untouched)
│   └── processed/
│       ├── cleaned_transactions.csv         # 392,692 cleaned purchase rows
│       ├── customer_rfm.csv                 # 4,338 customer RFM metrics & 1-5 scores
│       ├── customer_segments.csv            # 5 RFM segments + churn labels
│       ├── monthly_customer_analysis.csv    # 13 monthly acquisition/retention rows
│       ├── analysis_summary.csv             # Executive KPI & segment summary table
│       └── data_quality_report.csv          # Step-by-step data cleaning audit
├── charts/
│   ├── 01_monthly_revenue_and_customers.png
│   ├── 02_rfm_segment_distribution.png
│   ├── 03_churn_activity_distribution.png
│   └── 04_recency_distribution.png
├── sql/
│   ├── schema.sql                           # Oracle DDL (tables, PK/FK, CHECKs, indexes)
│   ├── customer_analysis.sql                # Revenue, frequency, top 10 & segment queries
│   ├── churn_analysis.sql                   # Recency, churn matrix & monthly trend queries
│   ├── analytics_views.sql                    # Oracle customer, segment & monthly views
│   ├── customer_rfm.ctl                       # SQL*Loader control for RFM CSV
│   ├── customer_segments.ctl                  # SQL*Loader control for segment CSV
│   ├── customer_transactions.ctl               # SQL*Loader control for transaction CSV
│   └── load_data.md                            # Oracle load order and reconciliation checks
├── powerbi/
│   ├── dax_measures.md                      # Validated DAX measures with Python targets
│   ├── dashboard_design.md                  # 3-page report blueprint & slicer architecture
│   ├── theme.json                           # Power BI color & visual styling theme
│   └── setup_guide.md                       # Step-by-step Power BI Desktop build guide
├── documentation/
│   ├── problem_statement.md
│   ├── objectives.md
│   ├── methodology.md
│   ├── rfm_explanation.md
│   ├── churn_definitions.md
│   ├── data_quality_report.md
│   ├── business_insights.md
│   ├── data_model.md                           # ERD and Power BI star schema
│   ├── customer_hand_check.md                  # Independent 20-customer RFM check
│   └── customer_hand_check.csv                 # Supporting sample calculations
├── tests/
│   └── test_analytics.py                    # Controlled-fixture & reconciliation tests
├── data_cleaning.py
├── rfm_analysis.py
├── churn_analysis.py
├── tools/
│   └── create_demo_video.py                    # Rebuild the silent project walkthrough
├── media/
│   └── customer_rfm_project_walkthrough.mp4    # Project demo video
├── requirements.txt
├── requirements-demo.txt                       # Optional OpenCV video dependency
├── .gitignore
├── PROJECT_AUDIT.md
└── README.md
```

---

## Quick Start (Python Pipeline & Tests)

1. Install dependencies (if not already installed):
   ```powershell
   pip install -r requirements.txt
   ```

2. Run the analytical pipeline sequentially:
   ```powershell
   python data_cleaning.py
   python rfm_analysis.py
   python churn_analysis.py
   ```

3. Run the automated test suite:
   ```powershell
   pytest -v
   ```

---

## Key Observed Results (Snapshot Date: `2011-12-09`)

| Metric | Value |
|---|---:|
| Raw Records Audited | `541,909` |
| Cleaned Completed Transactions | `392,692` (`72.46%`) |
| Distinct Valid Customers | `4,338` |
| Total Cleaned Revenue | `£8,887,208.89` |
| Active Customers (`< 60 days`) | `2,376` (`54.77%`) |
| At-Risk Customers (`60–90 days`) | `513` (`11.83%`) |
| Inactive Customers (`> 90 days`) | `1,449` (`33.40%`) |
| Repeat Purchase Rate (`>= 2 orders`) | `65.58%` (`2,845` customers) |
| Champions Segment Revenue Share | `65.68%` (`£5,836,780.97` from `1,087` customers) |

---

## Cleaning and RFM methodology

Completed purchase lines are retained after exact duplicate removal, valid date and customer checks, cancellation exclusion, positive quantity and price checks. Raw anomaly counts overlap; the sequential removal cascade reconciles exactly:

`541,909 - 5,268 duplicates - 135,037 unattributed rows - 8,872 remaining cancellations - 40 invalid-price rows = 392,692 cleaned lines`.

For each customer:

- **Recency:** snapshot date (`2011-12-09`) minus the calendar date of the last purchase; lower recency is better.
- **Frequency:** distinct completed invoice count; higher is better.
- **Monetary:** sum of rounded line revenue (`Quantity × UnitPrice`) in GBP; higher is better.
- **Scores:** 1–5 quintiles using deterministic `rank(method='first')` tie-breaking. R reverses the direction so more recent customers receive higher scores.

| Segment | Rule | Interpretation |
|---|---|---|
| Champions | `R >= 4, F >= 4, M >= 3` | Recent, frequent, high-value customers |
| Loyal Customers | `R >= 3, F >= 3`, excluding Champions | Recent repeat buyers |
| Potential Loyalists | `R >= 3, F <= 2` | Recent lower-frequency buyers |
| At-Risk Customers | `R = 2` or `R = 1 and F >= 3` | Cooling-off or formerly frequent buyers |
| Hibernating Customers | All remaining score combinations | Low-frequency, long-inactive buyers |

Inactivity status uses separate day thresholds: Active `<60`, At Risk `60–90`, and Inactive `>90` days. These are non-contractual retail churn indicators, not confirmed cancellations.

### KPI definitions

| KPI | Formula |
|---|---|
| Retention rate | Active customers ÷ total customers |
| At-risk rate | At-risk customers ÷ total customers |
| Inactivity-based churn rate | Inactive customers ÷ total customers |
| Repeat purchase rate | Customers with `Frequency >= 2` ÷ total customers |
| Average revenue per customer | Total cleaned revenue ÷ valid customers |
| Inactive revenue share | Inactive customers' historical revenue ÷ total revenue |

### Key business insight

In this snapshot, `1,087` Champions contribute `65.68%` of revenue. `513` customers are in the 60–90 day at-risk window and have `£539,462.37` in historical spend. Prioritize these accounts for win-back while treating seasonal inactivity cautiously. See [business insights](documentation/business_insights.md) for findings by segment, country, and month.

### Charts

![RFM segment customer and revenue shares](charts/02_rfm_segment_distribution.png)

![Customer activity and revenue by inactivity status](charts/03_churn_activity_distribution.png)

![Customer recency with inactivity thresholds](charts/04_recency_distribution.png)

![Monthly revenue and active customers](charts/01_monthly_revenue_and_customers.png)

### Oracle SQL

The Oracle 12c+ package contains table DDL, SQL*Loader controls, analytical views, and twelve SQL queries. Follow [`sql/load_data.md`](sql/load_data.md) from a clean schema. Oracle Database and SQL*Plus/SQL*Loader are not available in the build environment, so SQL execution and result reconciliation in Oracle are **not executed**. The current environment checks and unexecuted status are recorded in [Oracle execution report](documentation/oracle_execution_report.md).

### Power BI

The three-page report design, DAX measures, theme, month-grain model, slicer setup, and drill-through instructions are documented under [`powerbi/`](powerbi/setup_guide.md). Power BI Desktop could not be accessed in this environment: no executable was found on PATH or in common install locations, and Store-app inventory was denied. No PBIX is included or claimed as complete. Follow the setup guide to build `powerbi/Customer_Segmentation_RFM.pbix` in Desktop.

### Tests and verification

Run `pytest -v`. The current suite contains five tests for cleaning, revenue reconciliation, single-order customers, cancellations and negative quantities, tied scores, empty inputs, segment coverage, inactivity boundaries, KPIs, and cross-file consistency. Most recent local verification: pytest -v (5 passed; environment reports a pytest cache write warning and an AnyIO deprecation warning).

The independent 20-customer RFM check is in [`documentation/customer_hand_check.md`](documentation/customer_hand_check.md); its CSV has `20/20` matched rows. The ERD and star schema are in [`documentation/data_model.md`](documentation/data_model.md).

### Limitations and future work

- This is a historical snapshot ending `2011-12-09`; it is not current customer behavior.
- Cancellations and negative-quantity return rows are excluded rather than netted against original orders.
- Inactivity is a proxy for churn in non-contractual retail.
- Oracle execution and the actual PBIX remain unverified because the required applications are absent.
- Next steps are to execute the SQL package in Oracle, build and validate the three-page PBIX in Power BI Desktop, and refresh the analysis with a newer licensed transaction extract.

## Oracle SQL & Power BI Notes

- **Oracle SQL:** `sql/` contains Oracle DDL, three analytical views, twelve queries, and SQL*Loader controls. Load order and reconciliation targets are in `sql/load_data.md`. Oracle Database and SQL*Plus/SQL*Loader are unavailable here, so execution is not performed.
- **Power BI:** Power BI Desktop could not be accessed here (executable lookup found none and Store-app inventory was denied), so this project does not include a `.pbix` file. The CSV exports, model diagram, DAX measures, theme, dashboard design, and setup guide are ready for assembly in Desktop.
- **Project walkthrough:** `media/customer_rfm_project_walkthrough.mp4` is a silent video overview of the real pipeline outputs and recommendations. Rebuild it with `pip install -r requirements-demo.txt` followed by `python tools/create_demo_video.py`.
- **GitHub:** Published at https://github.com/udayjain06/HCL_Project_Customer_Segmentation_using_RFM on main; the original repository README commit is preserved.
