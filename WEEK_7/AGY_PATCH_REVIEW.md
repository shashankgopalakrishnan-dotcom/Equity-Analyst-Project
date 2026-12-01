No tools were run and no files were read. Below is the review of the patch across the 4 requested areas, followed by the open uncertainties and a short fix plan.

---

### 1. Period Binding Issues

1. **Stale heading bleed across tables (`period_binding.py`, `PeriodResolver`)**
   - The loop `for j in range(index-1, max(-1, index-4), -1)` searches up to 3 lines above the year row for `three months ended <Month> <Day>`.
   - It does not stop at blank lines, table boundaries, or other period headings (`Six Months Ended`, `Nine Months Ended`, `Year Ended`).
   - If `index-1` says `Six Months Ended June 30` and `index-3` says `Three Months Ended March 31`, the loop skips `index-1` and binds `March 31` (`3` months) to the 6-month table.

2. **Wrong column count when `% change` is `NM` or blank (`period_binding.py`)**
   - The check `if count!=3 or column>=2` requires `count == 3` in the data row.
   - If a row has `NM`, `—`, or an empty cell in the `% change` column, `count` is likely `2` instead of `3`, so valid numbers in columns `0` and `1` become `unresolved`. (Exact definition of `count` and `column` is **uncertain** because lines 1–139 are outside the diff.)

3. **Left-to-right year order assumption (`period_binding.py`, `quarterly_evidence.py`)**
   - Both `350 <= (dates[0]-dates[1]).days <= 380` and `350 <= (current-prior).days <= 380` require column `0` to be the newer year and column `1` to be the older year.
   - If a filing orders columns as `2024 | 2025 | % Change`, the difference is `-365` or `-366` days and both paths reject the table.

4. **Year-column order is not checked against pipe cells (`quarterly_evidence.py`, `shared_month_quarter`)**
   - `years` uses `re.findall(r'\b20\d{2}\b', s)` on any header line matching `%\s*change`.
   - It does not check pipe-separated column positions (`cells[:2]`), unlike `period_binding.py`.
   - If a table puts `% Change` in column `0` or `1` (for example, `| % Change | 2025 | 2024 |`), `len(years[0][1]) == 2` and `len(revenue) == 3` both pass, and `% Change` is silently stored as `revenue[0]` (`a`) or `revenue[1]` (`b`).
   - Any stray `20xx` year inside a `% change` header footnote can also satisfy or break `len(years[0][1]) != 2`.

---

### 2. Financial Correctness Issues

1. **`%` sign breaks `values(line)` on `% change` columns (`quarterly_evidence.py`)**
   - `values(line)` strips `$`, `,`, and replaces `−` with `-`, then checks `r'(?:-?\d+(?:\.\d+)?|\(-?\d+(?:\.\d+)?\))'`.
   - It does not strip `%`.
   - When a `% change` cell contains `12.5%` or `(3.2)%`, `values(lines[revenue_line])` drops that cell, returns `2` numbers, and triggers `len(revenue) != 3`.

2. **Double-negative crash in `values(line)` (`quarterly_evidence.py`)**
   - The regex allows `-?` inside parentheses: `\(-?\d+(?:\.\d+)?\)`.
   - For an input like `(-5)`, `'-' + cell[1:-1]` builds `'--5'`, which causes `Decimal('--5')` to raise `InvalidOperation`.

3. **Unbounded search for diluted EPS (`quarterly_evidence.py`, `shared_month_quarter`)**
   - `eps_lines` scans `range(revenue_line+1, len(lines))` to the end of the file with no statement-end or table-end boundary.
   - If the GAAP income statement uses a slightly different row label (for example, `Diluted net loss per share` or `...attributable to common stockholders`), `eps_lines` can skip it and match a `Diluted net income per share |` row from a later table in the document.

4. **Narrow Non-GAAP / unit / currency checks (`quarterly_evidence.py`, `shared_month_quarter`)**
   - Non-GAAP check `r'adjusted|non.?gaap'` only inspects 3 lines (`statement-1` to `statement+1`). It misses `pro forma`, `segment`, `supplemental`, `constant currency`, and any `Non-GAAP` label between `statement+2` and `revenue_line`.
   - `unit` only matches `r'in\s+thousands.*except\s+per\s+share'`, ignores `quarter_records`'s `currency` parameter, and hardcodes `'USD thousands'` and `'USD/share'`. Non-USD filings with that English unit phrase will be labeled as `USD`.
   - Negative EPS (`$(0.15)` or `-$0.15`) and `diluted net income per share` wording in the narrative fail the `quoted` regex (`diluted\s+earnings\s+per\s+share.*?\$\s*(\d+(?:\.\d+)?)`).
   - Because `.*?` can cross text on the narrative line, a line with `"diluted earnings per share ..."` followed later by a Non-GAAP comparison `"$X compared to $Y"` could match the Non-GAAP numbers (though `quoted == eps[:2]` blocks a mismatch unless the table EPS matches too).

5. **Overfit and inconsistent `alternative` fallback (`quarterly_evidence.py`, `quarter_records`)**
   - `alternative` hardcodes one issuer-specific row label (`total service revenues and vehicle sales`).
   - Standard `total revenues` tables with a shared month/day header (`len(candidates) == 1`) never reach `shared_month_quarter`.
   - Unlike `candidates`, `alternative` does not check the `a-5 .. a+5` line window around anchors, and uses a list instead of a set (so duplicate anchors for one line make `len(alternative) > 1` and fail).

---

### 3. Source Integrity Issues

1. **`exact_source_presentation` does not enforce presentation-only equivalence (`research_roles.py`)**
   - `exact_source_presentation` calls `quote_token_span(original, quoted, 0, len(quoted))`, slices `exact = original[span[0]:span[1]]`, and checks `direct_quote_matches(exact, original)`.
   - Because `exact` is already a substring of `original`, `direct_quote_matches(exact, original)` does not check that `exact` differs from `quoted` only by whitespace or hyphens.
   - Whether `quote_token_span` rejects ambiguous multi-occurrence matches and restricts changes to whitespace/hyphens is **uncertain** because `quote_token_span` and `direct_quote_matches` are outside the diff.

2. **In-place mutation and overwritten audit file (`research_roles.py`, `StrategyManager`)**
   - `citation['quote'] = exact` mutates `output` in place. Whether the full raw model response was already saved inside `self.calls.call` before mutation is **uncertain**.
   - `suffix = 'repair' if feedback else 'initial'` overwrites `research_quote_presentation_repair.json` if more than 1 repair turn runs. (Maximum repair rounds are **uncertain**.)

3. **Context reshaping risk (`team_runtime.py`, `source_table_context.py`)**
   - Moving fields such as `document`, `filing`, `kind`, or `period_end` out of each record into `shared_fields` relies on the model reading `shared_fields` accurately across large inputs.
   - Python equality `==` in `shared_fields` (`1 == True`, `0 == False`, `1 == 1.0`) can collapse distinct JSON types without failing the `!=` round-trip check.

---

### 4. Failure Modes

1. **`unpack_source_tables(packed) != packet` false failure (`source_table_context.py`, `team_runtime.py`)**
   - `pack_source_tables` runs `packed.setdefault('expected_output', {})['source_record_table_rules'] = RULE`.
   - If `packet` had no `'expected_output'` key, `unpack_source_tables` pops `'source_record_table_rules'` and leaves `'expected_output': {}`.
   - Then `unpack_source_tables(packed) != packet` evaluates to `True` and raises `ValueError('Source table packing did not preserve the original packet.')`.
   - `pack_source_tables` also raises `AttributeError` if `packet.get('context')` is `None`, and `unpack_source_tables` raises `KeyError` if `'expected_output'` is absent.

2. **Uncaught `ValueError` in `PeriodResolver` (`period_binding.py`)**
   - `date_value(f'{heading[1]} {heading[2]}, {year}')` can raise `ValueError` on invalid dates (for example, `February 29` in a non-leap year or a non-month word matching `[A-Za-z]+`).
   - This branch does not catch `ValueError` to return `unresolved(...)`. (Whether callers catch it is **uncertain**.)

3. **Uncertain if `packed` is actually sent to the model (`team_runtime.py`, `SingleCalls`)**
   - When `role == RESEARCH and not budget['fits']`, the code builds `body` from `packed`.
   - Whether lines after line 129 send `body` or rebuild the request from `packet` is **uncertain** because those lines are outside the diff.

4. **Limited token savings from `pack_source_tables` (`source_table_context.py`)**
   - Packing only compresses top-level lists in `packet['context']`, not nested lists (such as `period_evidence` or `inputs`), and adds `RULE` text. On quote-heavy packets, `budget['fits']` can still be `False` and raise `RuntimeError`.

---

### 5. Uncertain Items (Code Outside the Diff)

- `period_binding.py` (lines 1–139): exact definitions of `count`, `column`, `span`, `YEAR`, `DATE`, `period()`, `date_value()`, and whether callers catch `ValueError`.
- `quarterly_evidence.py`: definitions of `STATEMENT`, `QUARTER_IDS`, `original_anchor`, `arithmetic`, `numeric`, and how `quarter_records` handles `candidates` after line 118.
- `research_roles.py` / `quote_matching.py`: implementations of `quote_token_span`, `direct_quote_matches`, `self.calls.call`, and the number of repair iterations.
- `team_runtime.py`: lines after 129 in `SingleCalls` (whether `body` or `packet` is sent) and `request_parameters` / `request_budget` behavior.

---

### 6. Recommended Fix Plan

1. **Fix `period_binding.py`**: Stop the `heading` loop at blank lines or non-3-month period headers; handle `ValueError` from `date_value` by returning `unresolved`; verify how `count` behaves when `% change` is `NM` or blank; support `prior | current | % change` order if needed.
2. **Fix `quarterly_evidence.py`**:
   - Fix `values(line)` to reject `(-5)` and decide how `%` values in `% change` are parsed or checked by column position.
   - Parse `year_line` by pipe cells (checking `% change` column index) instead of flat `re.findall`.
   - Bound `eps_lines` to the current income statement (stop at blank lines, next statement header, or reconciliation headers).
   - Check `currency == 'USD'`, widen Non-GAAP/pro-forma checks across all `headers`, and replace the single-company `alternative` check with a general shared-month fallback using a set over the `a-5..a+5` window.
3. **Fix `research_roles.py`**: Verify `exact` differs from `quoted` only by whitespace/hyphen normalization (and is unique in `original`), save the raw model response before mutation, and keep per-attempt audit logs instead of overwriting `research_quote_presentation_repair.json`.
4. **Fix `source_table_context.py` and `team_runtime.py`**: Restore exact absence of `'expected_output'` during `unpack_source_tables`, guard `context is None`, use type-strict equality (`type(a) is type(b) and a == b`) for `shared_fields`, and confirm `SingleCalls` sends `body` (not `packet`).
