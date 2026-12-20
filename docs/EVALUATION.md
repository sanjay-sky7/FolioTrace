# Evaluation report - final measured runs

The six-page synthetic benchmark is jointly developed with the engine and is not a held-out generalization study. Both final raw files were produced on the submitter's Windows laptop on 20 December 2026, after OCR was restored. The initial degraded offline attempt (17/29 with 43 evidence items) is superseded by the final healthy local run. Both healthy runs index 73 evidence items and have zero ingestion warnings. The live provider was reported as Gemini; the JSON does not independently record its model ID. Inference settings and account access can change.

| Metric | Local | Vision |
|---|---:|---:|
| Strict passes | 29/29 | 16/29 |
| Strict pass rate | 100.00% | 55.17% |
| Median QA latency (ms) | 0.46 | 3714.44 |
| Mean QA latency (ms) | 0.73 | 4251.89 |
| Max QA latency (ms) | 3.53 | 14447.92 |
| Ingestion latency (ms) | 3251.28 | 3296.26 |
| Evidence items | 73 | 73 |
| Recorded processing_error cases | 0 | 0 |
| Estimated API cost (USD) | 0 | 0 |

The $0 vision result reflects configured estimates; actual provider bills were not inspected. Question latency excludes HTTP overhead and includes model response time in vision mode. API tests separately passed 12/12 on the laptop (1.77 s, one deprecation warning). The original scorer uses normalized exact answer, exact page set, valid evidence references/bounding boxes, correct status and no processing error.

## Manual live-model review

- Answer and designated abstention correctness: **25/29 (86.21%)**.
- Semantic correctness plus exact page set and automated evidence validity: **24/29 (82.76%)**.
- Comprehensive cited support under manual review: **21/29 (72.41%)**.

These are additional manual metrics, not replacement automated scores. Four substantive failures and four incompletely cited comparisons are explained in [VISION_EVALUATION.md](VISION_EVALUATION.md). In particular, a sufficient result with real evidence IDs can still be semantically wrong.

## All 29 cases - raw automatic outcome

Detailed evidence records, bounding boxes, full responses, reasons, and per-case latency are preserved in `eval/results_local.json` and `eval/results_vision.json` (and their CSVs).

| ID | Question | Expected | Local actual | Vision actual | Expected / local / vision pages | Local / vision strict |
|---|---|---|---|---|---|---|
| T01 | What is the reporting year? | 2025 | 2025 | 2025 | 1 / 1 / 1 | PASS / PASS |
| T02 | What is the headquarters? | Pune | Pune | Pune | 1 / 1 / 1 | PASS / PASS |
| T03 | Who is the project owner? | Asha Mehta | Asha Mehta | Asha Mehta | 1 / 1 / 1 | PASS / PASS |
| T04 | What is the audit status? | Complete | Complete | Complete | 1 / 1 / 1 | PASS / PASS |
| T05 | What is the target margin? | 15% | 15% | 15% | 1 / 1 / 1 | PASS / PASS |
| T06 | What is the revenue for Q2? | 18 INR lakhs | 18 INR lakhs | INR 18 lakhs | 2 / 2 / 2 | PASS / FAIL |
| T07 | What is the expense for Q4? | 15 INR lakhs | 15 INR lakhs | 15 INR lakhs | 2, 3 / 2, 3 / 2, 3 | PASS / PASS |
| T08 | Which quarter has the highest revenue? | Q4: 24 INR lakhs | Q4: 24 INR lakhs | Q4 has the highest revenue with 24 INR lakhs. | 2, 3 / 2, 3 / 2, 3 | PASS / FAIL |
| T09 | Which quarter has the lowest expense? | Q1: 8 INR lakhs | Q1: 8 INR lakhs | Q1 has the lowest expense with 8 INR lakhs. | 2, 3 / 2, 3 / 2 | PASS / FAIL |
| T10 | What is the total revenue? | 74 INR lakhs | 74 INR lakhs | 54 INR lakhs (Q1 Revenue: 12 + Q2 Revenue: 18 + Q3 Revenue: 20 + Q4 Revenue: 24 = 74? Wait: 12 + 18 = 30; 30 + 20 = 50; 50 + 24 = 74 INR lakhs) | 2, 3 / 2, 3 / 2, 3 | PASS / FAIL |
| T11 | What is the difference between Q4 and Q1 revenue? | 12 INR lakhs | 12 INR lakhs | 12 INR lakhs | 2, 3 / 2, 3 / 2, 3 | PASS / PASS |
| T12 | What is the average expense? | 11.75 INR lakhs | 11.75 INR lakhs | 11.75 INR lakhs | 2, 3 / 2, 3 / 2, 3 | PASS / PASS |
| T13 | What is East value in the chart? | 60 | 60 | 60 | 4 / 4 / 4 | PASS / PASS |
| T14 | Which region has the highest value in the chart? | South: 120 | South: 120 | South | 4 / 4 / 4 | PASS / FAIL |
| T15 | Which region has the lowest value in the chart? | East: 60 | East: 60 | East has the lowest value in the chart with 60 units. | 4 / 4 / 4 | PASS / FAIL |
| T16 | What is the difference in North and South in the chart? | 40 | 40 | Based on the Regional shipments chart on page 4, North shipments are 80 units and South shipments are 120 units. The difference between South and North is 40 units (Calculation: 120 units - 80 units = 40 units). | 4 / 4 / 4 | PASS / FAIL |
| T17 | What is the total value in the chart? | 360 | 360 | The document does not provide enough reliable evidence to answer this question. | 4 / 4 / None | PASS / FAIL |
| T18 | Which stage directly follows Capture in the system diagram? | Validate | Validate | The document does not provide enough reliable evidence to answer this question. | 5 / 5 / None | PASS / FAIL |
| T19 | Which stage is the final destination in the system diagram? | Archive | Archive | Archive | 5 / 5 / 5 | PASS / PASS |
| T20 | What is the inspection date? | 16 June 2025 | 16 June 2025 | 16 June 2025 | 6 / 6 / 6 | PASS / PASS |
| T21 | Who is the inspector? | Ravi Shah | Ravi Shah | The inspector is Ravi Shah. | 6 / 6 / 6 | PASS / FAIL |
| T22 | What is the combined primary capacity and backup capacity? | 200 | 200 | 200 | 6 / 6 / 6 | PASS / PASS |
| T23 | What is the project owner and inspector? | Project owner: Asha Mehta; Inspector: Ravi Shah | Project owner: Asha Mehta; Inspector: Ravi Shah | The project owner is Asha Mehta and the inspector is Ravi Shah. | 1, 6 / 1, 6 / 1, 6 | PASS / FAIL |
| T24 | What is the CEO's email address? | Abstain | The document does not provide enough reliable evidence to answer this question. | The document does not provide enough reliable evidence to answer this question. | None / None / None | PASS / PASS |
| T25 | What is the difference in revenue? | Abstain | The document does not provide enough reliable evidence to answer this question. | Since the question does not specify which quarters to compare, the revenue differences between each pair of quarters are as follows: Q1 to Q2 is 6 INR lakhs (18 - 12), Q1 to Q3 is 8 INR lakhs (20 - 12), Q1 to Q4 is 12 INR lakhs (24 - 12), Q2 to Q3 is 2 INR lakhs (20 - 18), Q2 to Q4 is 6 INR lakhs (24 - 18), and Q3 to Q4 is 4 INR lakhs (24 - 20). | None / None / 2, 3 | PASS / FAIL |
| T26 | What is the projected revenue next year? | Abstain | The document does not provide enough reliable evidence to answer this question. | The document does not provide enough reliable evidence to answer this question. | None / None / None | PASS / PASS |
| T27 | What is the equipment status? | Operational | Operational | Operational | 6 / 6 / 6 | PASS / PASS |
| T28 | What is the Output Actual for Line B? | 67 | 67 | 67 | 3 / 3 / 3 | PASS / PASS |
| T29 | Which line has the highest Output Planned? | Line B: 65 | Line B: 65 | Line B has the highest Output Planned with 65 units (compared to Line A's 50 units). | 3 / 3 / 3 | PASS / FAIL |

## Conclusion

On this benchmark local deterministic extraction is faster, with higher strict correctness, while live vision enables broader visual reasoning but can over-abstain, contradict itself, or cite incomplete comparative evidence. This does not establish the superiority of either approach on unseen documents. Future work: typed numeric plans, independent semantic validation, complete operand citations, and blind diverse PDF evaluation.
