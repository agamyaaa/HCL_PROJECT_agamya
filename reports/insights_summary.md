# Executive Insights Summary
**Project 9: Personal Expense Tracker and Budget Dashboard**

---

## 1. Headline Financial Overview (FY 2025)
- **Annual Net Spend:** `$46,454.88` across `536` verified transactions.
- **Gross Spend vs. Refunds:** `$46,980.38` gross debits offset by `$525.50` in `10` refunds.
- **Annual Budget Adherence:** `$53,580.00` total planned budget -> `$7,125.12` net remaining headroom (`86.7%` overall utilization).
- **Essential vs. Discretionary Split:** Essential categories account for `$34,388.23` (`74.0%` of net spend).
- **Peak vs. Lowest Spend Month:** Peak in `2025-06` (`$4,390.71`); lowest in `2025-10` (`$3,327.72`).
- **Dominant Payment Instrument:** `Bank Transfer` processed `42` transactions totaling `$18,315.44`.

---

## 2. Category Spend Ranking
| Rank | Category | Transactions | Annual Net Spend | Share of Total |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Housing & Rent | 24 | $17,220.00 | 37.1% |
| 2 | Groceries | 106 | $9,393.20 | 20.2% |
| 3 | Shopping & Electronics | 72 | $5,412.30 | 11.7% |
| 4 | Dining & Coffee | 126 | $3,584.36 | 7.7% |
| 5 | Transport & Fuel | 78 | $3,406.47 | 7.3% |
| 6 | Utilities & Internet | 43 | $2,824.99 | 6.1% |
| 7 | Travel & Hotels | 10 | $1,745.05 | 3.8% |
| 8 | Healthcare & Pharmacy | 29 | $1,543.57 | 3.3% |
| 9 | Entertainment & Subscriptions | 43 | $1,188.24 | 2.6% |
| 10 | Uncategorized | 5 | $136.70 | 0.3% |

---

## 3. PL/SQL Budget Governance Findings
- **BREACHED Category-Months:** `25`
- **WARNING Category-Months (85% - 100%):** `34`
- **OK Category-Months (< 85%):** `49`

### Flagged Budget Breaches
| Billing Month | Category | Actual Net Spend | Budget Limit | Overrun | Utilization |
| :--- | :--- | ---: | ---: | ---: | ---: |
| 2025-12 | Shopping & Electronics | $668.94 | $520.00 | $148.94 | **128.6%** |
| 2025-11 | Groceries | $1,123.96 | $880.00 | $243.96 | **127.7%** |
| 2025-07 | Shopping & Electronics | $660.63 | $520.00 | $140.63 | **127.0%** |
| 2025-02 | Travel & Hotels | $404.46 | $320.00 | $84.46 | **126.4%** |
| 2025-06 | Healthcare & Pharmacy | $239.48 | $190.00 | $49.48 | **126.0%** |
| 2025-12 | Travel & Hotels | $402.50 | $320.00 | $82.50 | **125.8%** |
| 2025-11 | Shopping & Electronics | $653.47 | $520.00 | $133.47 | **125.7%** |
| 2025-04 | Utilities & Internet | $340.71 | $280.00 | $60.71 | **121.7%** |
| 2025-06 | Dining & Coffee | $392.73 | $335.00 | $57.73 | **117.2%** |
| 2025-06 | Travel & Hotels | $370.40 | $320.00 | $50.40 | **115.8%** |
| 2025-11 | Entertainment & Subscriptions | $144.81 | $130.00 | $14.81 | **111.4%** |
| 2025-10 | Transport & Fuel | $344.05 | $310.00 | $34.05 | **111.0%** |
| 2025-01 | Transport & Fuel | $343.98 | $310.00 | $33.98 | **111.0%** |
| 2025-06 | Groceries | $967.47 | $880.00 | $87.47 | **109.9%** |
| 2025-11 | Transport & Fuel | $337.89 | $310.00 | $27.89 | **109.0%** |
| 2025-09 | Transport & Fuel | $337.68 | $310.00 | $27.68 | **108.9%** |
| 2025-05 | Shopping & Electronics | $561.98 | $520.00 | $41.98 | **108.1%** |
| 2025-05 | Groceries | $932.05 | $880.00 | $52.05 | **105.9%** |
| 2025-09 | Groceries | $928.51 | $880.00 | $48.51 | **105.5%** |
| 2025-12 | Transport & Fuel | $325.48 | $310.00 | $15.48 | **105.0%** |
| 2025-07 | Utilities & Internet | $288.06 | $280.00 | $8.06 | **102.9%** |
| 2025-05 | Utilities & Internet | $286.81 | $280.00 | $6.81 | **102.4%** |
| 2025-02 | Healthcare & Pharmacy | $192.32 | $190.00 | $2.32 | **101.2%** |
| 2025-01 | Entertainment & Subscriptions | $131.33 | $130.00 | $1.33 | **101.0%** |
| 2025-10 | Dining & Coffee | $335.61 | $335.00 | $0.61 | **100.2%** |

---

## 4. Actionable Recommendations
1. **Cap Holiday & Seasonal Discretionary Spikes:** `Shopping & Electronics` and `Travel & Hotels` drive the sharpest budget breaches. Establishing a sinking fund for Q4/summer travel will smooth monthly cash outflow.
2. **Monitor Dining & Coffee Mid-Month:** Use the `WARNING (>= 85%)` PL/SQL alert mid-month to curb discretionary food-delivery orders before crossing the 100% threshold.
3. **Review Uncategorized Cash/P2P Spend:** Periodically label the 5 fallback `Uncategorized` items so cash and P2P transfers are attributed accurately.
