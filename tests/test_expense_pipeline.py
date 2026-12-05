"""Automated verification suite for Project 9: Personal Expense Tracker."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def test_row_conservation_and_no_duplicate_txn_ids() -> None:
    raw_df = pd.read_csv(RAW_DIR / "raw_expenses.csv", dtype=str, keep_default_na=False)
    fact_df = pd.read_csv(PROCESSED_DIR / "fact_expenses.csv")
    quarantine_df = pd.read_csv(PROCESSED_DIR / "quarantined_rows.csv")

    assert len(fact_df) + len(quarantine_df) == len(raw_df)
    assert fact_df["txn_id"].is_unique
    assert set(quarantine_df["quarantine_reason"]) >= {"DUPLICATE_TXN_ID", "INVALID_DATE", "INVALID_AMOUNT"}


def test_uncategorised_expenses_handled() -> None:
    fact_df = pd.read_csv(PROCESSED_DIR / "clean_expenses_denormalized.csv")
    rule_matched = fact_df[fact_df["categorization_source"] == "RULE_MATCH"]
    fallback = fact_df[fact_df["categorization_source"] == "FALLBACK"]

    assert len(rule_matched) > 0, "Expected rule-matched rows recovered from blank/generic categories"
    assert (rule_matched["category_name"] != "Uncategorized").all()
    assert len(fallback) == 5, "Expected 5 truly unrecognised merchants in Uncategorized fallback"
    assert (fallback["category_name"] == "Uncategorized").all()


def test_refund_entries_normalized() -> None:
    fact_df = pd.read_csv(PROCESSED_DIR / "clean_expenses_denormalized.csv")
    refunds = fact_df[fact_df["txn_type"] == "REFUND"]
    debits = fact_df[fact_df["txn_type"] == "DEBIT"]

    assert len(refunds) > 0
    assert (refunds["signed_amount"] < 0).all()
    assert (refunds["gross_amount"] > 0).all()
    assert (debits["signed_amount"] > 0).all()
    assert (debits["signed_amount"] == debits["gross_amount"]).all()


def test_month_end_boundary_dates_preserved() -> None:
    fact_df = pd.read_csv(PROCESSED_DIR / "clean_expenses_denormalized.csv")
    boundaries = fact_df[fact_df["is_month_end_boundary"] == "Y"]

    # Jan 31 23:59:59, Mar 31 23:58:30, Dec 31 23:59:45 must stay in 2025-01, 2025-03, 2025-12
    assert len(boundaries) >= 3
    for _, row in boundaries.iterrows():
        assert row["billing_month"] == row["full_date"][:7]


def test_monthly_totals_reconcile_across_python_and_sql() -> None:
    recon_df = pd.read_csv(PROCESSED_DIR / "monthly_reconciliation.csv")
    assert len(recon_df) == 12
    assert (recon_df["reconciled_status"] == "MATCH").all()
    assert recon_df["variance_amount"].abs().max() < 0.01


def test_budget_breach_logic() -> None:
    alerts_df = pd.read_csv(PROCESSED_DIR / "budget_breach_alerts.csv")
    assert set(alerts_df["alert_status"]) == {"OK", "WARNING", "BREACHED"}

    for _, row in alerts_df.iterrows():
        if row["actual_net_spend"] > row["budget_limit"]:
            assert row["alert_status"] == "BREACHED"
        elif row["utilization_pct"] >= 85.0:
            assert row["alert_status"] == "WARNING"
        else:
            assert row["alert_status"] == "OK"


def test_summary_json_matches_processed_facts() -> None:
    summary = json.loads((PROCESSED_DIR / "data_quality_summary.json").read_text(encoding="utf-8"))
    fact_df = pd.read_csv(PROCESSED_DIR / "fact_expenses.csv")
    assert summary["total_clean_rows"] == len(fact_df)
    assert abs(summary["total_net_spend"] - round(float(fact_df["signed_amount"].sum()), 2)) < 0.01
    assert summary["all_months_reconciled"] is True
