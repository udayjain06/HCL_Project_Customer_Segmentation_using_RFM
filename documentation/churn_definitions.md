# Inactivity-Based Churn Definitions & KPIs

## 1. Important Analytical Disclaimer: Churn Proxy vs. Permanent Churn

In non-contractual retail and e-commerce, customers do not formally cancel an account or subscription. Therefore, **inactivity duration is used as an observable proxy for churn risk**, not proof that a customer has permanently left the business. A customer with `> 90` days of inactivity might simply be a seasonal holiday shopper (for example, a December 2010 wholesale buyer returning only during next peak season).

---

## 2. Activity & Churn Classification Thresholds

All inactivity durations are measured from the dataset's normalized maximum valid transaction date (**Snapshot Date: `2011-12-09`**):

$$\text{Recency (Days)} = \text{Snapshot Date} - \text{Customer Last Purchase Date}$$

| Status | Rule | Observed Count | Share of Customers | Revenue (GBP) |
|---|---|---:|---:|---:|
| **Active** | `Recency < 60` days (`0–59`) | 2,376 | 54.77% | 7,315,204.23 |
| **At Risk** | `60 <= Recency <= 90` days | 513 | 11.83% | 539,462.37 |
| **Inactive** | `Recency > 90` days | 1,449 | 33.40% | 1,032,542.29 |
| **Total** | All eligible customers | **4,338** | **100.00%** | **8,887,208.89** |

The three groups are **mutually exclusive and exhaustive** (`2,376 + 513 + 1,449 = 4,338`).

---

## 3. Core Business KPI Definitions

| KPI | Formula | Observed Value |
|---|---|---:|
| **Retention Rate (Active %)** | `(Active Customers / Total Customers) * 100` | **54.77%** |
| **At-Risk Rate (%)** | `(At-Risk Customers / Total Customers) * 100` | **11.83%** |
| **Inactivity-Based Churn Rate (%)** | `(Inactive Customers / Total Customers) * 100` | **33.40%** |
| **Non-Churned Customer Rate (%)** | `((Active + At-Risk) / Total Customers) * 100` | **66.60%** |
| **Repeat Purchase Rate (%)** | `(Customers with Frequency >= 2 / Total Customers) * 100` | **65.58%** (`2,845` customers) |
| **Average Revenue Per Customer** | `Total Revenue / Total Customers` | **£2,048.69** |
| **Inactive Revenue Share (%)** | `(Inactive Customer Revenue / Total Revenue) * 100` | **11.62%** (`£1,032,542.29`) |
