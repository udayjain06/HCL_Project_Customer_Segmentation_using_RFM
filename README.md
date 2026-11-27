# Customer Retention & Churn Intelligence Dashboard

**Domain:** Retail & E-Commerce Analytics  
**Academic Level:** Second-Year B.Tech CSE Data Analytics Project  
**Technologies:** Python (`pandas`, `numpy`, `matplotlib`), Oracle SQL, Power BI (DAX + Theme), `pytest`

---

## Overview

This project analyzes customer purchasing behavior, revenue concentration, and inactivity-based churn risk using the **UCI Online Retail** transaction dataset (`541,909` raw records across `2010-12-01` to `2011-12-09`).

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

## Oracle SQL & Power BI Notes

- **Oracle SQL:** `sql/` contains Oracle DDL, analytical queries, and SQL*Loader controls. Load order and reconciliation targets are in `sql/load_data.md`. Oracle Database and SQL*Loader are unavailable in this environment, so database execution remains pending.
- **Power BI:** Power BI Desktop is unavailable here, so this project does not include a `.pbix` file. The CSV exports, model diagram, DAX measures, theme, dashboard design, and setup guide are ready for assembly in Desktop.
- **Project walkthrough:** `media/customer_rfm_project_walkthrough.mp4` is a silent video overview of the real pipeline outputs and recommendations. Rebuild it with `pip install -r requirements-demo.txt` followed by `python tools/create_demo_video.py`.
- **Publishing:** The local Git repository is committed on `main`. No GitHub remote has been set; confirm a repository name and public/private visibility before upload.
