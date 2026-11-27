"""RFM (Recency, Frequency, Monetary) scoring and customer segmentation pipeline.

Computes customer-level Recency, Frequency, and Monetary metrics from cleaned
transactions, assigns 1-5 quintile scores, and maps every eligible customer
to one mutually exclusive RFM customer segment.
"""

from pathlib import Path
import numpy as np
import pandas as pd

DEFAULT_CLEANED_PATH = Path("data/processed/cleaned_transactions.csv")
DEFAULT_RFM_PATH = Path("data/processed/customer_rfm.csv")
DEFAULT_SEGMENTS_PATH = Path("data/processed/customer_segments.csv")

SEGMENT_ORDER = [
    "Champions",
    "Loyal Customers",
    "Potential Loyalists",
    "At-Risk Customers",
    "Hibernating Customers",
]


def _score_quintiles(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Assign 1-5 scores using deterministic rank-based quintiles."""
    n = len(series)
    if n == 0:
        return pd.Series(dtype="int64")

    ranks = series.rank(method="first", ascending=higher_is_better)
    if n < 5:
        return np.ceil((ranks / n) * 5).astype("int64").clip(1, 5)

    return pd.qcut(ranks, q=5, labels=[1, 2, 3, 4, 5]).astype("int64")


def assign_customer_segment(r_score: int, f_score: int, m_score: int) -> str:
    """Map an individual (R, F, M) score tuple to one of five segments."""
    if r_score >= 4 and f_score >= 4 and m_score >= 3:
        return "Champions"
    if r_score >= 3 and f_score >= 3:
        return "Loyal Customers"
    if r_score >= 3 and f_score <= 2:
        return "Potential Loyalists"
    if r_score == 2 or (r_score == 1 and f_score >= 3):
        return "At-Risk Customers"
    return "Hibernating Customers"


def calculate_rfm(
    cleaned_df: pd.DataFrame, snapshot_date: str | pd.Timestamp | None = None
) -> pd.DataFrame:
    """Calculate Recency, Frequency, Monetary metrics and 1-5 RFM scores per customer."""
    df = cleaned_df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    if "Revenue" not in df.columns:
        df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)

    if snapshot_date is None:
        ref_date = df["InvoiceDate"].dt.normalize().max()
    else:
        ref_date = pd.Timestamp(snapshot_date).normalize()

    primary_country = (
        df.groupby(["CustomerID", "Country"], as_index=False)
        .size()
        .sort_values(["CustomerID", "size", "Country"], ascending=[True, False, True])
        .drop_duplicates(subset=["CustomerID"], keep="first")
        .set_index("CustomerID")["Country"]
    )

    rfm = df.groupby("CustomerID", as_index=False).agg(
        FirstPurchaseDate=("InvoiceDate", "min"),
        LastPurchaseDate=("InvoiceDate", "max"),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("Revenue", "sum"),
        TotalTransactions=("InvoiceNo", "count"),
        TotalQuantity=("Quantity", "sum"),
    )

    rfm["Country"] = rfm["CustomerID"].map(primary_country)
    rfm["SnapshotDate"] = ref_date.strftime("%Y-%m-%d")
    rfm["Recency"] = (ref_date - rfm["LastPurchaseDate"].dt.normalize()).dt.days.astype("int64")
    rfm["Monetary"] = rfm["Monetary"].round(2)
    rfm["FirstPurchaseDate"] = rfm["FirstPurchaseDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    rfm["LastPurchaseDate"] = rfm["LastPurchaseDate"].dt.strftime("%Y-%m-%d %H:%M:%S")

    rfm["R_Score"] = _score_quintiles(rfm["Recency"], higher_is_better=False)
    rfm["F_Score"] = _score_quintiles(rfm["Frequency"], higher_is_better=True)
    rfm["M_Score"] = _score_quintiles(rfm["Monetary"], higher_is_better=True)
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str)
        + rfm["F_Score"].astype(str)
        + rfm["M_Score"].astype(str)
    )
    rfm["RFM_Total"] = (rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]).astype("int64")

    ordered_cols = [
        "CustomerID",
        "Country",
        "SnapshotDate",
        "FirstPurchaseDate",
        "LastPurchaseDate",
        "Recency",
        "Frequency",
        "Monetary",
        "TotalTransactions",
        "TotalQuantity",
        "R_Score",
        "F_Score",
        "M_Score",
        "RFM_Score",
        "RFM_Total",
    ]
    return rfm[ordered_cols].sort_values("CustomerID").reset_index(drop=True)


def segment_customers(rfm_df: pd.DataFrame) -> pd.DataFrame:
    """Assign mutually exclusive RFM segments and revenue contribution percentages."""
    seg = rfm_df[
        [
            "CustomerID",
            "Country",
            "Recency",
            "Frequency",
            "Monetary",
            "R_Score",
            "F_Score",
            "M_Score",
            "RFM_Score",
            "RFM_Total",
        ]
    ].copy()

    conditions = [
        (seg["R_Score"] >= 4) & (seg["F_Score"] >= 4) & (seg["M_Score"] >= 3),
        (seg["R_Score"] >= 3) & (seg["F_Score"] >= 3),
        (seg["R_Score"] >= 3) & (seg["F_Score"] <= 2),
        (seg["R_Score"] == 2) | ((seg["R_Score"] == 1) & (seg["F_Score"] >= 3)),
    ]
    choices = [
        "Champions",
        "Loyal Customers",
        "Potential Loyalists",
        "At-Risk Customers",
    ]
    seg["CustomerSegment"] = np.select(conditions, choices, default="Hibernating Customers")

    total_rev = seg["Monetary"].sum()
    seg["RevenueSharePct"] = (
        ((seg["Monetary"] / total_rev) * 100).round(4) if total_rev > 0 else 0.0
    )
    return seg.sort_values("CustomerID").reset_index(drop=True)


def run_rfm_pipeline(
    cleaned_path: str | Path = DEFAULT_CLEANED_PATH,
    rfm_path: str | Path = DEFAULT_RFM_PATH,
    segments_path: str | Path = DEFAULT_SEGMENTS_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load cleaned transactions, compute RFM & segments, and export CSVs."""
    cleaned_df = pd.read_csv(cleaned_path, dtype={"InvoiceNo": str, "StockCode": str})
    rfm_df = calculate_rfm(cleaned_df)
    segments_df = segment_customers(rfm_df)

    Path(rfm_path).parent.mkdir(parents=True, exist_ok=True)
    Path(segments_path).parent.mkdir(parents=True, exist_ok=True)
    rfm_df.to_csv(rfm_path, index=False)
    segments_df.to_csv(segments_path, index=False)
    return rfm_df, segments_df


if __name__ == "__main__":
    rfm_out, seg_out = run_rfm_pipeline()
    print(f"Customer RFM saved: {len(rfm_out):,} customers -> {DEFAULT_RFM_PATH}")
    print(f"Customer Segments saved: {len(seg_out):,} customers -> {DEFAULT_SEGMENTS_PATH}")
    summary = (
        seg_out.groupby("CustomerSegment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            Revenue=("Monetary", "sum"),
            AvgRecency=("Recency", "mean"),
            AvgFrequency=("Frequency", "mean"),
        )
        .sort_values("Revenue", ascending=False)
    )
    summary["RevenueSharePct"] = (summary["Revenue"] / summary["Revenue"].sum() * 100).round(2)
    print("\nSegment Breakdown:")
    print(summary.to_string(index=False))
