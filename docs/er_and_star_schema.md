# ER and Star-Schema Architecture
**Project 9: Personal Expense Tracker and Budget Dashboard**

## 1. Star-Schema Design
The Oracle database follows a clean **Kimball Star Schema** centered on `FACT_EXPENSES`, linked to conformed dimensions (`DIM_DATE`, `DIM_CATEGORY`, `DIM_PAYMENT_METHOD`) and paired with `DIM_MONTHLY_BUDGET` and `BUDGET_BREACH_ALERTS` for PL/SQL budget governance.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_EXPENSES : "TXN_DATE_KEY"
    DIM_CATEGORY ||--o{ FACT_EXPENSES : "CATEGORY_ID"
    DIM_PAYMENT_METHOD ||--o{ FACT_EXPENSES : "PAYMENT_METHOD_ID"
    DIM_CATEGORY ||--o{ DIM_MONTHLY_BUDGET : "CATEGORY_ID"
    DIM_CATEGORY ||--o{ BUDGET_BREACH_ALERTS : "CATEGORY_ID"

    DIM_DATE {
        NUMBER date_key PK "YYYYMMDD"
        DATE full_date
        CHAR billing_month "YYYY-MM"
        NUMBER year_num
        NUMBER month_num
        VARCHAR2 month_name
        NUMBER quarter_num
        CHAR is_month_end "Y/N"
        CHAR is_weekend "Y/N"
    }

    DIM_CATEGORY {
        NUMBER category_id PK
        VARCHAR2 category_name UK
        VARCHAR2 category_group "Essential / Discretionary / Uncategorized"
        CHAR is_essential "Y/N"
    }

    DIM_PAYMENT_METHOD {
        NUMBER payment_method_id PK
        VARCHAR2 method_name UK "UPI, Credit Card, Debit Card, Bank Transfer, Cash"
        VARCHAR2 instrument_type
    }

    FACT_EXPENSES {
        VARCHAR2 txn_id PK
        NUMBER date_key FK
        NUMBER category_id FK
        NUMBER payment_method_id FK
        TIMESTAMP txn_timestamp
        VARCHAR2 billing_month
        VARCHAR2 merchant_name
        VARCHAR2 description
        VARCHAR2 txn_type "DEBIT / REFUND"
        NUMBER gross_amount "Always >= 0"
        NUMBER signed_amount "Positive DEBIT, Negative REFUND"
        VARCHAR2 categorization_source "SOURCE / RULE_MATCH / FALLBACK"
        CHAR is_month_end_boundary "Y/N"
    }

    DIM_MONTHLY_BUDGET {
        NUMBER budget_id PK
        VARCHAR2 billing_month "YYYY-MM"
        NUMBER category_id FK
        NUMBER budget_limit
        NUMBER warning_threshold_pct "Default 85"
    }

    BUDGET_BREACH_ALERTS {
        NUMBER alert_id PK
        VARCHAR2 billing_month
        NUMBER category_id FK
        NUMBER actual_net_spend
        NUMBER budget_limit
        NUMBER variance_amount
        NUMBER utilization_pct
        VARCHAR2 alert_status "OK / WARNING / BREACHED"
        TIMESTAMP checked_at
    }
```

## 2. Key Design Decisions
1. **Billing Month Preservation (`is_month_end_boundary`):** Timestamps such as `2025-01-31 23:59:59` are parsed in local calendar time without UTC conversion, ensuring month-end transactions stay in `2025-01` rather than spilling into `2025-02`.
2. **Signed vs. Gross Amounts:** `FACT_EXPENSES` stores both `gross_amount` (absolute magnitude) and `signed_amount` (positive for `DEBIT`, negative for `REFUND`), enabling simple `SUM(signed_amount)` for Net Spend in SQL and DAX while keeping refund analytics auditable.
3. **Quarantine Table (`STG_EXPENSE_QUARANTINE`):** Duplicate transaction IDs or unparseable/corrupt source rows are quarantined with a rejection reason rather than silently dropped, maintaining full auditability during monthly reconciliation.
