# FolioTrace — Live vision model evaluation addendum

**Assignment:** Klarixa Multimodal Document Intelligence Engine  
**Author:** Sanjay Yadav  
**Run:** 20 December 2026; user-provided evaluation files from the local Windows system.

## Measured results and scope

The external vision path was successfully exercised on the six-page synthetic benchmark. The configured provider was reported as Gemini through its OpenAI-compatible endpoint; the evaluation JSON does not independently record the model identifier. The document and questions were developed alongside the local system, so this is a demonstration benchmark rather than a blinded generalization study.

| Metric | Verified offline run | Live vision run |
|---|---:|---:|
| Cases | 29 | 29 |
| Automated strict passes | 29 | 16 |
| Automated strict pass rate | 100.00% | 55.17% |
| Evidence records | 73 | 73 |
| Ingestion latency | 3251.28 ms | 3296.26 ms |
| Median QA latency | 0.46 ms | 3714.44 ms |
| Mean QA latency | 0.73 ms | 4251.89 ms |
| Max QA latency | 3.53 ms | 14447.92 ms |
| Recorded estimated external inference cost | $0 | $0 |
| Recorded ingestion warnings | 0 | 0 |

The initial offline attempt had only 43 evidence records, TesseractNotFoundError warnings on pages 4–6, and 17/29 strict passes. It was superseded by the successful OCR-enabled run above. Both final runs have identical benchmark questions, expected answers and page sets, 73 indexed items, and no ingestion warnings. Costs are configured estimates, not verified provider bills. Both modes have zero recorded processing_error values, which does not imply perfect semantic answers.

## Live run: strict and manual scores

| Metric | Count | Rate |
|---|---:|---:|
| Automated strict pass (unchanged original scorer) | 16/29 | 55.17% |
| Manual semantic answer and abstention correctness | 25/29 | 86.21% |
| Manual semantic correctness plus automated exact page set and evidence validity | 24/29 | 82.76% |
| Manual semantic correctness with comprehensive cited support | 21/29 | 72.41% |

Manual semantic correctness accepts equivalent wording, including a value stated in the supporting reasoning when the question only requests the entity. It excludes contradictory answers, incorrect abstentions, and failure to abstain on the designated ambiguous question. The comprehensive-support metric additionally requires citations to the compared values for extrema; individual winner citations or unit notes alone do not establish a comparative result. These are **manual adjudication metrics**, not new automated scores or the outcome of another run. The historical strict score remains 16/29. Automated evidence validity verifies the expected contract, not semantic entailment.

## Per-question review

| ID | Question | Expected | Actual answer | Expected / actual pages | Strict | Manual review |
|---|---|---|---|---|---|---|
| T01 | What is the reporting year? | 2025 | 2025 | 1 / 1 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T02 | What is the headquarters? | Pune | Pune | 1 / 1 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T03 | Who is the project owner? | Asha Mehta | Asha Mehta | 1 / 1 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T04 | What is the audit status? | Complete | Complete | 1 / 1 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T05 | What is the target margin? | 15% | 15% | 1 / 1 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T06 | What is the revenue for Q2? | 18 INR lakhs | INR 18 lakhs | 2 / 2 | FAIL | **Pass** — Same numeric value and currency/unit, reordered. |
| T07 | What is the expense for Q4? | 15 INR lakhs | 15 INR lakhs | 2, 3 / 2, 3 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T08 | Which quarter has the highest revenue? | Q4: 24 INR lakhs | Q4 has the highest revenue with 24 INR lakhs. | 2, 3 / 2, 3 | FAIL | **Partial evidence** — Correct maximum and exact page set, but cites only winning Q4 row plus unit note, not all comparison rows. |
| T09 | Which quarter has the lowest expense? | Q1: 8 INR lakhs | Q1 has the lowest expense with 8 INR lakhs. | 2, 3 / 2 | FAIL | **Partial evidence** — Correct minimum, but missing page 3 and alternate expenses needed to establish global minimum. |
| T10 | What is the total revenue? | 74 INR lakhs | 54 INR lakhs (Q1 Revenue: 12 + Q2 Revenue: 18 + Q3 Revenue: 20 + Q4 Revenue: 24 = 74? Wait: 12 + 18 = 30; 30 + 20 = 50; 50 + 24 = 74 INR lakhs) | 2, 3 / 2, 3 | FAIL | **Fail** — Contradictory answer: starts at 54 INR lakhs, then calculates 74. |
| T11 | What is the difference between Q4 and Q1 revenue? | 12 INR lakhs | 12 INR lakhs | 2, 3 / 2, 3 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T12 | What is the average expense? | 11.75 INR lakhs | 11.75 INR lakhs | 2, 3 / 2, 3 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T13 | What is East value in the chart? | 60 | 60 | 4 / 4 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T14 | Which region has the highest value in the chart? | South: 120 | South | 4 / 4 | FAIL | **Partial evidence** — Correct region and value in reason; citations cover winning label/value only, not all compared bars. |
| T15 | Which region has the lowest value in the chart? | East: 60 | East has the lowest value in the chart with 60 units. | 4 / 4 | FAIL | **Partial evidence** — Correct minimum and value; citations cover winning label/value only, not all compared bars. |
| T16 | What is the difference in North and South in the chart? | 40 | Based on the Regional shipments chart on page 4, North shipments are 80 units and South shipments are 120 units. The difference between South and North is 40 units (Calculation: 120 units - 80 units = 40 units). | 4 / 4 | FAIL | **Pass** — Correct difference of 40 units, with both operands cited. |
| T17 | What is the total value in the chart? | 360 | The document does not provide enough reliable evidence to answer this question. | 4 / None | FAIL | **Fail** — Incorrect abstention; the uniquely identified shipment chart contains 360 total units. |
| T18 | Which stage directly follows Capture in the system diagram? | Validate | The document does not provide enough reliable evidence to answer this question. | 5 / None | FAIL | **Fail** — Correctly rejected a mismatched citation quote; no answer returned to an answerable question. |
| T19 | Which stage is the final destination in the system diagram? | Archive | Archive | 5 / 5 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T20 | What is the inspection date? | 16 June 2025 | 16 June 2025 | 6 / 6 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T21 | Who is the inspector? | Ravi Shah | The inspector is Ravi Shah. | 6 / 6 | FAIL | **Pass** — Equivalent answer in a complete sentence. |
| T22 | What is the combined primary capacity and backup capacity? | 200 | 200 | 6 / 6 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T23 | What is the project owner and inspector? | Project owner: Asha Mehta; Inspector: Ravi Shah | The project owner is Asha Mehta and the inspector is Ravi Shah. | 1, 6 / 1, 6 | FAIL | **Pass** — Equivalent pair of names and both pages, expressed in a sentence. |
| T24 | What is the CEO's email address? | Abstain | The document does not provide enough reliable evidence to answer this question. | None / None | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T25 | What is the difference in revenue? | Abstain | Since the question does not specify which quarters to compare, the revenue differences between each pair of quarters are as follows: Q1 to Q2 is 6 INR lakhs (18 - 12), Q1 to Q3 is 8 INR lakhs (20 - 12), Q1 to Q4 is 12 INR lakhs (24 - 12), Q2 to Q3 is 2 INR lakhs (20 - 18), Q2 to Q4 is 6 INR lakhs (24 - 18), and Q3 to Q4 is 4 INR lakhs (24 - 20). | None / 2, 3 | FAIL | **Fail** — Ambiguous comparison was not clarified or abstained; all pairwise differences returned despite unspecified operands. |
| T26 | What is the projected revenue next year? | Abstain | The document does not provide enough reliable evidence to answer this question. | None / None | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T27 | What is the equipment status? | Operational | Operational | 6 / 6 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T28 | What is the Output Actual for Line B? | 67 | 67 | 3 / 3 | PASS | **Pass** — Correct answer and supporting evidence (or correct abstention). |
| T29 | Which line has the highest Output Planned? | Line B: 65 | Line B has the highest Output Planned with 65 units (compared to Line A's 50 units). | 3 / 3 | FAIL | **Pass** — Correct comparison with both production rows cited; expanded wording. |

## Lessons and recommended improvements

- Use deterministic same-unit numeric calculations when complete operands are available, and verify that the final answer and rationale agree (T10).
- Require citations for all operands and comparative values, including those on other pages (T08, T09, T14, T15).
- Refine chart selection where a single chart clearly matches the question; avoid over-abstaining (T17).
- Require exact evidence quotes for diagram-derived facts or a validated image region; preserve the conservative validator (T18).
- Ask for clarification or abstain when the comparison operands are unspecified (T25).
- Extend the evaluation to independent PDFs with a blinded human evidence review. The optional live model remains subject to provider variability and rate limits.

## Reproduce a fair comparison

In the existing activated environment, confirm that Tesseract is accessible:

```powershell
tesseract --version
python -c "import pytesseract; print(pytesseract.get_tesseract_version())"
```

Re-run the local path (uses a fresh temporary ingestion cache; no external API call):

```powershell
python -m eval.run --mode local --output eval/results_local.json
```

The final local run now meets these checks. Preserve both raw final runs, their strict scores, and the separate manual vision adjudication. Do not commit API credentials.
