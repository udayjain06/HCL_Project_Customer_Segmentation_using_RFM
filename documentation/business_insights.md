# Business Insights & Retention Recommendations

## Executive Summary

Across **4,338** identified customers and **£8,887,208.89** in cleaned completed purchase revenue (`2010-12-01` to `2011-12-09`):
- **Revenue is heavily concentrated in repeat Champions:** Just **25.06%** of customers (`1,087` Champions) generate **65.68%** (**£5,836,780.97**) of total revenue, averaging `10.25` orders and `12.5` days recency.
- **One-third of customers are currently inactive:** `1,449` customers (**33.40%**) have gone `> 90` days without purchasing, representing **£1,032,542.29** (**11.62%**) in historical revenue.
- **Immediate win-back opportunity sits in 513 At-Risk accounts:** `513` customers (**11.83%**) are in the `60–90` day cooling-off window (`£539,462.37` historical revenue), including `119` historically Loyal Customers and `286` RFM At-Risk accounts.

---

## Key Analytical Findings

### 1. Where Does Revenue Come From?
- **Champions (`1,087` customers | `65.68%` of revenue)** and **Loyal Customers (`858` customers | `15.83%` of revenue)** together represent **44.84%** of customers (`1,945`) yet drive **81.51%** (**£7,243,662.35**) of total revenue.
- **Geographic Concentration:** The **United Kingdom** accounts for **3,920** of `4,338` customers (`90.36%`) and **£7,285,024.64** (`81.97%` of revenue), followed by high-average-spend European wholesale markets: **Netherlands** (`9` customers, `£285,446.34`), **EIRE** (`3` customers, `£265,262.46`), **Germany** (`94` customers, `£228,678.40`), and **France** (`87` customers, `£208,934.31`).

### 2. Why Are Customers Becoming Inactive?
Cross-tabulating RFM Segments against Churn Status reveals two distinct inactivity drivers:
1. **Low-Frequency Drop-Off (Single-Order Attrition):**
   - Overall repeat purchase rate is `65.58%` (`2,845` repeat buyers vs. `1,493` one-time buyers).
   - Every single **Hibernating Customer** (`668` customers, avg frequency `1.06`, avg recency `277.0` days) is `Inactive (> 90 days)`. Most purchased once and never converted into a second order.
2. **Cooling-Off Repeat Buyers:**
   - Out of `1,067` RFM **At-Risk Customers** (avg frequency `2.55` orders), `286` are in the `60–90` day window and `781` have already crossed `> 90` days (`Inactive`).
   - Additionally, `119` **Loyal Customers** and `108` **Potential Loyalists** have entered the `60–90` day `At Risk` zone—if neglected for one more month, they will cross into `Inactive`.

### 3. Seasonal Purchasing & Retention Trends
- Monthly revenue grew steadily through 2011, climbing from `£446,084.92` (`758` active customers) in February 2011 to a peak of **`£1,156,205.61`** (`1,664` active customers, `2,657` orders) in **November 2011**. *(Note: `2011-12` captures only the first 9 days through `2011-12-09`, totaling `£517,190.44`.)*
- Returning customer share rose consistently from `43.72%` in `2011-01` to **`80.59%` in `2011-11`** (and `93.33%` in partial `2011-12`), showing that business growth in late 2011 was powered primarily by returning repeat buyers rather than new acquisition alone.

---

## Actionable Retention Strategy

1. **Immediate Priority (`60–90` Day Window — `513` Customers, `£539,462.37` Value):**
   - Trigger automated win-back outreach specifically for the **119 Loyal Customers** and **286 At-Risk Customers** currently between `60` and `90` days inactive before they cross the `90`-day churn threshold.
   - Rank outreach by historical spend (`sql/churn_analysis.sql` Query 3) so account managers focus first on high-frequency wholesale buyers.
2. **Convert One-Time Buyers Early (`Potential Loyalists` — `658` Customers):**
   - `Potential Loyalists` average only `1.20` orders at `35.8` days recency, and `108` of them are already entering the `60–90` day risk window. Send a targeted second-order incentive around day `30–45` post-first-purchase to prevent them from becoming `Hibernating`.
3. **Protect VIP Champions (`1,087` Customers — `65.68%` of Revenue):**
   - Avoid discounting to `Champions` (`100%` Active, avg recency `12.5` days); instead offer priority restock alerts, dedicated account support, and volume loyalty perks—especially to high-spend EU accounts (`Netherlands`, `EIRE`, `Germany`, `France`).
4. **Low-Cost Reactivation for Hibernating Accounts (`668` Customers):**
   - Avoid expensive manual outreach on single-order `Hibernating` accounts (`3.57%` of revenue); use low-cost seasonal catalog emails around Q4 peaks (Oct–Nov), after excluding known bulk-cancellation outliers (`CustomerID 12346` / `16446` upon sales verification).
