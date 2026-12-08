# Team 7 capstone presentation plan

**Format:** 10 minutes, following Dr. Zhang's Dec. 5 suggestion. Start the instructor-assigned ticker first and let the run continue in the background. Use Kroger (KR) as the prepared example; return to the live run near the end.

| Time | Segment | Presenter focus / evidence |
|---:|---|---|
| 0:00–0:45 | Start live run | Enter the instructor's ticker and exact run command; show that the desk is working. Avoid predicting a pass before the run finishes. |
| 0:45–2:00 | Client problem and product | State the investor question and explain that the desk gathers SEC evidence, produces role-based analysis, runs verification, then builds a worksheet view and final report. |
| 2:00–5:15 | Prepared example: KR | Walk through the Q3 2026 filing and the deciding number the Advisor used: comparable-quarter revenue growth of 2.997726% ($34,874M / $33,859M − 1), leading to the model's Hold output. Show the filing-linked claim and the saved worksheet. |
| 5:15–7:15 | What is distinctive | Show the integrated stage flow and saved `skill/`, `team/`, and `worksheet/` artifacts. Explain that the worksheet runs after verification, consumes the saved verified team output, and writes a traceable stage result joined into the final report. Then show the spin-off factor sensitivity check and be explicit that the actual two-name replay produced no rank change because important inputs are missing. |
| 7:15–8:30 | Evidence and limits | Show the human KR audit: 0 wrong claims among 23 checked, but four Q3 disclosures were missing. Clarify automated claim verification is not a complete filing audit or an investment guarantee. |
| 8:30–10:00 | Return to live demo | Inspect the completed output if ready. Report ticker, filing/period, whether Manager and Verifier passed, worksheet status, any missing evidence, and whether it is fit to show. If still running or failed, show the preserved run status and explain the blocker without implying success. |

## Demo checklist

- Before presentation: rehearse the exact environment, command, local key setup, expected runtime and recovery path. Never display the `.env` file or key.
- Prepare KR report, worksheet, audit and stage-artifact links in separate tabs.
- Have the README and saved run status ready if the unknown ticker is slow.
- Say which values are sourced facts, calculated metrics, assumptions and unavailable inputs.
- Do not claim the spin-off screen changed real rankings; the saved real-data comparison did not.
- The professor described this format as a suggestion, not an added project requirement.
