# Data Model: ERD and Power BI Star Schema

The SQL model stores the customer snapshot separately from the segment labels while keeping transaction lines as the detailed fact table. Power BI uses the segment export as the customer dimension and a month dimension shared by the transaction and monthly summary facts.

## Oracle physical schema

```mermaid
erDiagram
    CUSTOMER_RFM ||--|| CUSTOMER_SEGMENTS : "customer snapshot"
    CUSTOMER_RFM ||--o{ CUSTOMER_TRANSACTIONS : "has purchase lines"

    CUSTOMER_RFM {
        NUMBER customer_id PK
        VARCHAR2 country
        DATE snapshot_date
        DATE first_purchase_date
        DATE last_purchase_date
        NUMBER recency
        NUMBER frequency
        NUMBER monetary
        NUMBER r_score
        NUMBER f_score
        NUMBER m_score
        VARCHAR2 rfm_score
    }
    CUSTOMER_SEGMENTS {
        NUMBER customer_id PK,FK
        VARCHAR2 customer_segment
        NUMBER revenue_share_pct
        VARCHAR2 churn_status
        VARCHAR2 inactivity_bucket
    }
    CUSTOMER_TRANSACTIONS {
        NUMBER transaction_id PK
        VARCHAR2 invoice_no
        VARCHAR2 stock_code
        NUMBER quantity
        DATE invoice_date
        NUMBER unit_price
        NUMBER customer_id FK
        NUMBER revenue
    }
```

## Power BI analytical star

```mermaid
flowchart LR
    Customer["DimCustomer\ncustomer_segments.csv\n1 row per customer"] -->|1 to many| Transactions[("FactTransactions\ncleaned_transactions.csv\n1 row per line item")]
    Month["DimMonth\nmonth-grain calendar"] -->|1 to many| Transactions
    Month -->|1 to many| Monthly[("FactMonthly\nmonthly_customer_analysis.csv\n1 row per month")]
```

`DimCustomer` contains the customer-level RFM scores, segment, country, and inactivity status. `FactTransactions` contains cleaned line items. `DimMonth` joins on the start of each month; derive `OrderMonth` from `InvoiceDate` in Power Query. `FactMonthly` is a pre-aggregated table for new-versus-returning customer visuals. Since that export has no country or segment columns, those two slicers do not filter its visuals; the month slicer does. Use the transaction fact for visuals that must respond to Country and Customer Segment.

## Grain and relationship checks

| Table | Grain | Key / relationship |
|---|---|---|
| `CUSTOMER_RFM` / `customer_segments` | One row per valid customer | `CustomerID`; one-to-one in Oracle |
| `CUSTOMER_TRANSACTIONS` / `cleaned_transactions` | One row per cleaned invoice line | Oracle identity key; `CustomerID` many-to-one to customer |
| `DimMonth` | One row per calendar month | `MonthStartDate` one-to-many to both fact tables |
| `monthly_customer_analysis` | One row per month | `MonthStartDate`; aggregated fact |

Load the Oracle tables in this order: `CUSTOMER_RFM`, `CUSTOMER_SEGMENTS`, then `CUSTOMER_TRANSACTIONS`. See [`../sql/load_data.md`](../sql/load_data.md) for SQL*Loader controls and reconciliation queries.
