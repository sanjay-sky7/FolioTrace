# Evaluation report — actual local execution

**29 diverse questions; 29/29 passed (100.00%).** The benchmark is synthetic, jointly developed with the system, and not a held-out industry benchmark. Live vision inference is unverified; mock tests cover its contract only.

| Metric | Measured value |
|---|---:|
| Ingestion latency (6-page PDF, uncached) | 3856.01 ms |
| Evidence items | 73 |
| Median local QA latency (excludes HTTP overhead) | 0.21 ms |
| Mean local QA latency | 0.28 ms |
| Maximum local QA latency | 1.21 ms |
| Estimated external inference cost | USD 0.00 |
| API / reliability tests | 12 passed |

## Per-question results

The CSV/JSON preserve the question, expected/actual, source pages, full evidence text/cells/coordinates, pass/fail and latency. A correct abstention counts as a pass when the question was designed to lack evidence.

| ID | Question | Expected | Actual | Pages | Result |
|---|---|---|---|---|---|
| T01 | What is the reporting year? | 2025 | 2025 | 1 | PASS |
| T02 | What is the headquarters? | Pune | Pune | 1 | PASS |
| T03 | Who is the project owner? | Asha Mehta | Asha Mehta | 1 | PASS |
| T04 | What is the audit status? | Complete | Complete | 1 | PASS |
| T05 | What is the target margin? | 15% | 15% | 1 | PASS |
| T06 | What is the revenue for Q2? | 18 INR lakhs | 18 INR lakhs | 2 | PASS |
| T07 | What is the expense for Q4? | 15 INR lakhs | 15 INR lakhs | 2, 3 | PASS |
| T08 | Which quarter has the highest revenue? | Q4: 24 INR lakhs | Q4: 24 INR lakhs | 2, 3 | PASS |
| T09 | Which quarter has the lowest expense? | Q1: 8 INR lakhs | Q1: 8 INR lakhs | 2, 3 | PASS |
| T10 | What is the total revenue? | 74 INR lakhs | 74 INR lakhs | 2, 3 | PASS |
| T11 | What is the difference between Q4 and Q1 revenue? | 12 INR lakhs | 12 INR lakhs | 2, 3 | PASS |
| T12 | What is the average expense? | 11.75 INR lakhs | 11.75 INR lakhs | 2, 3 | PASS |
| T13 | What is East value in the chart? | 60 | 60 | 4 | PASS |
| T14 | Which region has the highest value in the chart? | South: 120 | South: 120 | 4 | PASS |
| T15 | Which region has the lowest value in the chart? | East: 60 | East: 60 | 4 | PASS |
| T16 | What is the difference in North and South in the chart? | 40 | 40 | 4 | PASS |
| T17 | What is the total value in the chart? | 360 | 360 | 4 | PASS |
| T18 | Which stage directly follows Capture in the system diagram? | Validate | Validate | 5 | PASS |
| T19 | Which stage is the final destination in the system diagram? | Archive | Archive | 5 | PASS |
| T20 | What is the inspection date? | 16 June 2025 | 16 June 2025 | 6 | PASS |
| T21 | Who is the inspector? | Ravi Shah | Ravi Shah | 6 | PASS |
| T22 | What is the combined primary capacity and backup capacity? | 200 | 200 | 6 | PASS |
| T23 | What is the project owner and inspector? | Project owner: Asha Mehta; Inspector: Ravi Shah | Project owner: Asha Mehta; Inspector: Ravi Shah | 1, 6 | PASS |
| T24 | What is the CEO's email address? | Insufficient | Insufficient | — | PASS |
| T25 | What is the difference in revenue? | Insufficient | Insufficient | — | PASS |
| T26 | What is the projected revenue next year? | Insufficient | Insufficient | — | PASS |
| T27 | What is the equipment status? | Operational | Operational | 6 | PASS |
| T28 | What is the Output Actual for Line B? | 67 | 67 | 3 | PASS |
| T29 | Which line has the highest Output Planned? | Line B: 65 | Line B: 65 | 3 | PASS |

## Scoring and interpretation

Strict normalized exact answer, exact expected page set, valid evidence references/bounding boxes, correct evidence status, no processing error. Visual semantics not independently machine verified.

A strict exact answer match can penalize equivalent phrasing in live vision mode. Live vision results need independent manual semantic adjudication. The local engine initially failed two diagram questions; implementing explicit arrow geometry resolved those failures. Merged header and unit provenance cases were then added. No live model results are fabricated.
