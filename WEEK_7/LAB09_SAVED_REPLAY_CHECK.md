# Lab 09 saved replay check

On December 1, 2026, I downloaded Joseph's published GOOG and MSFT joined reports and their saved replay reports at [commit 00b65aa](https://github.com/Jhuntine/Financial-Analysis/tree/00b65aaa9387a82e80ad64a8bba830fd1605a5cb/Checkpoint%203/Completed_Worksheets_2026-11-22). For each company, all four report downloads returned HTTP 200, the joined and replay files matched byte for byte, and the joined report's SHA-256 matched the package's `validation_summary.json`.

This independently checks the **published files**. It does not independently rerun the desk, prove the network was disabled during Joseph's run, or show that the current modified desk can replay. The package states its original replay used no network; that remains team-reported unless rerun. Its README also says it does not attest that another group actually chose the two names.
