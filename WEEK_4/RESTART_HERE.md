# Week 4 — Restart here

## Update — 2026-11-22 15:02 (Claude)

- **Tests:** The full suite passes: 171 tests. The 19 `test_live_seeker` failures came from stale made-up fixtures. `evidence_registry` now requires `candidate_link_verified: True` before a date becomes a registry fact (that rule has its own test). The `candidate()` fixture in `test_live_seeker.py` now sets it. No rule or test expectation changed.
- **First end-to-end run (partial):** `live_seeker.py` ran on a copy of the 88-of-110 checkpoint with `--start 2025-11-22` and no market data. The report has the three dates on line one and the final line `screens, not recommendations`. **Nothing ranked.** No name has an established distribution date, and no names were dropped. Fund names (for example Third Point Private Capital Income Fund, Adams Street Credit Solutions Fund) still appear on the watch list or unranked. The exclusion reader does not exist yet. The run was a preview in the Claude scratchpad, not a saved Lab 6 report.
- **Still open:** exclusion evidence reader (fund, no information statement, re-registration); parent CIK, ratio and record date readers; live LSEG and WRDS market snapshot; page start-date input and report output; real run after the scan finishes; zero-weight rerun on real inputs (the unit test passes); second-chat gap activity; official-close check.
- **Antigravity (Orca Terminal 5):** Signed in later. It built `exclusion_reader.py` and `test_exclusion_reader.py` (new files only). Claude reviewed them and fixed two defects, tests first: (1) a missing information statement (`None`) no longer drops a name, because the reader returns `None` for "not found" and that does not prove absence, so only an explicit `False` counts; (2) the fund text rule now matches the whole word "fund", not "refund" or "fundamental". The full suite passes: 188 tests.
- **Evidence scan:** Finished, 110 of 110 filing groups (`preliminary_evidence.json`). The CERT scan finished earlier, 890 of 890.
- **Exclusion reader on real data:** It dropped 0 of 110 names. The real records carry no fund evidence, form codes, or explicit `False` flags. It is **not wired into `live_seeker.py`**. To drop funds, `filing_reader.py` must first emit explicit fund text evidence (filing and section), and `live_seeker.py` must call `read_exclusion`. Then rerun the seeker on the finished checkpoint.

## CURRENT HANDOFF — 2026-11-22, user has limited Codex usage

**URGENT: user reports 1% Codex usage remaining.** Continue with Claude/Orca if needed. At last direct check the Form 10 evidence scan was 72/110 and the CERT history scan 880/890; checkpoints update at `seeker_runs/20261122/preliminary_evidence.json` and `cert_history.json`. They may have progressed since. A Claude Code task in tool session 27148 was creating `spinoff-seeker/live_seeker.py` and `test_live_seeker.py`; check actual files and results before editing or claiming completion. Run the full test suite and review carefully. Latest completed offline suite: 123 passed. A source-safety fix now requires candidate linkage to be verified before date evidence becomes a registry fact. Claude's earlier gap review and registry implementation are recorded below. Antigravity was not used: auto-review rejected its IDE action; the user then specifically said to use Orca and not the Antigravity app. Orca UI actions failed because its state changed. A paste-ready independent review request is in `LAB06_GAP_LIST.md`. No Brightspace submission or push was authorized.

- **Close cross-check:** An [SEC-filed pricing document](https://www.sec.gov/Archives/edgar/data/947263/000114036125042587/ef20059405_424b2.htm) independently reports the same MSFT 2025-11-14 closing price of $510.18 returned by LSEG. It is not Nasdaq's own historical-close record, so the lab's official-exchange comparison remains pending.

- **Goal:** Finish the four Lab 06 steps. User explicitly asked to keep working and to use Claude/Antigravity to conserve Codex limits. Do not submit or publish. The seeker is **not complete**.
- **Factor choices complete:** `MY_SCREEN_FACTORS.md` and `spinoff-seeker/factors.json`: 90 calendar days; equal weights of 1; points for price decline >=10%, spinoff/parent market value <=20%, and <=5 analysts. First eligible regular-way close to latest available close; latest reliable dated observations by screen date. These are user-approved initial hypotheses, not validated evidence. Missing inputs remain unranked.
- **Live SEC work in progress:** `seeker_runs/20261122/sec_index.json` is the 2025-11-22 to 2026-11-22 index (68,527 form rows, 110 Form 10 CIK groups). This filing-date window is incomplete for distribution dates. `preliminary_evidence.json` was at least 61/110 groups when last checked; scanner tool session 55855 was running. `cert_history.json` was at least 800/890 CERT-only CIKs checked; tool session 65937 was running. Both checkpoint continuously. Check the files and process state before restarting or asserting completion. The evidence scan supports `--resume`; the CERT scan does not. Do not run duplicate scans. Some documents are skipped when the accession-named full submission duplicates individually listed HTML; skipped paths are recorded. Source errors stay explicit.
- **Tests:** `python3 -m unittest discover -s WEEK_4/spinoff-seeker -p 'test_*.py'` passed 122 tests before the latest delegated work. These are component and snapshot tests, not evidence of a working end-to-end seeker. Re-run after changes.
- **Claude:** A read-only independent gap review completed while the scan ran; findings are recorded in `LAB06_GAP_LIST.md`. Claude also created `fact_resolution.py` and `evidence_registry.py` with tests; the primary agent tightened parent verification and the full suite passed. A further Claude task was running in session 27148 to create ONLY `live_seeker.py` and `test_live_seeker.py`. Check completion and review its code before using it. Do not accept unsupported facts or assume its tests passed. The user asked to use agent sessions in Orca, not the Antigravity app. The automatic approval review rejected a prior Antigravity IDE action; do not claim Antigravity completed a review.
- **Data access:** LSEG key works: existing reader returned MSFT.O $510.18 on 2025-11-14 for a 2025-11-17 12:00 Eastern filing time. Exchange comparison remains pending. WRDS Jupyter connection and I/B/E/S + CRSP metadata were directly observed; see `WRDS_ACCESS_CHECK.md`. `numest` is estimates, not proven unique analyst count. Ticker reuse and link-table lag prevent unverified matching. Databento key is present but its use was not requested for the screen. Never print or transmit keys.
- **Still required:** Finish and verify filing-to-registry linkage, parent identification and parent 8-Ks, classification/exclusions and later-filing exception, candidate reconciliation with the CERT results, robust actual-date and regular-way evidence, live LSEG and WRDS factor inputs, end-to-end tests and year-back screen, page start-date/report output, same-snapshot zero-weight rerun, and independent official-close check. A completed Claude gap review exists; Antigravity was requested but not performed. Record uncertainty and unresolved source failures; never treat missing data as zero or a candidate as a confirmed spinoff.

## Update — 2026-11-22: seeker implementation started

**Latest continuation:** Shashank chose a 90-calendar-day window, smaller spinoff/parent market-value ratio for more points, and fewer covering analysts for more points. His earlier chosen price direction is larger decline for more points. Weights, thresholds, and measurement periods remain unchosen; no real ranked screen has run. The WRDS Jupyter connection was opened and library/table metadata checked; see `WRDS_ACCESS_CHECK.md`. The I/B/E/S summary `numest` is a count of estimates, not verified as a count of unique analysts. Added an offline LSEG reader adapter requiring filing-backed regular-way-date evidence. Forty-eight component and snapshot-integration tests pass. The EDGAR end-to-end collector, full rule tests, actual report, page, and real zero-weight rerun remain pending. The automatic approval review rejected starting a new conversation in Antigravity IDE; the separate-chat gap activity remains pending. A paste-ready request is in `LAB06_GAP_LIST.md`.

**Latest screening-window correction:** Shashank considered 90 days but then said he is unsure. `MY_SCREEN_FACTORS.md` correctly marks the window undecided. Added `snapshot_screen.py` to screen supplied records and a same-snapshot zero-weight component test. Thirty-two offline component tests pass. This is not a live seeker and no real-data zero-weight rerun has been performed. No screen window, thresholds, or weights should be invented.

**Latest continuation:** Added `measures.py` and made-up-data tests for price change and relative size; added checks that records missing distribution or window-end dates are unranked. Thirty offline component tests passed. These components are not connected to a completed seeker; no new live screen, page run, or zero-weight experiment was performed. Shashank asked for help making the factor choices precise; the first question is whether the screen should last 90, 180, or 365 calendar days. Do not assume a choice until he answers. Other thresholds, weights, periods and directions are still needed.

**Most recent implementation:** Added `scoring.py` with explicit user-supplied binary threshold rules, missing-data handling, and ranking, plus `extract.py` with conservative explicit-label extraction and filing-folder document URL validation. Twenty-six offline component tests passed. The extraction only handles narrow labeled text and is not a general SEC filing extractor; these modules are not wired into an end-to-end seeker or a page. User factor thresholds, weights, periods, two directions, and the window remain unspecified. A real screen, page run, zero-weight rerun, and second-chat activity are not complete. LSEG reader connectivity was separately verified as stated below; WRDS dataset access remains unverified.

**LSEG connection tested:** At Shashank's request, a direct Workspace session returned six MSFT.O historical rows outside the network sandbox. The existing reader then returned `MSFT.O` close **$510.1800 on 2025-11-14** for filing time **2025-11-17 12:00 Eastern**. The sandboxed reader returned `not available`, so local Workspace access needed the approved unsandboxed retry in this test. The exchange's official close has not been independently checked. No key was displayed. This supersedes earlier instructions and notes saying the reader had not been run.

**Latest access update:** Shashank reports that LSEG Workspace is open on the laptop and that the Databento key was added. A value-safe check confirmed both `LSEG_APP_KEY` and `DATABENTO_API_KEY` are populated in the private course `.env`; no values were displayed and neither key's validity has been tested. The process-list check could not verify Workspace because the system process service was unavailable. The user previously said they would run the LSEG reader; no live LSEG or Databento call was made. Databento's role in this lab has not been specified; the user identified SEC EDGAR, LSEG and WRDS as requested sources.

**LSEG key update:** Shashank reported adding the LSEG app key. A value-safe check confirmed that `LSEG_APP_KEY` is populated in the course `.env`; the key was not displayed and its validity and data access have not been tested. Whether Workspace desktop is installed, running, and signed in remains unverified. The prior LSEG-configuration observations below are historical and the claim that the app-key field was blank is superseded. The user previously said they would run the reader.

**Latest data-source work:** A live SEC request successfully read the 2025 Q4 master index using the configured User-Agent and found 16,967 relevant form rows; these are not confirmed spinoffs. Added quarterly index retrieval, SEC filing-folder URL construction, and a report formatter. Seventeen offline component tests pass. The index retrieval dates are filing dates, not distribution dates; using a one-year filing cutoff alone could miss older registrations. Filing-content extraction, linkage across filings, real registry population, source adapters, scoring, complete rule coverage, runnable seeker and page integration remain unfinished. WRDS has not been connected; the Python package exists but no `.pgpass` file or `PGUSER` environment setting was found. LSEG remains unconfigured. No live LSEG data was requested.

**Data-source direction from Shashank:** The professor asked for SEC EDGAR, LSEG, and WRDS. Use EDGAR for filing discovery and sourced transaction facts; use the existing LSEG closes reader for price data; evaluate WRDS datasets and entitlements for data needed by the chosen measures and, where assigned, the historical factor check. Do not assume WRDS provides a particular field or point-in-time coverage until checked. A value-safe check found `SEC_USER_AGENT` populated, `LSEG_APP_KEY` and `LSEG_EXPORT_FILE` blank, and no `WRDS_USERNAME` in the course `.env`. The `wrds` Python package is present in the checked system interpreter; credentials may be configured elsewhere, so WRDS access is unverified rather than absent. No credentials or data were printed or requested, and no live connection was made.

**Latest continuation:** Added `spinoff-seeker/registry.py` and `test_registry.py` for storing explicitly sourced facts and recording exclusions and later-evidence overrides. Thirteen offline component tests pass with `python3 -m unittest discover -s WEEK_4/spinoff-seeker -p 'test_*.py' -v`. An initial Python 3.9 annotation error was fixed and the suite rerun. This registry component does not read filings or establish facts itself. The end-to-end seeker, report, page integration, live run, and zero-weight rerun remain unimplemented. The user's selected measures are saved in `MY_SCREEN_FACTORS.md`; directions for two factors, all weights and thresholds, measurement periods, sources, and the window are still needed. The separate-chat activity remains unverified.

- The user asked to execute the reconstructed spinoff-seeker prompt and create the agent skill. Student factor choices are needed to run a real ranking, not to begin building it.
- Skill instructions: `spinoff-seeker/SKILL.md`; a copy was installed at `~/.codex/skills/spinoff-seeker/SKILL.md` and the skill structure validator passed. This is an agent instruction file, not a finished executable seeker. Discovery in a new session has not been checked.
- Partial deterministic components: `spinoff-seeker/seeker_core.py`; tests: `spinoff-seeker/test_seeker_core.py`. Run `python3 -m unittest discover -s WEEK_4/spinoff-seeker -p 'test_*.py' -v` from the course root. Five tests passed on 2026-11-22. They cover only date stages, selection of a close explicitly marked regular-way, and binary factor-point behavior; they do not fulfill the prompt's requirement to test every rule.
- Still to implement: end-to-end EDGAR index and filing discovery, evidence-backed extraction and registry, exclusion and later-filing exception, actual reader integration and regular-way evidence, user-factor configuration and general scoring, report and CLI, full rule tests, live run, page integration, and same-input zero-weight rerun. Do not claim those exist or that the sample binary scoring is the user's chosen method.
- Partial SEC access and index parsing added in `spinoff-seeker/sec_index.py`, with four offline tests. Together the nine component tests pass. The SEC client and parser are not connected to a discovery pipeline; filing extraction, complete index coverage, and all other items above remain incomplete. No live SEC request was made by this code. The skill instructions alone do not satisfy the original request.
- `MY_SCREEN_FACTORS.md` remains blank. Do not invent the student's choices. The existing closes reader was not run; its prior instruction said the user would run it and live LSEG data must not be requested while making that change.

## Next step

Shashank should complete `MY_SCREEN_FACTORS.md` with his own factors, each factor's direction, chapter and weight, and the screening window in days. The course says no AI writes this list. Then use those choices to build and run the spinoff seeker.

## Current status

- The reconstructed seeker request is at `../PROMPT_LIBRARY/LAB06_SPINOFF_SEEKER_RECONSTRUCTED_PROMPT.md`.
- The seeker, its tests, and the screen on the page have **not** been built or run.
- `MY_SCREEN_FACTORS.md` is a blank template. The factors and screening window are pending Shashank's choices.
- The closes reader and a separate LSEG UV environment were created. The reader has not been run or checked against an exchange's official close. At the last check, both `LSEG_APP_KEY` and `LSEG_EXPORT_FILE` were blank in the private course `.env`. Check current configuration without printing any values. Keep `.env` and any export private.
- `SESSION_6_RESEARCH.md` records assistant-researched EDGAR examples: Versant as a spinoff and Biomolecular Life Holdings as a non-spinoff candidate. Shashank still needs to review the filings for the hand-search exercise.
- Klarman Chapter 10 is in this folder. Greenblatt Chapter 3 was not found here. The required reading responses remain for Shashank to write.
- The minimal Codex skill `~/.codex/skills/week4-skill-demo/SKILL.md` was created. It now appears in the session's available skills list. The separate skill validator previously could not run because its Python environment lacked `yaml`.
- Shashank has not been assigned a team. Treat team tasks as individual tasks with assistant support, while keeping decisions and work the course reserves for the student his own.

## Seeker work, in order

1. Build the skill from the reconstructed prompt. Preserve every rule, including both “never” rules. Use Shashank's factors, weights, directions, and window.
2. Run the made-up-data tests. Fix failures before the live run.
3. Run the seeker from a date about one year before the run. Save the report and add the screen to the existing page: start date in, report out. Check the three dates, ranked rows and factor points, watch list, dropped list with reasons and filings, and final line.
4. Set one factor's weight to zero in a separate temporary copy of the factors file. Rerun the same inputs. Check that factor's points disappear and the other factors' points do not change; ranks may change. Preserve Shashank's original choices.
5. The separate-chat gap-list activity remains to be done. Do not claim it was done unless observed.

If data, access, or a required choice is missing, record it as pending rather than inventing a result. Do not claim the price check, live run, page run, or course submission succeeded without observing it.

## Other Week 4 preparation

- Complete the two chapter responses, the EDGAR hand review, and the official-close comparison.
- Before Session 7, write the worksheet method, rates, purchase size, conviction rules, and six-part persona by hand; the course says no AI writes them.
- Choose the live filing, decide when to run it, record the model cutoff check, and choose the Thursday project. Shashank is currently working individually.
- The user previously said not to submit anything. Do not submit to Brightspace without a new instruction.

## Files and privacy

- Course overview: `README.md`.
- Sources and reading notes: `SESSION_6_RESEARCH.md`.
- Factors template: `MY_SCREEN_FACTORS.md`.
- Existing page and Flow: `../WEEK_3/week3_process_demo/`.
- Changes described here are local; no Week 4 push was confirmed.

## Update — 2026-11-22 15:40 (Claude)

- Tests: full suite passes. New: `completion_evidence.py` (27 tests), `distribution_pass.py` (10 tests).
- Distribution pass ran on the real index: 110 candidates, 461 own 8-Ks read, 0 fetch errors. Output: `seeker_runs/latest/evidence.json` (copy of `20261122/evidence_with_distributions_v2.json`).
- Result: 12 names have a completed distribution date from their own 8-Ks (for example Versant 2026-01-02, Mobility Global 2026-07-01, FedEx Freight 2026-06-01, Vylor 2026-10-01, MSGS Spinco 2026-10-26). Four more have a date but the filing link is unverified, so they stay blocked.
- Step 1 report: `seeker_runs/reports/seeker_report_20261122_153736_465797.md` (start 2025-11-22). Nobody is ranked. Two names are in their 90-day window (Vylor, MSGS Spinco) but have no price, market value or analyst count. The report says so and ends with "screens, not recommendations". It is marked INCOMPLETE (9 integration gaps).
- Step 2 zero-weight rerun (analyst_count weight 0, temp copy, `factors.json` unchanged): analyst_count points show 0.0 instead of "not available" and it leaves the missing-data reason. No other change. Ranks cannot change yet because nothing is ranked. Repeat once market data exists.
- Page panel (Antigravity): `seeker_panel.py` and `/run-seeker` added in `lab5_ui.py`, 9 tests pass. Reads `seeker_runs/latest/evidence.json`. Browser run not verified.
- Still missing: tickers and regular-way evidence (price), market values (LSEG `TR.CompanyMarketCap` works on MSFT.O), unique analyst counts (WRDS, not scriptable here), exclusion reader not wired into `live_seeker.py`.
- Step 3 (second AI chat on a gap item) is yours; paste-ready request is in `LAB06_GAP_LIST.md`. Step 4: no unresolved command errors.

## Update — 2026-11-22 16:00 (Claude)

- Exclusion reader is now wired into `evidence_registry.py`. New `fund_pass.py` (13 tests) reads each candidate's Form 10 text and records fund evidence only when it states BDC election or closed-end investment company status (hypotheticals ignored). Suite: 241 tests pass.
- `seeker_runs/latest/evidence.json` now includes fund evidence (backup before: `20261122/evidence_before_funds.json`). Latest report `seeker_runs/reports/seeker_report_20261122_155650_415795.md` drops 19 funds with reason and filing.
- Not caught: shells and non-1940-Act funds. They remain on the watch list.
- `LAB06_V_CHECKS.md` updated. Still open: prices, market values, analyst counts, ranking, partner checks.

## Update — 2026-11-22 17:05 (Claude)

- New `spinoff-seeker/market_snapshot.py` (5 tests) builds a market entry from supplied rows; it never adds analyst counts. `seeker_runs/latest/market.json` holds Vylor (CIK 2128626): ticker VYLR, LSEG closes and volume, market caps for Vylor and Corteva (2026-11-20), regular-way evidence from Vylor's 8-K filed 2026-10-05 (Item 1.01: regular-way trading began 2026-10-01).
- Report `seeker_runs/reports/seeker_report_20261122_170151_703261.md`: Vylor selling_pressure +1.23% (first regular-way close after distribution 2026-10-02 at 67.26; latest 2026-11-20 at 68.09), relative_size 8.63 (45.4bn vs Corteva 5.3bn; the two add up to about the 51.9bn pre-split Corteva cap). analyst_count unavailable, so Vylor is still unranked.
- Open: analyst count. LSEG `TR.NumberOfAnalysts` returns 16 (Vylor) and 4 (MSG Rangers) as of 2026-11-22, but its definition as unique analysts is not confirmed. The seeker needs `unique_analysts: true`, so I did not add it. User decision.
- MSGS Spinco (MSG Rangers, MSGR): no parent in registry and only "expected" regular-way wording found, so no price or relative size. Stays unranked.
- Antigravity was asked to add a volume column to `closes_reader.py` and `read_lseg.py` (note expected at `seeker_runs/antigravity_volume_note.md`). Not finished when I stopped.
- Lab 7 items not done because they are yours by the lab's rules: worksheet parts, persona, ASD-STE100 requests, live release, team ownership. Worksheet skill, hook and hit-rate command wait for those.
