# WRDS access check for Lab 06

In Shashank's existing WRDS Jupyter session, a new temporary Python console connected through `wrds.Connection()` and listed libraries and table metadata. No data rows were downloaded or exported.

- Observed accessible libraries include `ibes`, `crsp`, and `wrdsapps_link_crsp_ibes`.
- `ibes.statsum_epsus` exists. Its metadata includes `ticker`, `statpers`, `measure`, `fiscalp`, `fpi`, and `numest`. WRDS describes `numest` as **Number of Estimates**. Do not call it a count of unique analysts without confirming its definition for the selected measure, period, and date.
- `ibes.det_epsus` exists. Its metadata identifies `analys` as **Analyst Code**, alongside `ticker`, `measure`, `fpi`, `fpedats`, `revdats`, and `anndats`. A point-in-time analyst count still requires a documented method for active estimates, dates, identifiers, coverage and duplicates. It has not been implemented or validated.
- `wrdsapps_link_crsp_ibes.ibcrsphist` exists. Metadata includes `ticker`, `permno`, `sdate`, `edate`, and `score`. Inspect validity dates and link quality; do not join on current ticker alone.
- At the initial metadata check, no market-value or analyst-coverage observations had been obtained. See the later point-in-time example below; a verified company link and unique-analyst count remain pending.

## Point-in-time example check

For the Versant example already identified in `SESSION_6_RESEARCH.md`, the information statement lists exchange ticker `VSNT`. A read-only query of `ibes.id` returned an I/B/E/S ticker `05MI` with `sdates` of 2026-01-15, and older rows with I/B/E/S ticker `VSNT` dating from 1996–2005. This illustrates ticker reuse; it is not, by itself, a verified issuer-to-security link. A query of `wrdsapps_link_crsp_ibes.ibcrsphist` for `05MI` returned no rows. The `05MI` summary query returned observations dated 2026-08-20, including different `numest` values for different forecast periods. A detail query showed analyst codes and dates, but did not establish an active unique-analyst count. These are exploratory observations, not factor inputs; preserve the observation date, verify company identity and point-in-time semantics, and do not treat an absent link or estimate as zero analysts. No data was exported from WRDS.

Reference: [WRDS: Linking IBES to CRSP](https://wrds-www.wharton.upenn.edu/pages/wrds-research/database-linking-matrix/linking-ibes-with-crsp/).
