# Spin-off registry review: parent distribution evidence

AI source review, December 1, 2026. The baseline remains the saved November 22 snapshot, not an updated market-wide screen. The original registry is unchanged.

The parent MSG Knickerbockers' [October 27 8-K, Item 2.01](https://www.sec.gov/Archives/edgar/data/1636519/000119312526434274/d178604d8k.htm) reports that it distributed all outstanding MSG Rangers common shares on October 26. A separate local copy `registry_parent_filing_review_required.json` adds this parent filing to the Rangers record. This is source review, not a human audit or a complete review of the registry.

The parent 8-K and the [Rangers October 27 8-K](https://www.sec.gov/Archives/edgar/data/2132873/000119312526434266/d180862d8k.htm) state one Rangers share for every two corresponding parent shares for both classes. The [Rangers September 30 10-Q](https://www.sec.gov/Archives/edgar/data/2132873/000162828026071325/msgr-20260930.htm) appears to describe a different Class B ratio in one passage. Reconcile this discrepancy before presenting the ratio as independently verified; preserve both primary sources.

I reran the team's existing scoring function on the same three-name registry and the original November 22 as-of date, once with the original weights and once with only market-cap weight set to zero. The saved `comparison.json` shows two unranked names, zero ranked names, and zero nonzero retained factor points checked. Invariance passing here is not a meaningful demonstration of sensitivity. Missing shares, insider ownership, confirmed awards and first regular-way prices remain unresolved. Do not treat missing values as zero or the incomplete cohort as a representative screen.
