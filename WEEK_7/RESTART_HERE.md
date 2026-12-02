# Restart here — FIN 67110 Checkpoint 4

**Paused at the user's request:** December 2, 2026, approximately 4:55 p.m. ET. Stop work until Shashank resumes after the usage limit resets. The two then-active CBRL processes were terminated; their partial folders and logs remain, but neither wrote a final status. Do not call them verified or resume them implicitly.

**First action after restart:** Read [RESTART_HERE_CHECKPOINT4.md](RESTART_HERE_CHECKPOINT4.md), verify the current date and time, inspect saved statuses, then ask Shashank which outstanding work to resume if priorities have changed. CBRL's earnings 8-K was accepted Dec. 2 at 7:28:56 a.m. ET; its 24-hour deadline is **Dec. 3 at 7:28:56 a.m. ET**. The Checkpoint 4 submission deadline is **Dec. 3 at 11:59 p.m. ET**. Do not claim a late commit was timely.

## What exists

- [Updated product manual and tables](CHECKPOINT_4_PRODUCT_MANUAL_REVISED_DRAFT.md): a team-review draft, with a provisional ADI neutral/no-new-trade view and decision rationale. It is not a team-approved recommendation. It retains the three contribution placeholders and human-audit blanks.
- [CBRL 41-item source audit](CBRL_41_ITEM_SOURCE_AUDIT.md): AI-assisted, not human sign-off. It identifies a mistaken Q1 2027 sale-and-leaseback claim; the filing says Q4 fiscal 2026.
- [Spin-off source review](spinoff_review/UPDATED_SOURCE_REVIEW.md), [same-snapshot results](spinoff_review/updated_comparison.json), and [fictional rank-reversal demo](spinoff_review/synthetic_factor_demo.json). Vylor and MSG Rangers each preserve 20 nonzero equity-award points when market-cap weight is zero, but both remain unranked because actual inputs are incomplete. The fictional reversal is a code example, not real investment evidence.
- User-owned GitHub branch `checkpoint4-progress-20261201` includes a [desk review candidate](team_desk_candidate/README.md), copied from the team branch at `aa200e5` with proposed patches; 147 focused tests passed. It is not an approved team merge and no current-week live report has passed. The clean clone originally failed its context guard; after patching, a full run encountered Purdue HTTP 500. A genuine teammate-operated README run has not occurred.
- The team repository was checked Dec. 2: this GitHub account has read but not push access. Shashank authorized pushing to his own repository instead. Do not claim work has been merged into the team repository.

## Live report status

No verified current-week report or worksheet has been committed. CBRL's completed 16:37 run was NEEDS_REVIEW: 69 correct, 71 unsupported and 3 wrong numeric annotations; the Manager also flagged annual-versus-quarterly EPS ambiguity. The user requested a stop, so CBRL's newer local retry folder `WEEK_7/team-desk-current/runs/live/CBRL_2026-12-02_16-48-11_857268-0500_dd5587eb5e` was interrupted before final `status.json`, final Manager review, verifier, or worksheet. The clean-clone patched retry `WEEK_7/fresh-readme-check/runs/live/CBRL_2026-12-02_16-49-31_613943-0500_2b95d19559` had already encountered an HTTP 500 and was also stopped. Keep both as incomplete diagnostics. Marvell's 24-hour window expired Dec. 2 at 4:06:11 p.m. ET, with no passing report.

The CBRL 10-Q used by runs was accepted Dec. 2 at 9:47:38 a.m. ET, after the 8-K; disclose actual information cutoffs. A dated Dec. 1 price of $76.70 was supplied from LSEG; the desk itself treats it as user input, not independently verified date/source. Private raw LSEG responses and all keys stay local.

## What team members need to do and check

1. **Team lead / repository owner:** Review the proposed desk candidate and patch, decide which code to integrate, and provide the team's actual repository permalink for submission. Do not copy a failing run as a verified result.
2. **A teammate who did not author the README:** Follow setup from a fresh clone with their own locally configured key. Record date, exact commands, help needed, result and saved run. A successful local AI-assisted test does not replace this demonstration.
3. **Team desk owner:** If still within the CBRL window, fix source/period/number issues, rerun with a properly dated reference price, and require Manager, verifier, worksheet and hook to pass. Save the SEC acceptance time, actual GitHub commit and push times, report permalink and worksheet. If time has passed, record it as late; do not backdate.
4. **Client/recommendation owner and team:** Independently review the ADI inputs, $378.75 dated reference, $36.81–$44.18 practice worksheet range, annual/quarter definitions, business drivers and limits. Decide and record the team's actual recommendation and a specific condition that would change it. The draft's neutral stance is only a proposal.
5. **Spin-off feature owner:** Reconcile Vylor and MSG Rangers shares at separation, group economic ownership across MSGR share classes, and conflicting Class B ratio wording. Complete only source-supported factor inputs; replay the same real snapshot with and without market-cap weight and report scores/ranks honestly. Do not treat the synthetic reversal as a real-company result.
6. **Each member:** Write and review their own contribution paragraph; do not attribute Hermione's timely November 24 ADI run to Shashank.
7. **Named human reviewers:** Independently check selected live-report claims, calculations, sources, periods and units, then fill actual names and marks. AI-assisted reviews and blank worksheets are not completed human audits.
8. **Team lead:** Review the manual, tables, client decision and evidence; check the live demo and then submit one team repository permalink in Brightspace by the checkpoint deadline. Confirm the submission receipt.

**Security:** Never print, commit or upload `.env`, API keys, private raw LSEG data or virtual environments. Preserve original reports and do not bypass verification guards.
