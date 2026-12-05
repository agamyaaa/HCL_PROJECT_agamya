# Personal Expense Tracker and Budget Dashboard
**Project 9** | Domain: **Banking and Finance** | Stack: **Python (`pandas`), Oracle SQL & PL/SQL, Power BI**

An end-to-end personal finance analytics & budget governance project that ingests messy raw bank/card transaction exports, cleans and categorises expenses deterministically in Python, reconciles monthly totals across Python and SQL (`$0.00` variance across all 12 months), flags monthly budget breaches in Oracle PL/SQL, and surfaces executive KPIs and interactive drill-down visuals for Power BI.

---

## Key Verified Metrics (FY 2025 Dataset)
- **Raw Rows Ingested:** `544` (`536` clean fact rows + `8` quarantined audit rows)
- **Annual Gross Debit Spend:** `$46,980.38`
- **Total Refunds Offset:** `$525.50` across `10` refund entries
- **Reconciled Annual Net Spend:** `$46,454.88`
- **Annual Planned Budget:** `$53,580.00` (`86.7%` overall utilization, `+$7,125.12` net headroom)
- **PL/SQL Budget Governance Alerts:** `25 BREACHED`, `34 WARNING (>= 85%)`, `49 OK (< 85%)`
- **Monthly Python-to-SQL Reconciliation:** `12 / 12` months **MATCH** (`0.00` variance)

---

## Repository Structure

```text
personal-expense-tracker-bi/
├── data/
│   ├── raw/
│   │   ├── raw_expenses.csv                # 544 raw transactions with edge cases
│   │   └── monthly_budgets.csv             # 12-month category budget thresholds
│   └── processed/
│       ├── fact_expenses.csv               # Star-schema fact table (536 rows)
│       ├── dim_date.csv                    # Calendar dimension with billing_month
│       ├── dim_category.csv                # Category & Essential/Discretionary group
│       ├── dim_payment_method.csv          # Payment instrument dimension
│       ├── dim_monthly_budget.csv          # Monthly category budgets
│       ├── budget_breach_alerts.csv        # Alert output matching PL/SQL logic
│       ├── monthly_reconciliation.csv      # 12-month Python vs SQL reconciliation
│       ├── quarantined_rows.csv            # 8 quarantined rows + rejection reasons
│       └── data_quality_summary.json       # Pipeline verification metrics
├── docs/
│   ├── problem_statement_and_kpis.md       # Business problem & KPI formulas
│   ├── er_and_star_schema.md               # Mermaid ER / Star-Schema diagram
│   └── demo_video_script.md                # 2-minute walkthrough recording script
├── notebooks/
│   └── expense_analysis_walkthrough.ipynb  # Interactive Python walkthrough notebook
├── powerbi/
│   ├── POWERBI_BUILD_GUIDE.md              # Step-by-step .pbix assembly guide
│   ├── dax_measures.dax                    # All KPI, MoM, & budget DAX measures
│   ├── power_query_m_scripts.pq            # Power Query M scripts for star tables
│   └── expense_tracker_theme.json          # Custom Power BI executive theme
├── reports/
│   ├── data_quality_report.md              # Full ingestion & test-case audit
│   └── insights_summary.md                 # Executive spending & breach insights
├── sql/
│   ├── 01_ddl_tables.sql                   # Oracle Star-Schema & audit tables DDL
│   ├── 02_load_data.sql                    # Auto-generated Oracle INSERT seed script
│   ├── 03_analytics_queries.sql            # Window functions, MoM growth, rankings
│   ├── 04_reporting_views.sql              # Power BI reporting views
│   └── 05_plsql_budget_check.sql           # FN_BUDGET_STATUS & SP_CHECK_MONTHLY_BUDGETS
├── src/
│   ├── generate_raw_expenses.py            # Deterministic raw dataset generator
│   ├── etl_clean_categorize.py             # Cleaning, categorisation, SQL reconciliation
│   └── generate_reports_and_dashboard.py   # Report, notebook & HTML preview generator
├── tests/
│   └── test_expense_pipeline.py            # 7 automated pytest verification checks
├── dashboard_preview.html                  # Offline interactive BI dashboard preview
├── pyproject.toml                          # uv / Python 3.12 project configuration
└── README.md
```

---

## Key Test Cases Covered & Verified
1. **Uncategorised Expenses:** Blank/`N/A`/`Misc`/`Unknown` raw categories are resolved by deterministic merchant/description regex rules (`41` `RULE_MATCH` rows), while genuinely unrecognised receipts (`5` `FALLBACK` rows) are labelled `Uncategorized` and surfaced in `reports/data_quality_report.md`.
2. **Refund Entries:** Both negative-amount rows and sign-inconsistent `REFUND` rows (`10` total) are normalised into positive `gross_amount` and negative `signed_amount`, keeping Gross Spend (`$46,980.38`) and Net Spend (`$46,454.88`) auditable.
3. **Month-End Boundary Dates:** Late-night month-end timestamps (e.g., `2025-01-31 23:59:59`, `28/02/2025`, `2025-03-31 23:58:30`, `2025-12-31 23:59:45`) are parsed in local calendar time without UTC shift so they remain in their exact `billing_month`.
4. **Duplicates & Corrupt Rows:** `5` duplicate `txn_id`s, `2` invalid/blank amounts, and `1` invalid date are quarantined in `data/processed/quarantined_rows.csv` (`536 + 8 == 544`).

---

## Quick Start

### 1. Run the Python Pipeline & Tests
```powershell
uv sync
.\.venv\Scripts\python.exe src\generate_raw_expenses.py
.\.venv\Scripts\python.exe src\etl_clean_categorize.py
.\.venv\Scripts\python.exe src\generate_reports_and_dashboard.py
.\.venv\Scripts\pytest.exe -v
```

### 2. Run Oracle SQL & PL/SQL Scripts
Execute in order in **Oracle SQL*Plus / SQL Developer**:
1. `sql/01_ddl_tables.sql` — Creates star-schema tables, constraints, and indexes.
2. `sql/02_load_data.sql` — Populates dimensions, budgets, and all `536` cleaned transactions.
3. `sql/03_analytics_queries.sql` — Runs monthly reconciliation, MoM window functions, and category rankings.
4. `sql/04_reporting_views.sql` — Creates `VW_EXPENSES_BI`, `VW_MONTHLY_BUDGET_VS_ACTUAL`, and `VW_MONTHLY_SPEND_TREND`.
5. `sql/05_plsql_budget_check.sql` — Creates `FN_BUDGET_STATUS` and `SP_CHECK_MONTHLY_BUDGETS` and populates `BUDGET_BREACH_ALERTS`.

### 3. Preview or Assemble Power BI Dashboard
- **Instant Preview:** Open `dashboard_preview.html` in any browser for interactive KPI cards, Category Pie drill-down, Monthly Spend vs. Budget Trend Line, and PL/SQL Breach Alerts.
- **Power BI Desktop (`.pbix`):** Follow the 4-step guide in `powerbi/POWERBI_BUILD_GUIDE.md` using `powerbi/dax_measures.dax` and `powerbi/expense_tracker_theme.json`.
