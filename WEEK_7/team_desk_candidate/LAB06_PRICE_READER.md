# Lab 06 daily closing-price reader

`closing_price.py` is a standalone reader. It does not call the agent team,
read `.env`, or change the desk's existing `--price` option.

The project's existing historical-price reference is Stock Analysis:
`COST_fallback_report.md` identifies the history page, and `COST_audit.md`
records the price and trading date. The reader uses that source's literal
**Close** column, never **Adj. Close**. It does not apply price adjustments.
Source: https://stockanalysis.com/stocks/cost/history/

The only new package is `pandas-market-calendars`, used for NYSE/Nasdaq
regular-session schedules, holidays, and early closes. Requests and Beautiful
Soup are already project dependencies. Install the standalone requirements:

```sh
.venv/bin/python -m pip install -r requirements_lab06.txt
```

Try a Nasdaq-listed ticker and a cutoff with an explicit UTC offset:

```sh
.venv/bin/python closing_price.py COST "2026-11-10T15:00:00-05:00" --calendar NASDAQ
```

The output is JSON with the close as a decimal string, trading date,
regular-session closing timestamp, cutoff, calendar, and source URL. A timestamp
without a time zone is rejected. At exactly the session's closing instant, that
session is excluded: the close must be **strictly before** the cutoff. A future
cutoff is capped at the current time so future sessions cannot count as complete.

Use `--calendar NYSE` for NYSE listings (the default). The source's listing must
agree with the selected calendar. This reader supports US listings only.

The latest completed session is selected from the calendar before its price is
read. If that date is missing, invalid, outside the history table's available
window, or not published yet, the reader exits with status 1 and a JSON error.
It never silently substitutes an older date, an adjusted close, or a zero.
The source is a public HTML table; an access or table-format change is reported
as unavailable data. The reader does not paginate an unavailable historical date.

Run the deterministic tests (all sessions, prices, HTML, and HTTP responses are
made up; no network requests):

```sh
.venv/bin/python -B -m unittest -v test_closing_price
```

Also run the existing equity-desk tests to check the existing price calculations:

```sh
.venv/bin/python -B -m unittest -v test_closing_price test_equity_desk
```

The calendar package is imported only when the live reader needs a schedule.
The offline tests inject a fake calendar, so they do not require that optional
package. A live end-to-end price read has not been validated by these tests.
