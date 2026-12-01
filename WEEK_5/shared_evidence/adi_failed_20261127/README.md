# ADI run: failed and late

The November 27, 2026 run failed. It did not produce a complete verified report, worksheet, final joined report, or worksheet view. The draft contains an incomplete Advisor recommendation that did not pass the desk as a complete report; it should not be treated as a verified investment view. `incomplete_draft.md` and `partial_verifier_output_failed.md` are partial audit artifacts, not finished research.

The Research Analyst input exceeded the model's context budget in both attempts: the first used an estimated 73,353 input tokens, an 8,192-token output allowance, and a 2,048-token safety margin, against a 65,536-token window. The desk refused to silently discard source material. Other roles and verification ran on partial output, but the overall status remained failed. Zero unresolved numbers among the claims that the verifier processed does not make an incomplete report a passing report.

The earnings 8-K was accepted November 24, 2026 at 7:03:22 a.m. Eastern: https://www.sec.gov/Archives/edgar/data/6281/000000628126000087/0000006281-26-000087-index.html. The course's 24-hour deadline passed November 25 at 7:03:22 a.m. Eastern. The run used the 10-K accepted November 24 at 4:05:47 p.m. Eastern, which was not available when the earnings 8-K was accepted. This is a retrospective failed attempt and is not evidence of a timely decision.

The model provider was Purdue GenAI Studio, configured with gpt-oss:120b. A future retry requires an evidence-preserving approach to the oversized Research Analyst input; the failed local run and its original status must remain intact.
