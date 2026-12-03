# Kroger live-run desk patch — review notes

The attached [`team_desk_kroger_review_20261203.patch`](team_desk_kroger_review_20261203.patch) is based on team branch commit `aa200e581a6e4d4a6a594cc66753b8cf36b5610b`. It contains the local changes used for the passing KR report, including conservative Q3 release extraction, period binding for the Kroger third-quarter/YTD table, source-context limits, and role-prompt corrections.

The patch was not merged to the team repository. It is stored here in the user's own repository for teammate review. A new Python 3.12 virtual environment was created from the clean team clone. The focused offline suites passed **65 tests**; the complete KR desk command then passed, with Manager findings empty and 23/23 numerical claims accepted by code and semantic checks. The assistant used the user's local key; this does not count as a teammate-run demonstration.

No `.env`, credential, LSEG export, or raw model response is in this patch. The report package is linked from [`runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/`](runs/live/KR_2026-12-03_10-33-46_460344-0500_fa2c4db9f6/README.md). The team should apply and review the patch on a separate branch before adopting it.
