-- =============================================================================
-- 05_plsql_budget_check.sql : PL/SQL Budget Breach Evaluation & Alerting
-- Project 9: Personal Expense Tracker and Budget Dashboard
-- =============================================================================

SET SERVEROUTPUT ON;

-- 1. Deterministic Status Classification Function
CREATE OR REPLACE FUNCTION FN_BUDGET_STATUS (
    p_actual_spend IN NUMBER,
    p_budget_limit IN NUMBER,
    p_warning_pct  IN NUMBER DEFAULT 85
) RETURN VARCHAR2 IS
    v_util_pct NUMBER;
BEGIN
    IF p_budget_limit IS NULL OR p_budget_limit <= 0 THEN
        RETURN CASE WHEN NVL(p_actual_spend, 0) > 0 THEN 'BREACHED' ELSE 'OK' END;
    END IF;

    v_util_pct := (NVL(p_actual_spend, 0) / p_budget_limit) * 100;

    IF NVL(p_actual_spend, 0) > p_budget_limit THEN
        RETURN 'BREACHED';
    ELSIF v_util_pct >= NVL(p_warning_pct, 85) THEN
        RETURN 'WARNING';
    ELSE
        RETURN 'OK';
    END IF;
END FN_BUDGET_STATUS;
/

-- 2. Stored Procedure: Evaluate Monthly Budgets & Log Breach Alerts
CREATE OR REPLACE PROCEDURE SP_CHECK_MONTHLY_BUDGETS (
    p_billing_month IN VARCHAR2 DEFAULT NULL
) IS
    v_breach_count  PLS_INTEGER := 0;
    v_warning_count PLS_INTEGER := 0;
    v_ok_count      PLS_INTEGER := 0;

    CURSOR c_budget_eval IS
        SELECT
            b.BILLING_MONTH,
            b.CATEGORY_ID,
            c.CATEGORY_NAME,
            ROUND(NVL(SUM(f.SIGNED_AMOUNT), 0), 2) AS ACTUAL_NET_SPEND,
            ROUND(b.BUDGET_LIMIT, 2)               AS BUDGET_LIMIT,
            b.WARNING_THRESHOLD_PCT
        FROM DIM_MONTHLY_BUDGET b
        JOIN DIM_CATEGORY c ON b.CATEGORY_ID = c.CATEGORY_ID
        LEFT JOIN FACT_EXPENSES f
            ON f.CATEGORY_ID = b.CATEGORY_ID
           AND f.BILLING_MONTH = b.BILLING_MONTH
        WHERE (p_billing_month IS NULL OR b.BILLING_MONTH = p_billing_month)
        GROUP BY
            b.BILLING_MONTH,
            b.CATEGORY_ID,
            c.CATEGORY_NAME,
            b.BUDGET_LIMIT,
            b.WARNING_THRESHOLD_PCT
        ORDER BY b.BILLING_MONTH, b.CATEGORY_ID;

    v_variance NUMBER(12, 2);
    v_util_pct NUMBER(7, 2);
    v_status   VARCHAR2(15);
BEGIN
    FOR rec IN c_budget_eval LOOP
        v_variance := ROUND(rec.BUDGET_LIMIT - rec.ACTUAL_NET_SPEND, 2);
        IF rec.BUDGET_LIMIT > 0 THEN
            v_util_pct := ROUND((rec.ACTUAL_NET_SPEND / rec.BUDGET_LIMIT) * 100, 2);
        ELSE
            v_util_pct := 0;
        END IF;

        v_status := FN_BUDGET_STATUS(
            rec.ACTUAL_NET_SPEND,
            rec.BUDGET_LIMIT,
            rec.WARNING_THRESHOLD_PCT
        );

        MERGE INTO BUDGET_BREACH_ALERTS tgt
        USING (
            SELECT
                rec.BILLING_MONTH AS BILLING_MONTH,
                rec.CATEGORY_ID   AS CATEGORY_ID
            FROM DUAL
        ) src
        ON (
            tgt.BILLING_MONTH = src.BILLING_MONTH
            AND tgt.CATEGORY_ID = src.CATEGORY_ID
        )
        WHEN MATCHED THEN
            UPDATE SET
                tgt.ACTUAL_NET_SPEND = rec.ACTUAL_NET_SPEND,
                tgt.BUDGET_LIMIT     = rec.BUDGET_LIMIT,
                tgt.VARIANCE_AMOUNT  = v_variance,
                tgt.UTILIZATION_PCT  = v_util_pct,
                tgt.ALERT_STATUS     = v_status,
                tgt.CHECKED_AT       = SYSTIMESTAMP
        WHEN NOT MATCHED THEN
            INSERT (
                BILLING_MONTH,
                CATEGORY_ID,
                ACTUAL_NET_SPEND,
                BUDGET_LIMIT,
                VARIANCE_AMOUNT,
                UTILIZATION_PCT,
                ALERT_STATUS,
                CHECKED_AT
            )
            VALUES (
                rec.BILLING_MONTH,
                rec.CATEGORY_ID,
                rec.ACTUAL_NET_SPEND,
                rec.BUDGET_LIMIT,
                v_variance,
                v_util_pct,
                v_status,
                SYSTIMESTAMP
            );

        IF v_status = 'BREACHED' THEN
            v_breach_count := v_breach_count + 1;
            DBMS_OUTPUT.PUT_LINE(
                '[BREACHED] ' || rec.BILLING_MONTH || ' | ' || rec.CATEGORY_NAME ||
                ' | Actual: ' || TO_CHAR(rec.ACTUAL_NET_SPEND, '999,990.00') ||
                ' vs Budget: ' || TO_CHAR(rec.BUDGET_LIMIT, '999,990.00') ||
                ' (' || v_util_pct || '%)'
            );
        ELSIF v_status = 'WARNING' THEN
            v_warning_count := v_warning_count + 1;
        ELSE
            v_ok_count := v_ok_count + 1;
        END IF;
    END LOOP;

    COMMIT;

    DBMS_OUTPUT.PUT_LINE('------------------------------------------------------------');
    DBMS_OUTPUT.PUT_LINE(
        'Budget Check Complete -> BREACHED: ' || v_breach_count ||
        ' | WARNING: ' || v_warning_count ||
        ' | OK: ' || v_ok_count
    );
END SP_CHECK_MONTHLY_BUDGETS;
/

-- 3. Execute Budget Check for All Months
BEGIN
    SP_CHECK_MONTHLY_BUDGETS(NULL);
END;
/

-- 4. Inspect All Flagged Breaches & Warnings
SELECT
    a.BILLING_MONTH,
    c.CATEGORY_NAME,
    a.ACTUAL_NET_SPEND,
    a.BUDGET_LIMIT,
    a.VARIANCE_AMOUNT,
    a.UTILIZATION_PCT,
    a.ALERT_STATUS
FROM BUDGET_BREACH_ALERTS a
JOIN DIM_CATEGORY c ON a.CATEGORY_ID = c.CATEGORY_ID
WHERE a.ALERT_STATUS IN ('BREACHED', 'WARNING')
ORDER BY a.BILLING_MONTH, a.UTILIZATION_PCT DESC;
