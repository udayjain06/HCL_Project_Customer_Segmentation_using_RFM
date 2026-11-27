"""Controlled-dataset and output-reconciliation tests for the retention pipeline."""

from pathlib import Path
import sys

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from churn_analysis import (
    assign_churn_labels,
    build_monthly_analysis,
    calculate_business_kpis,
    classify_inactivity_status,
)
from data_cleaning import EXPECTED_COLUMNS, clean_transactions
from rfm_analysis import (
    SEGMENT_ORDER,
    assign_customer_segment,
    calculate_rfm,
    segment_customers,
)


@pytest.fixture()
def controlled_raw_df() -> pd.DataFrame:
    """Small synthetic retail dataset with known anomalies and expected metrics."""
    rows = [
        # Valid completed purchases (10 distinct customers, max date 2024-12-31)
        # Cust 101: 5 orders, Recency = 5, Total = 500.00
        ("50001", "A1", "Item A", 2, "2024-10-01 10:00:00", 50.0, 101.0, "United Kingdom"),
        ("50002", "A1", "Item A", 2, "2024-10-15 10:00:00", 50.0, 101.0, "United Kingdom"),
        ("50003", "A1", "Item A", 2, "2024-11-01 10:00:00", 50.0, 101.0, "United Kingdom"),
        ("50004", "A1", "Item A", 2, "2024-12-01 10:00:00", 50.0, 101.0, "United Kingdom"),
        ("50005", "A1", "Item A", 2, "2024-12-26 10:00:00", 50.0, 101.0, "United Kingdom"),
        # Exact duplicate of previous row (must be removed)
        ("50005", "A1", "Item A", 2, "2024-12-26 10:00:00", 50.0, 101.0, "United Kingdom"),
        # Cust 102: 4 orders, Recency = 0 (on snapshot date 2024-12-31), Total = 400.00
        ("50006", "A2", "Item B", 4, "2024-11-05 09:00:00", 25.0, 102.0, "France"),
        ("50007", "A2", "Item B", 4, "2024-11-20 09:00:00", 25.0, 102.0, "France"),
        ("50008", "A2", "Item B", 4, "2024-12-10 09:00:00", 25.0, 102.0, "France"),
        ("50009", "A2", "Item B", 4, "2024-12-31 12:00:00", 25.0, 102.0, "France"),
        # Cust 103: 3 orders, Recency = 31 (2024-11-30), Total = 180.00
        ("50010", "A3", "Item C", 3, "2024-10-10 11:00:00", 20.0, 103.0, "Germany"),
        ("50011", "A3", "Item C", 3, "2024-11-10 11:00:00", 20.0, 103.0, "Germany"),
        ("50012", "A3", "Item C", 3, "2024-11-30 11:00:00", 20.0, 103.0, "Germany"),
        # Cust 104: 2 orders, Recency = 59 (2024-11-02 -> Active boundary), Total = 90.00
        ("50013", "A4", "Item D", 1, "2024-10-05 14:00:00", 40.0, 104.0, "United Kingdom"),
        ("50014", "A4", None, 1, "2024-11-02 14:00:00", 50.0, 104.0, "United Kingdom"),
        # Cust 105: 1 order, Recency = 60 (2024-11-01 -> At Risk lower boundary), Total = 60.00
        ("50015", "A5", "Item E", 2, "2024-11-01 10:00:00", 30.0, 105.0, "Spain"),
        # Cust 106: 3 orders, Recency = 75 (2024-10-17 -> At Risk), Total = 150.00
        ("50016", "A6", "Item F", 1, "2024-09-01 10:00:00", 50.0, 106.0, "United Kingdom"),
        ("50017", "A6", "Item F", 1, "2024-09-20 10:00:00", 50.0, 106.0, "United Kingdom"),
        ("50018", "A6", "Item F", 1, "2024-10-17 10:00:00", 50.0, 106.0, "United Kingdom"),
        # Cust 107: 2 orders, Recency = 90 (2024-10-02 -> At Risk upper boundary), Total = 80.00
        ("50019", "A7", "Item G", 2, "2024-09-10 10:00:00", 20.0, 107.0, "France"),
        ("50020", "A7", "Item G", 2, "2024-10-02 10:00:00", 20.0, 107.0, "France"),
        # Cust 108: 4 orders, Recency = 91 (2024-10-01 -> Inactive boundary), Total = 240.00
        ("50021", "A8", "Item H", 3, "2024-07-01 10:00:00", 20.0, 108.0, "Germany"),
        ("50022", "A8", "Item H", 3, "2024-08-01 10:00:00", 20.0, 108.0, "Germany"),
        ("50023", "A8", "Item H", 3, "2024-09-01 10:00:00", 20.0, 108.0, "Germany"),
        ("50024", "A8", "Item H", 3, "2024-10-01 10:00:00", 20.0, 108.0, "Germany"),
        # Cust 109: 1 order, Recency = 150 (2024-08-03 -> Inactive), Total = 25.00
        ("50025", "A9", "Item I", 1, "2024-08-03 10:00:00", 25.0, 109.0, "United Kingdom"),
        # Cust 110: 1 order, Recency = 200 (2024-06-14 -> Inactive), Total = 15.00
        ("50026", "A10", "Item J", 1, "2024-06-14 10:00:00", 15.0, 110.0, "United Kingdom"),
        # Anomalous records that must be audited and excluded:
        ("50027", "B1", "Missing Cust", 2, "2024-12-01 10:00:00", 10.0, None, "United Kingdom"),
        ("50028", "B2", "Bad Date", 2, "not-a-valid-date", 10.0, 101.0, "United Kingdom"),
        ("C50029", "B3", "Cancelled Order", -3, "2024-12-05 10:00:00", 10.0, 101.0, "United Kingdom"),
        ("50030", "B4", "Negative Qty", -1, "2024-12-06 10:00:00", 10.0, 101.0, "United Kingdom"),
        ("50031", "B5", "Zero Price", 2, "2024-12-07 10:00:00", 0.0, 101.0, "United Kingdom"),
    ]
    return pd.DataFrame(rows, columns=EXPECTED_COLUMNS)


def test_data_cleaning_rules_and_revenue(controlled_raw_df: pd.DataFrame) -> None:
    """Tests 1-5: duplicates, missing CustomerIDs, invalid dates, negative qty/cancellations, revenue."""
    cleaned_df, report_df = clean_transactions(controlled_raw_df)

    # 32 raw rows: 1 duplicate, 1 bad date, 1 missing CustomerID, 1 cancellation, 1 neg qty, 1 zero price -> 26 clean rows
    assert len(cleaned_df) == 26
    assert cleaned_df["CustomerID"].nunique() == 10
    assert (cleaned_df["Quantity"] > 0).all()
    assert (cleaned_df["UnitPrice"] > 0).all()
    assert (~cleaned_df["InvoiceNo"].str.upper().str.startswith("C")).all()
    assert cleaned_df["CustomerID"].notna().all()
    assert cleaned_df["InvoiceDate"].notna().all()
    assert "UNKNOWN PRODUCT" in cleaned_df["Description"].values

    # Expected revenue: 500 + 400 + 180 + 90 + 60 + 150 + 80 + 240 + 25 + 15 = 1740.00
    assert round(float(cleaned_df["Revenue"].sum()), 2) == 1740.00

    # Verify quality report captures exact anomaly counts
    report_map = report_df.set_index("Metric")["Raw_Anomaly_Count"].to_dict()
    assert report_map["Exact Duplicate Transactions"] == 1
    assert report_map["Missing or Invalid CustomerID"] == 1
    assert report_map["Invalid or Missing InvoiceDate"] == 1
    assert report_map["Cancellation Invoices (Prefix 'C')"] == 1
    assert report_map["Non-Positive Quantity (<= 0)"] == 2  # cancellation (-3) + negative qty (-1)
    assert report_map["Invalid or Non-Positive UnitPrice (<= 0)"] == 1


def test_rfm_and_segmentation_controlled(controlled_raw_df: pd.DataFrame) -> None:
    """Tests 6-7: RFM calculations, score range, and exhaustive customer segmentation."""
    cleaned_df, _ = clean_transactions(controlled_raw_df)
    rfm_df = calculate_rfm(cleaned_df)
    seg_df = segment_customers(rfm_df)

    assert len(rfm_df) == 10
    assert rfm_df["SnapshotDate"].iloc[0] == "2024-12-31"
    assert round(float(rfm_df["Monetary"].sum()), 2) == 1740.00

    # Verify exact Recency, Frequency, Monetary for specific customers
    rec_map = rfm_df.set_index("CustomerID").to_dict("index")
    assert rec_map[101]["Recency"] == 5 and rec_map[101]["Frequency"] == 5 and rec_map[101]["Monetary"] == 500.00
    assert rec_map[102]["Recency"] == 0 and rec_map[102]["Frequency"] == 4 and rec_map[102]["Monetary"] == 400.00
    assert rec_map[104]["Recency"] == 59
    assert rec_map[105]["Recency"] == 60 and rec_map[105]["Frequency"] == 1
    assert rec_map[107]["Recency"] == 90
    assert rec_map[108]["Recency"] == 91

    # Verify scores are strictly in 1..5 and directionality holds
    for col in ["R_Score", "F_Score", "M_Score"]:
        assert rfm_df[col].between(1, 5).all()
    assert rec_map[102]["R_Score"] > rec_map[110]["R_Score"]
    assert rec_map[101]["F_Score"] > rec_map[110]["F_Score"]
    assert rec_map[101]["M_Score"] > rec_map[110]["M_Score"]

    # Every eligible customer receives exactly one valid segment
    assert len(seg_df) == 10
    assert seg_df["CustomerSegment"].isin(SEGMENT_ORDER).all()
    assert round(float(seg_df["RevenueSharePct"].sum()), 2) == 100.0

    # Verify all combinations of R, F, M in 1..5 map to a valid segment
    for r in range(1, 6):
        for f in range(1, 6):
            for m in range(1, 6):
                assert assign_customer_segment(r, f, m) in SEGMENT_ORDER


def test_inactivity_churn_classification_and_kpis(controlled_raw_df: pd.DataFrame) -> None:
    """Tests 8-9: non-overlapping churn status boundaries and KPI reconciliation."""
    # Exact boundary verification
    assert classify_inactivity_status(0) == "Active"
    assert classify_inactivity_status(59) == "Active"
    assert classify_inactivity_status(60) == "At Risk"
    assert classify_inactivity_status(90) == "At Risk"
    assert classify_inactivity_status(91) == "Inactive"

    cleaned_df, _ = clean_transactions(controlled_raw_df)
    rfm_df = calculate_rfm(cleaned_df)
    seg_df = assign_churn_labels(segment_customers(rfm_df))
    monthly_df = build_monthly_analysis(cleaned_df)
    kpi_df = calculate_business_kpis(cleaned_df, seg_df, str(rfm_df["SnapshotDate"].iloc[0]))

    # Active: 101, 102, 103, 104 (4); At Risk: 105, 106, 107 (3); Inactive: 108, 109, 110 (3)
    counts = seg_df["ChurnStatus"].value_counts().to_dict()
    assert counts == {"Active": 4, "At Risk": 3, "Inactive": 3}
    assert sum(counts.values()) == len(seg_df)

    # Monthly total revenue reconciles to cleaned transactions revenue
    assert round(float(monthly_df["TotalRevenue"].sum()), 2) == 1740.00

    kpi_map = kpi_df.set_index("Metric")["Value"].to_dict()
    assert int(kpi_map["Total Customers"]) == 10
    assert int(kpi_map["Active Customers (< 60 days)"]) == 4
    assert int(kpi_map["At-Risk Customers (60-90 days)"]) == 3
    assert int(kpi_map["Inactive Customers (> 90 days)"]) == 3
    assert float(kpi_map["Retention Rate (Active %)"]) == 40.0
    assert float(kpi_map["At-Risk Rate (%)"]) == 30.0
    assert float(kpi_map["Inactivity-Based Churn Rate (%)"]) == 30.0
    assert float(kpi_map["Total Revenue"]) == 1740.0
    assert float(kpi_map["Average Revenue Per Customer"]) == 174.0
    # Repeat customers (Frequency >= 2): 101, 102, 103, 104, 106, 107, 108 = 7 out of 10
    assert float(kpi_map["Repeat Purchase Rate (%)"]) == 70.0


def test_exported_pipeline_outputs_reconcile() -> None:
    """Verify exported CSV files exist, contain expected schemas, and reconcile totals."""
    processed_dir = Path("data/processed")
    expected_files = {
        "cleaned_transactions.csv": {"InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country", "Revenue"},
        "customer_rfm.csv": {"CustomerID", "Country", "SnapshotDate", "Recency", "Frequency", "Monetary", "R_Score", "F_Score", "M_Score", "RFM_Score"},
        "customer_segments.csv": {"CustomerID", "Country", "Recency", "Frequency", "Monetary", "CustomerSegment", "ChurnStatus", "RevenueSharePct"},
        "monthly_customer_analysis.csv": {"YearMonth", "MonthStartDate", "ActiveCustomers", "NewCustomers", "ReturningCustomers", "TotalOrders", "TotalRevenue"},
        "analysis_summary.csv": {"Section", "Metric", "Value", "Unit", "Notes"},
        "data_quality_report.csv": {"Metric", "Category", "Raw_Anomaly_Count", "Sequential_Rows_Removed", "Percent_of_Raw"},
    }

    for fname, req_cols in expected_files.items():
        fpath = processed_dir / fname
        assert fpath.exists(), f"Missing exported output: {fpath}"
        cols = set(pd.read_csv(fpath, nrows=5).columns)
        assert req_cols.issubset(cols), f"{fname} missing columns: {req_cols - cols}"

    cleaned = pd.read_csv(processed_dir / "cleaned_transactions.csv")
    rfm = pd.read_csv(processed_dir / "customer_rfm.csv")
    segments = pd.read_csv(processed_dir / "customer_segments.csv")
    monthly = pd.read_csv(processed_dir / "monthly_customer_analysis.csv")
    summary = pd.read_csv(processed_dir / "analysis_summary.csv")

    assert len(rfm) == len(segments) == cleaned["CustomerID"].nunique()
    assert set(rfm["CustomerID"]) == set(segments["CustomerID"]) == set(cleaned["CustomerID"])
    assert segments["CustomerSegment"].isin(SEGMENT_ORDER).all()
    assert segments["ChurnStatus"].isin(["Active", "At Risk", "Inactive"]).all()

    rev_cleaned = round(float(cleaned["Revenue"].sum()), 2)
    rev_rfm = round(float(rfm["Monetary"].sum()), 2)
    rev_seg = round(float(segments["Monetary"].sum()), 2)
    rev_monthly = round(float(monthly["TotalRevenue"].sum()), 2)
    rev_summary = round(float(summary.loc[summary["Metric"] == "Total Revenue", "Value"].iloc[0]), 2)
    assert rev_cleaned == rev_rfm == rev_seg == rev_monthly == rev_summary



def test_ties_and_empty_segments_are_handled() -> None:
    """Tie-heavy populations remain deterministic, and absent segments are valid."""
    tied = pd.DataFrame(
        [
            (str(70000 + customer_id), "SKU", "Equal item", 1, "2024-12-31 09:00:00", 10.0, customer_id, "UK")
            for customer_id in range(1, 11)
        ],
        columns=EXPECTED_COLUMNS,
    )
    first = calculate_rfm(tied)
    second = calculate_rfm(tied.sample(frac=1, random_state=7))
    pd.testing.assert_frame_equal(first, second)
    for column in ["R_Score", "F_Score", "M_Score"]:
        assert first[column].tolist() == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]

    empty_segments = segment_customers(first.iloc[0:0])
    assert empty_segments.empty
    assert "CustomerSegment" in empty_segments.columns
    assert empty_segments["RevenueSharePct"].sum() == 0
