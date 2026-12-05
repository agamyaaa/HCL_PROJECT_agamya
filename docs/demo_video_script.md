# Demo Video Script (2-Minute Walkthrough)
**Project 9: Personal Expense Tracker and Budget Dashboard**

Use this 4-part shot list when recording your screen capture (OBS / Loom / Windows Snipping Tool / PowerPoint):

| Timestamp | Screen to Show | Talking Points |
| :--- | :--- | :--- |
| **0:00 - 0:25** | `README.md` + `docs/er_and_star_schema.md` | Introduce Project 9 (**Personal Expense Tracker & Budget Dashboard**). Explain the 3-tier architecture: Python (`pandas`) ETL -> Oracle Star Schema & PL/SQL Budget Engine -> Power BI Dashboard. |
| **0:25 - 0:55** | Terminal running `etl_clean_categorize.py` + `pytest` + `reports/data_quality_report.md` | Highlight the 3 Key Test Cases: (1) blank/N/A/Misc categories recovered via regex rules + 5 unknown items flagged as `Uncategorized`, (2) refund entries normalised into Gross vs Net Spend, (3) `23:59:59` month-end boundary timestamps preserved. Show `0.00` variance across all 12 months. |
| **0:55 - 1:25** | `sql/01_ddl_tables.sql` & `sql/05_plsql_budget_check.sql` | Walk through `FACT_EXPENSES`, `DIM_MONTHLY_BUDGET`, `FN_BUDGET_STATUS`, and `SP_CHECK_MONTHLY_BUDGETS` populating `BUDGET_BREACH_ALERTS` (`BREACHED`, `WARNING`, `OK`). |
| **1:25 - 2:00** | Power BI Desktop (`Personal_Expense_Tracker.pbix`) or `dashboard_preview.html` | Show the 5 KPI cards, Category Pie/Donut chart, Monthly Spend vs. Budget Trend Line, filter by Month/Payment Method, and click a category slice to demonstrate interactive drill-down into transactions and PL/SQL breach alerts. |
