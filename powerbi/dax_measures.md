# Power BI DAX Measures & Python Validation Reference

All DAX measures below assume the recommended semantic model:
- **`customer_segments`** (`data/processed/customer_segments.csv`) — 1 row per `CustomerID` (Dimension / Customer Intelligence table)
- **`cleaned_transactions`** (`data/processed/cleaned_transactions.csv`) — line-item transaction table (`CustomerID` many-to-one -> `customer_segments[CustomerID]`)
- **`DimMonth`** — DAX calculated month-grain table linked to `cleaned_transactions[OrderMonth]` and `monthly_customer_analysis[MonthStartDate]`
- **`monthly_customer_analysis`** (`data/processed/monthly_customer_analysis.csv`) — pre-aggregated monthly trend table for acquisition vs. returning customer tracking

---

## 1. Core Customer & Revenue KPIs

```dax
Total Customers =
COUNTROWS(customer_segments)
```

```dax
Active Purchasing Customers (Period) =
DISTINCTCOUNT(cleaned_transactions[CustomerID])
```

```dax
Total Orders =
DISTINCTCOUNT(cleaned_transactions[InvoiceNo])
```

```dax
Total Revenue =
SUM(cleaned_transactions[Revenue])
```

```dax
Customer Lifetime Revenue (RFM) =
SUM(customer_segments[Monetary])
```

```dax
Average Revenue Per Customer =
DIVIDE([Customer Lifetime Revenue (RFM)], [Total Customers], 0)
```

```dax
Repeat Purchase Customers =
CALCULATE(
    COUNTROWS(customer_segments),
    customer_segments[Frequency] >= 2
)
```

```dax
Repeat Purchase Rate =
DIVIDE([Repeat Purchase Customers], [Total Customers], 0)
```

---

## 2. Retention & Inactivity-Based Churn Measures

```dax
Active Customers =
CALCULATE(
    COUNTROWS(customer_segments),
    customer_segments[ChurnStatus] = "Active"
)
```

```dax
At-Risk Customers =
CALCULATE(
    COUNTROWS(customer_segments),
    customer_segments[ChurnStatus] = "At Risk"
)
```

```dax
Inactive Customers =
CALCULATE(
    COUNTROWS(customer_segments),
    customer_segments[ChurnStatus] = "Inactive"
)
```

```dax
Retention Rate =
DIVIDE([Active Customers], [Total Customers], 0)
```

```dax
At-Risk Rate =
DIVIDE([At-Risk Customers], [Total Customers], 0)
```

```dax
Churn Rate (Inactivity Proxy) =
DIVIDE([Inactive Customers], [Total Customers], 0)
```

```dax
Average Recency (Days) =
AVERAGE(customer_segments[Recency])
```

```dax
Inactive Customer Revenue =
CALCULATE(
    SUM(customer_segments[Monetary]),
    customer_segments[ChurnStatus] = "Inactive"
)
```

```dax
At-Risk Customer Revenue =
CALCULATE(
    SUM(customer_segments[Monetary]),
    customer_segments[ChurnStatus] = "At Risk"
)
```

```dax
Inactive Revenue Share =
DIVIDE(
    [Inactive Customer Revenue],
    CALCULATE(SUM(customer_segments[Monetary]), ALL(customer_segments[ChurnStatus])),
    0
)
```

---

## 3. RFM Segmentation & Ranking Measures

```dax
Segment Revenue Share =
DIVIDE(
    [Customer Lifetime Revenue (RFM)],
    CALCULATE([Customer Lifetime Revenue (RFM)], ALL(customer_segments[CustomerSegment])),
    0
)
```

```dax
Segment Customer Share =
DIVIDE(
    [Total Customers],
    CALCULATE([Total Customers], ALL(customer_segments[CustomerSegment])),
    0
)
```

```dax
Customer Revenue Rank =
RANKX(
    ALLSELECTED(customer_segments[CustomerID]),
    [Customer Lifetime Revenue (RFM)],
    ,
    DESC,
    DENSE
)
```

---

## 4. Validation Against Python Outputs (`analysis_summary.csv`)

When no slicers are active, every Power BI KPI card must reconcile exactly with the Python pipeline output on the UCI Online Retail dataset (snapshot date `2011-12-09`):

| Measure | Expected Value | Python Source (`analysis_summary.csv`) |
|---|---:|---|
| `Total Customers` | `4,338` | `Total Customers` |
| `Active Customers` | `2,376` | `Active Customers (< 60 days)` |
| `At-Risk Customers` | `513` | `At-Risk Customers (60-90 days)` |
| `Inactive Customers` | `1,449` | `Inactive Customers (> 90 days)` |
| `Retention Rate` | `54.77%` | `Retention Rate (Active %)` |
| `Churn Rate (Inactivity Proxy)` | `33.40%` | `Inactivity-Based Churn Rate (%)` |
| `Repeat Purchase Rate` | `65.58%` | `Repeat Purchase Rate (%)` |
| `Total Revenue` / `Customer Lifetime Revenue (RFM)` | `£8,887,208.89` | `Total Revenue` |
| `Average Revenue Per Customer` | `£2,048.69` | `Average Revenue Per Customer` |
| `Inactive Customer Revenue` | `£1,032,542.29` | `Inactive Customer Revenue` |
| `Inactive Revenue Share` | `11.62%` | `Inactive Revenue Share (%)` |
