"""Data cleaning and data quality reporting pipeline for retail transactions.

Reads the raw UCI Online Retail dataset (or an equivalent CSV/Excel file),
audits anomalies without silently discarding records, cleans valid completed
purchase transactions, and exports both the cleaned dataset and a data quality
audit report.
"""

from pathlib import Path
import numpy as np
import pandas as pd

DEFAULT_RAW_PATH = Path("data/raw/Online_Retail.xlsx")
DEFAULT_CLEANED_PATH = Path("data/processed/cleaned_transactions.csv")
DEFAULT_QUALITY_REPORT_PATH = Path("data/processed/data_quality_report.csv")

EXPECTED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def load_raw_data(filepath: str | Path = DEFAULT_RAW_PATH) -> pd.DataFrame:
    """Load raw transaction data from Excel (.xlsx) or CSV (.csv)."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {path}")

    if path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path, dtype={"InvoiceNo": str, "StockCode": str})
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path, dtype={"InvoiceNo": str, "StockCode": str})
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")

    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {missing_cols}")

    return df


def _validate_customer_id(series: pd.Series) -> pd.Series:
    """Return integer CustomerID values where valid (> 0 and whole number), else NaN."""
    numeric_ids = pd.to_numeric(series, errors="coerce")
    is_valid = numeric_ids.notna() & (numeric_ids > 0) & (numeric_ids % 1 == 0)
    return numeric_ids.where(is_valid, np.nan)


def clean_transactions(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Audit anomalies and return (cleaned_transactions_df, data_quality_report_df)."""
    df = raw_df.copy()
    raw_count = len(df)

    # Standardize string columns before duplicate and cancellation checks.
    for col in ["InvoiceNo", "StockCode", "Description", "Country"]:
        df[col] = df[col].where(df[col].notna(), np.nan)
        mask = df[col].notna()
        df.loc[mask, col] = df.loc[mask, col].astype(str).str.strip()
        df.loc[mask & (df[col] == ""), col] = np.nan

    is_exact_dup = df.duplicated(subset=EXPECTED_COLUMNS, keep="first")
    parsed_dates = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    parsed_qty = pd.to_numeric(df["Quantity"], errors="coerce")
    parsed_price = pd.to_numeric(df["UnitPrice"], errors="coerce")
    valid_cust = _validate_customer_id(df["CustomerID"])
    is_cancellation = df["InvoiceNo"].fillna("").str.upper().str.startswith("C")

    # Independent raw anomaly counts (a single row may have multiple issues).
    raw_invalid_dates = int(parsed_dates.isna().sum())
    raw_missing_cust = int(valid_cust.isna().sum())
    raw_missing_desc = int(df["Description"].isna().sum())
    raw_missing_country = int(df["Country"].isna().sum())
    raw_cancellations = int(is_cancellation.sum())
    raw_non_pos_qty = int((parsed_qty.isna() | (parsed_qty <= 0)).sum())
    raw_non_pos_price = int((parsed_price.isna() | (parsed_price <= 0)).sum())
    raw_exact_dups = int(is_exact_dup.sum())

    df["_is_exact_dup"] = is_exact_dup
    df["InvoiceDate"] = parsed_dates
    df["Quantity"] = parsed_qty
    df["UnitPrice"] = parsed_price
    df["CustomerID_valid"] = valid_cust
    df["IsCancellation"] = is_cancellation

    # Sequential cleaning pipeline so removed counts reconcile exactly to final row count.
    seq_rows = []

    def _record_step(metric: str, category: str, raw_anomaly_cnt: int, mask_keep: pd.Series, action: str, notes: str) -> None:
        nonlocal df
        before = len(df)
        df = df.loc[mask_keep].copy()
        removed = before - len(df)
        pct_raw = round((raw_anomaly_cnt / raw_count) * 100, 2) if raw_count else 0.0
        seq_rows.append(
            {
                "Metric": metric,
                "Category": category,
                "Raw_Anomaly_Count": raw_anomaly_cnt,
                "Sequential_Rows_Removed": removed,
                "Percent_of_Raw": pct_raw,
                "Action_Taken": action,
                "Notes": notes,
            }
        )

    seq_rows.append(
        {
            "Metric": "Total Raw Records",
            "Category": "Dataset Overview",
            "Raw_Anomaly_Count": raw_count,
            "Sequential_Rows_Removed": 0,
            "Percent_of_Raw": 100.0 if raw_count else 0.0,
            "Action_Taken": "Loaded raw file",
            "Notes": "Initial record count before cleaning filters",
        }
    )

    # 1. Remove exact duplicate transactions first (matching raw columns).
    _record_step(
        "Exact Duplicate Transactions",
        "Duplicates",
        raw_exact_dups,
        ~df["_is_exact_dup"],
        "Drop exact duplicates (keep first)",
        "Prevents double-counting identical line items in revenue and quantity",
    )

    # 2. Remove invalid/unparseable transaction dates.
    _record_step(
        "Invalid or Missing InvoiceDate",
        "Date Validity",
        raw_invalid_dates,
        df["InvoiceDate"].notna(),
        "Remove invalid dates",
        "Required for time-series trends and RFM Recency calculation",
    )

    # 3. Remove records with missing or invalid CustomerID.
    _record_step(
        "Missing or Invalid CustomerID",
        "Customer Identity",
        raw_missing_cust,
        df["CustomerID_valid"].notna(),
        "Exclude unattributed transactions",
        "Customer-level RFM and churn require a valid positive integer CustomerID",
    )

    # 4. Remove cancellation invoices (InvoiceNo starting with 'C').
    _record_step(
        "Cancellation Invoices (Prefix 'C')",
        "Cancellations",
        raw_cancellations,
        ~df["IsCancellation"],
        "Exclude cancellation invoices",
        "Excluded from completed purchase revenue and frequency; tracked in audit",
    )

    # 5. Remove remaining non-positive quantities (returns/adjustments without 'C').
    _record_step(
        "Non-Positive Quantity (<= 0)",
        "Quantity Validity",
        raw_non_pos_qty,
        df["Quantity"].notna() & (df["Quantity"] > 0),
        "Exclude non-positive quantities",
        "Ensures only positive purchase quantities enter completed sales",
    )

    # 6. Remove zero or negative unit prices.
    _record_step(
        "Invalid or Non-Positive UnitPrice (<= 0)",
        "Price Validity",
        raw_non_pos_price,
        df["UnitPrice"].notna() & (df["UnitPrice"] > 0),
        "Exclude non-positive prices",
        "Removes free samples, price adjustments, and bad-debt write-offs",
    )

    # Impute missing Description/Country if any remain in valid rows.
    remaining_missing_desc = int(df["Description"].isna().sum())
    if remaining_missing_desc > 0:
        df["Description"] = df["Description"].fillna("UNKNOWN PRODUCT")

    remaining_missing_country = int(df["Country"].isna().sum())
    if remaining_missing_country > 0:
        df["Country"] = df["Country"].fillna("Unspecified")

    seq_rows.append(
        {
            "Metric": "Missing Product Description (Raw / Imputed in Clean)",
            "Category": "Completeness",
            "Raw_Anomaly_Count": raw_missing_desc,
            "Sequential_Rows_Removed": 0,
            "Percent_of_Raw": round((raw_missing_desc / raw_count) * 100, 2) if raw_count else 0.0,
            "Action_Taken": f"Imputed {remaining_missing_desc} remaining blanks as 'UNKNOWN PRODUCT'",
            "Notes": "Most raw blank descriptions occurred on zero-price/unattributed rows",
        }
    )

    seq_rows.append(
        {
            "Metric": "Missing Country (Raw / Imputed in Clean)",
            "Category": "Completeness",
            "Raw_Anomaly_Count": raw_missing_country,
            "Sequential_Rows_Removed": 0,
            "Percent_of_Raw": round((raw_missing_country / raw_count) * 100, 2) if raw_count else 0.0,
            "Action_Taken": f"Imputed {remaining_missing_country} remaining blanks as 'Unspecified'",
            "Notes": "Preserves geographic consistency for Power BI and SQL filtering",
        }
    )

    # Finalize cleaned schema.
    df["CustomerID"] = df["CustomerID_valid"].astype("int64")
    df["Quantity"] = df["Quantity"].astype("int64")
    df["UnitPrice"] = df["UnitPrice"].round(4)
    df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)

    cleaned_cols = [
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "CustomerID",
        "Country",
        "Revenue",
    ]
    cleaned_df = (
        df[cleaned_cols]
        .sort_values(["InvoiceDate", "InvoiceNo", "StockCode"])
        .reset_index(drop=True)
    )

    seq_rows.append(
        {
            "Metric": "Final Cleaned Completed Transactions",
            "Category": "Dataset Overview",
            "Raw_Anomaly_Count": len(cleaned_df),
            "Sequential_Rows_Removed": 0,
            "Percent_of_Raw": round((len(cleaned_df) / raw_count) * 100, 2) if raw_count else 0.0,
            "Action_Taken": "Retained for RFM, Churn, SQL, and Power BI",
            "Notes": "Valid CustomerID, positive Quantity & UnitPrice, valid Date, non-cancelled, deduplicated",
        }
    )

    quality_report_df = pd.DataFrame(seq_rows)
    return cleaned_df, quality_report_df


def run_cleaning_pipeline(
    raw_path: str | Path = DEFAULT_RAW_PATH,
    cleaned_path: str | Path = DEFAULT_CLEANED_PATH,
    report_path: str | Path = DEFAULT_QUALITY_REPORT_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute end-to-end data cleaning and write CSV outputs."""
    raw_df = load_raw_data(raw_path)
    cleaned_df, quality_report_df = clean_transactions(raw_df)

    cleaned_out = Path(cleaned_path)
    report_out = Path(report_path)
    cleaned_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.parent.mkdir(parents=True, exist_ok=True)

    cleaned_export = cleaned_df.copy()
    cleaned_export["InvoiceDate"] = cleaned_export["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    cleaned_export.to_csv(cleaned_out, index=False)
    quality_report_df.to_csv(report_out, index=False)

    return cleaned_df, quality_report_df


if __name__ == "__main__":
    cleaned, report = run_cleaning_pipeline()
    print(f"Cleaned transactions saved: {len(cleaned):,} rows -> {DEFAULT_CLEANED_PATH}")
    print(f"Total cleaned revenue: {cleaned['Revenue'].sum():,.2f}")
    print(f"Distinct valid customers: {cleaned['CustomerID'].nunique():,}")
    print("\nData Quality Summary:")
    print(report[["Metric", "Raw_Anomaly_Count", "Sequential_Rows_Removed", "Percent_of_Raw"]].to_string(index=False))
