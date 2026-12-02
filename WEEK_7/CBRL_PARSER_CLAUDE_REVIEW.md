# Review: EPS and revenue extraction, period binding

I did not run anything, and I did not see the code around the diff. Where a point depends on unseen code, I say "check".

## Summary

The direction is good. Most new paths fail closed: they raise or return `unresolved` when evidence is unclear. The main risks are:

- A GAAP check that also matches non-GAAP text.
- A revenue anchor that is checked for existence only.
- Date parsing that can crash instead of returning `unresolved`.
- Adjusted-row filtering that is easy to bypass.

## Cases where a wrong value can be accepted

1. **`slash_quarter` EPS check matches non-GAAP text.**
   - The pattern `GAAP\s+earnings\s+per\s+diluted\s+share\s+were\s+\$…` also matches inside "non-GAAP earnings per diluted share were $…".
   - Add a lookbehind such as `(?<!non-)(?<!non )`, or reject lines that contain `non.?gaap`. `shared_month_quarter` already does this.
   - The same pattern has no `(?!\d)` after the number. A table value of `0.1` would match `$0.12`. Add `(?!\d)`.

2. **`slash_quarter` revenue anchor is not tied to the chosen row.**
   - The code only checks that `revenue_anchors` is not empty.
   - This path runs whenever no "Total revenues" row is within ±5 lines of the anchor. It then searches the whole document for one candidate.
   - If the saved anchor points to a different table, the code can use an unrelated statement.
   - Require the anchor value or line to match the chosen row. At minimum, require the anchor to be inside `[start, stop)`.

3. **Alias row "Total service revenues and vehicle sales" is treated as total revenue.**
   - The guard that rejects a separate "Total revenues" row helps.
   - It only looks inside `lines[statement:stop]`. A subtotal can still pass if the real total is outside that window or has a different label.
   - Check: does a later "Total revenues" or "Total net revenues" row ever exist in the same table?

4. **`STATEMENT` is now broader.**
   - It now matches "consolidated income statement".
   - The main path takes the last match before the revenue row as the statement heading. A heading such as "Reconciliation of consolidated income statement…" can now become that heading.
   - Check that the main path still rejects adjusted, pro forma and supplemental headings. `shared_month_quarter` has this check; the main path may not.

5. **`equity_desk.py` adjusted-row guard is easy to bypass.**
   - The `-100` score is dead code. The later filter removes the same rows. Keep one of them.
   - The regex is anchored at line start. It allows two leading pipes (`| · |`) but not one pipe. A row such as `| Adjusted diluted EPS | 1.20 |` is not caught.
   - "Diluted EPS (non-GAAP)", "Diluted EPS, adjusted" and "Core EPS" are not caught.
   - A non-breaking hyphen (U+2011) or en dash in "non‑GAAP" fails `non[ -]?GAAP`. The line then gets the `+30` GAAP bonus. This is the reverse of the intended effect. Normalize Unicode dashes first.
   - A generic row such as "Diluted earnings per share" inside a non-GAAP table can still win. The comment says this case is the target, but the fix checks only the row's own text. Look at the nearby heading lines in `context` for "reconciliation" or "non-GAAP".
   - Revenue has no equivalent guard in `equity_desk.py` (adjusted, non-GAAP, pro forma, "organic" revenue).

6. **Fiscal-year heading assumes one month/day for all years.**
   - "Comparison of Fiscal Years ended June 30, 2025, 2024 and 2023" binds every year to June 30.
   - For 52/53-week companies, the real end dates differ by a few days. Check that this heading is only used when the filing states the date itself.
   - The year-list pattern also accepts `20252024` and `2025 2024` with no separator.
   - Repeated headings on several pages add several entries per year via `setdefault(...).append`. Check that the later code handles identical duplicates without calling them ambiguous.
   - In `text_period`, the code uses `entry.items()` and `entry['evidence']`. These are dict operations. The mapping values here are lists, so check that `self.calendars` reduces them to one dict.

7. **Numbers that are dates.** `TOKEN` still sees `12/31/2024` as the numbers 12, 31 and 2024. Check that date text is masked before value binding.

## Crash risks (should return `unresolved` instead)

- `DATE` allows `\d{2,4}`, so it matches a 3-digit year. `date_value` then raises `ValueError`.
- `13/45/2025`, "Sept 30" (the `%b` format fails) and February 29 in a non-leap year also raise.
- The new table branches and the `Comparison of…` branch call `date_value` without `try`. Only the heading branch uses `continue` on error. Wrap the table branches the same way, or check that a caller catches `ValueError`.

## Date ambiguity

- Slash dates are always read as MM/DD. `03/04/2025` could be 3 April. Nothing checks for a non-US filer.
- Fail closed when both numbers are ≤ 12 and the filing has no clear US marker, or require a "first quarter ended" heading plus a day greater than 12 in at least one date.
- Two-digit years use the Python pivot (69–99 → 1969–1999). That is fine today. It is not safe for old filings.

## Signs

- `values()` now rejects `(-5)` and `5)`. This is stricter and good.
- The `( 0.12 | )` repair is good, but only when `)` is the first thing in the next cell. `(5)%` or `(5 | )%` leaves a `%` that drops the cell.
- The EPS confirmation uses `str(eps[0])`, which gives `-0.12` for a loss. Release text normally writes `$(0.12)` or "loss of $0.12". So loss quarters will always fail. This is safe but means losses are unsupported. Say so in the code, or add loss handling with an explicit sign check.
- `shared_month_quarter` compares narrative `0.12` with table `-0.12`. It raises on mismatch. That is a good sign guard, but its narrative regex has no negative form either.
- Revenue change tolerance: `0.51` in `slash_quarter` and `0.11` in `shared_month_quarter`. With `0.51`, a sign flip or swapped columns is not detected when real growth is about ±0.25% or less. Whether that matters depends on how the downstream code uses the value.

## Dropped cells shift columns

- `values()` silently drops `—`, `-`, `n/m`, `12%` and similar cells.
- The code relies on `len(...)==3` and `len(eps) in (2,3)` to catch this. For EPS with two or three values, a dropped dash could still leave a plausible count.
- Return a placeholder for non-numeric cells instead of dropping them, and check columns by position.

## Adjusted vs GAAP

- Good: `slash_quarter` and `shared_month_quarter` reject headers with adjusted, non-GAAP or pro forma.
- The `basis` field says "GAAP as reported; not adjusted". The code proves this only by absence of those words in the header, plus the EPS row label. The word "GAAP" is never required. Consider a positive check.
- `shared_month_quarter` rejects the narrative line if it contains "adjusted" anywhere. Real releases often put both in one paragraph. This is a false negative, not a false positive.
- The `narrative` regex uses `.*?`. It can skip text and pick up the first "$x compared to $y" after the label. The later equality check with the table limits the risk.

## Overfitting and consistency

- The EPS label `Earnings (loss) per share – diluted:` (with a colon) looks tuned to one filer. If the values are on the next row, `values()` returns nothing and the path raises. If values are on the same row, it works. Check against more than one fixture.
- Units are hard-coded to `USD thousands`. The `currency` argument is ignored. The code only checks for "in thousands", not for "$" or a currency name.
- The 350–380 day check exists in two modules. Move it to one helper.
- The new early `return` statements skip anything after them in `quarter_records`. Check for post-processing (annual-fact exclusion, final validation) that is now bypassed.
- `from datetime import date` appears unused in the diff.

## `paired percentages`

- It needs an Oxford comma in both lists: "15%, 12%, and 10%" and "2025, 2024, and 2023". "15%, 12% and 10%" and "2025, 2024 and 2023" do not match. This is a false negative and is safe.
- It returns `unresolved` early when the calendar is missing. This can block a later method that would have resolved the token.
- It also binds the year token itself to the fiscal year. Check that this does not make a bare year look like a verified figure.
- The `[^.;]{0,220}?` gap stops at any decimal point. Safe, but it misses some sentences.

## Tests to add

- Non-GAAP value equals the GAAP value, with a non-GAAP narrative line.
- `$0.1` in the table, `$0.12` in the narrative.
- Loss quarter with `(0.12)` and `$(0.12)`.
- Row with a dash cell and a `%` cell.
- Adjusted row with a single leading pipe, with U+2011 hyphen, and with "(non-GAAP)" at the end.
- A generic "Diluted EPS" row under a non-GAAP heading.
- Slash dates `13/45/2025`, `1/2/202`, and a DD/MM filing.
- Heading "Sept 30"; February 29.
- A 52/53-week company under the `Comparison of Fiscal Years` heading.
- Duplicate headings on two pages.
- Saved revenue anchor pointing to a different table than the one `slash_quarter` finds.
- Alias revenue row with a later "Total revenues" row outside the window.
