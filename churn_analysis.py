"""Inactivity-based churn classification, business KPI computation, and EDA visualization.

Classifies customers into Active (< 60 days), At Risk (60-90 days), and
Inactive (> 90 days) relative to the dataset's maximum valid transaction date,
builds monthly customer trends, calculates core business KPIs, and generates
analytical PNG charts.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rfm_analysis import SEGMENT_ORDER

DEFAULT_CLEANED_PATH = Path("data/processed/cleaned_transactions.csv")
DEFAULT_RFM_PATH = Path("data/processed/customer_rfm.csv")
DEFAULT_SEGMENTS_PATH = Path("data/processed/customer_segments.csv")
DEFAULT_MONTHLY_PATH = Path("data/processed/monthly_customer_analysis.csv")
DEFAULT_SUMMARY_PATH = Path("data/processed/analysis_summary.csv")
DEFAULT_CHARTS_DIR = Path("charts")

CHURN_ORDER = ["Active", "At Risk", "Inactive"]


def classify_inactivity_status(recency_days: int) -> str:
    """Classify a single customer's inactivity status (proxy for churn risk)."""
    if recency_days < 60:
        return "Active"
    if recency_days <= 90:
        return "At Risk"
    return "Inactive"


def assign_churn_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Assign mutually exclusive inactivity-based churn labels and buckets."""
    out = df.copy()
    conditions = [
        out["Recency"] < 60,
        (out["Recency"] >= 60) & (out["Recency"] <= 90),
    ]
    choices = ["Active", "At Risk"]
    out["ChurnStatus"] = np.select(conditions, choices, default="Inactive")

    bucket_conditions = [
        out["Recency"] <= 30,
        (out["Recency"] > 30) & (out["Recency"] < 60),
        (out["Recency"] >= 60) & (out["Recency"] <= 90),
        (out["Recency"] > 90) & (out["Recency"] <= 180),
    ]
    bucket_choices = ["0-30 Days", "31-59 Days", "60-90 Days", "91-180 Days"]
    out["InactivityBucket"] = np.select(bucket_conditions, bucket_choices, default=">180 Days")
    return out


def build_monthly_analysis(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly purchasing, new vs returning customers, and revenue trends."""
    df = cleaned_df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)

    first_month = (
        df.groupby("CustomerID")["InvoiceDate"]
        .min()
        .dt.to_period("M")
        .astype(str)
    )
    df["CustomerFirstMonth"] = df["CustomerID"].map(first_month)
    df["IsNewCustomer"] = df["YearMonth"] == df["CustomerFirstMonth"]

    monthly = df.groupby("YearMonth", as_index=False).agg(
        ActiveCustomers=("CustomerID", "nunique"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalUnitsSold=("Quantity", "sum"),
        TotalRevenue=("Revenue", "sum"),
    )

    new_cust = (
        df.loc[df["IsNewCustomer"]]
        .groupby("YearMonth", as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "NewCustomers"})
    )

    monthly = monthly.merge(new_cust, on="YearMonth", how="left")
    monthly["NewCustomers"] = monthly["NewCustomers"].fillna(0).astype("int64")
    monthly["ReturningCustomers"] = (monthly["ActiveCustomers"] - monthly["NewCustomers"]).astype("int64")
    monthly["MonthStartDate"] = pd.to_datetime(monthly["YearMonth"] + "-01").dt.strftime("%Y-%m-%d")
    monthly["TotalRevenue"] = monthly["TotalRevenue"].round(2)
    monthly["AvgOrderValue"] = (monthly["TotalRevenue"] / monthly["TotalOrders"]).round(2)
    monthly["MonthlyRetentionSharePct"] = (
        (monthly["ReturningCustomers"] / monthly["ActiveCustomers"]) * 100
    ).round(2)

    cols = [
        "YearMonth",
        "MonthStartDate",
        "ActiveCustomers",
        "NewCustomers",
        "ReturningCustomers",
        "TotalOrders",
        "TotalUnitsSold",
        "TotalRevenue",
        "AvgOrderValue",
        "MonthlyRetentionSharePct",
    ]
    return monthly[cols].sort_values("YearMonth").reset_index(drop=True)


def calculate_business_kpis(
    cleaned_df: pd.DataFrame, segments_df: pd.DataFrame, snapshot_date: str
) -> pd.DataFrame:
    """Compute core retention, churn, revenue, and segment-level KPIs."""
    total_customers = int(len(segments_df))
    active_customers = int((segments_df["ChurnStatus"] == "Active").sum())
    at_risk_customers = int((segments_df["ChurnStatus"] == "At Risk").sum())
    inactive_customers = int((segments_df["ChurnStatus"] == "Inactive").sum())

    total_revenue = round(float(cleaned_df["Revenue"].sum()), 2)
    total_orders = int(cleaned_df["InvoiceNo"].nunique())
    total_transactions = int(len(cleaned_df))

    active_rev = round(float(segments_df.loc[segments_df["ChurnStatus"] == "Active", "Monetary"].sum()), 2)
    at_risk_rev = round(float(segments_df.loc[segments_df["ChurnStatus"] == "At Risk", "Monetary"].sum()), 2)
    inactive_rev = round(float(segments_df.loc[segments_df["ChurnStatus"] == "Inactive", "Monetary"].sum()), 2)

    repeat_customers = int((segments_df["Frequency"] >= 2).sum())

    def _pct(part: float, whole: float) -> float:
        return round((part / whole) * 100, 2) if whole > 0 else 0.0

    rows = [
        ("Overview", "Snapshot Date", snapshot_date, "date", "Maximum valid InvoiceDate used as reference"),
        ("Overview", "Total Cleaned Transactions", total_transactions, "rows", "Valid positive purchase line items"),
        ("Overview", "Total Orders", total_orders, "invoices", "Distinct InvoiceNo in cleaned dataset"),
        ("Customers", "Total Customers", total_customers, "customers", "Distinct valid CustomerIDs"),
        ("Customers", "Active Customers (< 60 days)", active_customers, "customers", "Customers with Recency < 60 days"),
        ("Customers", "At-Risk Customers (60-90 days)", at_risk_customers, "customers", "Customers with 60 <= Recency <= 90 days"),
        ("Customers", "Inactive Customers (> 90 days)", inactive_customers, "customers", "Customers with Recency > 90 days (churn proxy)"),
        ("Retention & Churn", "Retention Rate (Active %)", _pct(active_customers, total_customers), "percent", "Active Customers / Total Customers * 100"),
        ("Retention & Churn", "At-Risk Rate (%)", _pct(at_risk_customers, total_customers), "percent", "At-Risk Customers / Total Customers * 100"),
        ("Retention & Churn", "Inactivity-Based Churn Rate (%)", _pct(inactive_customers, total_customers), "percent", "Inactive Customers (>90d) / Total Customers * 100"),
        ("Retention & Churn", "Non-Churned Customer Rate (%)", _pct(active_customers + at_risk_customers, total_customers), "percent", "(Active + At-Risk) / Total Customers * 100"),
        ("Retention & Churn", "Repeat Purchase Customers", repeat_customers, "customers", "Customers with Frequency >= 2 distinct invoices"),
        ("Retention & Churn", "Repeat Purchase Rate (%)", _pct(repeat_customers, total_customers), "percent", "Repeat Purchase Customers / Total Customers * 100"),
        ("Revenue", "Total Revenue", total_revenue, "GBP", "Sum of Quantity * UnitPrice in cleaned transactions"),
        ("Revenue", "Average Revenue Per Customer", round(total_revenue / total_customers, 2) if total_customers else 0.0, "GBP", "Total Revenue / Total Customers"),
        ("Revenue", "Active Customer Revenue", active_rev, "GBP", "Revenue from Active customers"),
        ("Revenue", "At-Risk Customer Revenue", at_risk_rev, "GBP", "Revenue from At-Risk customers"),
        ("Revenue", "Inactive Customer Revenue", inactive_rev, "GBP", "Historical revenue from Inactive (>90d) customers"),
        ("Revenue", "Inactive Revenue Share (%)", _pct(inactive_rev, total_revenue), "percent", "Inactive Customer Revenue / Total Revenue * 100"),
    ]

    for seg_name in SEGMENT_ORDER:
        sub = segments_df.loc[segments_df["CustomerSegment"] == seg_name]
        seg_cnt = int(len(sub))
        seg_rev = round(float(sub["Monetary"].sum()), 2)
        rows.append(
            (
                "Segment Customers",
                f"{seg_name} - Customer Count",
                seg_cnt,
                "customers",
                f"{_pct(seg_cnt, total_customers)}% of customer base",
            )
        )
        rows.append(
            (
                "Segment Revenue",
                f"{seg_name} - Revenue",
                seg_rev,
                "GBP",
                f"{_pct(seg_rev, total_revenue)}% of total revenue",
            )
        )
        rows.append(
            (
                "Segment Revenue Share",
                f"{seg_name} - Revenue Share (%)",
                _pct(seg_rev, total_revenue),
                "percent",
                f"Revenue contribution from {seg_name}",
            )
        )

    return pd.DataFrame(rows, columns=["Section", "Metric", "Value", "Unit", "Notes"])


def generate_eda_charts(
    segments_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    charts_dir: str | Path = DEFAULT_CHARTS_DIR,
) -> list[Path]:
    """Generate clean, focused matplotlib charts for EDA and retention reporting."""
    out_dir = Path(charts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    generated = []

    plt.rcParams.update({"axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8})

    # 1. Monthly Revenue & Active Customers Trend
    fig, ax1 = plt.subplots(figsize=(10, 5))
    x = np.arange(len(monthly_df))
    bars = ax1.bar(x, monthly_df["TotalRevenue"] / 1000.0, color="#2B6CB0", alpha=0.85, label="Revenue (GBP '000)")
    ax1.set_ylabel("Total Revenue (GBP Thousands)", color="#2B6CB0", fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly_df["YearMonth"], rotation=45, ha="right")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    ax2.plot(x, monthly_df["ActiveCustomers"], color="#DD6B20", marker="o", linewidth=2.2, label="Active Customers")
    ax2.set_ylabel("Active Customers", color="#DD6B20", fontweight="bold")

    ax1.set_title("Monthly Revenue & Active Customer Trend", fontsize=13, fontweight="bold", pad=12)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True)
    fig.tight_layout()
    p1 = out_dir / "01_monthly_revenue_and_customers.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    generated.append(p1)

    # 2. RFM Segment Distribution: Customer Share vs Revenue Share
    seg_agg = (
        segments_df.groupby("CustomerSegment", as_index=False)
        .agg(Customers=("CustomerID", "count"), Revenue=("Monetary", "sum"))
    )
    seg_agg["CustomerSharePct"] = (seg_agg["Customers"] / seg_agg["Customers"].sum()) * 100
    seg_agg["RevenueSharePct"] = (seg_agg["Revenue"] / seg_agg["Revenue"].sum()) * 100
    seg_agg["CustomerSegment"] = pd.Categorical(seg_agg["CustomerSegment"], categories=SEGMENT_ORDER, ordered=True)
    seg_agg = seg_agg.sort_values("CustomerSegment")

    fig, ax = plt.subplots(figsize=(10, 5))
    idx = np.arange(len(seg_agg))
    width = 0.36
    b1 = ax.bar(idx - width / 2, seg_agg["CustomerSharePct"], width, label="% of Customers", color="#4A5568")
    b2 = ax.bar(idx + width / 2, seg_agg["RevenueSharePct"], width, label="% of Revenue", color="#2F855A")
    ax.set_xticks(idx)
    ax.set_xticklabels(seg_agg["CustomerSegment"], rotation=15, ha="right")
    ax.set_ylabel("Share (%)", fontweight="bold")
    ax.set_title("Customer Share vs. Revenue Contribution by RFM Segment", fontsize=13, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    for rect in list(b1) + list(b2):
        h = rect.get_height()
        ax.annotate(f"{h:.1f}%", (rect.get_x() + rect.get_width() / 2, h), ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    p2 = out_dir / "02_rfm_segment_distribution.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    generated.append(p2)

    # 3. Churn Status Distribution (Customers and Revenue)
    churn_agg = (
        segments_df.groupby("ChurnStatus", as_index=False)
        .agg(Customers=("CustomerID", "count"), Revenue=("Monetary", "sum"))
    )
    churn_agg["ChurnStatus"] = pd.Categorical(churn_agg["ChurnStatus"], categories=CHURN_ORDER, ordered=True)
    churn_agg = churn_agg.sort_values("ChurnStatus")
    colors = ["#2F855A", "#D69E2E", "#C53030"]

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10, 4.5))
    bars_c = ax_l.bar(churn_agg["ChurnStatus"], churn_agg["Customers"], color=colors)
    ax_l.set_title("Customers by Activity Status", fontweight="bold")
    ax_l.set_ylabel("Customer Count")
    ax_l.grid(axis="y", linestyle="--", alpha=0.4)
    for rect in bars_c:
        h = rect.get_height()
        ax_l.annotate(f"{int(h):,}", (rect.get_x() + rect.get_width() / 2, h), ha="center", va="bottom", fontsize=9)

    bars_r = ax_r.bar(churn_agg["ChurnStatus"], churn_agg["Revenue"] / 1000.0, color=colors)
    ax_r.set_title("Revenue by Activity Status", fontweight="bold")
    ax_r.set_ylabel("Revenue (GBP Thousands)")
    ax_r.grid(axis="y", linestyle="--", alpha=0.4)
    for rect in bars_r:
        h = rect.get_height()
        ax_r.annotate(f"{h:,.1f}k", (rect.get_x() + rect.get_width() / 2, h), ha="center", va="bottom", fontsize=9)

    fig.suptitle("Inactivity-Based Churn Intelligence Overview", fontsize=13, fontweight="bold")
    fig.tight_layout()
    p3 = out_dir / "03_churn_activity_distribution.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    generated.append(p3)

    # 4. Customer Recency Histogram with 60 & 90 Day Thresholds
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.hist(segments_df["Recency"], bins=30, color="#3182CE", edgecolor="white", alpha=0.85)
    ax.axvline(60, color="#D69E2E", linestyle="--", linewidth=2, label="At-Risk Threshold (60 days)")
    ax.axvline(90, color="#C53030", linestyle="--", linewidth=2, label="Inactive Threshold (90 days)")
    ax.set_xlabel("Recency (Days Since Last Purchase)", fontweight="bold")
    ax.set_ylabel("Number of Customers", fontweight="bold")
    ax.set_title("Customer Recency Distribution & Churn Proxy Thresholds", fontsize=13, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    p4 = out_dir / "04_recency_distribution.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    generated.append(p4)

    return generated


def run_churn_pipeline(
    cleaned_path: str | Path = DEFAULT_CLEANED_PATH,
    rfm_path: str | Path = DEFAULT_RFM_PATH,
    segments_path: str | Path = DEFAULT_SEGMENTS_PATH,
    monthly_path: str | Path = DEFAULT_MONTHLY_PATH,
    summary_path: str | Path = DEFAULT_SUMMARY_PATH,
    charts_dir: str | Path = DEFAULT_CHARTS_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Execute churn classification, monthly aggregation, KPI summary, and charts."""
    cleaned_df = pd.read_csv(cleaned_path, dtype={"InvoiceNo": str, "StockCode": str})
    rfm_df = pd.read_csv(rfm_path)
    segments_df = pd.read_csv(segments_path)

    enriched_segments = assign_churn_labels(segments_df)
    snapshot_date = str(rfm_df["SnapshotDate"].iloc[0])

    monthly_df = build_monthly_analysis(cleaned_df)
    summary_df = calculate_business_kpis(cleaned_df, enriched_segments, snapshot_date)

    Path(segments_path).parent.mkdir(parents=True, exist_ok=True)
    Path(monthly_path).parent.mkdir(parents=True, exist_ok=True)
    Path(summary_path).parent.mkdir(parents=True, exist_ok=True)

    enriched_segments.to_csv(segments_path, index=False)
    monthly_df.to_csv(monthly_path, index=False)
    summary_df.to_csv(summary_path, index=False)

    generate_eda_charts(enriched_segments, monthly_df, charts_dir=charts_dir)
    return enriched_segments, monthly_df, summary_df


if __name__ == "__main__":
    seg_df, mon_df, kpi_df = run_churn_pipeline()
    print(f"Updated segments with churn labels: {len(seg_df):,} customers -> {DEFAULT_SEGMENTS_PATH}")
    print(f"Monthly analysis saved: {len(mon_df):,} months -> {DEFAULT_MONTHLY_PATH}")
    print(f"Business KPI summary saved: {len(kpi_df):,} rows -> {DEFAULT_SUMMARY_PATH}")
    print("\nKey Business KPIs:")
    print(kpi_df.loc[kpi_df["Section"].isin(["Overview", "Customers", "Retention & Churn", "Revenue"]), ["Metric", "Value", "Unit"]].to_string(index=False))
