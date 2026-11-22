---
name: spinoff-seeker
description: Build, test, and run a filing-backed U.S. spinoff seeker and screen using SEC EDGAR, the user's close reader, and the user's factor rules.
---

# Spinoff seeker

Use this skill for the FIN 67110 spinoff seeker. Implement and run deterministic code for discovery, extraction, pricing, ranking, and reporting. The skill instructions alone are not an implemented seeker.

## Start

1. Read the user's seeker prompt and project instructions. Locate the existing close reader and the user-authored factors file. Inspect the existing implementation and tests rather than assuming they are complete.
2. Check which requested capabilities already work. When an implementation is missing, build it and meaningful made-up-data tests before making claims about it. Never replace missing functionality with fabricated outputs.
3. Obtain a start date and factor rules from the user when they are needed to run. Do not wait for them before completing independent implementation or tests. Respect the course instruction that the student writes the factors, directions, and screening window.
4. Keep credentials and licensed exports private. The user's earlier instruction was that the user would run the closes reader; do not open a live LSEG session or request market data unless that instruction has been changed.

## Required behavior

Read the user's start date and factor file. The file must state the factors, directions, weights, and post-distribution window. Do not choose or invent them. Require an explicit scoring method for each factor; otherwise report that ranking is blocked.

Discover candidates through SEC EDGAR Form 10 registration and amendment indexes, exchange CERT filings, and distribution 8-Ks. Read filing folders and parent-company filings, using the parent CIK when established. Send the SEC User-Agent from the user's private `.env` on every SEC request and obey SEC rate limits. Never expose the User-Agent or other environment values in reports or logs.

Maintain a registry of the parent, parent CIK, distribution ratio, record date, and distribution date. Associate every established fact with its filing and section. Leave unknown facts blank and disclose them. Never estimate a fact. Exclude a Form 10 without an information statement, a fund, or a registration of already-existing shares, with filing and reason; recognize an exception if a later filing establishes a parent distribution.

Assign registered, listing approved, trading, in-window, or past-window status based on documented evidence. A 10-Q, 10-K, or Form 4 in the new company's own list is trading evidence. Read the parent's distribution 8-K when available. Do not equate a missing filing with proof that an event did not occur.

Read prices through the existing closes reader. Select the first regular-way close strictly after the distribution date, never a when-issued price. Record the date with every price; if regular-way status or the close cannot be established, say it is unavailable. Do not obtain live LSEG data without the user's prior authorization to run the reader.

Rank names in the window using only the user's stated rules. Print each factor's points and list names that lack required dates or facts as unranked with reasons. Preserve missing data rather than treating it as zero. Save a timestamped report whose first line gives the run, price, and index dates. Include ranked names, watch list, dropped names with reasons and filing, unranked names, and limitations. End with exactly `screens, not recommendations`.

Every rule requires a meaningful made-up-data test. Update its test before changing the rule. Code must be company-neutral. The finished implementation must provide exact commands for the tests and a start-date run. Never claim live access or a test passed without observing it.

## Delivery and verification

Run the full offline suite and report its actual results. If requested, run the seeker from the start date, expose start-date input and report output on the existing page, and check the output against the report contract. For the zero-weight experiment, use a separate copy of the user's factor file and the same inputs and data snapshot. Check that the disabled factor contributes zero and that other factor points do not change; rankings may change. Keep the original factor file intact. Report missing inputs, unavailable data, untested capabilities, and incomplete actions separately.
