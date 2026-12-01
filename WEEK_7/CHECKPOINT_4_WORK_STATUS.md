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
- Claude reviewed a pasted selection of public test code in `CLAUDE_TEST_REVIEW.md`; suggestions are unverified review leads, not test results. An additional CLI review in `SECONDARY_CLI_REVIEW.md` had no source files or specific findings, and does not establish an Antigravity workspace review.

## Still needed

- Obtain a passing live run, worksheet, hook and filing evidence; verify actual commit and remote push times and report link.
- Two real human audits and named reviewer marks are pending. AI source review is not a human audit.
- Fresh-clone end-to-end run with a teammate is pending.
- Real-data spin-off comparison remains incomplete because required factor inputs are missing.
- Client decision, decision log and each member's own contribution paragraph need team review. See `CHECKPOINT_4_PRODUCT_MANUAL_DRAFT.md`.

At team branch aa200e5, the only `runs/live/*/final_report.md` is the November 24 ADI report. A second own live report is not present in that snapshot; check for later team work before concluding it does not exist.
