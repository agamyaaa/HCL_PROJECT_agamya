# Data-Quality & Reconciliation Report
**Project 9: Personal Expense Tracker and Budget Dashboard**

---

## 1. Ingestion & Row Conservation Audit
- **Total Raw Rows Ingested:** `544`
- **Clean Fact Rows Loaded:** `536`
- **Quarantined Rows:** `8` (DUPLICATE_TXN_ID: 5, INVALID_AMOUNT: 2, INVALID_DATE: 1)
- **Row Conservation Check (`Clean + Quarantined == Raw`):** `544 == 544` (**PASS**)

### Quarantined Rows Detail
| Raw Row | TXN ID | Raw Date | Merchant | Raw Amount | Quarantine Reason |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 537 | `TXN-1011` | `30/01/2025` | Chipotle Mexican Grill | `19.04` | `DUPLICATE_TXN_ID` |
| 538 | `TXN-1046` | `2025-02-26` | Costco Wholesale | `165.22` | `DUPLICATE_TXN_ID` |
| 539 | `TXN-1121` | `2025-04-02` | Oakwood Apartments | `1350.00` | `DUPLICATE_TXN_ID` |
| 540 | `TXN-1211` | `2025-06-17` | Costco Wholesale | `152.94` | `DUPLICATE_TXN_ID` |
| 541 | `TXN-1331` | `26/08/2025` | Amazon Marketplace | `25.23` | `DUPLICATE_TXN_ID` |
| 542 | `TXN-1537` | `INVALID_DATE` | Shell Fuel Station | `40.00` | `INVALID_DATE` |
| 543 | `TXN-1538` | `2025-07-15` | Target Store #88 | `` | `INVALID_AMOUNT` |
| 544 | `TXN-1539` | `2025-09-12` | Whole Foods Market | `ERR_NAN` | `INVALID_AMOUNT` |

---

## 2. Key Test Case Verification
### A. Uncategorised Expense Resolution
- **Source-Provided Categories (`SOURCE`):** `490` rows
- **Auto-Categorised by Python Keyword Rules (`RULE_MATCH`):** `41` rows
- **Flagged as `Uncategorized` for Review (`FALLBACK`):** `5` rows

#### Uncategorised Rows Flagged for User Review
| TXN ID | Date | Merchant | Description | Signed Amount |
| :--- | :--- | :--- | :--- | ---: |
| `TXN-1532` | 2025-03-14 | LOCAL KIOSK #99 | Miscellaneous counter item | $18.50 |
| `TXN-1533` | 2025-05-22 | VENMO P2P TRANSFER | Split bill payment | $45.00 |
| `TXN-1534` | 2025-08-09 | CASH MEMO 4412 | Unlabelled receipt | $27.00 |
| `TXN-1535` | 2025-10-19 | CORNER MART XYZ | Quick stop purchase | $14.20 |
| `TXN-1536` | 2025-12-11 | GIFT BAZAAR STALL | Holiday craft fair | $32.00 |

### B. Refund Entries Normalisation
- **Total Refund Transactions Normalised:** `10`
- **Total Gross Debit Outflow:** `$46,980.38`
- **Total Refunds Credited:** `$525.50`
- **Reconciled Net Spend (`Gross - Refunds`):** `$46,454.88`

### C. Month-End Boundary Dates (Local Calendar Preservation)
- **Late-Night Month-End Boundary Rows (`>= 23:00`):** `3`
| TXN ID | Raw Timestamp | Parsed Billing Month | Category | Signed Amount |
| :--- | :--- | :--- | :--- | ---: |
| `TXN-1527` | `2025-01-31 23:59:59` | `2025-01` | Transport & Fuel | $24.80 |
| `TXN-1529` | `2025-03-31 23:58:30` | `2025-03` | Dining & Coffee | $11.25 |
| `TXN-1531` | `2025-12-31 23:59:45` | `2025-12` | Shopping & Electronics | $74.00 |

---

## 3. 12-Month Python-to-SQL Total Reconciliation
- **All 12 Months Reconciled (`abs(variance) < $0.01`):** `True`

| Billing Month | Txns | Gross Spend | Refunds | Python Net Spend | SQL Net Spend | Variance | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 2025-01 | 41 | $3,430.76 | $0.00 | $3,430.76 | $3,430.76 | $0.00 | **MATCH** |
| 2025-02 | 45 | $4,052.71 | $48.50 | $4,004.21 | $4,004.21 | $0.00 | **MATCH** |
| 2025-03 | 38 | $3,590.42 | $0.00 | $3,590.42 | $3,590.42 | $0.00 | **MATCH** |
| 2025-04 | 40 | $3,692.34 | $48.50 | $3,643.84 | $3,643.84 | $0.00 | **MATCH** |
| 2025-05 | 49 | $4,274.53 | $0.00 | $4,274.53 | $4,274.53 | $0.00 | **MATCH** |
| 2025-06 | 48 | $4,501.21 | $110.50 | $4,390.71 | $4,390.71 | $0.00 | **MATCH** |
| 2025-07 | 43 | $3,686.71 | $0.00 | $3,686.71 | $3,686.71 | $0.00 | **MATCH** |
| 2025-08 | 43 | $3,592.56 | $48.50 | $3,544.06 | $3,544.06 | $0.00 | **MATCH** |
| 2025-09 | 42 | $3,917.62 | $0.00 | $3,917.62 | $3,917.62 | $0.00 | **MATCH** |
| 2025-10 | 47 | $3,376.22 | $48.50 | $3,327.72 | $3,327.72 | $0.00 | **MATCH** |
| 2025-11 | 51 | $4,456.54 | $110.50 | $4,346.04 | $4,346.04 | $0.00 | **MATCH** |
| 2025-12 | 49 | $4,408.76 | $110.50 | $4,298.26 | $4,298.26 | $0.00 | **MATCH** |
