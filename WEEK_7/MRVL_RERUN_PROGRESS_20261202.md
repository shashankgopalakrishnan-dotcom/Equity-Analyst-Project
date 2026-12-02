# MRVL and CBRL reruns — December 2, 2026

Work in progress. Do not represent the following as completed reports or a 24-hour live-report commit.

Marvell's earnings 8-K accession 0001104659-26-133339 was accepted December 1 at 16:06:11 ET; deadline December 2 at 16:06:11 ET. Its 10-Q was accepted at 16:15:04 ET. Disclose the actual 10-Q information cutoff. The prior desk run failed and had 61 unresolved numerical items.

The source table lists sequential quarters (October 31, 2026; August 1, 2026; November 1, 2025) followed by two nine-month columns. A local parser and period-binding change select the current and prior-year quarter rather than the immediately preceding quarter. Values from the saved earnings release are revenue USD 3,155.2 million and USD 2,074.5 million and current GAAP diluted EPS USD 0.75. Automated code checks for these and calculated growth passed; human checking and semantic verification remain pending. These extraction results do not establish that the report passes. The current desk worksheet requires no preferred shares, so eligibility must be checked and missing inputs cannot be manufactured.

The December 1 regular-session reference close is $153.67, as reported by [Yahoo Finance historical prices](https://nz.finance.yahoo.com/quote/MRVL/history/) and [Stock Analysis](https://stockanalysis.com/stocks/mrvl/history/). The desk receives it as a user-supplied price; it does not itself verify the source or date. Check the historical data provider's adjustment policy before treating it as an official exchange print.

A fresh MRVL run was started with --price 153.67; a fresh CBRL run with --price 76.70 was also started. Inspect their logs and complete statuses, Manager review, verification marks, worksheet and actual commit/push timestamps. The CBRL filing deadline is December 3 at 07:28:56 ET. The 138 focused tests passed locally; this is not an end-to-end pass or independent model approval. Changes are supplied as a review patch to the team's code; they have not been merged by the team.
