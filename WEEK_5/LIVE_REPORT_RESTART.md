# Live report: ADI

Selected: Analog Devices (ADI), fiscal Q4 2026. Company scheduled release for November 24, 2026 at 7:00 a.m. Eastern: https://investor.analog.com/news-releases/news-release-details/analog-devices-report-fourth-quarter-fiscal-year-2026-financial/

The filing and live report are pending. Find the earnings 8-K and its EDGAR Accepted time; the course requires commit and push within 24 hours of that time: https://cinderzhang.github.io/FIN67110-Fall2026/project.html#the-live-record

Shared desk clone: WEEK_5/team-desk, branch lab08-team-share. Read LAB08_SETUP.md. Existing course root .env has API_KEY and SEC_USER_AGENT names; do not copy or expose credentials in a commit. Dependencies were subsequently installed; see the setup section below.

User's GitHub account currently has read-only access to both linked teammate repositories. Confirm the intended team repository and obtain write access or an authorized alternative before pushing. The course root remote is the user's Equity-Analyst-Project; its use as the team repository is not established.

Next: after filing, confirm the selected 8-K contains the new release, run the desk for ADI, inspect actual verification status, worksheet view, hook results and filing evidence. Preserve failures. Commit and push only a passing report with worksheet view under runs/live; capture commit permalink, EDGAR Accepted time and actual commit/push times. Do not claim timeliness without comparing timestamps. This session has no scheduled future run.

## Setup and factor check (November 22)

The shared branch at 22972cdbb8cac0f5c916f3833be90784653418ae was cloned locally. The complete Lab 08 requirements were installed. A private local .env was configured from the existing course environment without exposing values. Purdue model-list check succeeded and includes the configured model; a full report generation has not been tested. The desk --help entry point ran.

The shared branch's full seeker offline suite passed 96 tests, including zero-market-cap-weight and unchanged other-factor point tests. These use fixtures and do not establish a real saved-registry comparison or investment performance. A team registry was not supplied in the clean clone. Obtain the team's exact saved registry and baseline factors before performing the real replay; do not substitute a different registry or change the baseline factor file.
