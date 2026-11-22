# Week 4 — The Investor's Desk

Course instructions: [Week 4 index](https://cinderzhang.github.io/FIN67110-Fall2026/week-04/index.html)

## Outcomes

- Build a seeker skill that finds spinoffs on EDGAR from a start date, keeps a registry of facts with their filings, prices each name with your reader, and ranks a screen by declared factors. Do not estimate a fact the seeker could not find.
- Build a worksheet skill that fills a company's facts from its filings, computes owner cash flow and a value range with the arithmetic printed, and lets your persona judge what the numbers cannot show.
- Add a hook that refuses “done” when a number in a skill's output is not in a filing, a facts file, or a printed computation.
- Explain what the ranking claims, what the value range claims, and which one the hit rate scores.
- File the team's first live report.

## Read this week

### Required

1. **Greenblatt, J. (1997). _You Can Be a Stock Market Genius_. Simon & Schuster. Chapter 3, on spinoffs — about 40 minutes.** Get it from the Libraries. Write one line: Who sells a spinoff in its first months, and why does that have nothing to do with its value?
2. **Klarman, S. A. (1991). _Margin of Safety_. HarperCollins. Chapter 10, pages on spinoffs — about 20 minutes.** The book is out of print and has not been reprinted. Ask Purdue Libraries for an interlibrary loan. If it does not arrive in time, Greenblatt's chapter carries the week. Write one line: When is the parent the cheap piece? The book's key philosophies are on the course deck, with the margin, three value ranges, and the catalyst as things you can change.
3. **Your agent's skills page and hooks page — about 20 minutes.** Read the pages for Claude Code, Codex, or Antigravity. Each explains where a skill lives on your computer, what its first file must contain, and how a hook stops an action. Identify the trust step: a hook runs as you. Also read Burke Holland's _Completely understand hooks in less than 20 minutes_ and Anthropic's _Automate actions with hooks_. For Codex, watch Standarity's _OpenAI Codex CLI Course #18: /hooks_.

### Optional

1. **Spinoff evidence.** Read Cusatis, Miles and Woolridge (1993) and the later papers that re-examined their results on the course readings page. Read the sample periods before the results. Write one line: What would a season's hit rate need to show before your ranking is more than a story?
2. **Graham, B. (1973). _The Intelligent Investor_, Chapter 15.** Stocks below net current asset value. This is a second seeker option for Thursday.
3. **The instructor's FAskills — about 15 minutes.** Read the README and processing folder. It has a Python layer that scores a company before a persona sees the data. Ask: Which lines are code, and which are a model?
4. **virattt's `ai-hedge-fund` — README only, about 10 minutes.** Read about its investor personas, risk manager, and portfolio manager. Do not install it. It uses a paid data source that this course does not use. Ask: Which agent does your desk lack?

## Teaching notes: hook, view, and live record

- **Hook:** Check each number against its source: the run's facts file, saved filing text, printed arithmetic, or the skill's own rates and weights. A number with no supported source fails. Print the failing line. At the finishing event, the agent must continue after a refusal and correct the output. Read the hook before enabling it because it runs with your permissions. A hook that calls a model is a model call, not a deterministic check.
- **Two horizons:** The value range describes years. The view describes whether the price is above or below value for a specific filing. Score only a view written before the market reaction. Use the last close before the filing time and the first close after it. Mark a view written after the reaction as “after.” A coin is a baseline that agrees with about half of reactions.
- **Backtest contamination:** Ask the model for a figure from a known release in a fresh chat with tools off. If it answers correctly, it may have seen the release. Do not treat that quarter as a clean test. A live release is the clean test described by the course.
- **Live record:** Each week, run the desk on at least one earnings release or other SEC report filed that week. For a quarter's capital spending from a 10-Q, subtract the prior filing's year-to-date amount from the current filing's year-to-date amount. Record each source.
- **Starting company set:** Oracle, Microsoft, Alphabet, Amazon, Meta, CoreWeave, NVIDIA, AMD, Broadcom, Dell, Super Micro, and Vertiv. Use the course calendar to see when each reports.

## Course work levels

### Must

- Build the seeker, its filing-backed registry, and its ranked screen.
- Build the worksheet for a company your partner selects. Include your hand-written persona and the hook.
- Record a view on the live filing, file the first live report, and start the project your team chose.

### Expand — optional

- Build a second seeker for stocks below net current asset value, using the facts file the desk already reads; or
- Run a pre-registered factor check on past spinoffs with WRDS.

### Ship — optional

- Package both skills as a plugin that teammates can install with one command. Add evaluations that compare the same question with and without the skill, then add a release tag.

## Before Session 6 — Lab 06

- [x] Add the closes reader and connect it to the Week 3 Flow. It uses daily closes, treats each close as 4:00 p.m. Eastern, and selects the last close strictly before the filing time. It uses a separate UV environment for `lseg-data` because the LSEG and CrewAI package requirements conflict.
- [x] Rewrite the request in ASD-STE100 and save it at [`PROMPT_LIBRARY/LAB06_RECONSTRUCTED_PROMPT.md`](../PROMPT_LIBRARY/LAB06_RECONSTRUCTED_PROMPT.md).
- [x] Install `lseg-data` with `uv sync --project WEEK_3/lseg_reader`.
- [ ] Configure `LSEG_APP_KEY` in the private `.env` and open Workspace, or set `LSEG_EXPORT_FILE` to a CSV outside the course folder. These source settings are not confirmed.
- [ ] Run the reader yourself and check one close against the exchange's official close. I did not open a Workspace session or request market data.
- [ ] Complete the required readings and write their one-line responses. See “Read this week.”
- [ ] Find two Form 10 filers by hand: one recent spinoff and one filer that is not a spinoff. Record the supporting filings and the required spinoff facts.
- [ ] Write the factor list by hand. Include each factor, its predicted direction, its chapter, and the number of days a company stays in the screen. The course says AI must not write this list.
- [ ] Read the agent's skills and hooks pages. Create a minimal skill and confirm the agent can list it.

## Before Session 7 — Lab 07

- [ ] Run the seeker from a start date one year back. Confirm its tests pass.
- [ ] Write the worksheet method, rates, client purchase size, conviction rules, and persona by hand. Put them in files the skill can read. The course says AI must not write them.
- [ ] Choose a live filing with the team. Decide who runs it during the filing window.
- [ ] Record the model's cutoff answer and the provider's documented cutoff, or record “not disclosed” with the page checked.
- [ ] Choose the team's Thursday project.

## Arrive with

- [ ] Agent team with a graph and verifier.
- [ ] Closes reader, Checkpoint 2 filed, readings done, one recent Form 10 opened, and handwritten factor list ready.

These boxes are a preparation checklist. They are unchecked because completion has not been confirmed here.
