# Analytical Methodology

## 1. End-to-End Pipeline Architecture

```text
data/raw/Online_Retail.xlsx (541,909 rows)
        │
        ▼  [data_cleaning.py]
data/processed/cleaned_transactions.csv (392,692 rows)
data/processed/data_quality_report.csv
        │
        ▼  [rfm_analysis.py]
data/processed/customer_rfm.csv (4,338 customers)
data/processed/customer_segments.csv
        │
        ▼  [churn_analysis.py]
data/processed/customer_segments.csv (+ ChurnStatus & InactivityBucket)
data/processed/monthly_customer_analysis.csv (13 months)
data/processed/analysis_summary.csv (34 KPI rows)
charts/*.png (4 analytical charts)
```

## 2. Data Cleaning Rules (`data_cleaning.py`)

Records are audited sequentially in a transparent cascade:
1. **Exact Duplicate Removal:** Deduplicate identical rows across all 8 raw columns (`keep='first'`), removing `5,268` rows.
2. **Date Validation:** Convert `InvoiceDate` via `pd.to_datetime(..., errors='coerce')` and remove unparseable timestamps (`0` rows in UCI dataset).
3. **Customer Identity Validation:** Retain only positive integer `CustomerID` values, excluding `135,037` remaining unattributed guest/POS rows (`135,080` raw rows = `24.93%`).
4. **Cancellation & Return Exclusion:** Exclude invoices whose `InvoiceNo` starts with `'C'` (`8,872` remaining rows) and any non-positive `Quantity <= 0` rows (`0` remaining after cancellations).
5. **Price Validity:** Exclude records with `UnitPrice <= 0` (`40` remaining rows).
6. **Line-Item Revenue:** Calculate `Revenue = ROUND(Quantity * UnitPrice, 2)` for every valid line item (`£8,887,208.89` total).

## 3. Snapshot Reference Date

To prevent artificial recency inflation caused by analyzing historical 2010–2011 data in a later year, the **analytical snapshot date** is set dynamically to the normalized maximum valid transaction date in the cleaned dataset: `2011-12-09`.

## 4. Analytical Consistency Across Tools

- **Python** computes the ground-truth metrics and CSV exports.
- **Oracle SQL** reproduces customer revenue, frequency, recency, top 10 rankings, monthly retention cohorts, and segment revenue shares directly from normalized tables.
- **Power BI DAX** operates directly on `cleaned_transactions.csv`, `customer_segments.csv`, and `monthly_customer_analysis.csv`, reconciling identically against `analysis_summary.csv`.
