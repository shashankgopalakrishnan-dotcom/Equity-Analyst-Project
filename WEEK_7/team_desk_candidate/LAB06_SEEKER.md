# Lab 06 seeker: continuation and review

Run the socket-blocked offline suite from the project root:

```sh
.venv/bin/python -B spinoff_seeker/run_tests.py
```

Start a screen, or continue a saved screen in a **new** timestamped folder:

```sh
.venv/bin/python -u -B -m spinoff_seeker.seeker 2025-11-10
.venv/bin/python -u -B -m spinoff_seeker.seeker --resume-from spinoff_runs/SAVED_RUN
```

Resume retains the saved candidate universe, start date, as-of date and factors.
Repeat `--resume-from` to import a checked diagnostic batch. `--cache-from`
adds response/parsed-document sources without trusting their candidate results.
The source folders are read-only inputs. Keep them: the continuation's evidence
references and cache ancestry can depend on them.

Each candidate result is written atomically with a checksum, registration
signature, extraction policy and completion status. Only compatible successful
receipts are skipped. Interrupted, transiently failed, corrupt or incompatible
work is retried. An earlier parser omitted narrative text, so its classifications
must be revalidated; its checksum-verified raw downloads can still be reused.
Compatible parsed documents are reused. An incomplete price read stays missing.

`progress.json` and `progress.jsonl` distinguish completed/total candidates,
downloads, cache hits, parsed/reused documents and skipped ancillary exhibits.
`resume_checkpoint.json` records the remaining queue. `--limit-candidates 3`
is a bounded batch, and `--max-downloads 100` is a diagnostic download ceiling;
neither is a complete market screen. The report exposes pending candidates.

Registration attachment selection uses form/folder indexes, primary documents,
EX-99 documents and evidence-qualified exhibit references. Older registrations
and amendments remain eligible. Ancillary 8-K selection retains filings since
the requested distribution start and evidence-referenced older support; it does
not parse every historical routine 8-K. Unreferenced pre-start announcements can
need human review. A missing fact is never estimated.

After the final report is saved, audit its saved sources and arithmetic:

```sh
.venv/bin/python -B -m spinoff_seeker.audit spinoff_runs/FINAL_RUN
```

This is a source-location and arithmetic audit. It cannot prove exhaustive
discovery, semantic completeness or missing disclosures. Review warnings,
missing dates/factors, US-listing evidence and the trading proxy. A successful
HTTP request is not proof that all required information was extracted.

For the zero-weight check, copy the final factors file, set only
`factors.market_cap.weight` to `0`, and replay the **same** registry:

```sh
.venv/bin/python -B -m spinoff_seeker.seeker 2025-11-10 --registry-input spinoff_runs/FINAL_RUN/registry.json --factors PATH_TO_ZERO_WEIGHT_FACTORS.json
.venv/bin/python -B -m spinoff_seeker.audit spinoff_runs/FINAL_RUN --compare spinoff_runs/ZERO_WEIGHT_RUN --zero-factor market_cap
```

Registry replay makes no network requests. The comparison checks identical
saved inputs and unchanged points for the remaining factors, without rescaling.
If no real names have nonzero factor points, that live-data comparison is limited;
the positive synthetic tests remain separate evidence.

For a long-running scan, the finalizer can wait for its PID, retry unfinished
or transiently failed candidates once, then audit and produce the zero-weight
report. It writes both report paths and unresolved gaps to `outcome.json`:

```sh
.venv/bin/python -u -B -m spinoff_seeker.finalize spinoff_runs/SAVED_RUN --wait-pid PID --output spinoff_runs/FINALIZATION_FOLDER
```

Without `--wait-pid`, it requires an existing report. It cannot repair missing
disclosures or prove exhaustive coverage. `needs_review` remains explicit when
candidate work, source checks or arithmetic checks fail. Even
`audited_with_coverage_limits` is not a claim that every disclosure was extracted.
