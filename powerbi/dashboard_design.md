# Power BI Dashboard Design Specification (3-Page Layout)

- **Canvas Size:** 16:9 (`1280 x 720` px)
- **Theme File:** `powerbi/theme.json`
- **Global Slicers (Top or Left Header Bar on all pages, synced across pages):**
  1. **Month** (`DimMonth[MonthStartDate]`, month-grain date range — filters transaction and monthly trend visuals)
  2. **Country** (`customer_segments[Country]`, Multi-select dropdown)
  3. **Customer Segment** (`customer_segments[CustomerSegment]`, Multi-select dropdown)

---

## Page 1: Executive Overview

**Analytical Purpose:** Provide leadership with an immediate health check of customer retention, churn risk, monthly demand trajectory, and segment revenue concentration.

### Top KPI Row (5 Cards)
1. **Total Customers** (`[Total Customers]`)
2. **Active Customers** (`[Active Customers]`)
3. **Retention Rate** (`[Retention Rate]`)
4. **Churn Rate** (`[Churn Rate (Inactivity Proxy)]`)
5. **Total Revenue** (`[Total Revenue]`)

### Visual Grid (2 x 2)
| Position | Visual Type | Fields | Purpose |
|---|---|---|---|
| Top-Left | Donut Chart | Legend: `customer_segments[ChurnStatus]`; Values: `[Total Customers]` | Customer activity distribution (`Active` 54.8%, `At Risk` 11.8%, `Inactive` 33.4%) |
| Top-Right | Line and Clustered Column Chart | X-axis: `monthly_customer_analysis[MonthStartDate]`; Column: `TotalRevenue`; Line: `ActiveCustomers` | Monthly purchasing & revenue trend (`2010-12` to `2011-12`) |
| Bottom-Left | Clustered Bar Chart | Y-axis: `customer_segments[CustomerSegment]`; X-axis: `[Total Customers]` | Customer count across the 5 RFM segments |
| Bottom-Right | Horizontal Stacked / Clustered Bar Chart | Y-axis: `customer_segments[CustomerSegment]`; X-axis: `[Customer Lifetime Revenue (RFM)]` + Tooltip `[Segment Revenue Share]` | Revenue contribution by segment (highlights Champions at 65.68%) |

---

## Page 2: Customer Segmentation

**Analytical Purpose:** Compare purchasing behavior, order frequency, and revenue yield across all five RFM customer segments and surface top high-value accounts.

### Top KPI Row (4 Cards)
1. **Champions Revenue Share** (`CALCULATE([Segment Revenue Share], customer_segments[CustomerSegment] = "Champions")`)
2. **Repeat Purchase Rate** (`[Repeat Purchase Rate]`)
3. **Average Revenue Per Customer** (`[Average Revenue Per Customer]`)
4. **Total Orders** (`[Total Orders]`)

### Main Visuals
| Position | Visual Type | Fields | Purpose |
|---|---|---|---|
| Top-Left | Clustered Column Chart | X-axis: `customer_segments[CustomerSegment]`; Y-axis: `[Customer Lifetime Revenue (RFM)]` | Segment-wise revenue comparison across Champions, Loyal Customers, Potential Loyalists, At-Risk Customers, and Hibernating Customers |
| Top-Right | Scatter Chart | Details: `CustomerID`; X-axis: `Recency`; Y-axis: `Frequency`; Size: `Monetary`; Legend: `CustomerSegment` | Visualizes RFM separation across recency, purchase frequency, and spend |
| Bottom-Left | Matrix / Summary Table | Rows: `CustomerSegment`; Values: `[Total Customers]`, `[Segment Customer Share]`, `[Customer Lifetime Revenue (RFM)]`, `[Segment Revenue Share]`, `AVERAGE(Frequency)`, `AVERAGE(Recency)` | Complete 5-segment performance scorecard |
| Bottom-Right | Table (Top 15 Customers) | Columns: `CustomerID`, `Country`, `CustomerSegment`, `Recency`, `Frequency`, `Monetary`, `[Customer Revenue Rank]` (Visual-level filter: `Customer Revenue Rank <= 15`) | Identifies highest-revenue accounts for VIP retention |

---

## Page 3: Churn Intelligence

**Analytical Purpose:** Quantify inactivity exposure, inspect recency thresholds (60-day and 90-day markers), and prioritize at-risk customers for win-back campaigns.

### Top KPI Row (5 Cards)
1. **At-Risk Customers** (`[At-Risk Customers]`)
2. **Inactive Customers** (`[Inactive Customers]`)
3. **Average Recency (Days)** (`[Average Recency (Days)]`)
4. **Inactive Customer Revenue** (`[Inactive Customer Revenue]`)
5. **Inactive Revenue Share** (`[Inactive Revenue Share]`)

### Main Visuals
| Position | Visual Type | Fields | Purpose |
|---|---|---|---|
| Top-Left | Clustered Column Chart | X-axis: `customer_segments[InactivityBucket]` (`0-30`, `31-59`, `60-90`, `91-180`, `>180`); Y-axis: `[Total Customers]` | Inactivity distribution across the customer lifecycle |
| Top-Right | Clustered Bar Chart | Y-axis: `customer_segments[CustomerSegment]`; Legend: `customer_segments[ChurnStatus]`; X-axis: `[Total Customers]` | Shows where At-Risk (`60-90d`) and Inactive (`>90d`) customers sit across RFM segments |
| Bottom-Left | Bar Chart / Card | Y-axis: `customer_segments[ChurnStatus]`; X-axis: `[Customer Lifetime Revenue (RFM)]` | Compares Active revenue vs. At-Risk revenue vs. Inactive historical revenue |
| Bottom-Right | Actionable Win-Back Table | Columns: `CustomerID`, `Country`, `CustomerSegment`, `Recency`, `Frequency`, `Monetary` (Visual filter: `ChurnStatus = "At Risk"` sorted descending by `Monetary`) | Ready-to-export retention outreach list for 60–90 day At-Risk buyers |


## Drill-through and Drill-Down Specification

- Monthly trend hierarchy: `Year > Quarter > MonthLabel`, sorted by month start.
- Executive Overview segment visual drills through to Customer Segmentation with `CustomerSegment` preserved.
- Customer table drills through to Churn Intelligence with `CustomerID` preserved.
- Add Back buttons and preserve Month, Country, and Customer Segment filters. These interactions require validation in the actual PBIX.
