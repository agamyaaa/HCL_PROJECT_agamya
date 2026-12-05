// =============================================================================
// power_query_m_scripts.pq : Power Query (M) Ingestion Scripts
// Update ProjectRootPath to your local folder path (or swap to Oracle.Database)
// =============================================================================

// Parameter: ProjectRootPath
// Example: "C:\Users\RCC\.gemini\antigravity\scratch\personal-expense-tracker-bi\data\processed\"

// --- 1. fact_expenses ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "fact_expenses.csv"),
        [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"txn_id", type text},
        {"date_key", Int64.Type},
        {"category_id", Int64.Type},
        {"payment_method_id", Int64.Type},
        {"txn_timestamp", type datetime},
        {"billing_month", type text},
        {"merchant_name", type text},
        {"description", type text},
        {"txn_type", type text},
        {"gross_amount", Currency.Type},
        {"signed_amount", Currency.Type},
        {"categorization_source", type text},
        {"is_month_end_boundary", type text}
    })
in
    TypedTable

// --- 2. dim_date ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "dim_date.csv"),
        [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"date_key", Int64.Type},
        {"full_date", type date},
        {"billing_month", type text},
        {"year_num", Int64.Type},
        {"month_num", Int64.Type},
        {"month_name", type text},
        {"quarter_num", Int64.Type},
        {"is_month_end", type text},
        {"is_weekend", type text}
    })
in
    TypedTable

// --- 3. dim_category ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "dim_category.csv"),
        [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"category_id", Int64.Type},
        {"category_name", type text},
        {"category_group", type text},
        {"is_essential", type text}
    })
in
    TypedTable

// --- 4. dim_payment_method ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "dim_payment_method.csv"),
        [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"payment_method_id", Int64.Type},
        {"method_name", type text},
        {"instrument_type", type text}
    })
in
    TypedTable

// --- 5. dim_monthly_budget ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "dim_monthly_budget.csv"),
        [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"budget_id", Int64.Type},
        {"billing_month", type text},
        {"category_id", Int64.Type},
        {"category_name", type text},
        {"budget_limit", Currency.Type},
        {"warning_threshold_pct", Int64.Type}
    })
in
    TypedTable

// --- 6. budget_breach_alerts ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "budget_breach_alerts.csv"),
        [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"billing_month", type text},
        {"category_id", Int64.Type},
        {"category_name", type text},
        {"actual_net_spend", Currency.Type},
        {"budget_limit", Currency.Type},
        {"variance_amount", Currency.Type},
        {"utilization_pct", type number},
        {"alert_status", type text}
    })
in
    TypedTable
