# Data Quality Audit Report

**Source Dataset:** `data/raw/Online_Retail.xlsx` (UCI Machine Learning Repository — Online Retail)  
**Date Span:** `2010-12-01 08:26:00` to `2011-12-09 12:50:00`  
**Raw Rows:** `541,909` | **Cleaned Rows:** `392,692` (`72.46%` retained)

---

## 1. Anomaly Audit & Sequential Cleaning Cascade

All problematic rows were logged prior to filtering so no records were silently dropped. Note that raw anomaly counts are measured independently (a single row can fail multiple checks), while sequential removal counts reconcile strictly to the final row total (`541,909 - 5,268 - 135,037 - 8,872 - 40 = 392,692`).

| Audit Metric | Raw Anomaly Count | Sequential Rows Removed | % of Raw | Cleaning Decision |
|---|---:|---:|---:|---|
| Total Raw Records | 541,909 | 0 | 100.00% | Preserved untouched in `data/raw/` |
| Exact Duplicate Transactions | 5,268 | 5,268 | 0.97% | Deduplicated (`keep='first'`) across all 8 columns |
| Invalid or Missing `InvoiceDate` | 0 | 0 | 0.00% | Validated via `pd.to_datetime(..., errors='coerce')` |
| Missing or Invalid `CustomerID` | 135,080 | 135,037 | 24.93% | Excluded (unattributed transactions cannot enter RFM/churn) |
| Cancellation Invoices (`InvoiceNo` starts with `C`) | 9,288 | 8,872 | 1.71% | Excluded from completed purchase sales |
| Non-Positive `Quantity` (`<= 0`) | 10,624 | 0 | 1.96% | All remaining `<= 0` quantities after cancellations lacked `CustomerID` |
| Invalid or Non-Positive `UnitPrice` (`<= 0`) | 2,517 | 40 | 0.46% | Excluded zero-price/freebie/adjustment entries |
| Missing `Description` | 1,454 | 0 | 0.27% | All blank descriptions belonged to already-excluded invalid rows (`0` imputed in clean set) |
| Missing `Country` | 0 | 0 | 0.00% | All `38` raw countries intact (`37` countries in cleaned customer set) |
| **Final Cleaned Transactions** | **392,692** | — | **72.46%** | Exported to `data/processed/cleaned_transactions.csv` |

---

## 2. Methodological Caveat on Cancellations

Completed purchase transactions exclude cancellation rows (`InvoiceNo` starting with `'C'`) rather than netting future returns against historical orders. Consequently, two high-value single/low-frequency orders that were subsequently cancelled in the raw log (`CustomerID 16446` and `CustomerID 12346`) remain visible in gross completed purchase rankings. This assumption is explicitly documented so business stakeholders verify large single-order anomalies before outreach.
