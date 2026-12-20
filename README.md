# FolioTrace | Multimodal Document Intelligence Engine

**Klarixa technical assignment | Submission by Sanjay Yadav**

A runnable PDF question-answering system that returns evidence-grounded answers, page-level provenance and normalized source bounding boxes. It offers a zero-API-cost local inference path and an optional vision-language-model path for complex, arbitrary visual content.

## Evaluation highlights

The FolioTrace dashboard supports drag-and-drop PDF ingestion, page navigation and zoom, cited-region highlights, question history and explicit evidence status. No frontend library or internet connection is required for local mode.

| Metric | Offline | Live vision (Gemini) |
|---|---:|---:|
| Strict benchmark passes | **29/29 (100%)** | **16/29 (55.17%)** |
| Manual semantic answer correctness | 29/29 (strict matches) | 25/29 (86.21%) |
| Median QA latency | 0.46 ms | 3714.44 ms |
| Mean QA latency | 0.73 ms | 4251.89 ms |
| Ingestion time | 3251.28 ms | 3296.26 ms |
| Indexed evidence items | 73 | 73 |
| Recorded external inference estimate | $0.00 | $0.00 |
| Ingestion warnings | 0 | 0 |

12/12 API and reliability tests also passed on the local Windows system (1.77 s; one dependency deprecation warning). The live model was configured as Gemini through the compatible API. Its model identifier is not captured in the raw evaluation JSON. These are actual runs supplied by the submitter on 20 December 2026, from the same six-page synthetic benchmark. Manual vision scores do not replace the original strict score. The benchmark is not a blind generalization study; recorded cost is not verified billing. See [evaluation summary](docs/EVALUATION.md), [case-by-case vision review](docs/VISION_EVALUATION.md) and raw JSON/CSV results.

## 1. Quick start (local mode, no API key required)

Prerequisites: Python 3.11 or 3.12, Tesseract OCR (English language data), and a terminal. On Ubuntu/Debian install `sudo apt-get update && sudo apt-get install -y tesseract-ocr`. On Windows, install Tesseract OCR and add its installation directory to PATH; run `tesseract --version` to verify. On macOS, `brew install tesseract`.

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell (instead of the preceding command):
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** for the upload/question UI with clickable source regions, or **http://127.0.0.1:8000/docs** for interactive Swagger REST documentation. Upload `eval/benchmark.pdf` to try the system immediately. Example: “Which quarter has the highest revenue?” The local response is `Q4: 24 INR lakhs`, with page 2 and 3 table rows and the source unit note.

Docker alternative: `docker build -t klarixa-engine .` then `docker run --rm -p 127.0.0.1:8000:8000 klarixa-engine`. Mount a volume at `/app/data` for persistence (ensure the container user can write there). Docker configuration is supplied but the image was not built in the evaluation environment.

## 2. Enable the general-purpose vision path (recommended for unfamiliar documents)

Copy `.env.example` to `.env` and set `VISION_API_KEY` to your own API key. Use `VISION_MODEL` and `VISION_BASE_URL` to choose a vision-capable chat-completions provider that supports JSON responses. For the live Gemini run, the configuration used the Google OpenAI-compatible endpoint with `VISION_MODEL=gemini-3.5-flash-lite` and `VISION_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`. The selected model must be available to your account. Never commit secrets. Provider quotas and pricing vary; use actual rates for the optional cost variables. Leave rates unset if unknown.

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --env-file .env
```

The default `auto` mode uses the vision provider if a key is configured, otherwise the local engine. Use `local` to avoid external inference or `vision` to explicitly request it. In vision mode, selected rendered PDF pages and evidence text are sent to the configured provider; only upload documents you are authorized to disclose. Provider errors produce an insufficient response with an explicit error code, not a fabricated answer. If provider pricing variables are unset, cost is `null`; actual provider bills may differ.

**Verification boundary:** Both local inference and live vision inference were exercised on the synthetic benchmark. Mock tests verify several failure and citation-validation cases. The live run produced 16/29 strict passes and 25/29 manually correct answers; incomplete comparative citations and four substantive failures remain. The provider integration is functional, not universally accurate.

## 3. REST contract

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service availability and vision configuration |
| POST | `/v1/documents` | Multipart `file` PDF; returns document ID, page count, warnings, cache state and ingestion latency |
| GET | `/v1/documents/{id}` | Document metadata |
| POST | `/v1/documents/{id}/questions` | JSON `question` and optional `mode` (`auto`, `local`, `vision`) |
| GET | `/v1/documents/{id}/pages/{page}` | Rendered JPEG page for visual citation inspection |

```bash
curl -F "file=@eval/benchmark.pdf" http://127.0.0.1:8000/v1/documents
# Replace DOCUMENT_ID with the response's document_id.
curl -X POST http://127.0.0.1:8000/v1/documents/DOCUMENT_ID/questions \
  -H 'Content-Type: application/json' \
  -d '{"question":"Which quarter has the highest revenue?","mode":"local"}'
```

The response contains `answer`, `source_pages` (1-based), `evidence` (stable evidence ID, page, kind, text, normalized `[x0,y0,x1,y1]` bounding box and table cells/visual descriptions as applicable), `evidence_status` (`sufficient`/`insufficient`), `reason`, `mode`, `latency_ms`, `estimated_cost_usd`, `processing_error`, plus provider usage metadata when applicable. Empty citations and source pages represent abstention. Bounding boxes use top-left origin and normalized page coordinates.

The actual response to the example is saved as `eval/example_response.json`; all 29 full answers/evidence are in `eval/results_local.json` and CSV. Unsupported questions are answered with an explicit insufficiency response. Invalid uploads return 422, oversized uploads 413, unknown IDs/pages 404. Unexpected ingestion errors return 500 without exposing stack traces to clients.

## 4. Architecture and design decisions

![Architecture diagram](docs/architecture.png)

1. **Ingestion:** PyMuPDF extracts native blocks, table grids and image regions while rendering each page. Pages are cached by SHA-256-derived ID. The original PDF bytes are not persisted; extracted text and page images are. Temporary staging prevents partial manifests from being exposed.
2. **Multimodal evidence:** Text blocks preserve page coordinates. Native tables retain row/header mapping, two-tier merged headers and explicit unit notes; adjacent schemas may supply continued headers. Raster pages use Tesseract OCR plus a color-suppression pass for graphical labels. OCR rows are linked by alignment. A conservative OpenCV recognizer verifies simple horizontally aligned colored nodes and arrowhead orientation. Full page images are retained for the vision path.
3. **Retrieval:** BM25 ranks textual/structured evidence, then aggregates page relevance and adds adjacent pages. Documents up to the configured page budget are supplied in full. Larger documents use a bounded selection (default 6 pages), a latency/cost trade-off. The local engine checks structured evidence across all ingested pages rather than relying on truncated retrieval.
4. **Reasoning:** Local QA uses explicit label/column matching, numeric operations (sum, min/max, mean, absolute difference), and limited pixel-derived chart/diagram facts. Vision QA receives full rendered pages plus evidence, and is prompted to inspect layout, axes, legends, diagrams and calculation operands. Vision answers must use supplied IDs and verbatim text quotes or specific visual descriptions.
5. **Grounding:** Citation IDs, quote occurrence, page bounds, and evidence status are validated before returning a sufficient vision answer. For inferred table headers and unit notes, related provenance is included. The UI shows the page and highlighted region. These checks establish provenance, not formal semantic entailment or pixel-level truth of a model's description.
6. **Observability:** Structured logs capture ingestion/QA latency, mode, document ID, cache hit, warnings, failures and estimated provider cost. Cost is token usage times configured USD-per-million-token rates. Local inference incurs zero API cost, not zero hardware cost. No raw question or document text is written to application telemetry by design.

### Capability coverage

| Assignment requirement | Implementation |
|---|---|
| Text & layout | Native blocks with bounding boxes; OCR for scanned/image-heavy pages; full-page vision |
| Tables | Cell evidence, multi-tier merged-header heuristic, adjacent-page header and unit provenance |
| Graphs & charts | OCR of printed values and horizontal alignment; vision for scales, legends, unlabelled values and trends |
| Images & diagrams | Embedded regions, simple directed-chain geometry + OCR; general vision reasoning |
| Numerical reasoning | Deterministic local arithmetic on same-unit structured data; vision calculation prompt |
| Cross-page reasoning | All local evidence; ranked pages and neighbors for vision; every supporting page cited |
| Insufficient evidence | Conservative abstention, invalid citation rejection, explicit processing failures |

## 5. Reproduce evaluation

```bash
python -m pip install -r requirements-dev.txt
python -m eval.make_fixture
python -m eval.run --mode local
python -m pytest -q
# Optional live evaluation, only after configuring a real key in the shell:
# python -m eval.run --mode vision --output eval/results_vision.json
```

`eval/benchmark.pdf` is a synthetic six-page PDF with a two-column summary, financial table spanning two pages, merged group header, raster bar chart, raster flow diagram and scanned page. `eval/questions.json` contains independent expected answers/page sets; the application contains no fixture-specific names or values. The runner calls the REST endpoints using FastAPI's TestClient, records actual answers and full evidence, and scores exact normalized answer, exact source page set, correct evidence status, valid evidence IDs/coordinates, and absence of processing errors. `tests/test_api.py` includes a separately generated unseen PDF, cache/limit/error handling and mocked vision validation. The benchmark is intentionally small and synthetic; it does not establish universal accuracy. The fixture and engine were developed together, so results should be treated as an engineering demonstration rather than held-out generalization evidence. For a stronger assessment, run blind independent PDFs, add human visual-evidence grading and compare multiple VLMs.

See `docs/EVALUATION.md` for measured results, `docs/VISION_EVALUATION.md` for manual adjudication and `eval/results_local.*` and `eval/results_vision.*` for raw expected/actual answers, citations and pass/fail. Run Tesseract verification before ingesting; if cached OCR output is incomplete, remove only the affected cached document directory.

## 6. Known limitations and next steps

- Local mode does not answer unrestricted narrative questions; it cannot reliably understand arbitrary diagrams, scatter plots, stacked charts, images without readable text, or charts without printed values. Its diagram recognizer is limited to simple horizontal colored-node chains with dark arrows. Use vision mode for broader multimodal reasoning.
- OCR currently uses English, may fail on low-quality scans, handwriting, rotated or highly stylized text. Page images are capped at 1,800 pixels on the longest side; tiny chart labels may be unreadable. Improve with high-resolution tiled crops, orientation detection and multilingual OCR.
- Table extraction is strongest for ruled native tables. Merged-cell and header continuation rules are heuristics; unrelated adjacent tables of identical schema may be confused. Borderless and scanned tables require vision or a dedicated table model. Add explicit table identity/layout embeddings and robust cell-level spans.
- Local reasoning uses exact labels and limited operations, not deep semantic parsing. Unknown question qualifiers, similarly named metrics and mixed-unit inputs can be challenging. No unsupported conversion or general inference is intended. More formal typed query plans and unit normalization are future improvements.
- BM25 is inexpensive but can miss semantically related content and textless images in long PDFs. Add dense text and vision embeddings, reranking and iterative retrieval. A bounded page budget can lead to abstention or incomplete context.
- Vision output validation checks citation provenance/shape, not semantic entailment. A real model may still misread a chart or cite an irrelevant region. Add independent answer verification, calibrated uncertainty and human evaluation on unseen PDFs.
- A full model-specific pricing table was deliberately not hard-coded. Set actual provider rates for approximate cost. The recorded live benchmark estimate was $0 under the configured rates; the provider invoice was not inspected.
- Prototype intended for a trusted single-user environment. No auth, per-user isolation, encryption, rate limits, automatic deletion or distributed job queue. A content-hash ID is not an access control mechanism. For public deployment add authentication, tenant-scoped IDs, quotas, isolated workers, encrypted storage, deletion/TTL, network and request limits. PDF parsing/OCR can be resource-intensive even within limits. Use a reverse proxy request-size limit and sandbox workers for untrusted uploads.
- Ingestion is synchronous; for large documents migrate to a background worker and job-status API. Cache currently persists until manual deletion of the `data` directory. Changing extraction logic may require clearing old cache.
- PyMuPDF is AGPL/commercial dual-licensed; evaluate licensing obligations before proprietary commercial deployment.

## 7. Repository map

```
app/engine.py          extraction, retrieval, reasoning, grounding, telemetry
app/visual.py          pixel-level flow diagram recognizer
app/main.py            FastAPI service
app/index.html         browser UI and source-region viewer
eval/make_fixture.py   reproducible synthetic PDF generator
eval/benchmark.pdf     six-page evaluation document
eval/questions.json    expected answer and source annotations
eval/run.py            REST-level benchmark scorer
eval/results_local.*   measured offline per-question results and evidence
eval/results_vision.*  measured live per-question results and evidence
eval/example_response.json complete example API answer
tests/test_api.py      unseen PDF, failures, API and provider-mock tests
docs/architecture.*   editable Graphviz source, SVG and PNG
docs/EVALUATION.md    evaluation summary and limitations
docs/VISION_EVALUATION.md manual vision adjudication
docs/Technical_Submission.pdf final technical report
Dockerfile            container setup
```
