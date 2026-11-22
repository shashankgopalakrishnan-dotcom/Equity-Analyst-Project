# Lab 6, V: prove it on the known answer

Status as of 2026-11-22. Report checked: `seeker_runs/reports/seeker_report_20261122_153736_465797.md`.
"Pass" means I saw it in the saved report. Partner steps are not done.

| Check | Status | Evidence or what is missing |
|---|---|---|
| Partner's hand-found spinoff, in its window, with parent and Form 10 dates | **Pending (partner)** | Partner must name a spinoff. Closest candidate: Vylor Inc., parent Corteva, Inc., distributed 2026-10-01, window ends 2026-12-30. The report shows these, but the date comes from Vylor's own 8-K, not the Form 10. Partner reads the Form 10 and compares. |
| Fund or shell Form 10 filer dropped with reason and filing | **Pass for funds; shells not covered** | Report `seeker_report_20261122_155650_415795.md` lists 19 funds under Dropped, each with reason "fund" and the Form 10 filing (e.g. Garry Oak Capital BDC LLC, `.../2159316/0001104659-26-129080.txt`). Rule: the Form 10 text says it is a business development company or a closed-end investment company; hypothetical sentences are ignored. Not caught: funds outside the 1940 Act (e.g. real estate or infrastructure trusts whose text lacks the phrase) and shells. They stay on the watch list, not guessed. Partner should open one dropped filing and confirm. |
| First price after distribution, never when-issued | **Not shown on real data** | Unit tests cover the rule (`first_regular_close` needs regular-way evidence, strictly after distribution). No real name has a price yet: no ticker and no regular-way evidence. |
| One registry row: partner opens filing and section, finds ratio and dates | **Partial** | Dates: Vylor 2026-10-01, `https://www.sec.gov/Archives/edgar/data/2128626/0001193125-26-414335.txt`, Item 1.01. MSGS Spinco 2026-10-26, `.../2132873/0001193125-26-434266.txt`, Item 1.01. Ratio: not available (no ratio reader). Partner can check the dates now. |
| Ranking: partner recomputes one name's points from the factors file | **Fail** | No name is ranked. Points need selling_pressure, relative_size and analyst_count, and none has data. |
| Last line is "screens, not recommendations" | **Pass** | Last line of the report is exactly that. |
| A fact the skill could not find: blank and said in the report | **Pass** | Missing values show "not available" with a reason (e.g. "Missing factor data: selling_pressure, relative_size, analyst_count"). Nothing was guessed. |

## To close the two failures
1. (Done 2026-11-22) Exclusion reader wired into the registry; `fund_pass.py` adds fund evidence.
2. Get tickers, regular-way evidence, market values (LSEG) and analyst counts, then rerun. Then the first-price and ranking checks can be shown.
