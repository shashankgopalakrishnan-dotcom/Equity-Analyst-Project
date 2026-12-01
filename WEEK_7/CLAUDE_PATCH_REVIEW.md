# Review: financial-research desk patch

I read the diff only. I could not read the helper functions it calls (`quote_token_span`, `direct_quote_matches`, `STATEMENT`, `YEAR`, `date_value`, `numeric`). I did not run tests. Where a finding depends on one of those helpers, I say so.

## Blocking

**1. The GAAP check is weak. `quarterly_evidence.py`, `shared_month_quarter`**
- The `adjusted|non-gaap` test looks at only 3 lines: `statement-1` to `statement+1`. A title such as "Adjusted" on `statement+2` passes.
- The EPS row search covers `range(revenue_line+1, len(lines))`, which is the whole rest of the release. If the income statement has no row that starts with "Diluted net income per share", a later reconciliation table can supply the one row that matches. The code then labels it "GAAP as reported; not adjusted." That text is hard-coded.
- The narrative regex does not exclude "non-GAAP diluted earnings per share … $X compared to $Y". If the adjusted and GAAP values are equal, the cross-check cannot tell them apart.
- **Fix:**
  - Reject `adjusted|non-?gaap|pro forma|as adjusted` anywhere in `lines[statement-3:revenue_line]`.
  - Search for the EPS row only between `revenue_line` and the next table break (a blank line, or a line that is not a table row).
  - Require the narrative sentence to say GAAP, or to have no `adjusted|non-gaap` before the match. Use a negative look-behind.
  - Only set `basis` to GAAP after these checks pass.

**2. `values()` still crashes on `(-5)`. `quarterly_evidence.py`**
- The new regex `\(-?\d…\)` accepts `(-5)`. The next line builds `'-'+'-5'` = `--5`, and `Decimal` raises `InvalidOperation`.
- A footnote marker such as `(1)` becomes the value −1. It shifts the columns.
- **Fix:**
  - Use `\(\d+(?:\.\d+)?\)` for the parenthesis form.
  - Ignore cells that match `\(\d\)` when they come right after a label cell. Better, drop footnote markers before parsing.

**3. Columns are not checked against the reported % change. `shared_month_quarter`**
- `values()` drops blank cells, `—`, `NM` and any `12%` cell that is not split into `12 | %`. Two outcomes follow:
  - The row often gives 2 values, so `len(revenue)!=3` fails. This is a safe false negative.
  - A blank prior-year cell plus a numeric change cell gives `[current, change]`, which looks like 2 periods. For EPS, the narrative check catches this. For revenue, nothing catches it.
- **Fix:** Check that `revenue[2]` is within 0.5 points of `(revenue[0]/revenue[1]-1)*100`. Reject the row if it is not. This checks the alignment and the change column in one step.

**4. The alternate revenue row is issuer-specific and can be a subtotal. `quarter_records`**
- The regex `total service revenues and vehicle sales` is hard-coded.
- The branch runs when `candidates` has 0 items or more than 1. With more than 1, the code skips the ambiguity check.
- If a separate `Total revenues` row exists in the statement, the alternate row is a subtotal. The code still labels it as revenue.
- **Fix:**
  - Run the branch only when `candidates` is empty.
  - Reject it if any `^\s*total\s+revenues?\s*\|` row exists between `statement` and the end of the table.
  - Move the allowed labels into a named constant.

**5. The quote repair does not enforce uniqueness. `research_roles.py`, `exact_source_presentation`**
- The docstring says "unique". The code only checks that `exact` is a substring of `original`. It does not count matches. That depends on `quote_token_span`, which I did not read.
- Failure case: the source line is `Diluted … | $ 0.30 | $ 0.30`. The model quotes `$0.30`. The code picks the first span. The later column binding in `period_binding` then points to the wrong column.
- A second failure case: if the span expands to token boundaries, `1,200` can become `(1,200)`. The sign changes without notice. This happens only if `quote_token_span` expands spans. I do not know whether it does.
- **Fix:**
  - Count all normalized occurrences. Accept only when the count is exactly 1.
  - Require the quote to have at least 2 tokens, or a label token plus a number.
  - Require that the numeric tokens (sign, parentheses, `%`, `$`) are the same in `quoted` and `exact`.
  - Re-run the claim check after the repair. Today the claim text is not re-checked.

**6. The "lossless" check is not strict. `source_table_context.py` and `team_runtime.py`**
- Pack and verify both use Python `==`. In Python, `0 == False`, `1 == True` and `1 == 1.0`. A shared field can change type, and `unpack(packed) != packet` still returns `False`.
- If the packet has no `expected_output`, pack adds it and unpack leaves `{}`. The equality check then fails and the whole research call fails.
- If `expected_output` is not a dict, `setdefault(...)[...]` raises `TypeError`.
- **Fix:**
  - Group and verify with a canonical form: `json.dumps(x, sort_keys=True, default=str)`, or a type-aware compare.
  - In unpack, restore the original state: if pack created `expected_output`, remove it.
  - Check `isinstance(..., dict)` before you use it.

## Should fix

**7. Packing hoists the period and basis fields.** The data is lossless, but the model reads less well. `period_end`, `duration`, `basis`, `unit` and `column` move to `shared_fields`, away from each row. The model may then drop the period or the GAAP label when it writes a claim. I did not measure this. It is a risk I expect. **Fix:** hoist only provenance fields (`document`, `filing`, `kind`). Keep the binding fields on every row.

**8. `period_binding.py` look-back.** The 3-line search for "three months ended" can reach the heading of the table above. It also ignores a conflicting "six/nine/twelve months ended" in the same window. **Fix:** stop the search at a blank line or at the previous table's last row. Reject the table if a longer-duration heading is in the window. Also, `date_value` may raise on an invalid date such as `February 29, 2025`. Wrap it, and return `unresolved`.

**9. Hard-coded units.** `'USD thousands'` and `'USD/share'` ignore the `currency` argument of `quarter_records`. A non-USD filing is mislabeled. **Fix:** build the unit from `currency`, or reject non-USD.

**10. Duplicate anchors.** `eps_anchors` and `anchors` can hold the same line twice. Then `len(...)!=1` fails. **Fix:** use `sorted(set(...))`.

**11. Overwritten audit file.** `research_quote_presentation_{initial|repair}.json` is overwritten on each repair round. Add the attempt number to the name.

**12. Synthetic ratio quote.** The growth record `quote` is "Comparable prior-year quarter revenue growth: …". That is not source text. Confirm the quote-integrity check exempts `kind=='ratio'` and does not let a model cite it as a source quote.

**13. Wide scan windows.** `statement` is the nearest earlier heading with no distance limit. Limit `revenue_line - statement` to about 15 lines. Remove the `date` import if nothing uses it (the diff shows no use).

**14. `section_ranges`.** The `i\s*t\s*e\s*m` pattern is low risk. Test it against a table of contents that repeats each heading.

## Tests to add

1. Row `| Revenue | (-5) | 10 | NM |` raises no `InvalidOperation`.
2. Row with a blank prior-year cell and a numeric change cell is rejected.
3. Revenue change column that does not match `(a/b-1)*100` within 0.5 points is rejected.
4. Statement with both `Total revenues` and `Total service revenues and vehicle sales` is rejected.
5. Release where only a non-GAAP reconciliation has "Diluted net income per share" is rejected.
6. Narrative with GAAP and non-GAAP EPS in one line, with equal numbers, is rejected, or is accepted only on the GAAP sentence.
7. Repeated `$ 0.30 | $ 0.30` with a bare-number model quote gives no repair.
8. Packing with `True`/`1`/`1.0` values gives a loud failure. A packet with no `expected_output` round-trips.
9. Table directly under another table's "three months ended" heading, with a "twelve months ended" heading in the window, stays `unresolved`.
