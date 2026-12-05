"""ETL Pipeline: Cleaning, Categorisation, Star-Schema Export & Reconciliation.

Project 9: Personal Expense Tracker and Budget Dashboard
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SQL_DIR = BASE_DIR / "sql"
REPORTS_DIR = BASE_DIR / "reports"

CATEGORY_METADATA = {
    "Housing & Rent": (1, "Essential", "Y"),
    "Groceries": (2, "Essential", "Y"),
    "Utilities & Internet": (3, "Essential", "Y"),
    "Healthcare & Pharmacy": (4, "Essential", "Y"),
    "Transport & Fuel": (5, "Essential", "Y"),
    "Dining & Coffee": (6, "Discretionary", "N"),
    "Shopping & Electronics": (7, "Discretionary", "N"),
    "Entertainment & Subscriptions": (8, "Discretionary", "N"),
    "Travel & Hotels": (9, "Discretionary", "N"),
    "Uncategorized": (10, "Uncategorized", "N"),
}

PAYMENT_METHOD_META = {
    "Bank Transfer": (1, "Electronic"),
    "Credit Card": (2, "Card"),
    "Debit Card": (3, "Card"),
    "UPI": (4, "Digital Wallet"),
    "Cash": (5, "Physical"),
}

# Deterministic keyword rules for uncategorised transactions
CATEGORY_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("Housing & Rent", re.compile(r"oakwood|apartments|hoa|rent|lease", re.I)),
    ("Groceries", re.compile(r"trader\s*joes|whole\s*foods|costco|aldi|grocer|supermarket", re.I)),
    ("Utilities & Internet", re.compile(r"power|light|fibernet|broadband|water\s*works|t-mobile|wireless|electric", re.I)),
    ("Healthcare & Pharmacy", re.compile(r"cvs|walgreens|pharmacy|dental|clinic|health", re.I)),
    ("Transport & Fuel", re.compile(r"shell|chevron|fuel|gas|uber|lyft|metro\s*transit", re.I)),
    ("Dining & Coffee", re.compile(r"starbucks|chipotle|olive\s*garden|blue\s*bottle|coffee|doordash|bistro|dinner", re.I)),
    ("Shopping & Electronics", re.compile(r"amazon|target|best\s*buy|zara|electronics|apparel", re.I)),
    ("Entertainment & Subscriptions", re.compile(r"netflix|spotify|amc|theatre|steam|streaming", re.I)),
    ("Travel & Hotels", re.compile(r"delta|air\s*lines|marriott|airbnb|hotel|flight", re.I)),
]

MISSING_CATEGORY_TOKENS = {"", "N/A", "NA", "MISC", "UNKNOWN", "NULL", "NONE"}


def parse_local_timestamp(raw_val: str) -> datetime | None:
    """Parse mixed date/timestamp strings in local calendar time without UTC shift."""
    text = str(raw_val).strip()
    if not text or text.upper() in {"INVALID_DATE", "NULL", "NAN"}:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%Y/%m/%d", "%m-%d-%Y"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def classify_category(raw_cat: str, merchant: str, description: str) -> tuple[str, str]:
    """Return (clean_category, categorization_source)."""
    cleaned_raw = str(raw_cat).strip()
    if cleaned_raw and cleaned_raw.upper() not in MISSING_CATEGORY_TOKENS and cleaned_raw in CATEGORY_METADATA:
        return cleaned_raw, "SOURCE"

    haystack = f"{merchant} {description}"
    for target_cat, pattern in CATEGORY_RULES:
        if pattern.search(haystack):
            return target_cat, "RULE_MATCH"

    return "Uncategorized", "FALLBACK"


def sql_escape(val: str) -> str:
    return val.replace("'", "''")


def build_oracle_load_script(
    dim_date: pd.DataFrame,
    dim_cat: pd.DataFrame,
    dim_pm: pd.DataFrame,
    dim_budget: pd.DataFrame,
    fact_exp: pd.DataFrame,
) -> str:
    """Generate a self-contained Oracle SQL script to populate all star-schema tables."""
    lines = [
        "-- =============================================================================",
        "-- 02_load_data.sql : Auto-generated Oracle Star-Schema Seed Script",
        "-- Project 9: Personal Expense Tracker and Budget Dashboard",
        "-- =============================================================================",
        "SET DEFINE OFF;",
        "",
        "-- Clear existing fact/dimension rows in FK-safe order",
        "DELETE FROM BUDGET_BREACH_ALERTS;",
        "DELETE FROM FACT_EXPENSES;",
        "DELETE FROM DIM_MONTHLY_BUDGET;",
        "DELETE FROM DIM_DATE;",
        "DELETE FROM DIM_PAYMENT_METHOD;",
        "DELETE FROM DIM_CATEGORY;",
        "",
        "-- 1. Populate DIM_CATEGORY",
    ]

    for _, r in dim_cat.iterrows():
        lines.append(
            f"INSERT INTO DIM_CATEGORY (CATEGORY_ID, CATEGORY_NAME, CATEGORY_GROUP, IS_ESSENTIAL) "
            f"VALUES ({int(r['category_id'])}, '{sql_escape(r['category_name'])}', "
            f"'{sql_escape(r['category_group'])}', '{r['is_essential']}');"
        )

    lines.append("")
    lines.append("-- 2. Populate DIM_PAYMENT_METHOD")
    for _, r in dim_pm.iterrows():
        lines.append(
            f"INSERT INTO DIM_PAYMENT_METHOD (PAYMENT_METHOD_ID, METHOD_NAME, INSTRUMENT_TYPE) "
            f"VALUES ({int(r['payment_method_id'])}, '{sql_escape(r['method_name'])}', "
            f"'{sql_escape(r['instrument_type'])}');"
        )

    lines.append("")
    lines.append("-- 3. Populate DIM_DATE")
    for _, r in dim_date.iterrows():
        lines.append(
            f"INSERT INTO DIM_DATE (DATE_KEY, FULL_DATE, BILLING_MONTH, YEAR_NUM, MONTH_NUM, "
            f"MONTH_NAME, QUARTER_NUM, IS_MONTH_END, IS_WEEKEND) VALUES ("
            f"{int(r['date_key'])}, DATE '{r['full_date']}', '{r['billing_month']}', "
            f"{int(r['year_num'])}, {int(r['month_num'])}, '{r['month_name']}', "
            f"{int(r['quarter_num'])}, '{r['is_month_end']}', '{r['is_weekend']}');"
        )

    lines.append("")
    lines.append("-- 4. Populate DIM_MONTHLY_BUDGET")
    for _, r in dim_budget.iterrows():
        lines.append(
            f"INSERT INTO DIM_MONTHLY_BUDGET (BUDGET_ID, BILLING_MONTH, CATEGORY_ID, BUDGET_LIMIT, WARNING_THRESHOLD_PCT) "
            f"VALUES ({int(r['budget_id'])}, '{r['billing_month']}', {int(r['category_id'])}, "
            f"{r['budget_limit']:.2f}, {int(r['warning_threshold_pct'])});"
        )

    lines.append("")
    lines.append("-- 5. Populate FACT_EXPENSES")
    for _, r in fact_exp.iterrows():
        lines.append(
            f"INSERT INTO FACT_EXPENSES (TXN_ID, DATE_KEY, CATEGORY_ID, PAYMENT_METHOD_ID, "
            f"TXN_TIMESTAMP, BILLING_MONTH, MERCHANT_NAME, DESCRIPTION, TXN_TYPE, "
            f"GROSS_AMOUNT, SIGNED_AMOUNT, CATEGORIZATION_SOURCE, IS_MONTH_END_BOUNDARY) VALUES ("
            f"'{sql_escape(r['txn_id'])}', {int(r['date_key'])}, {int(r['category_id'])}, "
            f"{int(r['payment_method_id'])}, TO_TIMESTAMP('{r['txn_timestamp']}', 'YYYY-MM-DD HH24:MI:SS'), "
            f"'{r['billing_month']}', '{sql_escape(r['merchant_name'])}', '{sql_escape(r['description'])}', "
            f"'{r['txn_type']}', {r['gross_amount']:.2f}, {r['signed_amount']:.2f}, "
            f"'{r['categorization_source']}', '{r['is_month_end_boundary']}');"
        )

    lines.extend(["", "COMMIT;", ""])
    return "\n".join(lines)


def run_pipeline() -> dict:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    SQL_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(RAW_DIR / "raw_expenses.csv", dtype=str, keep_default_na=False)
    budgets_raw_df = pd.read_csv(RAW_DIR / "monthly_budgets.csv")

    total_raw_rows = len(raw_df)
    quarantined: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    clean_records: list[dict] = []

    for idx, row in raw_df.iterrows():
        txn_id = row["txn_id"].strip()
        if txn_id in seen_ids:
            quarantined.append({**row.to_dict(), "quarantine_reason": "DUPLICATE_TXN_ID", "raw_row_index": str(idx + 1)})
            continue

        parsed_dt = parse_local_timestamp(row["txn_date"])
        if parsed_dt is None:
            quarantined.append({**row.to_dict(), "quarantine_reason": "INVALID_DATE", "raw_row_index": str(idx + 1)})
            continue

        amt_str = row["amount"].strip()
        try:
            raw_amt = float(amt_str)
        except ValueError:
            quarantined.append({**row.to_dict(), "quarantine_reason": "INVALID_AMOUNT", "raw_row_index": str(idx + 1)})
            continue

        if raw_amt == 0:
            quarantined.append({**row.to_dict(), "quarantine_reason": "ZERO_AMOUNT", "raw_row_index": str(idx + 1)})
            continue

        seen_ids.add(txn_id)

        raw_type = row["txn_type"].strip().upper()
        if raw_type == "REFUND" or raw_amt < 0:
            txn_type = "REFUND"
            gross_amount = round(abs(raw_amt), 2)
            signed_amount = round(-abs(raw_amt), 2)
        else:
            txn_type = "DEBIT"
            gross_amount = round(abs(raw_amt), 2)
            signed_amount = round(abs(raw_amt), 2)

        merchant = " ".join(row["merchant"].strip().split())
        description = " ".join(row["description"].strip().split())
        payment_method = row["payment_method"].strip()
        clean_cat, cat_source = classify_category(row["raw_category"], merchant, description)

        billing_month = parsed_dt.strftime("%Y-%m")
        date_key = int(parsed_dt.strftime("%Y%m%d"))
        next_day = parsed_dt.toordinal() + 1
        next_day_month = datetime.fromordinal(next_day).month
        is_month_end = "Y" if next_day_month != parsed_dt.month else "N"
        is_boundary_late = "Y" if (is_month_end == "Y" and parsed_dt.hour >= 23) else "N"

        clean_records.append(
            {
                "txn_id": txn_id,
                "date_key": date_key,
                "full_date": parsed_dt.strftime("%Y-%m-%d"),
                "txn_timestamp": parsed_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "billing_month": billing_month,
                "merchant_name": merchant,
                "description": description,
                "category_name": clean_cat,
                "category_id": CATEGORY_METADATA[clean_cat][0],
                "payment_method": payment_method,
                "payment_method_id": PAYMENT_METHOD_META[payment_method][0],
                "txn_type": txn_type,
                "gross_amount": gross_amount,
                "signed_amount": signed_amount,
                "categorization_source": cat_source,
                "is_month_end": is_month_end,
                "is_month_end_boundary": is_boundary_late,
                "is_weekend": "Y" if parsed_dt.weekday() >= 5 else "N",
                "year_num": parsed_dt.year,
                "month_num": parsed_dt.month,
                "month_name": parsed_dt.strftime("%b"),
                "quarter_num": (parsed_dt.month - 1) // 3 + 1,
            }
        )

    fact_full = pd.DataFrame(clean_records).sort_values(["txn_timestamp", "txn_id"]).reset_index(drop=True)
    quarantine_df = pd.DataFrame(quarantined)

    # Build Dimension Tables
    dim_category = pd.DataFrame(
        [
            {
                "category_id": meta[0],
                "category_name": name,
                "category_group": meta[1],
                "is_essential": meta[2],
            }
            for name, meta in CATEGORY_METADATA.items()
        ]
    ).sort_values("category_id")

    dim_payment_method = pd.DataFrame(
        [
            {
                "payment_method_id": meta[0],
                "method_name": name,
                "instrument_type": meta[1],
            }
            for name, meta in PAYMENT_METHOD_META.items()
        ]
    ).sort_values("payment_method_id")

    dim_date = (
        fact_full[
            [
                "date_key",
                "full_date",
                "billing_month",
                "year_num",
                "month_num",
                "month_name",
                "quarter_num",
                "is_month_end",
                "is_weekend",
            ]
        ]
        .drop_duplicates(subset=["date_key"])
        .sort_values("date_key")
        .reset_index(drop=True)
    )

    dim_budget = budgets_raw_df.copy()
    dim_budget["category_id"] = dim_budget["category_name"].map(lambda c: CATEGORY_METADATA[c][0])
    dim_budget["budget_id"] = range(1, len(dim_budget) + 1)
    dim_budget = dim_budget[
        ["budget_id", "billing_month", "category_id", "category_name", "budget_limit", "warning_threshold_pct"]
    ]

    fact_expenses = fact_full[
        [
            "txn_id",
            "date_key",
            "category_id",
            "payment_method_id",
            "txn_timestamp",
            "billing_month",
            "merchant_name",
            "description",
            "txn_type",
            "gross_amount",
            "signed_amount",
            "categorization_source",
            "is_month_end_boundary",
        ]
    ].copy()

    # Load into SQLite verification DB to execute star-schema joins & PL/SQL-equivalent check
    db_path = PROCESSED_DIR / "expense_tracker_verify.db"
    if db_path.exists():
        db_path.unlink()

    with sqlite3.connect(db_path) as conn:
        dim_category.to_sql("dim_category", conn, index=False)
        dim_payment_method.to_sql("dim_payment_method", conn, index=False)
        dim_date.to_sql("dim_date", conn, index=False)
        dim_budget.to_sql("dim_monthly_budget", conn, index=False)
        fact_expenses.to_sql("fact_expenses", conn, index=False)

        sql_monthly = pd.read_sql_query(
            """
            SELECT
                d.billing_month,
                COUNT(*) AS sql_txn_count,
                ROUND(SUM(CASE WHEN f.txn_type = 'DEBIT' THEN f.gross_amount ELSE 0 END), 2) AS sql_gross_spend,
                ROUND(SUM(CASE WHEN f.txn_type = 'REFUND' THEN f.gross_amount ELSE 0 END), 2) AS sql_refunds,
                ROUND(SUM(f.signed_amount), 2) AS sql_net_spend
            FROM fact_expenses f
            JOIN dim_date d ON f.date_key = d.date_key
            GROUP BY d.billing_month
            ORDER BY d.billing_month
            """,
            conn,
        )

        # Simulate Oracle PL/SQL SP_CHECK_MONTHLY_BUDGETS logic in SQL
        breach_df = pd.read_sql_query(
            """
            SELECT
                b.billing_month,
                c.category_id,
                c.category_name,
                ROUND(COALESCE(SUM(f.signed_amount), 0), 2) AS actual_net_spend,
                ROUND(b.budget_limit, 2) AS budget_limit,
                ROUND(b.budget_limit - COALESCE(SUM(f.signed_amount), 0), 2) AS variance_amount,
                ROUND((COALESCE(SUM(f.signed_amount), 0) / b.budget_limit) * 100.0, 2) AS utilization_pct,
                CASE
                    WHEN COALESCE(SUM(f.signed_amount), 0) > b.budget_limit THEN 'BREACHED'
                    WHEN (COALESCE(SUM(f.signed_amount), 0) / b.budget_limit) * 100.0 >= b.warning_threshold_pct THEN 'WARNING'
                    ELSE 'OK'
                END AS alert_status
            FROM dim_monthly_budget b
            JOIN dim_category c ON b.category_id = c.category_id
            LEFT JOIN fact_expenses f
                ON f.category_id = b.category_id
               AND f.billing_month = b.billing_month
            GROUP BY b.billing_month, c.category_id, c.category_name, b.budget_limit, b.warning_threshold_pct
            ORDER BY b.billing_month, c.category_id
            """,
            conn,
        )

    # Reconciliation: Python clean dataframe vs SQLite star-schema query
    py_monthly = (
        fact_full.groupby("billing_month", as_index=False)
        .agg(
            py_txn_count=("txn_id", "count"),
            py_gross_spend=("gross_amount", lambda s: round(s[fact_full.loc[s.index, "txn_type"] == "DEBIT"].sum(), 2)),
            py_refunds=("gross_amount", lambda s: round(s[fact_full.loc[s.index, "txn_type"] == "REFUND"].sum(), 2)),
            py_net_spend=("signed_amount", lambda s: round(s.sum(), 2)),
        )
        .sort_values("billing_month")
    )

    reconciliation = py_monthly.merge(sql_monthly, on="billing_month", how="outer")
    reconciliation["variance_amount"] = (reconciliation["py_net_spend"] - reconciliation["sql_net_spend"]).round(2)
    reconciliation["reconciled_status"] = reconciliation["variance_amount"].abs().lt(0.01).map({True: "MATCH", False: "MISMATCH"})

    assert (reconciliation["reconciled_status"] == "MATCH").all(), "Monthly reconciliation failed!"
    assert len(fact_expenses) + len(quarantine_df) == total_raw_rows, "Row conservation check failed!"

    # Save processed CSVs
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    dim_category.to_csv(PROCESSED_DIR / "dim_category.csv", index=False)
    dim_payment_method.to_csv(PROCESSED_DIR / "dim_payment_method.csv", index=False)
    dim_budget.to_csv(PROCESSED_DIR / "dim_monthly_budget.csv", index=False)
    fact_expenses.to_csv(PROCESSED_DIR / "fact_expenses.csv", index=False)
    fact_full.to_csv(PROCESSED_DIR / "clean_expenses_denormalized.csv", index=False)
    quarantine_df.to_csv(PROCESSED_DIR / "quarantined_rows.csv", index=False)
    reconciliation.to_csv(PROCESSED_DIR / "monthly_reconciliation.csv", index=False)
    breach_df.to_csv(PROCESSED_DIR / "budget_breach_alerts.csv", index=False)

    # Generate Oracle 02_load_data.sql
    oracle_load_sql = build_oracle_load_script(dim_date, dim_category, dim_payment_method, dim_budget, fact_expenses)
    (SQL_DIR / "02_load_data.sql").write_text(oracle_load_sql, encoding="utf-8")

    # Summary metrics JSON
    cat_source_counts = fact_full["categorization_source"].value_counts().to_dict()
    quarantine_counts = quarantine_df["quarantine_reason"].value_counts().to_dict()
    breach_counts = breach_df["alert_status"].value_counts().to_dict()

    total_gross = round(float(fact_full.loc[fact_full["txn_type"] == "DEBIT", "gross_amount"].sum()), 2)
    total_refunds = round(float(fact_full.loc[fact_full["txn_type"] == "REFUND", "gross_amount"].sum()), 2)
    total_net = round(float(fact_full["signed_amount"].sum()), 2)
    total_budget = round(float(dim_budget["budget_limit"].sum()), 2)

    summary = {
        "total_raw_rows": int(total_raw_rows),
        "total_clean_rows": int(len(fact_expenses)),
        "total_quarantined_rows": int(len(quarantine_df)),
        "quarantine_breakdown": {k: int(v) for k, v in quarantine_counts.items()},
        "categorization_breakdown": {k: int(v) for k, v in cat_source_counts.items()},
        "refund_count": int((fact_full["txn_type"] == "REFUND").sum()),
        "month_end_boundary_count": int((fact_full["is_month_end_boundary"] == "Y").sum()),
        "total_gross_spend": total_gross,
        "total_refunds": total_refunds,
        "total_net_spend": total_net,
        "total_annual_budget": total_budget,
        "annual_budget_variance": round(total_budget - total_net, 2),
        "overall_budget_utilization_pct": round((total_net / total_budget) * 100.0, 2),
        "breach_alert_breakdown": {k: int(v) for k, v in breach_counts.items()},
        "all_months_reconciled": bool((reconciliation["reconciled_status"] == "MATCH").all()),
    }
    (PROCESSED_DIR / "data_quality_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    run_pipeline()
