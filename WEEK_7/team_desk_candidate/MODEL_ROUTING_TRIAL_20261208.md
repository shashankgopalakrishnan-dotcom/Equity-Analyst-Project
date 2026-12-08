# Purdue model-routing trial — December 8, 2026

## Setup

This is a local experiment in `team_desk_candidate`; it is not yet merged into the team repository. The API key was read through a temporary ignored `.env` symlink to the workspace `.env`; the symlink was removed after the runs. No key value is recorded here.

The router assigned Qwen `qwen2.5:72b` to Research Analyst, Gemma 4 `gemma4:26b-a4b` to Financial Analyst, and gpt-oss `gpt-oss:120b` to Investment Advisor, Strategy Manager, and Verifier. Purdue's model-list endpoint confirmed all three IDs were available. Research Analyst output was capped at 6,144 tokens, with the existing 2,048-token safety reserve.

## TOL

Run: `runs/model-routing-test/TOL_2026-12-08_15-14-49_338308-0500_7b6a2189d6`

- The initial Research Analyst packet was losslessly packed as `source_record_table_v2`. Estimated input was 56,061 tokens; with 6,144 output tokens and 2,048 safety tokens, the estimate was 64,253 of 65,536. Qwen returned a structured result (`finish_reason=stop`).
- The Research Analyst repair packet estimated 57,783 input + 6,144 output + 2,048 safety = 65,975, so the local guard blocked the request before an API call.
- Gemma's initial Financial Analyst request fit its local budget (16,100 input + 16,384 output + 2,048 safety). Purdue returned `finish_reason=length`, so that response was rejected. The Financial Analyst repair returned a parseable result.
- The advisor, manager, and all 11 semantic verifier batches completed. The overall team status remained failed because the required analyst stages had failed; no worksheet or final report was produced.

## SNOW

Run: `runs/model-routing-test/SNOW_2026-12-08_15-24-25_106935-0500_7234a2adf4`

- The initial Research Analyst packet was losslessly packed as `source_record_table_v2`: 60,666 estimated input + 6,144 output + 2,048 safety = 68,858, above the 65,536-token limit. The local guard blocked it before a Qwen API call.
- The remaining run was stopped after this hard failure to avoid spending model calls on a run that could not pass. This SNOW attempt is incomplete and has no final report or worksheet.

## Check and conclusion

`python -B test_purdue_api.py` passed all 8 tests, including role routing and the reduced Research Analyst output allowance. `py_compile` passed for the modified Python modules. `pytest` is not installed in the available environment, so the tests were run with the module's built-in `unittest` runner.

The model switch did **not** eliminate the context failure. It made the initial TOL Research Analyst request fit and complete, but the repair still exceeded the budget; SNOW's initial request still exceeded it. The separate output-length failure in Gemma's TOL Financial Analyst response also means routing alone does not produce a passing desk run. Next work should reduce or partition Research Analyst evidence without dropping source support, and make its repair packet smaller; separately tune Financial Analyst output so it returns complete JSON. Keep deterministic period checks authoritative.
