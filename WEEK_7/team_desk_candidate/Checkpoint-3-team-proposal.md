# Team 7 — Checkpoint 3
**Client:** An investor seeking absolute return.

## The desk

```mermaid
flowchart TD
    A["Run desk.py"] -->|screen| S["Run the seeker and select the top ticker"]
    A -->|ticker| R["Look up the ticker in the registry"]
    S --> K["Prepare the seeker skill output"]
    R --> K
    K -->|"skill/seeker_output.txt"| T["Run and verify the agent team"]
    T -->|"team/worksheet_input.json"| W["Run the worksheet"]
    T -->|"team/verified_report.md"| F["Assemble the final report"]
    W -->|"worksheet/worksheet.md"| F
    F -->|"final_report.md"| H["Run the final output hook"]
```

The file paths are relative to the same run folder. The output hook checks files after each stage, including the final report. If a check fails, the desk stops and preserves the run folder.

[Team desk repository and README](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/lab08-team-share/README.md)

## The joins

The seeker is a pipeline step when the command runs in screen mode. The Research Analyst may quote the saved seeker output and must never recompute its values.

The worksheet uses a **pipeline join**. After the agent team passes verification, the desk writes `team/worksheet_input.json` and passes it to the worksheet. The final report lists the filings on its first line and puts the worksheet below the verified team report.

We used the saved ADIG practice run to check the file paths in this diagram.

## We own

Our team owns the spin-off screen’s market-cap sensitivity check. We will use the same saved registry and compare the original ranking with a ranking that sets the market-cap weight to zero. We will record which positions change and verify that the insider ownership and management equity incentive scores stay the same.

## Roles

- **Hermione Jiang** maintains the `desk.py` integration, documents the pipeline join and output hook, ran and published the Week 6 ADI report, and compiles and submits the team's Checkpoint 3 proposal.
- **Joseph Huntine** runs the desk on the two tickers selected by another team and prepares the three-column comparison for one of them.
- **Shashank Gopalakrishnan** is responsible for Team 7’s Week 6 live record. He selected the ADI earnings release and documented the run setup.

## Lab 09 testing

Joseph Huntine tested the joined desk on Alphabet (GOOG) and Microsoft
(MSFT) using saved, verified team reports. Both final reports include a
worksheet view and reproduced exactly in offline replay.

The three-column comparison shows that the join preserved the checked core claims and carried the worksheet view into the final report.

[Final reports, worksheets, and three-column comparisons](https://github.com/Jhuntine/Financial-Analysis/blob/00b65aaa9387a82e80ad64a8bba830fd1605a5cb/Checkpoint%203/Completed_Worksheets_2026-11-22/README.md)

**Manual and cross-team spot-check.** Hermione Jiang (Team 7) checked quarterly revenue for the three months ended September 30, 2026. Jason, a member of another team, also checked both figures. Both amounts matched the joined reports and the corresponding SEC exhibits. Alphabet (GOOG) reported $127,577 million (Exhibit 99.1, saved line 154), and Microsoft (MSFT) reported $92,279 million (Exhibit 99.1, saved line 167).

## Live record

[Team 7 live reports](https://github.com/hermione0305/FIN67110-AI-Equity-Research/tree/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live)

| Week / ticker | Release | EDGAR Accepted (ET) | GitHub commit (ET) | Within 24 hours |
| --- | --- | --- | --- | --- |
| Week 6 / ADI | [FY2026 Q4 earnings 8-K](https://www.sec.gov/Archives/edgar/data/6281/000000628126000087/0000006281-26-000087-index.htm) | Nov 24, 2026, 7:03:22 a.m. | [Nov 24, 2026, 12:40:16 p.m.](https://github.com/hermione0305/FIN67110-AI-Equity-Research/blob/a38efecb3853904368f79cc8d12e190d39c9c861/runs/live/ADI_2026-11-24_12-37-52_083862-0500_a5ba5da0f8/final_report.md) | Yes (5h 36m 54s) |

The final report includes the worksheet view and passed the output hook. The worksheet is labeled `practice / after` and excluded from hit-rate scoring.
