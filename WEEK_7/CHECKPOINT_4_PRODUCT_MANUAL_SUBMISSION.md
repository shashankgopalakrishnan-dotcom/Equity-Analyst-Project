# Team 7 — Checkpoint 4 product manual

**Package status: assembled December 6, 2026, for team review.** This manual records the available evidence and open items without treating them as completed. Teammates have reviewed prior work, as reported by Shashank; the checked package still needs the required report-level audit tables and counts. The team should publish the accepted package from its chosen team repository and record the submission permalink. Updated against the submitted [Checkpoint 3 proposal](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/aa200e581a6e4d4a6a594cc66753b8cf36b5610b/Checkpoint-3-team-proposal.md).

**Team:** Hermione Jiang, Joseph Huntine, Shashank Gopalakrishnan.
**Client:** An investor seeking absolute return.
**Question:** Can a desk read a U.S. company's filings and earnings release, support a view of value against price, and show the evidence behind that view?

## 1. What the desk does

The desk is intended to read the selected company's SEC filings and earnings release, produce an agent-team report, check its numerical claims, run the value worksheet on a passing saved team run, and present a final report with a client view. A ticker absent from the saved spin-off registry receives `not applicable` for the spin-off sections. A model does not choose the order of the pipeline.

**Status:** The shared repository documents this workflow, its local page, and offline replay. Hermione published a separate ADI report within the filing window; our later ADI attempt failed and our Costco practice needed review. The team report demonstrates one completed output, not general success on every fresh run. A fresh-clone ready check and this week's live report remain to be evidenced. The team should replace these statements if newer dated evidence supports a different status.

### The workflow and joins

```mermaid
flowchart TD
    U["Client: desk.py TICKER or screen"] --> S["Screen when requested; select ticker"]
    S --> E["SEC filings and saved evidence"]
    E --> A["Research and Financial Analysts"]
    A --> I["Investment Advisor and Strategy Manager"]
    I --> V["Mandatory Verifier"]
    V -->|"Passing team output file"| W["Worksheet pipeline"]
    W --> F["Final report with worksheet view"]
    V --> F
    H["Hook: checks outputs at stage boundaries and final report"] -.-> E
    H -.-> V
    H -.-> W
    H -.-> F
```

For `screen`, the seeker is a pipeline step. The Research Analyst can read the saved seeker output as a file, quote its supported lines, and must not recompute its values. The worksheet is a pipeline step because the orchestrator runs it only after team verification, passes it the saved verified team output, saves a distinct worksheet artifact, then joins that result into the final report. This makes valuation inputs and calculations reproducible and traceable as a stage output rather than an unrecorded manual judgment. The hook checks stage outputs and the final join. On a failure, the desk stops and preserves the run folder. The team must verify that the final diagram matches actual files and calls in the version submitted. See the [KR skill output](runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/skill/seeker_output.txt), [verified team output](runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/team/verified_report.md), and [worksheet view](runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/worksheet/worksheet.md), with stage traces under each `team/nodes/` folder.

**What we own:** The team is developing the spin-off screen's market-cap sensitivity check. The plan is to compare the same saved registry under the original weights and with the market-cap weight set to zero. The updated three-name starter still has missing inputs and no ranked names. On the same saved snapshot, equity-award evidence gives Vylor and MSG Rangers 20 points each in both runs; zeroing the market-cap weight preserves these two nonzero scores. Market-cap inputs remain unavailable, so this does not establish a change in ranking or predictive performance. See the [source review](spinoff_review/UPDATED_SOURCE_REVIEW.md), [machine comparison](spinoff_review/updated_comparison.json), and [readable position-movement table](spinoff_review/market_cap_zero_sensitivity.md). The check passed its invariance assertions but no position moved: both names were unranked in both runs because key inputs are missing.

**Demonstration only:** A separate fictional two-name test produces a rank reversal when the market-cap weight is set to zero, while the other factors remain unchanged. [Synthetic calculation](spinoff_review/synthetic_factor_demo.json). This is a controlled code test, not a ranking of real companies.


### How a new user runs it

Team-documented source: [shared desk at commit aa200e5](https://github.com/hermione0305/FIN67110-AI-Equity-Research/tree/aa200e581a6e4d4a6a594cc66753b8cf36b5610b), [setup instructions](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/aa200e581a6e4d4a6a594cc66753b8cf36b5610b/LAB08_SETUP.md). This is a current remote branch snapshot, not proof that every team member has tested it.

From a fresh clone of the team's chosen repository, the documented setup uses Python 3.12, `requirements_lab08.txt`, and the user's own local `.env`. Follow the linked setup instructions. Do not commit credentials, private market-data exports, or environments.

```sh
.venv/bin/python -u -B desk.py TICKER
.venv/bin/python -u -B desk.py screen
.venv/bin/python -u -B desk.py --replay /path/to/SAVED_DESK_RUN
.venv/bin/python -u -B lab05_page.py
```

The documented local page opens at `http://127.0.0.1:8080`. A replay needs a complete sealed saved run, which a clean clone does not automatically include. `--price` is a user-provided input in the documented branch; do not present it as an automatically obtained close. The generic worksheet can leave price, valuation, and other inputs unavailable.

**README demonstration status:** The course asks a teammate who did not write the README to run the desk from a fresh clone on a company they select. No saved record of that teammate-run end-to-end demonstration was found in the checked package. The assistant's clean-clone runs are development evidence, not a substitute.

| Date | Runner who did not write the README | Exact command | Fresh clone | Help needed | Outcome and run link |
|---|---|---|---|---|---|
| Dec. 2, 2026 | AI assistant; not a teammate | Python 3.12; installed `requirements_lab08.txt`; ran README help commands and attempted CBRL run | Yes | Used the account's local key; no teammate assistance recorded | Help checks passed; CBRL run stopped at the context guard. A patched attempt later received Purdue API HTTP 500. No passing report resulted. |
| Dec. 3, 2026 | AI assistant; not a teammate | Fresh Python 3.12 clone of team commit `aa200e5`; `desk.py KR --mode quarterly --price 66.94` | Yes | Used the account's local key; no teammate assistance recorded | Full KR run passed automated checks and generated report/worksheet. It was published to Shashank's personal repository, not the team's repository. |

**Local clean-clone check, December 2:** An AI assistant cloned team commit `aa200e5`, created a new Python 3.12 virtual environment, installed `requirements_lab08.txt`, and ran both help commands. Using the user’s locally configured key, it started `.venv/bin/python -u -B desk.py CBRL --price 76.70 --output runs/live`; the Research Analyst hit the context-budget guard, so this is a failed end-to-end check. This was not run by a teammate and does not satisfy the pending teammate check. The run folder is local and no successful report permalink exists. The proposed local patch was subsequently applied to that clone; 147 focused tests passed in its newly installed environment. A separate patched end-to-end run then encountered a Purdue API HTTP 500 during the Research Analyst call; it cannot establish a passing result. The run is preserved locally.

**AI-run clean clone and full run, December 3:** The same fresh Python 3.12 clone was repaired from team commit `aa200e5`; 65 focused offline tests passed. Its full `KR --mode quarterly --price 66.94` run passed the Manager and Verifier, with 23 of 23 numerical annotations correct, and produced a worksheet view. The report package is linked in the Week 7 row below. This was run by the assistant with the user's local key; it is not a teammate README demonstration and does not replace team review of the source patch.

## 2. Client recommendation and its limits

**Team-published ADI worksheet view:** The published report states that the worksheet value is **less than the reference price**, with **low conviction** under its supplied method. It uses an LSEG close dated November 23, 2026 and is explicitly labeled `practice / after`; the worksheet view is separate from the saved team Advisor rating. [Published report](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live/ADI_2026-11-24_12-37-52_083862-0500_a5ba5da0f8/final_report.md). The report itself says to exclude this worksheet view from a pre-release hit-rate score. The team must review the assumptions and decide how to communicate its client recommendation; do not treat our later failed ADI attempt as a passing recommendation.

The team's retrospective exercise worksheets for GOOG and MSFT each state **less than the historical reference price**, with **low conviction** under the saved worksheet rules. They are practice views produced after the first post-filing close. They are separate from the saved team Advisor ratings. They do not prove a timely live decision or future return. See [Joseph's completed package and worksheets](https://github.com/Jhuntine/Financial-Analysis/blob/00b65aaa9387a82e80ad64a8bba830fd1605a5cb/Checkpoint%203/Completed_Worksheets_2026-11-22/README.md).

The ADI worksheet gives a concrete starting point for team review: its low and mid cases are $36.81 and $44.18 per share, compared with the November 23 LSEG close of $378.75. Those estimates capitalize historical owner cash flow at 12% and 10%; they are method-dependent and do not establish the team’s independent recommendation. The report labels the worksheet practice / after. A teammate must check the inputs, arithmetic, date and suitability, then document the client decision and conditions that would change it.

For a final live recommendation, the team should insert the company, filing and period, as-of time, reference-price source and time, worksheet value range and assumptions, the deciding number, the view, its uncertainty, and what evidence would change the view. A team member should review the recommendation and state who accepts responsibility for it.

**Week 7 provisional decision — KR:** The desk's Advisor selected **Hold**, using comparable-quarter revenue growth of **2.997726%** (Q3 revenue of $34,874 million divided by prior-year Q3 revenue of $33,859 million, less one). The filing-backed inputs and calculation passed the automated Verifier. Hermione's subsequent human audit found **0 errors in 23 claims reviewed**, but identified **four missing Q3 disclosures** in the report's financial statement analysis: year-to-date sales, shareowners' equity, operating cash flow, and capital expenditures. The report is therefore not a complete summary of the quarter. This top-line growth figure is not evidence that shares are undervalued. The worksheet contains a user-entered $66.94/share but no dated close receipt; it could not calculate annual owner cash flow, per-share value, or a release-versus-price view. For team discussion, use “Hold / no new position pending a complete filing review, a dated reference price, and a supported valuation” as the cautious candidate, not as an approved team recommendation. Revisit it after addressing the audit's omissions, confirming price/date and annual cash-flow/capex inputs, and assessing transportation costs, customer-value investment, associate wages, and sales deleverage. The team has not signed off.

**Provisional decision for team review — ADI:** Do not initiate a new position on the saved worksheet alone; retain a neutral / no-new-trade stance pending team review of the audit and a current price. The original worksheet uses FY2025 cash flow even though the Nov. 24 earnings release already contained FY2026 full-year financial statements. Shashank's audit recalculates the simplified owner-cash-flow cases using those FY2026 figures at approximately $80.92–$97.11 per share, still well below the Nov. 23 LSEG close of $378.75. This is a source-audit sensitivity, not a full DCF or expected return. The audit also flags commercial paper omitted from debt totals, an Advisor Buy that conflicts with the worksheet's less-than-price/low-conviction view, and a `practice / after` label that conflicts with the commit occurring before the regular close. The team has not approved a client action; it should reconcile the audit findings and valuation method before deciding.


## 3. Live record

A qualifying record requires a filing from that Monday–Sunday week and a report committed **and pushed within 24 hours** of its EDGAR Accepted time. Keep the actual filing, commit, and push evidence. Also identify whether the view was recorded after the first post-filing close for hit-rate purposes. A report can be within 24 hours yet be too late for a pre-close view. See the [course live-record rule](https://cinderzhang.github.io/FIN67110-Fall2026/project.html#the-live-record).

| Week / company | Filing and EDGAR Accepted time (ET) | Report and commit permalink | Commit time (ET) | Pushed within 24 hours? | View before first post-filing close? | Status |
|---|---|---|---|---|---|---|
| Week 6 — ADI, team report | [8-K, Nov. 24, 2026, 7:03:22 a.m.](https://www.sec.gov/Archives/edgar/data/6281/000000628126000087/0000006281-26-000087-index.html) | [Team final report](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live/ADI_2026-11-24_12-37-52_083862-0500_a5ba5da0f8/final_report.md); [commit](https://github.com/hermione0305/FIN67110-AI-Equity-Research/commit/a38efecb3853904368f79cc8d12e190d39c9c861) | Nov. 24, 12:40:16 p.m. | Yes: push event 12:40:18 p.m. ET, 5h 36m 56s after acceptance | Report labels worksheet `practice / after`; exclude it from pre-release hit-rate scoring as stated | Published by Hermione; proposal says hook passed. Independent hook-receipt review pending. |
| Week 7 — KR | [8-K, Dec. 3, 2026, 7:04:21 a.m.](https://www.sec.gov/Archives/edgar/data/56873/000110465926134087/0001104659-26-134087-index.html) | [Passing report](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/blob/bc0680d230e03282f5be2c1f3d556e8ce7452bd4/WEEK_7/runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/final_report.md); [commit](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/commit/bc0680d230e03282f5be2c1f3d556e8ce7452bd4) | Dec. 3, 10:45:12 a.m. ET | Yes: pushed at 10:45:25 a.m. ET, 3h 41m 4s after acceptance; deadline Dec. 4, 7:04:21 a.m. ET | Yes: both run and push preceded the Dec. 3 regular close | Desk passed; worksheet has no valuation; price input undated; team recommendation pending |
| Week 6 — ADI, later separate attempt | Same 8-K | [Failed-attempt evidence](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/tree/3c0f30013aa4d22ce6bd9822f4aadccb419ae7c9/WEEK_5/shared_evidence/adi_failed_20261127) | Failed evidence committed Dec. 1, 8:49:39 a.m. | No | No completed view | Our November 27 attempt failed; no worksheet or final report |
| Week 7 — CBRL | [8-K accepted Dec. 2, 2026, 7:28:56 a.m. ET](https://www.sec.gov/Archives/edgar/data/1067294/000110465926133605/0001104659-26-133605-index.html) | No passing report committed | — | Pending; deadline Dec. 3, 7:28:56 a.m. ET | Not established | Latest completed checks remain unresolved. A 10-Q accepted 9:47:38 a.m. ET on Dec. 2 was also used; disclose the actual cutoff. |
| Week 7 — MRVL | [8-K accepted Dec. 1, 2026, 4:06:11 p.m. ET](https://www.sec.gov/Archives/edgar/data/1835632/000110465926133339/0001104659-26-133339-index.html) | No passing report committed | — | No: 24-hour deadline elapsed | Not established | Attempts failed or need review; a later run is late. |
| Additional runs | No other qualifying report is documented in the evidence reviewed for this package. | Not documented | Not documented | Not established | Not established | Team should add any additional reports it can verify. |

Our **later November 27 ADI attempt** used a 10-K accepted on November 24 at 4:05:47 p.m. Eastern, later than the earnings 8-K. It failed and is separate from Hermione's November 24 team report. Do not score the failed attempt's incomplete Advisor text as a live view. The team must confirm whether it has other live reports. The team's submitted proposal states that its November 24 report passed the output hook; the posted commit contains the final report, but standalone hook receipts were not found at the checked paths.

## 4. Audits and readiness

The [project instructions](https://cinderzhang.github.io/FIN67110-Fall2026/project.html) call for hand audits of **two of the team's own live reports**, each checked against the filings the desk read. The audits file needs two claim-level tables, with error and missing counts at the top of each. It also needs one ready-check line giving the README command, date, runner, and whether help was needed.

| Candidate report | Why selected | Audit evidence currently saved | Errors / missing counts | Status |
|---|---|---|---|---|
| Week 6 ADI team report | Team-published live report; published worksheet view has explicit timing and low-conviction limitations | [Signed ADI human source audit](ADI_HUMAN_SOURCE_AUDIT.md) | 0 errors; 4 missing/unsupported findings across 36 claims | Human audit completed by Shashank; four material caveats are detailed in the audit |
| Week 7 KR report | Most recent full run; useful for checking period mapping, units, calculations, and price limitations | [Signed KR human audit](KR_HUMAN_AUDIT_WORKSHEET.md) | 0 errors; 4 missing Q3 disclosures across 23 claims reviewed | Human audit completed by Hermione; team should confirm KR qualifies as a team-owned live report because it was published on Shashank's personal branch |

The package now has two signed claim-level audits: Shashank's ADI report and Hermione's KR report. KR was pushed to Shashank's personal branch, so the team should confirm it qualifies as its second own live report or replace it with another qualifying team-repository report. The GOOG/MSFT comparisons are retrospective practice checks, not substitutes for audits of two own live reports.

## 5. What happened after the views

### Hit-rate table

| Report | Ticker | Filing accepted | View evidence | First post-filing close / reaction | Hit-rate treatment |
|---|---|---|---|---|---|
| [Team-published report](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live/ADI_2026-11-24_12-37-52_083862-0500_a5ba5da0f8/final_report.md) | ADI | Nov. 24, 2026, 7:03:22 a.m. ET | Worksheet says value below reference price, low conviction, and `practice / after` | Not reconciled in this package; report itself says exclude from pre-release hit-rate score | Exclude unless team reconciles timing label and course rule |
| [KR report](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/blob/bc0680d230e03282f5be2c1f3d556e8ce7452bd4/WEEK_7/runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/final_report.md) | KR | Dec. 3, 2026, 7:04:21 a.m. ET | Advisor Hold; worksheet has no supported per-share value or dated market-close comparison | No directional value-versus-price view to score | Not eligible for directional hit-rate calculation |

No hit rate is reported. A small set of live weeks would not establish a durable investment edge; do not infer a return signal from a Hold rating or an unavailable worksheet comparison. GOOG/MSFT exercises are also practice / after.

### Costco historical base rate

The eight Costco releases before the September 24, 2026 reference filing produced a **2.3277% median absolute close-to-close reaction**, using LSEG prices. Databento Nasdaq closing-cross values matched all 16 selected prices to the cent. The user reported that the instructor accepts both sources. This is an LSEG/Databento result, not a completed CRSP-only result; the two 2026 CRSP pairs were unavailable in the account checked. One student hand recomputation is pending. See [the saved summary](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/blob/3c0f30013aa4d22ce6bd9822f4aadccb419ae7c9/WEEK_5/costco_base_rate/PUBLIC_SUMMARY.md).

The magnitude base rate describes those eight Costco releases; it does not establish a directional hit rate or prove a valuation model's predictive power. A small number of live weeks cannot establish a durable investment edge.

## 6. Decision log and what the join changed

| Observation | How detected | Result and next step | Status |
|---|---|---|---|
| Checkpoint 1 CMG report: revenue and capital spending were reported 1,000 times too large. | Instructor feedback on the FY2025 report identified $11,925.6 billion of revenue and $666.3 billion of capex as unit errors. | Trace reported figures to the filing units and test scale before a report passes. The earlier next-day review used model assistance; it is not a hand audit. | Instructor feedback; check current desk on the original trigger before claiming the issue is fixed. |
| Checkpoint 1 CMG report: omitted debt-to-equity and quarterly diluted EPS, and labeled total food-cost dollar growth as food inflation. | Instructor identified missing Q3 diluted EPS of $0.27 and said 10-K line 00519 identified 40 basis points of underlying inflation. | Require the metric, period, definition and filing citation; flag unavailable ratios explicitly. Check whether the current debt fallback and semantic checks work on the original cases. | Instructor feedback; current behavior on these cases unverified. |
| Checkpoint 1 CMG recommendation and quality control did not meet the requested standard. | Instructor found the Buy lacked a deciding number and did not explain the labor and G&A drivers of the 220-basis-point Q3 operating-margin decline; ratio arithmetic and citations were incomplete. | Require a deciding number, traceable citations and printed ratio arithmetic. Verify the Manager revision path on an actual seeded report. | Instructor feedback; earlier partner sign-off was pending and current completion is unverified. |
| ADI Research Analyst input exceeded the model context limit. | The saved budget estimated 73,353 input tokens plus 8,192 output and 2,048 safety against a 65,536-token window. | Both Research Analyst attempts were blocked. The run failed before the worksheet. Develop and test an evidence-preserving approach; do not silently omit source material or weaken the guard. | Observed in Nov. 27 run; unresolved |
| Costco fresh practice did not pass review. | The saved team status records 131 correct and 87 unsupported numerical claims. | The pipeline stopped before the worksheet. Unsupported means the checks did not establish support; it does not automatically mean every value is wrong. | Observed; unresolved |
| MSG Rangers extraction used a hypothetical pro-forma date and wrong parent. | Compared the registry against the actual 8-K. | Preserved the original and created a separate correction. Other fields remain to be reviewed. | Corrected in a bounded local starter; general extractor not fixed or verified |
| Same-snapshot market-cap-zero check was not informative. | The updated source-backed comparison preserves two nonzero equity-award scores when market-cap weight is zero. | Both names remain unranked because market-cap and insider-ownership inputs are missing; there is no observed ranking change. | Factor retention checked; real-data sensitivity remains incomplete. |

**Three-column join comparison:** [GOOG comparison](team_repo_transfer/Checkpoint%203/Completed_Worksheets_2026-11-22/GOOG_Three_Column_Comparison.md) and [MSFT comparison](team_repo_transfer/Checkpoint%203/Completed_Worksheets_2026-11-22/MSFT_Three_Column_Comparison.md). These exact copies came from Joseph’s repository at pinned commit `00b65aaa9387a82e80ad64a8bba830fd1605a5cb`; see the [transfer note](team_repo_transfer/README.md). The package describes the selected team reports as reviewed recoveries, and its comparisons use the same saved team report in both columns to control model variation. Its worksheet view is separate from the team Advisor rating. These comparisons do not prove that a fresh model run will pass. The team-repository copy is pending because this account has read-only permission there.

**Checkpoint 1 source:** The instructor feedback supplied by Shashank on December 1 reported these CMG findings and a 100/100 checkpoint grade, with an estimated 65% had accuracy been graded. The feedback describes earlier work; the current team desk must be tested before claims of repair. [The saved peer-check file](../WEEK_2/CMG_LAB02_STEP7_PEER_CHECK.md) and [earlier audit template](../WEEK_2/AUDIT_TEMPLATE.md) provide context; a model-assisted review is not a completed human hand audit.

**Team judgment — draft for member review:** The desk can help collect filings, calculate defined ratios, and check cited numbers, but a passing automated check does not establish that a period, unit, business explanation, or client action is sound. The team's prior errors and unresolved live runs show why the final filing trace, interpretation, price/value comparison, and decision should remain subject to human review. We would not delegate approval of a trade to the model. A meaningful revision to the KR view requires a dated reference price, a supported annual value estimate, and a team-agreed threshold for comparable sales and margin trends. No successful adversarial live-report attack result is claimed here; the product manual records earlier verifier tests and their limitations.

## 7. Data, models, and human responsibility

The lecture's four-layer stack is data → interface → reasoning → action. In this desk, saved filings are data; readers and tools provide the interface; roles and the Verifier perform the research and checking; the final report and client view inform action. Code computes supported ratios. The model is instructed to distinguish measures such as GAAP and adjusted EPS. A cited figure can still have the wrong period, unit, definition, or interpretation; a person must review the evidence and the conclusion.

**Licensed data:** Check each provider's agreement and the institution's permitted workflow before sending licensed WRDS, LSEG, or other data to an external model or publishing raw exports. WRDS data should remain in the authorized calculation environment unless the applicable terms permit the proposed use. Our Costco LSEG/Databento selected prices appeared in assistant tool output; whether that processing was permitted has not been established. Raw exports were not put in the public project commit. Document the team's actual approved workflow rather than asserting unverified compliance.

## 8. Individual contributions

The three contribution paragraphs are included in the [Checkpoint 4 contributions document](CHECKPOINT_4_CONTRIBUTIONS.md). They are member-provided drafts; each person should review and confirm their own paragraph before submission.

## 9. Submission status

| Required element | Evidence in this package | Status as of Dec. 6, 2026 |
|---|---|---|
| Runnable desk and instructions | Team README/setup link and commands in Section 1 | Documented; teammate fresh-clone full-run demonstration not recorded |
| Live report within 24 hours | KR filing, report, commit and push in Section 3 | Completed on Shashank's personal branch; team-repository integration not verified |
| Product manual with tables | This manual | Assembled; team should confirm repository version and all links |
| Client recommendation and decision log | KR recommendation is in Section 2 and [decision log](CHECKPOINT_4_CLIENT_DECISION_LOG.md) | Candidate only; team approval and quantitative reconsideration triggers pending |
| Individual contribution paragraphs | [Contributions document](CHECKPOINT_4_CONTRIBUTIONS.md) | Draft text supplied; each member to confirm their own paragraph |
| Two hand audits | Section 4 and [audit record](CHECKPOINT_4_AUDITS.md) | ADI: 36 claims, 0 errors, 4 findings; KR: 23 claims, 0 errors, 4 missing Q3 disclosures. KR's team-report eligibility still needs confirmation. |
| Spin-off feature | Section 1 and saved same-snapshot comparison | Work in progress; retained scores are shown but no real-data ranking change is established |
| Team repository permalink and Brightspace submission | None verified | Team owner to integrate accepted files and record submission receipt |

The date and presentation slot should be confirmed against the current course schedule/Brightspace. This package does not certify that a Brightspace upload occurred.

**Presentation note:** The user's announcement says rehearse a 10-minute presentation. The current project page says 11 minutes plus three minutes of questions. Confirm the instructor's latest direction and the team's assigned slot in Brightspace.

## Working update — December 1, 2026

The team branch was independently cloned at commit `aa200e581a6e4d4a6a594cc66753b8cf36b5610b`. Its desk and UI help commands ran using an existing virtual environment. This is an entry-point check only; a fresh dependency installation and a full successful clean-clone run are still pending.

A team-saved Costco verifier challenge changed both an EPS claim and the quotation in its test copy; the verifier caught that seeded error using the unchanged filing. The overall test report remained `NEEDS_REVIEW` (226 correct, 57 unsupported and 4 wrong). See the team's `checkpoint_evidence/lab04_checkpoint2/README.md` at the commit above. Do not present the full report as passed.

For this week's live record, CPRT and VSTS earnings filings were found on December 1, but the attempts did not produce a qualifying report: the source preparation or Research Analyst context guard stopped the team. A CTRN attempt also failed after its Research Analyst repair exceeded the context budget; the verifier recorded 112 unresolved numeric claims. These are not completed live records. The earlier ADI human-audit worksheet remains an unsigned template; Shashank's signed [ADI human source audit](ADI_HUMAN_SOURCE_AUDIT.md) was added Dec. 6 and supersedes it for report-level audit status. See `CHECKPOINT_4_WORK_STATUS.md` for the dated run history.

## Working update — December 2

The user-owned progress branch contains a [41-item AI-assisted CBRL source audit](https://github.com/shashankgopalakrishnan-dotcom/Equity-Analyst-Project/blob/b61dfe3/WEEK_7/CBRL_41_ITEM_SOURCE_AUDIT.md) and a review patch. The audit identified a Q1 2027 sale-and-leaseback statement contradicted by the 10-K, which says Q4 fiscal 2026. The original user-run reports are not thereby verified. The team should review any patch before integration, then run the full desk and preserve every finding.

The Dec. 2 16:37 ET CBRL attempt ended `NEEDS_REVIEW`: its saved Verifier records 69 correct, 71 unsupported and 3 wrong numeric annotations. The Manager also flagged ambiguity between annual $1.40 EPS and quarter $0.53 EPS in the price-to-earnings discussion. These findings are retained, and no worksheet or verified live report was completed. An experimental local guard now rejects spelled-out number words in Financial Analyst claim text so the Python metrics render numbers; 147 focused tests passed, but the new guard has not yet been proven by a passing live run.

The source-review update confirmed equity-award evidence for Vylor and MSG Rangers and found an October 27 MSGR close of $177.61 from Stock Analysis; the issuer says regular-way trading began that day. This is a historical public-data observation, not an independent official exchange print. Shares at separation and group ownership still need reconciliation before any ranking. See [source review](spinoff_review/UPDATED_SOURCE_REVIEW.md).

As of this December 2 update, the recommendation was still a proposal for the team. Later notes below add both human audits and the contribution drafts. The team decision, individual confirmation of contribution paragraphs, and teammate-operated README demonstration remain open; the assistant's clean-clone run does not substitute for that teammate demonstration.

## Working update — December 3: Kroger live report

Kroger's Q3 2026 earnings 8-K, accession `0001104659-26-134087`, was accepted at 7:04:21 a.m. ET. The assistant ran the desk at 10:33:46.460 a.m. ET, before the first post-filing market close. The run passed: Manager findings were empty and all 23 numeric annotations passed code and semantic verification. The worksheet view was saved. The report was committed at 10:45:12 a.m. ET and pushed at 10:45:25 a.m. ET, within the 24-hour window. It is in the user's repository, not the team repository.

This passing status covers the desk's configured checks, not team sign-off. The run stores $66.94/share as a user-entered price without a dated market-close receipt. Annual owner cash flow, per-share value, and a release-versus-price result are unavailable. The Advisor's Hold output uses Q3 comparable-year revenue growth of 2.997726%; it is not a valuation conclusion, and the team has not agreed to a client action. The decision log at `KR_LIVE_REPORT_DECISION_LOG.md` identifies the filing drivers and review limits.

The spin-off feature remains work in progress on real data. The updated bounded registry records source-backed equity-award evidence for Vylor and MSG Rangers, but both still lack market-cap and insider-ownership inputs. With market-cap weight reduced from 50 to zero, each retains 20 equity-award points and neither name ranks; this is not a meaningful real-data ranking-change demonstration. The synthetic example demonstrates only the ranking code. Keep those distinctions in the presentation.

## Update — December 6, 2026: KR human audit

Hermione Jiang completed and signed a human audit of 23 material KR report claims against the Q3 earnings release and Q2 10-Q. She recorded **0 errors** and **4 missing Q3 disclosures**: year-to-date sales, shareowners' equity, operating cash flow, and capital expenditures. Two equity amounts and two debt amounts carry definition/scope caveats. The report and worksheet are linked in the [audit worksheet](KR_HUMAN_AUDIT_WORKSHEET.md). This audit strengthens the evidence review but also shows that the report's Q3 financial coverage is incomplete; add the missing items before presenting it as a comprehensive client report.

The package now contains signed ADI and KR report-level audits. The ADI report is in the team's repository. KR was pushed to Shashank's personal branch, so the team should confirm it qualifies as the second own live report or select another team-repository report. Shashank also reports that teammates reviewed prior work; the package records the individual signed audit results separately.


## Update — December 8, 2026: response to Checkpoint 3 feedback

- **Market-cap sensitivity:** Ran the same-snapshot replay and the desk's `compare_scores` audit. The invariant-factor check passed for two candidates and retained two nonzero equity-incentive scores. The new [position movement table](spinoff_review/market_cap_zero_sensitivity.md) shows that neither position moved: both remain unranked because market-cap and insider-ownership inputs are missing. The real-data ranking sensitivity remains incomplete.
- **Traceable live pipeline:** Added the full KR `skill/`, `team/`, and `worksheet/` outputs beneath the live run directory. The manual now links the stage artifacts and explains that the worksheet consumes the verified team output, writes its own saved result, and joins that result to the final report.
- **GOOG/MSFT comparisons:** Copied both tables to [team-repository transfer staging](team_repo_transfer/README.md), preserving Joseph's attribution and the source commit. They still need to be copied or merged into the team repository because this account lacks write permission there.
- **Shashank's work:** Added an [evidence index](SHASHANK_CP3_CONTRIBUTION_EVIDENCE.md) pointing to my live-run, parser-fix, audit, and documentation artifacts.
- **Capstone presentation:** The professor's Dec. 5 suggestion is captured in the [10-minute demo plan](CAPSTONE_PRESENTATION_PLAN.md): start the unknown ticker first, use KR as the prepared case, then return to the live result and disclose its actual status.
