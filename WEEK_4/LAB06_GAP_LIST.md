# Lab 06 seeker: gap list

Checked against the original seeker request. A gap is not complete until its behavior is verified.

1. **EDGAR discovery and filing evidence:** Connect full index scanning to Form 10 filing folders, amendments, CERTs, distribution 8-Ks, and parent filings. Establish facts with filing and section, preserve missing or conflicting facts, and distinguish planned from completed distributions. Test non-spinoff exclusions and the later-filing exception. Avoid silently treating limited lookback as a complete universe.
2. **Prices and other data:** Connect the existing LSEG closes reader, establish regular-way status, and obtain dated market values and analyst-coverage data from authorized sources. WRDS account and dataset access remain unverified. The LSEG session returned a historical close, but the exchange comparison is pending.
3. **Factors and ranking:** User selected three measures and a 90-calendar-day window. Remaining directions, weights, thresholds, and measurement periods require the user's decisions. Missing data must not become zero. Test same-input zero-weight changes.
4. **Report and page:** Connect discovery, registry, prices and ranking to a timestamped report with three dates, ranked rows and factor points, watch list, sourced dropped list, limitations, and required final line. Add start-date input and report output to the existing page.
5. **Complete tests and run:** Test every rule using made-up data, run the full suite, run the live seeker from about one year back, check the output, and perform the zero-weight rerun using the same inputs and data snapshot. The existing component tests are not an end-to-end validation.

**Separate-chat item selected:** Item 1. Ask Antigravity to independently inspect the current code and original prompt, then identify concrete EDGAR discovery and extraction gaps. Keep the response as a review; do not change the factor choices, `.env`, or the source code in that chat.

**Claude review observed:** A separate read-only Claude Code session completed while the SEC scan was running. It reported that filing-to-registry population, parent 8-K reads, exclusion decisions, and live price integration are missing; the current filing-date index cutoff can miss older registrations. It also flagged future-dated names disappearing from the prototype report and insufficient SEC retries. Claude stated it did not run tests or inspect test files. These findings are a review, not proof that the suggested fixes were applied. The requested Antigravity review remains unverified.

## Request to paste into the separate agent chat

```text
Review gap 1 in WEEK_4/LAB06_GAP_LIST.md for the Lab 06 spinoff seeker. Compare the original request in PROMPT_LIBRARY/LAB06_SPINOFF_SEEKER_RECONSTRUCTED_PROMPT.md against the code in WEEK_4/spinoff-seeker/. Identify specific gaps in SEC index discovery, filing-folder retrieval, fact extraction, evidence and dates, exclusion rules, and parent-filing lookup. Identify relevant files, give concrete test cases and a prioritized fix list. This is a read-only review: do not modify files, run live data requests, read .env, choose factors, or claim an end-to-end seeker exists.
```
