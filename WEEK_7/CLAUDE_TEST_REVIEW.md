I could not open the repo in this session, so I have no line numbers. The paste has none either. I give the file, the class and the test name instead. I take the first file to be `test_equity_desk.py`, because the second file imports `fixture` from it. I do not know the name of the second file. All new tests below should use made-up fixtures. None of them needs a change to real filing evidence.

## Units

**What is covered:**
- `test_exact_tag_period_unit_and_accession` (verifier tests) rejects a unit of `shares`.
- `fixture()` uses the unit named in `desk.CONCEPTS`.

**Gaps:**
1. `FactTests` never feeds a fact under the wrong unit key to `choose_tag` or `extract_facts`. Examples are revenue only under `EUR`, or EPS only under `USD` instead of `USD/shares`. Add a test that expects `None` or a `ValueError`, not a silent pick.
2. Scale is never tested. The fixture uses `120` as the full USD value. `test_line_allows_spacing_and_accounting_negative` accepts the quote `$ 120 million` for the value `120`. A real XBRL value would be `120000000`. The test does not show whether the verifier treats "120 million" and `120000000` as the same number. If it does, the test should say so. If it does not, this is a real hole.
3. No test mixes units in one ratio. `ratio()` uses USD inputs only. Add a case that divides `USD` by `USD/shares` and expect `unsupported`.
4. `test_arithmetic_and_current_debt` calls `calculate(..., 60)` with a plain `60`. Nothing states that the price is in USD. Ratio units (percent against fraction) are checked only through the numbers 20 and .5.

## Missing debt

**What is covered:**
- `test_missing_is_not_zero_and_nonpositive_eps_has_no_pe` deletes `LongTermDebtCurrent` and expects `None`.
- `test_total_long_term_debt_does_not_double_count_current` covers the total-debt tag.

**Gaps:**
1. Nobody tests a missing `LongTermDebtNoncurrent` while the current part is present. The expected result is `None`, not 10/60. This is the more dangerous case.
2. Nobody tests both debt tags missing. Does "no debt reported" mean zero or unknown? The code has no stated rule, and the tests do not state one either.
3. A reported value of `0` is not tested against an absent tag. The test name says "missing is not zero". Only the absent case is checked.
4. The debt date can differ from the equity date, and no test covers it. `test_aligns_dates_not_comparative_fy_and_excludes_quarters` covers only operating income.
5. Equity of zero or less is not tested for `debt_to_equity`. `test_zero_denominator_and_missing_prior` covers revenue only.
6. The tests check `value is None` and nothing else. They do not check that `arithmetic` or a reason field says why the value is missing.
7. No verifier test uses a missing-debt record. Add a report that prints `0` or a made-up number for missing debt and expect `unsupported`. Add one that prints "not reported" and expect no false mark.

## Citations

**What is covered:** This is the strongest area. The tests check tag, period, unit, accession, quote text and line number. They also check a forged quote, the adjacent line, duplicate IDs, an uncited number, a changed visible number and the older explicit-fact format.

**Gaps:**
1. Line citations vary only `line` and `quote`. Nobody varies `filing` or `period_end` for `kind: line` (`test_line_allows_spacing...`). Only the seeded EPS test changes a period.
2. Nobody tests a line number that is out of range, zero or negative. Nobody tests a `document` name that has no saved file.
3. I cannot see the quote match code. If it matches by substring, `120` could match `$1,200 million`. Add a test with that quote and expect `wrong` or `unsupported`.
4. Nobody tests thousands separators, percent signs or negative values with a minus sign in `report_numbers`. The only parse test uses `120` and `77`.
5. A 10-K/A accession is not tested. `test_restated_comparative_uses_latest_filing` checks the value `9` but not the `accn` or `filed` of the cited row.
6. `verification_facts.json` hard-codes the release accession `0000000001-26-000003`. No test links it to what `index_details` finds.
7. No test cites a peer. `step5` is run with `peers=[]`. This may be outside Checkpoint 1.

## Manager revision

I found no test for this in either file. No test mentions a manager, a revision or a second draft. These are the closest items:
- `test_changed_visible_number_is_checked_instead_of_hidden_annotation` simulates an edit after annotation.
- `test_rerun_refuses_to_overwrite_existing_verification` blocks a second run in the same folder.

**Gaps:**
1. Nothing covers the full path: a manager requests a change, the analyst revises, and the verifier checks the revised report again. The rerun test suggests a revision needs a new folder or an explicit step. No test shows which one.
2. `test_only_thesis_is_skipped_deciding_number_is_checked` skips every number inside `advisor-thesis` markers. A revision could put a changed number inside those markers and the verifier would skip it. Test what happens when a revision moves a number into or out of the thesis block.
3. `test_verifier_context_contains_only_three_allowed_inputs` is a good model. Add a manager note file and check it never enters the packet.
4. No test shows that a revision keeps its source markers. No test checks a limit on revision rounds.

## Uncertainties

- I cannot see `equity_desk.py` or `desk_verifier.py`. Some gaps may already be handled in code that the tests do not reach.
- I infer from the test values that `debt_to_equity` = 0.5 means (20 + 10) / 60. I did not check the `CONCEPTS` order.
- I do not know if "manager revision" exists in the code yet. If it does not, gap 1 of that section is a missing feature, not a missing test.
- In `test_zero_denominator_and_missing_prior`, I am not sure why return on equity is `None`. Zero revenue is not an equity input. The cause may be the missing prior period.
