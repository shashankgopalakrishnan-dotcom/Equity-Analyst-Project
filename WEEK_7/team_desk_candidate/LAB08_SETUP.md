# Lab 08: shared desk setup

Use Python 3.12 and run these commands from the repository root. The local web
page uses the standard library and needs no separate JavaScript installation.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements_lab08.txt
cp .env.example .env
```

Edit `.env` locally. Replace `API_KEY` with your Purdue GenAI Studio key and
`SEC_USER_AGENT` with your name and contact email. Do not commit `.env`, keys,
credentials, virtual environments, downloaded filings or local run folders.
The example contains placeholders only. `purdue_genai.json` contains public
endpoint/model settings, not credentials. Purdue access to the configured
model is required for a live team run; there is no paid-provider fallback.
No model or SEC request is needed for the following entry-point checks:

```bash
.venv/bin/python -B desk.py --help
.venv/bin/python -B lab05_page.py --help
```

Run a ticker, a fresh market-wide screen, or a saved-registry screen:

```bash
.venv/bin/python -u -B desk.py TICKER
.venv/bin/python -u -B desk.py screen
.venv/bin/python -u -B desk.py screen --registry /path/to/registry.json
```

The live screen can take a long time and fetch SEC data. The saved-registry
Seeker node does not refresh filings or prices; it preserves the registry's
as-of date and warnings. If it selects a ticker, the subsequent team can fetch
missing issuer data and call Purdue. An empty screen ends with
`Spinoff parts: not applicable` and `Run status: empty_screen`.

Start the local page:

```bash
.venv/bin/python -u -B lab05_page.py
```

Open http://127.0.0.1:8080. The page starts the same `desk.py` command and shows
the final report. It uses the local project environment. Stop it with Ctrl-C.

The order is fixed in code: seeker (for screen), selection, team, worksheet,
final report. The team retains its mandatory Verifier. Failed or unresolved
team verification stops the pipeline and preserves the folder. The worksheet
reads the team's saved completion file; it does not fetch data or call a model.
Its missing inputs remain unavailable. The final report contains the verified
team report, then the worksheet. Hooks check the outputs.

All new outputs go under ignored `runs/`. Earlier `research_data/` and
`spinoff_runs/` caches are also ignored. No saved run or reviewed filing cache
is supplied by a clean clone. Bring those separately when testing saved inputs.

Replay a completed desk run without network or model calls:

```bash
.venv/bin/python -u -B desk.py --replay /path/to/SAVED_DESK_RUN
```

Replay needs the complete sealed folder, including its saved semantic packets.
It fails if evidence changed, cached checks are missing, or the resulting final
report differs. It writes a new folder and preserves the source. Replaying an
older report after code changes can fail the byte-identical check; do not claim
that it passed without inspecting the result.

To carry an existing reviewed Lab 07 worksheet, supply both saved evidence and
the reviewed Markdown. They must refer to the selected ticker:

```bash
.venv/bin/python -u -B desk.py TICKER --team-run /path/to/PASSING_TEAM_RUN --worksheet-source /path/to/LAB07_EVIDENCE --reviewed-worksheet /path/to/REVIEWED_WORKSHEET.md
```

This uses saved team evidence and cached semantic results, carries the worksheet
unchanged and checks its numeric sources. It does not add a new semantic review
of the reviewed prose. Evidence and local run folders are not shipped in Git.

Run relevant offline tests without a model key:

```bash
.venv/bin/python -B -m unittest -v test_reviewed_worksheet test_saved_registry_screen test_integrated_desk.DeskTests test_integrated_desk.IntegrationBoundaryTests test_closing_price
.venv/bin/python -B spinoff_seeker/run_tests.py
```

These tests use made-up evidence. They do not establish that a live report is
correct. Some other legacy model-adapter test fixtures require a locally cached
tiktoken tokenizer; an uncached tokenizer can attempt a download. Offline replay
itself does not fetch a tokenizer. Saved diagnostic reports and seeded-error
runs remain local. Lab 08 still has unresolved numerical/report-review cases;
the generic worksheet does not supply missing reviewed valuation inputs.
