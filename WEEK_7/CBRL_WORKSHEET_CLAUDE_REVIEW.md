# Review: saved-input equity worksheet patch

**Verdict: do not merge yet.** The design is careful in several places. It fails closed. It matches accession, end date and form. It never calls the user price a market close. But some paths can still give a wrong per-share number or a view that sounds firmer than the evidence.

## Must fix

**1. A negative cash flow breaks the sign logic.**
- `compute` divides `total` by `shares` and never checks `total > 0`.
- Take a flow of -9. The test implies a low multiple of 8.33 (75 / 9), if "low" means the lower multiple.
- Then low = -75 and mid is more negative, so "low" is higher than "mid".
- `threshold = low * (1 - discount)` becomes -60. That is above -75, so the discount moves the threshold the wrong way.
- A negative flow is not an equity value anyway. Equity cannot be worth less than zero.
- Fix: require `total > 0` for every case. If not, fail closed and state the reason.

**2. The equity vs enterprise value claim is not tested.**
- The new limitation says the cash flow is "post-interest". No code checks this. The test shows only `12 + 5 - 8 = 9`, and I cannot tell from the diff what each term is.
- If interest is added back, or the rate is a cost of capital and not a cost of equity, the result is closer to enterprise value. Then net debt must come off before you divide by shares.
- "Debt is not deducted a second time" is true only under that condition. The text states it as fact.
- These items are also not handled:
  - **Noncontrolling interests.** Consolidated cash flow includes 100% of subsidiaries. The share count covers the parent's common shares only.
  - **Dilution.** The count is basic. Options, RSUs and convertibles are ignored.
  - **Share classes.** One XBRL value may cover one class only.
  - **Net borrowing.** It is not in the proxy.
- Each of these can raise value per share. Fix: make the limitation conditional, record which terms are in `owner_cash_flow`, and label the count "basic".

**3. The preferred-stock gate is too narrow.**
- `PreferredStockSharesIssued == 0` is a good fail-closed test. A missing tag gives `None`, which is not 0.
- But zero issued shares does not prove "no preferred". The code does not look at:
  - shares outstanding;
  - the preferred carrying value;
  - redeemable preferred in temporary equity;
  - subsidiary preferred.
- Many clean issuers omit the tag. For them the view silently never appears, with no reason shown. Fix: add an `unavailable` entry that says why.

**4. The as-of dates do not line up, and the output hides them.**
- The share count is as of the 10-Q period end. The test uses 2026-03-31. On 2026-12-02 that date would be about 8 months old, and at least two newer 10-Qs would normally exist.
- Nothing checks that the selected 10-Q is the latest filing.
- The price has no date at all.
- Nothing shows that the cash flow period (12 months?) ends at or before the share date.
- The "Provisional worksheet view" paragraph prints none of these dates.
- Fix: add a staleness limit. Print the share date, the accession and the price status in the paragraph.

**5. The source chain has gaps.**
- `import_team` copies a file only `if (source/name).is_file()`, into a folder that may already exist. If the new run has no `selected_filings.json`, an old copy stays. That file could then pair with a different run's `companyfacts_raw.json`. The accession match will probably catch this, but it is luck, not a check.
- Nothing compares the CIK or ticker in `selected_filings.json` with `companyfacts_raw.json`.
- `compute` takes a `spinoff` argument, and the new block never reads it. The diff does not show how it is used above. If a separation case reaches this block, it would divide the parent's cash flow by the parent's share count. Please confirm this path is blocked.
- The block uses `price` again, not the validated `value` from the lines above. I cannot see how `price` is set. If it can be `NaN` or infinite, `Decimal(str(price)) > 0` may raise or pass. The text "user-supplied price" is hard-coded. If a saved dated close can reach this block, that label would be wrong.

## Should fix

**False certainty**
- `entry_threshold_met` is a pass/fail flag built from one low case, one price of unknown date, and basic shares. The text says "not a trading recommendation", but the output is an entry rule. Show the numbers next to it.
- `result['unavailable'].pop('release_view', None)` removes a warning. I cannot see its text. `market_close` stays listed as unavailable while a view is shown. Keep one clear message.
- The render text says "equal than" when the comparison is `equal`.
- `v = total/shares` prints up to 28 digits. Round for display. The test also locks in the `'6.000'` string format.
- If `minimum_discount` is a JSON float, `Decimal(0.2)` carries binary error. Store it as a string.

**Unsupported references**
- `entry_threshold` lists `inputs` as `['low_value_per_share','minimum_discount']`. `minimum_discount` is not in `result['inputs']` or `result['sources']`. The reference points to nothing.
- The reference price is not listed as an input to the threshold, and the rule file and value are not named. Call it "rule threshold 0.2 from worksheet_rules.json", not "the stated entry threshold".

## Test gaps

The one test covers only the happy path (10 shares, 0 preferred, price 10, low 7.5, threshold 6.000). Add cases for:
- negative or zero cash flow;
- preferred above 0;
- two different share values for the same fact;
- wrong accession or end date;
- missing, zero or `NaN` price;
- a bad discount value;
- non-`None` `spinoff`;
- a stale `selected_filings.json` left in the folder.

The last assertion, `assertNotIn('view', ...)`, would also pass if the code broke for any other reason. Assert that `low_value_per_share` is absent too, and check the reason text.

## What is good

- It fails closed on missing or ambiguous XBRL values.
- Provenance (file, tag, accession, end date) is recorded for the share inputs.
- It states that the price date is not verified.

**Merge-blocking items:** 1, 2 (the conditional wording), 4 (dates in the output) and the `spinoff` and stale-file questions in 5.
