# Problem Statement and KPI Definitions
**Project 9: Personal Expense Tracker and Budget Dashboard**  
**Domain:** Banking and Finance

---

## 1. Problem Statement
Individuals and households frequently manage spending across multiple payment instruments (UPI, credit cards, debit cards, bank transfers, and cash) where raw bank/card CSV exports suffer from inconsistent date formats, missing or generic merchant categories, duplicate exports, and refund reversals. Without an automated data pipeline and structured budget enforcement, it is difficult to track true monthly net spend, reconcile totals against source statements, or detect category budget overruns before month-end.

This project implements an end-to-end **Personal Expense Tracker and Budget Analytics System** using:
- **Python (`pandas`)** for ingestion, data-quality auditing, deterministic rule-based expense categorisation, refund/boundary-date normalisation, and automated source-to-clean reconciliation.
- **Oracle SQL & PL/SQL** for normalised star-schema storage (`DIM_DATE`, `DIM_CATEGORY`, `DIM_PAYMENT_METHOD`, `DIM_BUDGET`, `FACT_EXPENSES`), analytical views, and a **PL/SQL budget-breach detection procedure** (`SP_CHECK_MONTHLY_BUDGETS`).
- **Power BI** for executive KPI cards, category share visuals (pie/donut), monthly spend vs. budget trend lines, and interactive slicers with category-to-merchant drill-down.

---

## 2. Business Objectives
1. **100% Financial Reconciliation:** Ensure cleaned monthly net spend matches the valid source transaction total (`0.00` variance after deduplication and invalid-row quarantine).
2. **Automated Categorisation:** Eliminate uncategorised spend ambiguity by mapping blank/generic categories via deterministic merchant-keyword rules while transparently quarantining or flagging genuinely unknown merchants as `Uncategorized`.
3. **Proactive Budget Governance:** Automatically evaluate monthly actual net spend against configured category budgets in Oracle PL/SQL and log `OK`, `WARNING (>= 85%)`, or `BREACHED (> 100%)` alerts.
4. **Actionable Visibility:** Deliver an interactive Power BI dashboard answering *where money goes*, *how spending trends over time*, and *which categories breach budgets*.

---

## 3. KPI Definitions & Formulas

| KPI | Business Definition | Formula | Granularity |
| :--- | :--- | :--- | :--- |
| **Gross Spend** | Total outflow before refunds | $\sum(\text{Amount where Txn\_Type} = \text{'DEBIT'})$ | Month / Category / Card |
| **Total Refunds** | Total credited reversals/refunds | $\sum(|\text{Amount}| \text{ where Txn\_Type} = \text{'REFUND'})$ | Month / Category |
| **Net Spend** | True out-of-pocket expenditure | $\text{Gross Spend} - \text{Total Refunds}$ | Month / Category / Card |
| **Monthly Budget** | Planned ceiling per category per month | $\sum(\text{Budget\_Limit})$ | Month / Category |
| **Budget Variance** | Remaining headroom (+) or overrun (-) | $\text{Monthly Budget} - \text{Net Spend}$ | Month / Category |
| **Budget Utilisation (%)** | Percentage of budget consumed | $\frac{\text{Net Spend}}{\text{Monthly Budget}} \times 100$ | Month / Category |
| **Breach Flag** | Automated PL/SQL threshold status | `BREACHED` if $> 100\%$, `WARNING` if $\ge 85\%$, else `OK` | Month / Category |
| **MoM Spend Growth (%)** | Month-over-month change in Net Spend | $\frac{\text{Net Spend}_t - \text{Net Spend}_{t-1}}{\text{Net Spend}_{t-1}} \times 100$ | Month |
| **Avg Transaction Value** | Average debit ticket size | $\frac{\text{Gross Spend}}{\text{Count(DEBIT Transactions)}}$ | Month / Category |
| **Uncategorised Rate (%)** | Share of rows needing manual review | $\frac{\text{Count(Category} = \text{'Uncategorized'})}{\text{Total Clean Rows}} \times 100$ | Overall / Month |

---

## 4. Measurable Acceptance Criteria Mapping

| Criterion | Verification Method |
| :--- | :--- |
| **Monthly totals match source** | `etl_clean_categorize.py` asserts exact equality (`abs(diff) < 0.01`) between raw deduplicated valid source monthly totals and processed CSV / SQLite-verified Oracle query monthly totals. |
| **Budget breach flagged by PL/SQL** | `sql/05_plsql_budget_check.sql` defines `FN_BUDGET_STATUS` and `SP_CHECK_MONTHLY_BUDGETS`, inserting alerts into `BUDGET_BREACH_ALERTS`; verified via automated Python/SQL test harness reproducing exact breach logic. |
| **Category pie and trend line in dashboard** | Implemented in Power BI Project (`powerbi/`) with Category Donut/Pie, Monthly Spend vs Budget Trend Line, 5 KPI cards, 4 slicers, and Category -> Subcategory -> Merchant drill-down (plus verified in `dashboard_preview.html`). |
