# Same-snapshot market-cap-zero sensitivity

**Run date:** December 8, 2026
**Snapshot:** `registry_updated_review_required.json`; start date 2025-11-22, as-of date 2026-11-22; evidence retrieval date 2026-12-02.
**Method:** Replayed the same saved registry with market-cap weight 50 and then 0. No other factor weights or inputs were changed. `audit.compare_scores` passed: 2 scored candidates checked, 4 retained factor-point comparisons checked, 2 retained nonzero factor scores, and no invariance failures.

| Position | Baseline rank (weight 50) | Zero-cap rank (weight 0) | Market-cap input / points | Insider ownership | Equity-incentive points, baseline → zero-cap | Position moved? |
|---|---:|---:|---|---|---:|---|
| Vylor Inc. (CIK 2128626) | Unranked | Unranked | Missing / unavailable → 0.0 at zero weight | Missing | 20 → 20 | No |
| MSG Rangers Corp. (CIK 2132873) | Unranked | Unranked | Missing / unavailable → 0.0 at zero weight | Missing | 20 → 20 | No |

**Result:** 0 of 2 positions changed rank; 0 candidates ranked in either run. The equity-incentive points were invariant. This validates that zeroing the market-cap weight leaves the other available factor points unchanged, but it does **not** demonstrate a meaningful real-data ranking sensitivity because both names lack market-cap and insider-ownership inputs. Do not present the result as a successful rank-change demonstration. The separate fictional example is only a code demonstration.

**Reproduce:** `WEEK_5/team-desk/.venv/bin/python -B WEEK_7/spinoff_review/replay_updated_snapshot.py --desk WEEK_7/team-desk-current` (adjust the paths to the checked team desk and its Python environment). The detailed machine output is in [updated_comparison.json](updated_comparison.json); source limitations are in [UPDATED_SOURCE_REVIEW.md](UPDATED_SOURCE_REVIEW.md).
