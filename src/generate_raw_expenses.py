"""Generate a realistic, deterministic 12-month raw expense dataset and budget table.

Includes intentional data-quality and domain test cases:
1. Uncategorised expenses (blank/N/A/Misc mapped by rules + truly unknown fallback)
2. Refund entries (negative values and sign-inconsistent REFUND rows)
3. Month-end boundary dates (23:59:xx timestamps and mixed DD/MM/YYYY vs YYYY-MM-DD)
4. Duplicate transaction IDs, whitespace noise, and corrupt rows for quarantine audit
"""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

CATEGORIES_CONFIG = {
    "Housing & Rent": {
        "budget": 1500.00,
        "merchants": [
            ("Oakwood Apartments", "Monthly apartment rent", (1350.0, 1350.0)),
            ("City Property HOA", "Monthly maintenance fee", (85.0, 85.0)),
        ],
        "txns_per_month": (1, 2),
        "methods": ["Bank Transfer"],
    },
    "Groceries": {
        "budget": 880.00,
        "merchants": [
            ("Trader Joes #104", "Weekly groceries", (42.0, 125.0)),
            ("Whole Foods Market", "Organic produce and pantry", (35.0, 118.0)),
            ("Costco Wholesale", "Bulk household groceries", (85.0, 185.0)),
            ("Aldi Supermarket", "Fresh food and dairy", (28.0, 88.0)),
        ],
        "txns_per_month": (7, 10),
        "methods": ["Debit Card", "Credit Card", "UPI"],
    },
    "Dining & Coffee": {
        "budget": 335.00,
        "merchants": [
            ("Starbucks #412", "Morning latte and pastry", (5.5, 16.0)),
            ("Chipotle Mexican Grill", "Lunch bowl", (11.5, 22.0)),
            ("Olive Garden Bistro", "Weekend dinner", (38.0, 82.0)),
            ("Blue Bottle Coffee", "Espresso beans and coffee", (9.0, 24.0)),
            ("DoorDash Order", "Takeout food delivery", (18.0, 48.0)),
        ],
        "txns_per_month": (8, 12),
        "methods": ["Credit Card", "UPI", "Debit Card"],
    },
    "Utilities & Internet": {
        "budget": 280.00,
        "merchants": [
            ("Metro Power & Light", "Monthly electricity bill", (82.0, 145.0)),
            ("FiberNet Broadband", "High-speed internet plan", (65.0, 65.0)),
            ("City Water Works", "Municipal water utility", (32.0, 52.0)),
            ("T-Mobile Wireless", "Mobile phone plan", (45.0, 45.0)),
        ],
        "txns_per_month": (3, 4),
        "methods": ["Bank Transfer", "Credit Card"],
    },
    "Transport & Fuel": {
        "budget": 310.00,
        "merchants": [
            ("Shell Fuel Station", "Gasoline refill", (34.0, 62.0)),
            ("Uber Trip", "City ride share", (12.0, 38.0)),
            ("Metro Transit Pass", "Monthly commuter pass", (45.0, 55.0)),
            ("Chevron Gas #29", "Fuel purchase", (30.0, 58.0)),
        ],
        "txns_per_month": (5, 7),
        "methods": ["Credit Card", "UPI", "Debit Card"],
    },
    "Shopping & Electronics": {
        "budget": 520.00,
        "merchants": [
            ("Amazon Marketplace", "Household and tech items", (22.0, 165.0)),
            ("Target Store #88", "Home supplies and apparel", (25.0, 115.0)),
            ("Best Buy Electronics", "Computer accessories", (45.0, 240.0)),
            ("ZARA Retail", "Seasonal clothing", (38.0, 130.0)),
        ],
        "txns_per_month": (3, 6),
        "methods": ["Credit Card", "Debit Card"],
    },
    "Healthcare & Pharmacy": {
        "budget": 190.00,
        "merchants": [
            ("CVS Pharmacy", "Prescription and OTC meds", (14.0, 68.0)),
            ("Walgreens Health", "Wellness and pharmacy", (12.0, 55.0)),
            ("City Dental Clinic", "Routine checkup copay", (45.0, 120.0)),
        ],
        "txns_per_month": (1, 3),
        "methods": ["Debit Card", "Credit Card", "Cash"],
    },
    "Entertainment & Subscriptions": {
        "budget": 130.00,
        "merchants": [
            ("Netflix.com", "Monthly streaming plan", (15.99, 15.99)),
            ("Spotify Premium", "Music subscription", (11.99, 11.99)),
            ("AMC Theatres", "Movie tickets and snacks", (22.0, 46.0)),
            ("Steam Games", "Digital game purchase", (19.99, 59.99)),
        ],
        "txns_per_month": (3, 4),
        "methods": ["Credit Card", "UPI"],
    },
    "Travel & Hotels": {
        "budget": 320.00,
        "merchants": [
            ("Delta Air Lines", "Domestic flight booking", (165.0, 340.0)),
            ("Marriott Courtyard", "Weekend hotel stay", (135.0, 245.0)),
            ("Airbnb Booking", "Short stay lodging", (110.0, 220.0)),
        ],
        "txns_per_month": (0, 2),
        "methods": ["Credit Card"],
    },
}

NOISE_BLANK_CATS = ["", "N/A", "Misc", "Unknown", "  ", "null"]


def format_random_date(dt: datetime, rng: random.Random) -> str:
    """Vary raw date formats to test date parser robustness."""
    choice = rng.random()
    if choice < 0.65:
        return dt.strftime("%Y-%m-%d")
    if choice < 0.80:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    if choice < 0.92:
        return dt.strftime("%d/%m/%Y")
    return f" {dt.strftime('%Y/%m/%d')} "


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)

    rows: list[dict[str, str]] = []
    txn_counter = 1001

    # Generate 12 months: 2025-01 to 2025-12
    for month in range(1, 13):
        month_start = datetime(2025, month, 1)
        if month == 12:
            next_month = datetime(2026, 1, 1)
        else:
            next_month = datetime(2025, month + 1, 1)
        days_in_month = (next_month - month_start).days

        for cat_name, cfg in CATEGORIES_CONFIG.items():
            # Fixed monthly housing
            if cat_name == "Housing & Rent":
                for merch, desc, (lo, hi) in cfg["merchants"]:
                    dt = datetime(2025, month, 2, 9, 15, 0)
                    rows.append(
                        {
                            "txn_id": f"TXN-{txn_counter}",
                            "txn_date": format_random_date(dt, rng),
                            "merchant": merch,
                            "description": desc,
                            "raw_category": cat_name,
                            "payment_method": cfg["methods"][0],
                            "txn_type": "DEBIT",
                            "amount": f"{rng.uniform(lo, hi):.2f}",
                        }
                    )
                    txn_counter += 1
                continue

            # Seasonal boosts to trigger realistic WARNING and BREACHED months
            count = rng.randint(*cfg["txns_per_month"])
            if cat_name == "Shopping & Electronics" and month in (11, 12):
                count += 4  # Holiday shopping spike -> BREACHED
            if cat_name == "Dining & Coffee" and month in (7, 10):
                count += 5  # Summer / Autumn dining spike -> BREACHED
            if cat_name == "Travel & Hotels" and month in (6, 8, 12):
                count = 2  # Peak travel months -> BREACHED or WARNING
            if cat_name == "Groceries" and month in (5, 11):
                count += 2

            for _ in range(count):
                merch, desc, (lo, hi) = rng.choice(cfg["merchants"])
                day = rng.randint(1, days_in_month)
                hour = rng.randint(8, 22)
                minute = rng.randint(0, 59)
                dt = datetime(2025, month, day, hour, minute, 0)
                amt = round(rng.uniform(lo, hi), 2)

                # Intentionally strip category on ~9% of rule-matchable rows
                raw_cat = (
                    rng.choice(NOISE_BLANK_CATS)
                    if rng.random() < 0.09
                    else cat_name
                )
                # Add whitespace noise on some merchant names
                raw_merch = f"  {merch}  " if rng.random() < 0.08 else merch

                rows.append(
                    {
                        "txn_id": f"TXN-{txn_counter}",
                        "txn_date": format_random_date(dt, rng),
                        "merchant": raw_merch,
                        "description": desc,
                        "raw_category": raw_cat,
                        "payment_method": rng.choice(cfg["methods"]),
                        "txn_type": "DEBIT",
                        "amount": f"{amt:.2f}",
                    }
                )
                txn_counter += 1

        # Add explicit REFUND entries in selected months
        if month in (2, 4, 6, 8, 10, 11, 12):
            refund_specs = [
                ("Amazon Marketplace", "Order return refund", "Shopping & Electronics", "Credit Card", -48.50, "REFUND"),
                ("ZARA Retail", "Apparel size return", "Shopping & Electronics", "Credit Card", 62.00, "REFUND"),
                ("Delta Air Lines", "Flight itinerary credit", "Travel & Hotels", "Credit Card", -115.00, "DEBIT"),
            ]
            # Pick 1-2 refunds per selected month
            for merch, desc, cat, method, amt, ttype in refund_specs[: (2 if month in (6, 11, 12) else 1)]:
                day = rng.randint(10, days_in_month)
                dt = datetime(2025, month, day, 14, 30, 0)
                rows.append(
                    {
                        "txn_id": f"TXN-{txn_counter}",
                        "txn_date": dt.strftime("%Y-%m-%d"),
                        "merchant": merch,
                        "description": desc,
                        "raw_category": cat if month % 2 == 0 else "",
                        "payment_method": method,
                        "txn_type": ttype,
                        "amount": f"{amt:.2f}",
                    }
                )
                txn_counter += 1

    # --- Explicit Key Test Cases ---
    # 1. Month-end boundary dates (late night 23:55 - 23:59:59, mixed formats)
    boundary_rows = [
        ("2025-01-31 23:59:59", "Uber Trip", "Late night month-end ride", "Transport & Fuel", "Credit Card", "DEBIT", "24.80"),
        ("28/02/2025", "Trader Joes #104", "Feb month-end grocery run", "", "Debit Card", "DEBIT", "56.40"),
        ("2025-03-31 23:58:30", "Starbucks #412", "Month-end midnight snack", "Dining & Coffee", "UPI", "DEBIT", "11.25"),
        ("30/06/2025", "CVS Pharmacy", "Half-year medical refill", "N/A", "Debit Card", "DEBIT", "29.90"),
        ("2025-12-31 23:59:45", "Amazon Marketplace", "Year-end order", "Shopping & Electronics", "Credit Card", "DEBIT", "74.00"),
    ]
    for dt_str, merch, desc, cat, method, ttype, amt in boundary_rows:
        rows.append(
            {
                "txn_id": f"TXN-{txn_counter}",
                "txn_date": dt_str,
                "merchant": merch,
                "description": desc,
                "raw_category": cat,
                "payment_method": method,
                "txn_type": ttype,
                "amount": amt,
            }
        )
        txn_counter += 1

    # 2. Truly uncategorised expenses (no matching keyword -> fallback 'Uncategorized')
    uncat_rows = [
        ("2025-03-14", "LOCAL KIOSK #99", "Miscellaneous counter item", "", "Cash", "DEBIT", "18.50"),
        ("2025-05-22", "VENMO P2P TRANSFER", "Split bill payment", "Misc", "UPI", "DEBIT", "45.00"),
        ("2025-08-09", "CASH MEMO 4412", "Unlabelled receipt", "Unknown", "Cash", "DEBIT", "27.00"),
        ("2025-10-19", "CORNER MART XYZ", "Quick stop purchase", "", "Debit Card", "DEBIT", "14.20"),
        ("2025-12-11", "GIFT BAZAAR STALL", "Holiday craft fair", "N/A", "Cash", "DEBIT", "32.00"),
    ]
    for dt_str, merch, desc, cat, method, ttype, amt in uncat_rows:
        rows.append(
            {
                "txn_id": f"TXN-{txn_counter}",
                "txn_date": dt_str,
                "merchant": merch,
                "description": desc,
                "raw_category": cat,
                "payment_method": method,
                "txn_type": ttype,
                "amount": amt,
            }
        )
        txn_counter += 1

    # 3. Duplicate transaction IDs (5 exact duplicates to test deduplication)
    for dup_idx in [10, 45, 120, 210, 330]:
        rows.append(dict(rows[dup_idx]))

    # 4. Corrupt rows (to test quarantine logging without silent data loss)
    corrupt_rows = [
        {
            "txn_id": f"TXN-{txn_counter}",
            "txn_date": "INVALID_DATE",
            "merchant": "Shell Fuel Station",
            "description": "Corrupt date export",
            "raw_category": "Transport & Fuel",
            "payment_method": "Credit Card",
            "txn_type": "DEBIT",
            "amount": "40.00",
        },
        {
            "txn_id": f"TXN-{txn_counter + 1}",
            "txn_date": "2025-07-15",
            "merchant": "Target Store #88",
            "description": "Missing amount field",
            "raw_category": "Shopping & Electronics",
            "payment_method": "Debit Card",
            "txn_type": "DEBIT",
            "amount": "",
        },
        {
            "txn_id": f"TXN-{txn_counter + 2}",
            "txn_date": "2025-09-12",
            "merchant": "Whole Foods Market",
            "description": "Non-numeric amount string",
            "raw_category": "Groceries",
            "payment_method": "Credit Card",
            "txn_type": "DEBIT",
            "amount": "ERR_NAN",
        },
    ]
    rows.extend(corrupt_rows)

    # Write raw_expenses.csv
    raw_expenses_path = RAW_DIR / "raw_expenses.csv"
    fieldnames = [
        "txn_id",
        "txn_date",
        "merchant",
        "description",
        "raw_category",
        "payment_method",
        "txn_type",
        "amount",
    ]
    with raw_expenses_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # Write monthly_budgets.csv (all 12 months x 9 budgeted categories + Uncategorized=0)
    budgets_path = RAW_DIR / "monthly_budgets.csv"
    with budgets_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["billing_month", "category_name", "budget_limit", "warning_threshold_pct"],
        )
        writer.writeheader()
        for month in range(1, 13):
            b_month = f"2025-{month:02d}"
            for cat_name, cfg in CATEGORIES_CONFIG.items():
                writer.writerow(
                    {
                        "billing_month": b_month,
                        "category_name": cat_name,
                        "budget_limit": f"{cfg['budget']:.2f}",
                        "warning_threshold_pct": "85",
                    }
                )

    print(f"Generated {len(rows)} raw expense rows -> {raw_expenses_path}")
    print(f"Generated monthly budget table -> {budgets_path}")


if __name__ == "__main__":
    main()
