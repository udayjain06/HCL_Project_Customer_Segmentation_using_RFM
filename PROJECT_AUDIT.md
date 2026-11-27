# Project Audit — Customer Retention & Churn Intelligence Dashboard

**Evaluation Role:** Strict Academic Project Evaluator  
**Audit Date:** `2026-11-27`  
**Dataset Evaluated:** UCI Online Retail (`data/raw/Online_Retail.xlsx`)

---

## Core Requirement Audit

| Requirement | Status | Evidence |
|---|---|---|
| Dataset acquired | PASS | Downloaded official UCI Online Retail Excel file to `data/raw/Online_Retail.xlsx` (23,715,344 bytes); verified `541,909` rows and `8` expected columns spanning `2010-12-01` to `2011-12-09`. |
| Data cleaning | PASS | Executed `data_cleaning.py`; audited `5,268` exact duplicates, `135,080` raw missing/invalid `CustomerID`s, `9,288` raw `C*` cancellations, `10,624` raw non-positive quantities, `2,517` raw non-positive prices, and `1,454` raw blank descriptions; exported `392,692` cleaned rows to `data/processed/cleaned_transactions.csv` and sequential audit cascade to `data/processed/data_quality_report.csv` (`541,909 - 5,268 - 135,037 - 8,872 - 40 = 392,692`). |
| RFM analysis | PASS | Executed `rfm_analysis.py`; computed Recency (snapshot `2011-12-09`), distinct-invoice Frequency, Monetary spend, and 1–5 rank-quintile scores (`R_Score`, `F_Score`, `M_Score`) for all `4,338` valid customers in `data/processed/customer_rfm.csv`; total Monetary (`8,887,208.89` GBP) reconciles exactly with `cleaned_transactions.csv`. |
| Customer segmentation | PASS | `rfm_analysis.py` mapped all `4,338` customers into 5 mutually exclusive segments (`Champions`: 1,087; `Loyal Customers`: 858; `At-Risk Customers`: 1,067; `Hibernating Customers`: 668; `Potential Loyalists`: 658) in `data/processed/customer_segments.csv`; revenue shares sum to `100.00%` and exhaustive coverage of all 125 `(R,F,M)` combinations is verified by `pytest`. |
| Churn analysis | PASS | Executed `churn_analysis.py`; classified `4,338` customers into non-overlapping inactivity tiers (`Active <60d`: 2,376; `At Risk 60-90d`: 513; `Inactive >90d`: 1,449), exported `13` monthly rows to `data/processed/monthly_customer_analysis.csv`, and generated 4 matplotlib visualizations in `charts/`. |
| Oracle SQL scripts | PARTIALLY COMPLETED | Authored genuine Oracle 12c+ scripts `sql/schema.sql`, `sql/customer_analysis.sql`, and `sql/churn_analysis.sql` covering all 3 tables (PK, FK, CHECK constraints, indexes) and all 12 analytical queries (`CTEs`, `RANK() OVER`, `CASE`, `HAVING`, `JOIN`, window percentages); verified zero MySQL/SQLite syntax tokens. **Database execution is `NOT EXECUTED`** because Oracle Database/`sqlplus` is not installed in this environment. |
| Power BI preparation | PASS | Created `powerbi/dax_measures.md`, `powerbi/dashboard_design.md`, `powerbi/theme.json` (JSON-validated), and `powerbi/setup_guide.md` covering all 3 required dashboard pages, global slicers, and Python-reconciled DAX validation targets, backed by clean CSV exports. *(Note: live `.pbix` authoring was `NOT EXECUTED` because Power BI Desktop is not installed locally; no fake `.pbix` file was created.)* |
| KPI calculations | PASS | `churn_analysis.py` computed and exported `34` KPI rows to `data/processed/analysis_summary.csv`, including Retention Rate (`54.77%`), At-Risk Rate (`11.83%`), Inactivity-Based Churn Rate (`33.40%`), Repeat Purchase Rate (`65.58%`), Total Revenue (`8,887,208.89` GBP), Average Revenue Per Customer (`2,048.69` GBP), Inactive Revenue (`1,032,542.29` GBP / `11.62%`), and segment contributions. |
| Automated tests | PASS | Executed `pytest -v` on `tests/test_analytics.py` (`5 passed in 5.11s`), verifying duplicates, missing `CustomerID`s, invalid dates, negative quantities/cancellations, revenue math, RFM scoring, exhaustive segmentation, churn boundaries (`0, 59, 60, 90, 91`), KPI arithmetic on controlled fixtures, and full cross-file reconciliation of all exported CSVs. |
| Documentation | PASS | Created `README.md` and all 9 concise documents under `documentation/` (`problem_statement.md`, `objectives.md`, `methodology.md`, `rfm_explanation.md`, `churn_definitions.md`, `data_quality_report.md`, `business_insights.md`, `data_model.md`, `customer_hand_check.md`) grounded directly in observed dataset metrics. |

---

## Environment Execution Breakdown

| Component | Execution Status | Reason |
|---|---|---|
| Python Pipeline (`data_cleaning.py`, `rfm_analysis.py`, `churn_analysis.py`) | EXECUTED & PASSED | Python 3.13.12 with `pandas`, `numpy`, `matplotlib`, `openpyxl` available locally |
| Automated Test Suite (`pytest -v`) | EXECUTED & PASSED | `5/5` tests passed in `5.11s` |
| Oracle Database (`sql/*.sql`) | NOT EXECUTED | No local Oracle Database or `sqlplus` client installed |
| Power BI Desktop (`.pbix` generation) | NOT EXECUTED | Power BI Desktop not installed on build machine |


## Completion Addendum (2026-11-27)

### Checklist items completed during the final audit

| Item | Status | Evidence |
|---|---|---|
| ER / star-schema diagram | COMPLETE | `documentation/data_model.md` documents Oracle relationships, Power BI model grain, and slicer behavior. |
| 20-customer manual calculation sample | COMPLETE | `documentation/customer_hand_check.md` and `.csv`; independently rebuilt from transaction lines and reconciled 20/20 against the exported RFM and segment tables. |
| Oracle CSV load scripts | COMPLETE, NOT EXECUTED | Three SQL*Loader controls and run/reconciliation instructions are in `sql/`; Oracle client/database is unavailable. |
| Edge-case coverage | COMPLETE | New test covers tied metrics, repeatable scoring, and empty segment input; existing fixture covers one-order customers, cancellation/return rows, and recency boundaries. |
| Demo video | COMPLETE | Silent walkthrough at `media/customer_rfm_project_walkthrough.mp4`, generated from the project's observed chart outputs. |
| Power BI `.pbix` | NOT COMPLETE | Power BI Desktop is not installed; a real interactive report must be assembled and saved in that application. No placeholder binary was created. |
| Oracle runtime validation | NOT COMPLETE | SQL*Plus / SQL*Loader and an Oracle database are unavailable here. Load targets and expected totals are documented. |
| GitHub publication | LOCAL REPO READY; REMOTE PENDING | The local Git repository is committed on `main`; no GitHub remote is configured. Publication is pending the repository name and public/private visibility. |

### Verification during final audit

- Final suite: `python -B -m pytest -v -p no:cacheprovider` passed `5/5` in `5.11s`; the installed AnyIO pytest plugin emitted one upstream deprecation warning.
- Independent customer reconciliation: all `4,338` customers were recomputed from cleaned transaction lines; the selected sample is `20/20` matched.
- Tool availability: Python 3.13.12 and pytest are available; Power BI Desktop and Oracle SQL*Plus/SQL*Loader are unavailable; no GitHub remote is configured.
