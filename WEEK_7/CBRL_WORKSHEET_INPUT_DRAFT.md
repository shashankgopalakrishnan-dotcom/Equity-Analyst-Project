# CBRL worksheet inputs — research draft, review pending

This source-and-arithmetic draft is not a completed desk worksheet, a verified report, or an investment recommendation. It uses the team's existing Lab 07 method and rates as a sensitivity illustration. Reviewer sign-off is blank.

The fiscal 2026 source is the [2026 10-K, accession 0001104659-26-110772](https://www.sec.gov/Archives/edgar/data/1067294/000110465926110772/0001104659-26-110772-index.html), year ended July 31, 2026. The shares and preferred-stock source is the [2026 10-Q, accession 0001104659-26-133636](https://www.sec.gov/Archives/edgar/data/1067294/000110465926133636/0001104659-26-133636-index.html), accepted December 2 at 09:47:38 ET, after the earnings 8-K. All amounts are USD unless marked otherwise.

| Input | Amount | Source and period |
|---|---:|---|
| Net income | $31,675,000 | `us-gaap:NetIncomeLoss`, FY ended 2026-07-31, 10-K. |
| Depreciation | $122,358,000 | `us-gaap:Depreciation`, same FY and 10-K accession. |
| Capital spending | $117,782,000 | `us-gaap:PaymentsToAcquirePropertyPlantAndEquipment`, same FY and 10-K accession. |
| Common shares outstanding | 22,430,654 | `us-gaap:CommonStockSharesOutstanding`, 2026-10-30, 10-Q. |
| Preferred shares issued | None reported | Saved 10-Q line 121 says no preferred shares issued; a zero preferred deduction still requires the reviewer to check all relevant claims and the valuation method. |
| Reference price | $76.70/share | LSEG `TR.PriceClose`, December 1, before the December 2 earnings 8-K; see `CBRL_PRICE_PROVENANCE.md`. |

The team's stated proxy is net income + depreciation − capital spending. Substituting the above amounts gives $31,675,000 + $122,358,000 − $117,782,000 = **$36,251,000**. Using the team's saved 12% and 10% capitalization-rate assumptions gives approximately $302.09m and $362.51m respectively. If the reviewer confirms zero preferred deduction and the use of the 10-Q's common-share count, those amounts divided by 22,430,654 shares produce illustrative values of **$13.47 and $16.16 per share**, compared with the $76.70 reference close.

This is a historical, post-interest cash-flow proxy and a constant capitalization exercise; it is not a full DCF, not a demonstrated forecast, and not proof of undervaluation or overvaluation. It excludes amortization, other noncash adjustments, working-capital changes, future growth, and other items a fuller owner-earnings or cash-flow analysis might require. Debt and cash must not be adjusted a second time without revisiting the method. Separately, reported cash from operations less capex is $206.204m − $117.782m = $88.422m, which is a different measure and must not be silently substituted for the team's proxy.

Before a view can be added to a desk report, a team member must independently check the source numbers, capital structure, dates, rate assumptions, arithmetic, valuation definition, price provenance, competing risks, and whether the method is appropriate for this company. The current executable worksheet leaves per-share value and release view unavailable; this document does not replace that pipeline.

Reviewer: __________________  Date/time: __________________  Result: __________________
