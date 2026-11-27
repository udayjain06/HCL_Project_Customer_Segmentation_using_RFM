# Independent 20-Customer RFM Hand Check

**Result: 20 of 20 sampled customers match the exported RFM and segment outputs.**

The sample contains four customers from each of the five segments. Within each segment, customer IDs are selected at evenly spaced positions after sorting by ID, so the selection is deterministic. The independent calculation rebuilds customer metrics from the cleaned transaction line items, then compares them with `customer_rfm.csv` and `customer_segments.csv`.

## Calculation steps

1. Recompute each line's revenue as `ROUND(Quantity * UnitPrice, 2)` and sum it per customer for Monetary (GBP).
2. Count distinct completed `InvoiceNo` values per customer for Frequency; `CleanedLines` is included to distinguish line count from order count.
3. Set the snapshot date to the maximum transaction date in the cleaned data (`2011-12-09`) and calculate calendar-day Recency from the customer's last purchase.
4. Rank all 4,338 customers with the documented deterministic `rank(method='first')` tie rule, assign quintile scores, and apply the five documented segment rules. The sample shows the resulting R, F, and M scores.

For a direct manual check, filter `data/processed/cleaned_transactions.csv` to any listed `CustomerID`, sum its line revenues, count distinct invoice numbers, and compare its last invoice date with the snapshot date. The complete sample is also available as CSV beside this document.

## Recomputed sample

| CustomerID | Segment | Lines | Invoices | Last purchase | Recency days | Monetary (GBP) | R | F | M | RFM | Match |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| 12347 | Champions | 182 | 7 | 2011-12-07 | 2 | 4,310.00 | 5 | 5 | 5 | 555 | PASS |
| 14360 | Champions | 117 | 4 | 2011-11-08 | 31 | 2,118.03 | 4 | 4 | 5 | 445 | PASS |
| 16442 | Champions | 171 | 3 | 2011-12-08 | 1 | 609.30 | 5 | 4 | 3 | 543 | PASS |
| 18283 | Champions | 721 | 16 | 2011-12-06 | 3 | 2,045.53 | 5 | 5 | 4 | 554 | PASS |
| 12352 | Loyal Customers | 85 | 8 | 2011-11-03 | 36 | 2,506.04 | 3 | 5 | 5 | 355 | PASS |
| 14780 | Loyal Customers | 27 | 2 | 2011-10-16 | 54 | 447.68 | 3 | 3 | 2 | 332 | PASS |
| 16354 | Loyal Customers | 39 | 2 | 2011-10-07 | 63 | 395.80 | 3 | 3 | 2 | 332 | PASS |
| 18287 | Loyal Customers | 70 | 3 | 2011-10-28 | 42 | 1,837.28 | 3 | 4 | 4 | 344 | PASS |
| 12349 | Potential Loyalists | 73 | 1 | 2011-11-21 | 18 | 1,757.55 | 4 | 1 | 4 | 414 | PASS |
| 13689 | Potential Loyalists | 6 | 1 | 2011-10-07 | 63 | 910.00 | 3 | 1 | 3 | 313 | PASS |
| 15836 | Potential Loyalists | 10 | 1 | 2011-10-20 | 50 | 137.37 | 3 | 2 | 1 | 321 | PASS |
| 18277 | Potential Loyalists | 8 | 1 | 2011-10-12 | 58 | 110.38 | 3 | 2 | 1 | 321 | PASS |
| 12348 | At-Risk Customers | 31 | 4 | 2011-09-25 | 75 | 1,797.24 | 2 | 4 | 4 | 244 | PASS |
| 14436 | At-Risk Customers | 9 | 1 | 2011-09-02 | 98 | 89.06 | 2 | 1 | 1 | 211 | PASS |
| 16342 | At-Risk Customers | 15 | 4 | 2011-09-25 | 75 | 322.41 | 2 | 4 | 2 | 242 | PASS |
| 18278 | At-Risk Customers | 9 | 1 | 2011-09-27 | 73 | 173.90 | 2 | 2 | 1 | 221 | PASS |
| 12346 | Hibernating Customers | 1 | 1 | 2011-01-18 | 325 | 77,183.60 | 1 | 1 | 5 | 115 | PASS |
| 13990 | Hibernating Customers | 16 | 1 | 2011-05-10 | 213 | 311.30 | 1 | 1 | 2 | 112 | PASS |
| 16124 | Hibernating Customers | 11 | 1 | 2011-01-26 | 317 | 249.00 | 1 | 2 | 1 | 121 | PASS |
| 18281 | Hibernating Customers | 7 | 1 | 2011-06-12 | 180 | 80.82 | 1 | 2 | 1 | 121 | PASS |

## Scope notes

This validates customer aggregation, scoring, and segmentation against the exported CSVs. The separate controlled-fixture tests cover cancelled invoices, negative quantities, single-order buyers, ties, empty segment inputs, and inactivity boundaries. The 20-customer sample is not a substitute for running the Oracle scripts or assembling the Power BI report.
