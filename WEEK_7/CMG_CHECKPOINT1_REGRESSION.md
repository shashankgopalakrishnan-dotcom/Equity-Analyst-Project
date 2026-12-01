# CMG Checkpoint 1: saved-facts regression

AI-assisted code and SEC XBRL review; not a human hand audit or a complete live report. On December 1, the current team desk's `equity_desk.extract_facts` and `calculate` functions were run against the saved CMG companyfacts JSON from the November 7 run. Selected fiscal year: January 1–December 31, 2025; accession [0001058090-26-000009](https://www.sec.gov/Archives/edgar/data/1058090/000105809026000009/0001058090-26-000009-index.html). Values below are exact saved SEC XBRL fact values; monetary units are USD.

| Measure | Code result | Interpretation |
|---|---:|---|
| Revenue | 11,925,601,000 | $11.925601 billion; the original CP1 report's $11,925.6 billion was 1,000 times too large. `us-gaap:Revenues`. |
| Property and equipment capital spending | 666,336,000 | $0.666336 billion; the original CP1 report's $666.3 billion was 1,000 times too large. `us-gaap:PaymentsToAcquirePropertyPlantAndEquipment`. |
| Selected total long-term debt | 0 | `us-gaap:LongTermDebt`, as of December 31, 2025. The code identifies this tag as including current maturities. |
| Current-debt tag | unavailable | The code does not treat the missing separate tag as an independently established zero. |
| Stockholders' equity | 2,830,607,000 | `us-gaap:StockholdersEquity`, as of December 31, 2025. |
| Debt / equity | 0.0 | 0 / 2,830,607,000 = 0, using the selected total-debt tag and avoiding double-counting. This does not mean all liabilities or lease obligations are zero. |
| Operating cash flow less capex | 1,447,590,000 | 2,113,926,000 − 666,336,000; a mechanical cash-flow calculation, not an investment recommendation. |

Scope: this checks the fact extraction and ratio functions against the saved machine-readable values. It does **not** prove that a full newly generated CMG report formats every figure correctly, that the 10-K passage has been checked by a human, or that the current Manager catches every missing citation. Partner sign-off remains pending.
