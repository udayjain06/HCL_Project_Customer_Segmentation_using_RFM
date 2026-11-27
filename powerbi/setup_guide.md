# Power BI Desktop Setup Guide

> **Environment Note:** Power BI Desktop was not installed on the build machine, so a `.pbix` binary file was not generated or fabricated. Follow these steps in Microsoft Power BI Desktop (Windows) to assemble the 3-page dashboard directly from the validated CSV exports.

---

## Step 1: Run the Python Data Pipeline
Ensure all processed files exist in `data/processed/`:
```powershell
python data_cleaning.py
python rfm_analysis.py
python churn_analysis.py
```

---

## Step 2: Import Datasets into Power BI Desktop
1. Open **Power BI Desktop**.
2. Click **Home → Get Data → Text/CSV** and import:
   - `data/processed/cleaned_transactions.csv`
   - `data/processed/customer_segments.csv`
   - `data/processed/monthly_customer_analysis.csv`
3. In **Power Query Editor** (Transform Data):
   - Set `cleaned_transactions[InvoiceDate]` to **Date/Time**, then add `OrderMonth` with `Date.StartOfMonth(Date.From([InvoiceDate]))` and set it to **Date**.
   - Confirm `CustomerID` is **Whole Number** in both `cleaned_transactions` and `customer_segments`.
   - Confirm `UnitPrice`, `Revenue`, `Monetary`, and `RevenueSharePct` are **Decimal Number**.
   - Confirm both `MonthStartDate` columns are type **Date**.
4. Click **Close & Apply**.

---

## Step 3: Build Month Table & Model Relationships
1. Under **Modeling → New Table**, create one row per month:
   ```dax
   DimMonth =
   VAR StartMonth = DATE(2010, 12, 1)
   RETURN
   SELECTCOLUMNS(
       GENERATESERIES(0, 12, 1),
       "MonthStartDate", EOMONTH(StartMonth, [Value] - 1) + 1,
       "YearMonth", FORMAT(EOMONTH(StartMonth, [Value] - 1) + 1, "YYYY-MM"),
       "MonthLabel", FORMAT(EOMONTH(StartMonth, [Value] - 1) + 1, "MMM YYYY")
   )
   ```
   Use `DimMonth[MonthStartDate]` for a month-grain date slicer.
2. In **Model View**, create active, single-direction relationships:
   - `customer_segments[CustomerID]` **(1)** → `cleaned_transactions[CustomerID]` **(*)**
   - `DimMonth[MonthStartDate]` **(1)** → `cleaned_transactions[OrderMonth]` **(*)**
   - `DimMonth[MonthStartDate]` **(1)** → `monthly_customer_analysis[MonthStartDate]` **(*)**
3. The Country and Customer Segment slicers filter customer and transaction visuals. The monthly summary is pre-aggregated without those fields, so those slicers do not change its values; its month slicer does.

---

## Step 4: Apply the Dashboard Theme
1. Go to **View → Themes → Browse for themes**.
2. Select `powerbi/theme.json`.

---

## Step 5: Create DAX Measures
1. Create a blank measure table (`Modeling → New Table → _Measures = {1}` and hide the dummy column) or place measures inside `customer_segments`.
2. Copy every measure from `powerbi/dax_measures.md`.
3. Format rate/share measures as **Percentage (2 decimals)** and monetary measures as **Currency (£ / GBP, 2 decimals)**.

---

## Step 6: Build the 3 Dashboard Pages & Sync Slicers
Follow `powerbi/dashboard_design.md` to build:
1. **Executive Overview**
2. **Customer Segmentation**
3. **Churn Intelligence**

Add the three global slicers (`DimMonth[MonthStartDate]`, `customer_segments[Country]`, `customer_segments[CustomerSegment]`) on Page 1, then open **View → Sync slicers** to sync them across all 3 pages. Country and segment slicers do not filter the pre-aggregated `monthly_customer_analysis` table because it contains no country or segment fields.

---

## Step 7: Reconcile Numbers Before Publishing
Verify that with no slicers selected:
- **Total Customers** = `4,338`
- **Active Customers** = `2,376` (`54.77%` Retention Rate)
- **At-Risk Customers** = `513` (`11.83%`)
- **Inactive Customers** = `1,449` (`33.40%` Churn Rate)
- **Total Revenue** = `£8,887,208.89`
- **Inactive Customer Revenue** = `£1,032,542.29` (`11.62%`)
