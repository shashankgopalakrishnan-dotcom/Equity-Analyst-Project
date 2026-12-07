# Team 7 — Checkpoint 4 report audits

## README ready-check line

**Ready check (Dec. 3, 2026):** AI assistant on Shashank's account; fresh Python 3.12 clone of team commit `aa200e5`; ran `desk.py KR --mode quarterly --price 66.94` after installing `requirements_lab08.txt`; used the account's locally configured key; no teammate help was used; full KR run passed automated checks and generated a report/worksheet. This was not a teammate run and does **not** satisfy the course's teammate clean-clone demonstration requirement. The report was pushed to Shashank's personal repository, not the team's repository.

The course asks a teammate who did not write the README to run the desk from a fresh clone on a company they choose. Record that separate run here when completed, including any help and the final result.

## Report 1 — ADI team live report

**Report:** [ADI final report](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live/ADI_2026-11-24_12-37-52_083862-0500_a5ba5da0f8/final_report.md)  
**Filing:** [SEC 8-K index](https://www.sec.gov/Archives/edgar/data/6281/000000628126000087/0000006281-26-000087-index.html), accepted Nov. 24, 2026 at 7:03:22 a.m. ET.  
**Why chosen:** Published team live report; suitable for checking whether important claims, periods, units, and the worksheet view agree with the filing and saved inputs.

**Audit counts:** 36 material claims reviewed; 0 errors; 4 missing/unsupported findings, recorded with four detailed material caveats in the audit.

**Human audit status:** Completed by Shashank Gopalakrishnan. See the [signed ADI human source audit](ADI_HUMAN_SOURCE_AUDIT.md). The older [ADI candidate worksheet](ADI_HUMAN_AUDIT_WORKSHEET.md) remains a blank earlier template and is superseded by the signed source audit for these counts.

| Reviewer | Date | Claims checked | Errors | Missing/unsupported | Result and filing-backed notes |
|---|---|---:|---:|---:|---|
| Shashank Gopalakrishnan | Dec. 6, 2026, 9:00 p.m.; timezone not specified | 36 material claims | 0 | 4 findings | Signed source audit checks the earnings release, FY2025 10-K, Q3 10-Q, insider Forms 4, worksheet arithmetic, and LSEG inputs. Four material caveats are documented. |

## Report 2 — KR

**Report:** [KR final report and worksheet](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/blob/bc0680d230e03282f5be2c1f3d556e8ce7452bd4/WEEK_7/runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/final_report.md)  
**Filing:** [SEC 8-K index](https://www.sec.gov/Archives/edgar/data/56873/000110465926134087/0001104659-26-134087-index.html), accepted Dec. 3, 2026 at 7:04:21 a.m. ET.  
**Why selected:** Most recent passing run; it tests period mapping, financial-statement units, comparable-quarter arithmetic, and whether the report correctly limits its recommendation when price/value inputs are unavailable.

**Audit counts:** 23 material claims reviewed; 0 errors; 4 missing/unsupported Q3 disclosures.

**Repository qualification:** This report was pushed to Shashank's personal repository. Confirm that the team adopts it as a team live report before using it as the second qualifying audit. If the requirement is interpreted as two reports already in the team's own repository, select another qualifying team report instead.

**Human audit status:** Completed by Hermione Jiang. The signed [KR human audit worksheet](KR_HUMAN_AUDIT_WORKSHEET.md) records 23 material claims audited, 0 errors, and 4 missing/unsupported Q3 disclosures. Two equity comparisons and two debt figures are marked verified with caveats because their definitions/scope differ. The reviewer also notes the lack of a dated price receipt and supported per-share valuation.

| Reviewer | Date | Claims checked | Errors | Missing/unsupported | Result and filing-backed notes |
|---|---|---:|---:|---:|---|
| Hermione Jiang | Dec. 6, 2026, 7:41 p.m. EST | 23 material claims | 0 | 4 missing Q3 disclosures | Signed audit records 4 omitted Q3 figures: YTD sales, shareowners' equity, operating cash flow, and capex. See the worksheet for sources and reviewer observations. |

## What the auditor should do

For each report selected, the human reviewer should:

1. Open the exact filing(s) the report says it used, not only the model's copied excerpt.
2. Check every material number and statement against the filing's line/table, period, unit, and definition. Distinguish GAAP from adjusted results and actuals from forecasts.
3. Recompute ratios and growth calculations from the cited inputs; record the formula and arithmetic.
4. Check non-numeric interpretation for consistency with management's actual wording and the reported drivers.
5. Check that the recommendation names a deciding number, dated price reference, business drivers, uncertainty, and a concrete condition for reconsideration—or clearly marks unavailable inputs.
6. Record every error and missing/unsupported item, summarize the error and missing counts at the top of the report's audit table, and sign with reviewer name and date.

The ADI and KR audit counts come from their signed human worksheets, not from automated verifier results. Both audit reports are now documented. Confirm that the team adopts the KR report, which is on Shashank's personal branch, as one of its own live reports under the course rule. The teammate README demonstration remains a separate requirement and has not been documented.
