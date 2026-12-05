# Power BI Desktop Build Guide (`.pbix`)
**Project 9: Personal Expense Tracker and Budget Dashboard**

Because `.pbix` is a proprietary Microsoft binary file created by Power BI Desktop, follow these quick steps (takes ~5 minutes) to produce `powerbi/Personal_Expense_Tracker.pbix` using the pre-built processed datasets, theme, and DAX measures in this folder:

## Step 1: Load the Star-Schema Tables
1. Open **Power BI Desktop**.
2. Click **Get Data -> Text/CSV** (or connect to Oracle via **Get Data -> Oracle database** and select `VW_EXPENSES_BI`, `VW_MONTHLY_BUDGET_VS_ACTUAL`, `BUDGET_BREACH_ALERTS`).
3. For CSV mode, load all 6 files from `data/processed/`:
   - `fact_expenses.csv`
   - `dim_date.csv`
   - `dim_category.csv`
   - `dim_payment_method.csv`
   - `dim_monthly_budget.csv`
   - `budget_breach_alerts.csv`
4. Verify relationships in **Model View**:
   - `dim_date[date_key]` (1) -> (*) `fact_expenses[date_key]`
   - `dim_category[category_id]` (1) -> (*) `fact_expenses[category_id]`
   - `dim_payment_method[payment_method_id]` (1) -> (*) `fact_expenses[payment_method_id]`
   - `dim_category[category_id]` (1) -> (*) `dim_monthly_budget[category_id]`
   - `dim_category[category_id]` (1) -> (*) `budget_breach_alerts[category_id]`

## Step 2: Apply Theme & Create DAX Measures
1. Go to **View -> Themes -> Browse for themes** and select `powerbi/expense_tracker_theme.json`.
2. Create a `_Measures` table (**Home -> Enter Data**) and paste the measures from `powerbi/dax_measures.dax`.

## Step 3: Build Dashboard Pages & Visuals (Acceptance Criteria)
### Page 1: Executive Spend & Budget Overview
- **Top Row (5 KPI Cards):**
  1. `Net Spend`
  2. `Monthly Budget`
  3. `Budget Variance`
  4. `Budget Utilization %`
  5. `Breached Category-Months`
- **Slicers (Left / Header Bar):**
  1. `dim_date[billing_month]` (Dropdown / Tile)
  2. `dim_category[category_group]` (`Essential` vs `Discretionary`)
  3. `dim_payment_method[method_name]`
  4. `fact_expenses[txn_type]` (`DEBIT` vs `REFUND`)
- **Main Visuals (Required by Acceptance Criteria):**
  1. **Category Pie / Donut Chart:** Legend = `dim_category[category_name]`, Values = `[Net Spend]`. Add drill-down hierarchy: `category_group -> category_name -> merchant_name`.
  2. **Monthly Spend vs. Budget Trend Line Chart:** X-axis = `dim_date[billing_month]`, Y-axis = `[Net Spend]` and `[Monthly Budget]`.
  3. **Category Budget vs. Actual Clustered Bar Chart:** Y-axis = `dim_category[category_name]`, X-axis = `[Net Spend]`, `[Monthly Budget]`.

### Page 2: PL/SQL Budget Breach Alerts & Transaction Drill-Through
- **Table Visual:** `budget_breach_alerts` filtered to `alert_status IN ("BREACHED", "WARNING")` with conditional formatting on `alert_status` (`BREACHED` = Red, `WARNING` = Amber).
- **Transaction Detail Table:** `txn_id`, `txn_timestamp`, `category_name`, `merchant_name`, `payment_method`, `txn_type`, `signed_amount`, `categorization_source`.
- Enable **Drill-through** on `dim_category[category_name]` from Page 1 -> Page 2.

## Step 4: Save
Save as `powerbi/Personal_Expense_Tracker.pbix`.
