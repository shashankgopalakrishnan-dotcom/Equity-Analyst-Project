I read the diff only. I did not run the code or the tests. I could not see `quote_token_span`, `period()`, `self.calendars` or `check_claim`, so some findings depend on those. I mark those as "verify".

## Likely bugs, most serious first

**1. `period_binding.text_period` (paired percentages): the wrong list can bind to the years.**
- The gap `[^.;]{0,220}?` lets the first percentage list pair with a later "during fiscal … respectively" phrase.
- Example: "X was 5%, 4% of revenue; margins were 3%, 2% during fiscal 2023, 2022, respectively". The match takes `5%, 4%` as the values. `finditer` does not overlap, so it never tests `3%, 2%`.
- Result: `5%` resolves to fiscal 2023 with method `paired percentages`. This is a wrong period on a real number.
- Fix: require the values list to sit directly before the years phrase. Or pick the closest list, and reject the match if the gap holds another `%` token.

**2. `period_binding` (`Comparison of Fiscal Years ended …` header): it infers dates for years the text does not state.**
- One month and day is copied to every year in the list. This is wrong for 52/53-week companies. Their year-end date moves each year, for example the last Saturday of September.
- Example: "September 28, 2024, 2023 and 2022" gives 2023-09-28 and 2022-09-28. Both are made up.
- The new comment says "never infer a missing fiscal-year calendar", but this code does exactly that.
- Fix: accept the header only if the filing says the year-end is fixed. Otherwise leave the earlier years unresolved.

**3. `period_binding` table branches: uncaught `ValueError`.**
- `DATE` now accepts `\d{1,2}/\d{1,2}/\d{2,4}`. That includes 3-digit years such as `3/31/202`, and invalid values such as `13/45/2024`.
- `date_value(c)` in the "first quarter ended" branch is not guarded, so it raises and may crash the resolver.
- The "three months ended" branch has the same problem with unusual month words such as "Sept".
- Fix: wrap both calls and return `unresolved(...)`.

**4. `quarterly_evidence.sequential_quarters`: weaker provenance than the other two parsers.**
- Diluted EPS comes from the statement row alone. It is not checked against `matches['diluted_eps']`. `slash_quarter` and `shared_month_quarter` both check it. The anchor check here covers revenue only.
- The "previous quarter" column is only required to satisfy `ds[0] > ds[1] > ds[2]`. No check says it is about one quarter before `ds[0]`. This does not change the output today, because only columns 0 and 2 are used. It does make the name "sequential" untrue.
- The same gap exists in the new `period_binding` branch for `count==5`.

**5. `quarterly_evidence.slash_quarter`: anchor checks are not tied to a period, and one is too strict.**
- The EPS and revenue anchors are matched by value only. They are not tied to "first quarter" or the current column. A prior-year or year-to-date figure that happens to match would confirm the current value.
- The EPS regex ends with `(?![\d.])`. A sentence that ends "were $0.30." fails, because the period is rejected. This fails closed, but it is a false negative.
- A negative EPS (`-0.30`) can never match "were $(0.30)". This also fails closed.

**6. `quarterly_evidence.shared_month_quarter`: a subtotal may be labelled as total revenue.**
- "Total service revenues and vehicle sales" becomes "latest total revenue".
- The only guard is that no row matching `total revenue(s) |` exists in the statement. A statement that has other revenue lines under a different label, such as "Net revenues", would pass.
- Condition: this matters only for statements built that way. Verify against the filings you target.

**7. `research_roles.exact_source_presentation` and `split_wrapped_source_quote`: the sign and unit guard looks only at the adjacent character.**
- It checks for `(`, `-`, `−` before the span and `)`, `%` after it. In EDGAR tables the `%` is often in the next cell, as in `12 | %`. `lstrip()` then sees `|`, so the guard passes. A model quote of `12` is rewritten as valid and the `%` is lost.
- `\u200b` is not whitespace in Python, so `(\u200b1,234` also gets past the guard.
- En-dash and em-dash minus signs are not in the guard list.
- Fix: strip pipes and zero-width characters before testing the neighbours.
- Verify: the docstring says "unique". The non-table path depends on `quote_token_span` returning only one match. I could not confirm that.
- Verify: `split_wrapped_source_quote` adds `source_id`s for lines L+1 and L+2. Confirm that `check_claim` tests these against `allowed`.

**8. `remove_redundant_nonratio_calculation_ids`: it contradicts its own docstring and can crash.**
- "Leave errors visible" does not fit with the code, which removes IDs whose kind is `missing`.
- `key.startswith` raises if the model returns a non-string ID.
- It also adds `calculation_ids: []` to claims that had no such key.

**9. `team_runtime` / `source_table_context`: packing edge cases.**
- If the original packet has no `expected_output`, the round-trip check fails. `pack` adds the key and `unpack` leaves `{}`. This raises a hard `ValueError` instead of falling back.
- The v2 `_model_input` audit uses the same filename as v1, so the v1 file is overwritten. The v1 token count is not recorded.
- When the original packet fits, no `_model_input` audit is written. The audit trail is inconsistent.
- The round trip proves the structure can be restored. It does not prove the model reads positional rows correctly. Test this with a live call.

## Low severity
- `values()`: the new regex rejects `(-5)` after `−` is turned into `-`. The old regex accepted it. Mixed sign and parentheses are rare.
- `quarter_records`: when no candidate row exists, the final error comes from `slash_quarter`. The original message, "No unique total-revenue row beside the saved Step 6 anchor", is lost.
- `text_period`: `TOKEN` takes a trailing comma (`2023,`), so the span of a non-final year token will not equal `year.span()`. Only year-token binding is affected. Verify.
- `section_ranges`: `i\s*t\s*e\s*m` also matches "I tem"-style text at the start of a line. Low risk.

## Not seen as bugs
The `0.51` and `0.11` revenue-percentage tolerances, the 350–380 day window and the hard-coded units all follow their header checks. Failures there close safely.
