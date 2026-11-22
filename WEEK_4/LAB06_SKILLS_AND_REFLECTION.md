# Lab 6: skills with scripts, and reflection (draft)

Claude's draft from the saved state on 2026-11-22. Edit it into your own words before you use it. The reflection is yours to say to your partner.

## Skills with scripts

**What a skill is.** A folder the agent loads when a task matches the skill's description. It holds instructions and the scripts that sit beside them.

**Why a seeker needs scripts.** Instructions only ask a model to behave. A script does the same thing every run and can be tested. Dates, window ends, filters, points and the last line of the report must not change between runs. In the seeker, scripts do this work: `completion_evidence.py`, `distribution_pass.py`, `fund_pass.py`, `fact_resolution.py`, `scoring.py`, `live_seeker.py`. Each has tests on made-up data.

**Lines of the report that come from code, and what a reader must still check.**

| Report line | Comes from code | Reader still checks in the filing |
|---|---|---|
| Run date, price date, index date | Yes | Nothing |
| Window ends (distribution date + 90 days) | Yes | That the distribution date is right |
| Distribution date | Code finds the sentence | The reader opens the 8-K and section named and confirms the sentence says the distribution happened on that date |
| Parent | Code finds the name next to the completion sentence | Same filing and section |
| Dropped: fund, reason, filing | Code matches the Form 10 phrase | That the Form 10 text really says BDC or closed-end investment company |
| Points per factor, rank | Yes, from factors.json | Inputs (price, market values, analyst count), not yet present |
| "not available" and its reason | Yes | Whether the fact exists somewhere the reader can find |
| Final line | Yes | Nothing |

**FAskills first screen (the `financial-researcher` skill).** Its flow has a PROCESS step before any of the nine investor personas sees data. `processing.run_analysis()` computes composite scores (Piotroski, Altman, Beneish), quality flags and warnings from the raw statements, then formats the context for each expert. The personas read numbers that code computed. They do not compute them.

**Equivalent in the seeker.** The registry and scoring layer. Code resolves facts from filing evidence (`build_registry`), measures factors, and applies factors.json before anyone reads a word. A model or a person only reads the result and the cited filing.

## Reflect (to say to your partner)

1. **The name at the top of my screen, and the line that put it there.**
   No name is ranked yet, because no name has price, market value or analyst data. The first name in its window is **Vylor Inc.** (parent Corteva, distributed 2026-10-01, window ends 2026-12-30). The line that put it there is from its 8-K, Item 1.01: "At 12:03 a.m., New York City time, on October 1, 2026 (the “Effective Time”), Corteva, Inc. (“Corteva”) completed its previously announced separation into two independent, publicly traded companies…". If a name gets ranked later, replace this answer.

2. **The registry fact I trust least, and why.**
   The distribution date for **ADI GLOBAL DISTRIBUTION INC.** (2026-08-03). It comes from one sentence, "In addition, the Distribution was completed on August 3, 2026." The sentence does not name the company or the parent, so the code cannot tell this Distribution from another one in the same 8-K. The filing is the candidate's own, and the date is within 10 days of filing, but I would open the 8-K before I relied on it. Atrium Therapeutics (2026-02-26) has the same weakness.

## Before Session 7
The 45-minute list is on the Week 4 page. I have not seen it, so I have not done it.
