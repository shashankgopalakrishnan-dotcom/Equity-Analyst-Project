# Checkpoint 4 work status — December 1, 2026

Working record; not a completed submission. Times are Eastern.

## Team repository and setup

- Current team branch fetched to detached worktree `team-desk-current` at aa200e581a6e4d4a6a594cc66753b8cf36b5610b. Credentials are local and excluded from Git. The Purdue configuration names `gpt-oss:120b`; no paid fallback configured.
- GitHub API reports this account has pull but not push permission to the team repository. A team owner needs to grant write access or push a reviewed package.
- Separate clean clone `readiness-clean` checked out aa200e5. `desk.py --help` and `lab05_page.py --help` passed using the existing shared virtual environment, not a newly installed one. A complete fresh-setup and end-to-end clean-clone test remains pending.

## Live record: open attempts

- CPRT earnings 8-K accession 0001193125-26-482831, accepted December 1, 2026 at 06:30:40. Filing index: https://www.sec.gov/Archives/edgar/data/900075/000119312526482831/0001193125-26-482831-index.html . Deadline: December 2, 06:30:40.
- CPRT first quarterly-mode attempt selected 10-Q evidence rather than the earnings-release mode. It stopped NEEDS_REVIEW after missing required 10-Q research sections. The second default-mode attempt stopped on Item 7 section extraction. These are failed runs, not reports for the live record.
- Narrow local fix in `team-desk-current/research_roles.py` recognizes SEC headings where extraction inserts whitespace inside Item. Test `test_split_item_headings_select_mda_and_stop_at_market_risk` passed, as did all 16 `test_research_roles` tests. Actual CPRT Item 7 selects lines 688–917, stopping at Item 7A. A subsequent CPRT attempt exceeded the Research Analyst context budget; do not omit filing evidence to bypass the guard.
- VSTS earnings 8-K accession 0001628280-26-076329, accepted December 1 at 07:05:39; deadline December 2 at 07:05:39. Its Research Analyst also exceeded the context budget. It finished FAILED with 4 unresolved numeric claims; no worksheet or final report was produced.
- CTRN earnings 8-K accession 0001104659-26-133049, accepted December 1 at 07:00:06; deadline December 2 at 07:00:06. Attempt failed: the Research Analyst repair exceeded the context budget; the verifier recorded 112 unresolved numeric claims. No worksheet or final report was produced.
- Each attempt is under ignored `team-desk-current/runs/live/`. No completed new live report has been committed or pushed as of this note. Never count a partial report as a verified output.

## Tests and independent checks

- 56 offline tests passed in `test_equity_desk`, `test_desk_verifier`, `test_desk_flow`, `test_live_failures`, and `test_saved_registry_screen`. These are fixture checks, not a real company hand audit. The existing test explicitly treats missing current debt as unknown in one case; the Checkpoint 1 CMG fallback remains to be verified against its actual filing.
- Team branch `checkpoint_evidence/lab04_checkpoint2` already has a stronger Costco test. Claim N00157 and its quoted copied source were changed from 20.76 to 21.76 while the original filing stayed intact; the verifier corrected the EPS. The full report separately remained NEEDS_REVIEW with 226 correct, 57 unsupported and 4 wrong.
- Claude reviewed a pasted selection of public test code in `CLAUDE_TEST_REVIEW.md`; suggestions are unverified review leads, not test results. An additional CLI review in `ANTIGRAVITY_REVIEW.md` had no source files or specific findings, and does not establish an Antigravity workspace review.

## Still needed

- Obtain a passing live run, worksheet, hook and filing evidence; verify actual commit and remote push times and report link.
- Two real human audits and named reviewer marks are pending. AI source review is not a human audit.
- Fresh-clone end-to-end run with a teammate is pending.
- Real-data spin-off comparison remains incomplete because required factor inputs are missing.
- Client decision, decision log and each member's own contribution paragraph need team review. See `CHECKPOINT_4_PRODUCT_MANUAL_DRAFT.md`.

At team branch aa200e5, the only `runs/live/*/final_report.md` is the November 24 ADI report. A second own live report is not present in that snapshot; check for later team work before concluding it does not exist.

## Later December 1 progress

- Copart source-table heading, shared quarter dates, reported revenue change and literal-source quotation presentation received local changes. A 97-test offline suite passed. The patch is saved on the user's progress branch; it is not yet merged into the team repo. Independent reviews identified additional risks, and the implementation was tightened; the reviews did not rerun the final code.
- The saved CPRT release now yields GAAP quarterly revenues of $1,210.944m and $1,155.030m, $0.35 diluted EPS, and 4.840913% year-over-year revenue growth. Code verifier accepted those four parsed inputs; source/semantic human audit remains pending.
- The CMG fact/ratio regression uses saved SEC XBRL: fiscal 2025 revenue $11,925,601,000 and capex $666,336,000. Debt/equity is zero only because the selected reported total debt tag is zero and includes current maturities; missing separate current debt was not invented. See `CMG_CHECKPOINT1_REGRESSION.md`.
- A new source-backed registry copy adds the Rangers parent 8-K; a later 10-Q appears to conflict with the 8-K on one share-class ratio. The existing factor comparison still has no ranked names or nonzero retained points. `spinoff_review/REVIEW_NOTES.md` documents the discrepancy.
- Rechecked Joseph's saved GOOG/MSFT joined and replay report bytes: each matched the published replay and its recorded SHA-256. This does not independently rerun offline replay or establish the partner selection. See `LAB09_SAVED_REPLAY_CHECK.md`.
- LSEG Workspace returned `Session is not opened`; no verified CPRT input price was supplied. User was asked to reconnect. Do not publish the API key or private data files.
- Marvell (MRVL) filed an earnings 8-K on December 1 at 16:06:11 ET; 24-hour deadline December 2 at 16:06:11. Its Research Analyst's initial response ended at the output-token limit, and its quarterly facts were unavailable. No passing MRVL report exists as of this note. The 10-Q selected for that run was accepted at 16:15:04, after the earnings 8-K; any eventual report must disclose its actual information as-of time.
- Further CPRT retries still had Manager findings; the latest verification is in progress. No passing new live report or complete worksheet has yet been committed. Do not mark a retry passed merely because parsing or isolated numerical checks passed.
- User requested blank reviewer-name and signature spaces. Leave them empty until a real person performs the reviews.
