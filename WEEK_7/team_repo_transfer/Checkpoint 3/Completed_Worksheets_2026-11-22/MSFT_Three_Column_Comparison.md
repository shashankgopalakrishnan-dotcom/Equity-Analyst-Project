## MSFT

Annual and quarterly periods remain those of the saved team. Every worksheet amount below is checked against its saved source or Python expression. Monetary inputs are USD; shares are counts; rates, discounts and participation are percentages; P/E and price/value are multiples.

| Parts alone: verified team and completed worksheet | Joined desk: final report | Evidence and finding |
|---|---|---|
| **1. Total revenue, latest fiscal year**<br>$331,839 million | $331,839 million | SAME. Parts: Correct; joined: Correct.<br>10-K L1088; us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $331,839 million |
| **2. Annual revenue growth**<br>17.788687% | 17.788687% | SAME. Parts: Correct; joined: Correct.<br>(331,839,000,000 / 281,724,000,000 - 1) * 100 = 17.788687; operands: 10-K L1088; us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $331,839 million; 10-K L1088; us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax; 2024-07-01 to 2025-06-30; 0001193125-26-323660; $281,724 million |
| **3. Operating income and operating margin**<br>$155,237 million; 46.780818% | $155,237 million; 46.780818% | SAME. Parts: Correct; joined: Correct.<br>10-K L1105; us-gaap:OperatingIncomeLoss; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $155,237 million<br>155,237,000,000 / 331,839,000,000 * 100 = 46.780818; operands: 10-K L1105; us-gaap:OperatingIncomeLoss; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $155,237 million; 10-K L1088; us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $331,839 million |
| **4. Net income attributable to the company**<br>$133,749 million | $133,749 million | SAME. Parts: Correct; joined: Correct.<br>10-K L1113; us-gaap:NetIncomeLoss; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $133,749 million |
| **5. Annual diluted EPS, GAAP**<br>$17.95 per share | $17.95 per share | SAME. Parts: Correct; joined: Correct.<br>10-K L1118; us-gaap:EarningsPerShareDiluted; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $17.95 per share |
| **6. Return on average equity**<br>34.038627% | 34.038627% | SAME. Parts: Correct; joined: Correct.<br>133,749,000,000 / ((442,387,000,000 + 343,479,000,000) / 2) * 100 = 34.038627; operands: 10-K L1113; us-gaap:NetIncomeLoss; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $133,749 million; 10-K L1213; us-gaap:StockholdersEquity; 2026-06-30; 0001193125-26-323660; $442,387 million; 10-K L1213; us-gaap:StockholdersEquity; 2025-06-30; 0001193125-26-323660; $343,479 million |
| **7. Debt to equity**<br>0.091083x | 0.091083x | SAME. Parts: Correct; joined: Correct.<br>(31,067,000,000 + 9,227,000,000) / 442,387,000,000 = 0.091083; operands: 10-K L1195; us-gaap:LongTermDebtNoncurrent; 2026-06-30; 0001193125-26-323660; $31,067 million; 10-K L1187; us-gaap:LongTermDebtCurrent; 2026-06-30; 0001193125-26-323660; $9,227 million; 10-K L1213; us-gaap:StockholdersEquity; 2026-06-30; 0001193125-26-323660; $442,387 million |
| **8. Free cash flow**<br>$66,987 million | $66,987 million | SAME. Parts: Correct; joined: Correct.<br>182,935,000,000 - 115,948,000,000 = 66,987,000,000; operands: 10-K L1248; us-gaap:NetCashProvidedByUsedInOperatingActivities; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $182,935 million; 10-K L1265; us-gaap:PaymentsToAcquirePropertyPlantAndEquipment; 2025-07-01 to 2026-06-30; 0001193125-26-323660; $115,948 million |
| **9. Latest quarter revenue**<br>$92,279 million | $92,279 million | SAME. Parts: Correct; joined: Correct.<br>Exhibit 99.1 L167; 3 months ended 2026-09-30; column 1; $92,279 million; header lines 155, 156, 158, 159 |
| **10. Quarter revenue growth versus the same quarter last year**<br>18.804475% | 18.804475% | SAME. Parts: Correct; joined: Correct.<br>(92279 / 77673 - 1) * 100 = 18.804475; operands: Exhibit 99.1 L167; 3 months ended 2026-09-30; column 1; $92,279 million; header lines 155, 156, 158, 159; Exhibit 99.1 L167; 3 months ended 2025-09-30; column 2; $77,673 million; header lines 155, 156, 158, 159 |
| **11. Quarter diluted EPS, GAAP**<br>$4.92 per share | $4.92 per share | SAME. Parts: Correct; joined: Correct.<br>Exhibit 99.1 L197; 3 months ended 2026-09-30; column 1; $4.92 per share; header lines 155, 156, 158, 159 |
| **View**<br>Buy | Buy | SAME. Analyst judgment; a filing does not prescribe a Buy/Hold/Sell view. The deciding metric is checked in the next row. |
| **Deciding number**<br>ratio:subject:quarter_revenue_growth_pct: 18.804475% | ratio:subject:quarter_revenue_growth_pct: 18.804475% | SAME. Parts: (92279 / 77673 - 1) * 100 = 18.804475; operands: Exhibit 99.1 L167; 3 months ended 2026-09-30; column 1; $92,279 million; header lines 155, 156, 158, 159; Exhibit 99.1 L167; 3 months ended 2025-09-30; column 2; $77,673 million; header lines 155, 156, 158, 159<br>Joined: (92279 / 77673 - 1) * 100 = 18.804475; operands: Exhibit 99.1 L167; 3 months ended 2026-09-30; column 1; $92,279 million; header lines 155, 156, 158, 159; Exhibit 99.1 L167; 3 months ended 2025-09-30; column 2; $77,673 million; header lines 155, 156, 158, 159 |
| **after_tax_earnings**<br>133749000000 | 133749000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:NetIncomeLoss&#124;2025-07-01&#124;2026-06-30&#124;0001193125-26-323660&#124;USD |
| **depreciation**<br>34300000000 | 34300000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:Depreciation&#124;2025-07-01&#124;2026-06-30&#124;0001193125-26-323660&#124;USD |
| **capital_spending**<br>115948000000 | 115948000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:PaymentsToAcquirePropertyPlantAndEquipment&#124;2025-07-01&#124;2026-06-30&#124;0001193125-26-323660&#124;USD |
| **annual_gaap_diluted_eps**<br>17.95 | 17.95 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:EarningsPerShareDiluted&#124;2025-07-01&#124;2026-06-30&#124;0001193125-26-323660&#124;USD/shares |
| **owner_cash_flow**<br>52101000000 | 52101000000 | SAME. Python calculation. calc&#124;owner_cash_flow. 133749000000 + 34300000000 - 115948000000 = 52101000000 |
| **common_shares**<br>7427000000 | 7427000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:CommonStockSharesOutstanding&#124;-&#124;2026-09-30&#124;0001193125-26-436133&#124;shares |
| **cash_and_short_investments**<br>64509000000 | 64509000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:CashCashEquivalentsAndShortTermInvestments&#124;-&#124;2026-09-30&#124;0001193125-26-436133&#124;USD |
| **noncurrent_debt**<br>31090000000 | 31090000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:LongTermDebtNoncurrent&#124;-&#124;2026-09-30&#124;0001193125-26-436133&#124;USD |
| **current_debt**<br>4391000000 | 4391000000 | SAME. Exact tag, period, accession and unit in saved raw SEC company facts. tag&#124;us-gaap:LongTermDebtCurrent&#124;-&#124;2026-09-30&#124;0001193125-26-436133&#124;USD |
| **current_total_debt**<br>35481000000 | 35481000000 | SAME. Python calculation. calc&#124;current_total_debt. 31090000000 + 4391000000 = 35481000000 |
| **preferred_claim**<br>0 | 0 | SAME. Declared method input, not an SEC fact. method&#124;unidentified_preferred_deduction |
| **low_rate**<br>12% | 12% | SAME. Declared method input, not an SEC fact. method&#124;low_rate |
| **mid_rate**<br>10% | 10% | SAME. Declared method input, not an SEC fact. method&#124;mid_rate |
| **minimum_discount**<br>20% | 20% | SAME. Declared method input, not an SEC fact. method&#124;minimum_discount |
| **low_equity_capitalization**<br>434175000000 | 434175000000 | SAME. Python calculation. calc&#124;low_equity_capitalization. 52101000000 / 12 * 100 = 434175000000 |
| **mid_equity_capitalization**<br>521010000000 | 521010000000 | SAME. Python calculation. calc&#124;mid_equity_capitalization. 52101000000 / 10 * 100 = 521010000000 |
| **low_common_equity**<br>434175000000 | 434175000000 | SAME. Python calculation. calc&#124;low_common_equity. 434175000000 - 0 = 434175000000 |
| **mid_common_equity**<br>521010000000 | 521010000000 | SAME. Python calculation. calc&#124;mid_common_equity. 521010000000 - 0 = 521010000000 |
| **low_common_value_per_share**<br>58.459001 | 58.459001 | SAME. Python calculation. calc&#124;low_common_value_per_share. 434175000000 / 7427000000 = 58.459001 |
| **mid_common_value_per_share**<br>70.150801 | 70.150801 | SAME. Python calculation. calc&#124;mid_common_value_per_share. 521010000000 / 7427000000 = 70.150801 |
| **close**<br>531.01 | 531.01 | SAME. LSEG MSFT.O, unadjusted 2026-10-28 regular-session close. price |
| **price_to_low_case**<br>9.08346 | 9.08346 | SAME. Python calculation. calc&#124;price_to_low_case. 531.01 / 58.459001 = 9.08346 |
| **low_case_discount_pct**<br>-808.346005% | -808.346005% | SAME. Python calculation. calc&#124;low_case_discount_pct. (58.459001 - 531.01) / 58.459001 * 100 = -808.346005 |
| **maximum_purchase_price**<br>46.767201 | 46.767201 | SAME. Python calculation. calc&#124;maximum_purchase_price. 58.459001 * (100 - 20) / 100 = 46.767201 |
| **historical_annual_pe**<br>29.58273 | 29.58273 | SAME. Python calculation. calc&#124;historical_annual_pe. 531.01 / 17.95 = 29.58273 |
| **insider_lookback_days**<br>90 | 90 | SAME. Declared method input, not an SEC fact. method&#124;insider_lookback_days |
| **filings_count**<br>44 | 44 | SAME. Saved original Form 4 XML; bounded code P review. insider&#124;filings_count |
| **purchases_count**<br>0 | 0 | SAME. Saved original Form 4 XML; bounded code P review. insider&#124;purchases_count |
| **purchased_shares**<br>0 | 0 | SAME. Saved original Form 4 XML; bounded code P review. insider&#124;purchased_shares |
| **purchase_size**<br>10000 | 10000 | SAME. Declared method input, not an SEC fact. method&#124;purchase_size |
| **liquidity_sessions**<br>20 | 20 | SAME. Declared method input, not an SEC fact. method&#124;liquidity_sessions |
| **maximum_participation**<br>1% | 1% | SAME. Declared method input, not an SEC fact. method&#124;maximum_participation |
| **median_daily_dollar_volume**<br>10254355945.265 | 10254355945.265 | SAME. Median of close times reported shares for the exact saved twenty-session window. volume |
| **purchase_share_pct**<br>0.000098% | 0.000098% | SAME. Python calculation. calc&#124;purchase_share_pct. 10000 / 10254355945.265 * 100 = 0.000098 |
| **Worksheet view / conviction**<br>less / low | less / low | SAME. Exercise direction follows the low-case entry screen; conviction follows the disclosed method. This is separate from the frozen Advisor view. |
| **Entry / liquidity screens**<br>fail / pass | fail / pass | SAME. Supplied minimum discount and maximum participation rules. |
| **Spinoff parts**<br>Not applicable | Not applicable | SAME. No applicable saved seeker entry; no market-wide spinoff screen was performed. |
| **Record status**<br>Practice / after | Practice / after | SAME. Retrospective, excluded from pre-release hit-rate scoring. |

The saved team report is a disclosed reviewed recovery with a passing Manager and Verifier. Its correction record remains in [the prior team package](../Submission/MSFT/parts_alone/team/reviewed_recovery.json). This comparison does not claim an unassisted new team generation or a historical Week Four run.

[Standalone worksheet](MSFT_Final/worksheet.md) · [Joined report](joined_runs/MSFT_2026-11-22_16-02-10_616783-0500_a08fd87e50/final_report.md) · [Seeded-error proof](validation_proofs/MSFT/proof.json)
