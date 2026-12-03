# CBRL pre-filing reference price

- Filing: CBRL earnings 8-K, accepted December 2, 2026, 07:28:56 Eastern.
- Reference: LSEG Workspace `TR.PriceClose`, CBRL.O, December 1, 2026: $76.70 per share. This is the prior regular trading day's close, before the filing.
- Retrieval: the private local response file was saved December 2, 2026 at 12:57:36 ET; file time is a proxy, not an independently captured request timestamp. The response had two rows for the same date and price, one with volume and one without. They represent one observation, not two independent prices.
- Corroboration: [Stock Analysis daily history](https://stockanalysis.com/stocks/cbrl/history/) also shows December 1 close $76.70. This is a separate secondary source; neither check is a direct official Nasdaq closing-auction record.
- Privacy: the raw LSEG response remains local and must not be committed. If used as `--price 76.70`, the desk treats it as user-supplied; attach this provenance and the filing time when reporting it.
