# Technical Specification — Universal Markdown Ingestion Engine

The detailed **"how"** to the project brief's **"why"**. Where the brief
([`project-brief.md`](project-brief.md)) sets vision and scope, this document is
the working contract: exact API shapes, module responsibilities, configuration,
error semantics, and the invariants every change must preserve.

If code and this spec disagree, that is a bug in one of them — reconcile them and
note it in [`decisions.md`](decisions.md).

---

## 1. Invariants (do not break these)

1. **Determinism (scoped — see ADR-013, amended by ADR-027).** Fidelity outranks
   strict reproducibility *where fidelity is asked for*. The default paths are
   deterministic and stay so — `clean_markdown()` normalization, the
   PyMuPDF/Mammoth parsers (the **default** document engine, ADR-027), and
   Trafilatura URL extraction all yield byte-identical output for a fixed input
   (no timestamps, no random ordering, no wall-clock-dependent content). The
   **docling** engine (ADR-014; selected per deployment or per request) is
   ML-based and **best-effort**: its Markdown may vary run-to-run, and that is
   intended, not a bug. Do not "fix" it. (Live web pages also legitimately
   change; that is content drift, not a determinism violation — see §7.)
2. **Single contract.** Humans and agents receive the same `MarkdownResponse`
   JSON. There is no consumer-specific response shape.
3. **Normalization is universal.** Every Markdown-producing path ends in
   `cleaner.clean_markdown()`.
4. **Fair-use guards are unconditional.** Every heavy conversion runs inside the
   concurrency semaphore and under the rate limiter.
5. **Layer decoupling.** Frontend ↔ backend communicate only over HTTP; the
   frontend's only backend knowledge is `MARKDOWN_API_BASE`.

---

## 2. API contract

Base URL is the deployed backend (Hugging Face Space). All responses are JSON.
The machine-readable schema is FastAPI's auto-generated `/openapi.json`; the
interactive docs are at `/docs`.

### `GET /ping`
- **Purpose:** liveness/readiness for the UI status badge and background monitors.
- **Rate limit:** exempt (`@limiter.exempt`, honoured by `SlowAPIMiddleware`).
- **200 response:**
  ```json
  {
    "status": "ok",
    "service": "markdown-ingestion-engine",
    "version": "0.10.0",
    "engines": ["docling", "fast", "glm-ocr", "pymupdf"],
    "available_engines": ["fast", "pymupdf"],
    "default_engine": "pymupdf",
    "mcp_endpoint": "/mcp",
    "keyword_methods": ["frequency", "yake"],
    "default_keyword_methods": ["frequency", "yake"]
  }
  ```
  `engines` lists the names a caller may pass as `engine` on a convert request
  (plus the always-accepted `auto`), so a client can offer the choice without
  hard-coding it. `available_engines` is the subset this *deployment* can
  actually run: the local parser plus each remote engine whose service is
  configured. A remote engine that is not configured is still accepted — and
  falls back — so a client should offer only what is listed here (ADR-034).
  `fast` (ADR-059, API 0.18.0) is local and always listed; a client should still
  read it from this list, because an older server rejects it with a 400.
  `default_engine` is the one `auto` resolves to *here* — i.e.
  this deployment's `WISEAU_PDF_ENGINE`, reported as the engine that will
  actually run (anything but `docling`, `glm-ocr` or `fast` runs the local parser). A client uses it
  to label its "auto" option and size a progress estimate (ADR-027).
  `mcp_endpoint` is the path of this deployment's MCP endpoint, or `null` if it
  serves none — `WISEAU_MCP_PATH` may have moved it, so a client discovers the
  connector URL rather than assuming `/mcp` (ADR-029).
  `keyword_methods` is the set of keyword methods this build can actually run
  (the optional ones are absent unless installed) and `default_keyword_methods`
  is what `POST /keywords` runs when a request names none — the same
  offer-what-works contract, applied to §17 (ADR-032).

### `POST /mcp` — the MCP endpoint
- **Purpose:** the agent-facing Model Context Protocol surface, served by this
  app rather than a separate process (ADR-029), so the deployed service URL plus
  this path *is* the connector URL any LLM is given. Speaks MCP's
  streamable-HTTP transport (JSON-RPC), **not** the REST contract above.
- **Path:** `WISEAU_MCP_PATH`, default `/mcp`; published by `/ping` as
  `mcp_endpoint`. Absent entirely when `WISEAU_MCP_MOUNT=0` or the optional MCP
  SDK is not installed.
- **Rate limit:** the default (`60/min`, `1000/day`) — it is an undecorated
  route like any other. The conversions it triggers are limited separately, on
  the convert routes it calls over loopback.
- **Not in `/openapi.json`.** The schema describes the REST contract; advertising
  a JSON-RPC endpoint inside it would mislead a function-calling client.
- **Tools and behaviour:** see [`mcp.md`](mcp.md). Deploying it: see
  [`hosting.md`](hosting.md).

### `GET /metrics`
- **Purpose:** operational counters for *this process* — request/job timings,
  peak concurrency, memory, and which extraction engine served each conversion
  (see §12). Not part of the conversion contract; shape may change without a
  major bump.
- **Rate limit:** the default (`60/min`, `1000/day`), applied by
  `SlowAPIMiddleware` because it carries no explicit `@limiter.limit`. It does no
  heavy work, so it takes no job slot.
- **200 response:** a JSON object; see §12 for the fields.

### `POST /convert/url`
- **Purpose:** render a URL (JS-aware) and extract primary content as Markdown.
- **Rate limit:** `20/minute` per IP.
- **Request body:**
  ```json
  { "url": "https://example.com/article", "engine": "auto", "split_chapters": false }
  ```
  `url` is validated as an `HttpUrl`. `engine` is optional (see the box below);
  on this endpoint it applies only when the URL turns out to serve a **PDF** —
  an HTML page is extracted by Trafilatura regardless. `split_chapters` is
  optional and defaults to `false` (see §15).
- **200 response:** `MarkdownResponse` (see §3).
- **Errors:** `400` the URL resolves to a non-public address and this
  deployment refuses to fetch it (§13), or `engine` names an engine this build
  cannot run; `422` invalid URL (FastAPI validation); `429` rate limited;
  `502` extraction/render failure.

### `POST /convert/file`
- **Purpose:** parse an uploaded PDF, DOCX, or image into Markdown. Scanned /
  handwritten PDFs and image uploads are OCR'd automatically (see §10).
- **Rate limit:** `20/minute` per IP.
- **Request:** `multipart/form-data` with a `file` field and optional `engine`,
  `split_chapters` (see the box below and §15) and `reader` fields. `reader`
  (ADR-055, API 0.16.0): `true` for reader mode (detected page furniture left
  out, a continued table's repeated header row written once), `false` for every
  word as printed; omitted, the deployment's `WISEAU_FURNITURE` decides
  (faithful unless `drop`). Reader mode runs the `furniture` and `tables` passes
  even when `WISEAU_STRUCTURE` does not name them.
- **Constraints:** extension must be `.pdf`, `.docx`, or an image type
  (`.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.webp`, `.gif`); body must
  be non-empty and ≤ `MAX_UPLOAD_BYTES` (default 25 MB). The limit is enforced
  while the part is *streamed*, so an oversized body is refused without being
  assembled in memory.
- **200 response:** `MarkdownResponse`.
- **Errors:** `400` empty upload or an unknown `engine`; `413` too large;
  `415` unsupported type; `429` rate limited; `502` parse failure.

### `POST /convert/bundle`
- **Purpose:** the same conversion as `/convert/file`, returned as a ZIP that
  carries what a Markdown string cannot: the document IR and the images of its
  figures (ADR-052; roadmap 3.4). Added in API 0.15.0.
- **Rate limit:** `20/minute` per IP; one job slot, as `/convert/file`.
- **Request:** `multipart/form-data` with a `file` field and optional `engine`
  and `reader` (as `/convert/file`). No `split_chapters`.
- **Constraints:** as `/convert/file`.
- **200 response:** `application/zip`, `Content-Disposition: attachment;
  filename="<slug>.zip"`, headers `X-Wiseau-Figures` and
  `X-Wiseau-Table-Images` (counts). Entries, in this order, with fixed
  timestamps so the same document gives the same bytes:
  - `document.md`: `/convert/file`'s Markdown, except that each figure with an
    exported image is linked where it stands, `![caption](assets/figure-001.png)`
    (the alt text is the caption a `caption_of` relation links, when the
    captions pass runs), and a table whose cells could not be rebuilt is
    followed by `![Table image](assets/table-001.png)`.
  - `document.json`: the IR (§19), with the structure passes' types and
    relations (§20) and each figure's `asset` path.
  - `assets/figure-NNN.png`, `assets/table-NNN.png`: crops rendered at 150 dpi.
    Figures come from the layout pass's picture regions on scans and from the
    PDF's placed images (≥ 36 pt a side, under 85% of the page) on text-layer
    pages.
- **Errors:** as `/convert/file`.
- Images travel as files beside the Markdown, never inside it: ADR-024 still
  holds for every response.

### `POST /convert/batch`
- **Purpose:** convert several uploaded documents in one request, so "convert
  these thirty reports" is one call rather than thirty against a `20/minute`
  limit, and the client can offer them as one archive (§16, ADR-031).
- **Rate limit:** `5/minute` per IP — tighter than the single-document routes,
  because one request buys up to `MAX_BATCH_FILES` conversions.
- **Request:** `multipart/form-data` with the `files` part **repeated once per
  document**, plus optional `engine` and `reader` (applied to every document,
  as `/convert/file`). `split_chapters` is accepted only as `false`.
- **Constraints:** at most `MAX_BATCH_FILES` documents (default 20); each
  document ≤ `MAX_UPLOAD_BYTES`; the batch as a whole ≤ `MAX_BATCH_BYTES`
  (default 50 MB). Documents are read and converted one at a time, so peak
  memory is one document, not the batch.
- **200 response:** `BatchResponse` (see §3) — returned whenever the *request*
  was valid, even if every document in it failed.
- **Errors:** `400` `split_chapters` was true (mutually exclusive — §16), an
  unknown `engine`, or more than `MAX_BATCH_FILES` documents; `413` the batch
  exceeds `MAX_BATCH_BYTES`; `422` no `files` part; `429` rate limited. A
  *document* that cannot be converted is **not** an error status: it is an entry
  with `status: "error"` inside a 200.

### `POST /convert/url/stream`, `POST /convert/file/stream`, `POST /convert/batch/stream` (ADR-058, API 0.17.0)

The same three conversions, with the same inputs, rate limits and job slot,
answered as **NDJSON** (`application/x-ndjson`): one JSON object a line, sent as
the work happens. Errors found before the work starts (a bad engine, an empty or
oversized upload, a batch over its limits, `split_chapters` on a batch) are
ordinary HTTP errors, exactly as on the plain routes. Once the stream has begun
the status is 200, and a failure arrives as an `error` event.

| `event` | Fields | Meaning |
| ------- | ------ | ------- |
| `queued` | — | Every job slot is busy; this conversion waits. |
| `started` | — | It holds a slot and is running. |
| `document` | `index`, `count`, `source` | Batch only: document `index` of `count` starts. |
| `stage` | `stage`, sometimes `pages`, `ocr_pages` | A stage started: `render`, `extract`, `inspect`, `text_layer`, `ocr`, `mammoth`, `docling`, `glm-ocr`, `structure`, `chapters`, `normalize`. |
| `page` | `page`, `pages`, `method` (`ocr`/`text`), `ocr_done`, `ocr_pages` | A page finished, in page order. |
| `fallback` | `engine`, `reason` | A remote engine failed; the local parser is taking over (ADR-014). |
| `heartbeat` | — | Nothing new for `WISEAU_STREAM_HEARTBEAT_SECONDS` (default 10); the job is alive. |
| `result` | `result`, `elapsed_s`, `cpu_s` | Last line on success. `result` is exactly the plain route's response body. `cpu_s` is the process's CPU during the job, so it includes helper threads and any concurrent job. |
| `error` | `status`, `detail` | Last line on failure: the status and detail the plain route would have returned. |

docling and GLM-OCR run in other services and report only `stage` (and
`fallback`); a text-layer PDF reports its pages in a burst after one
PyMuPDF4LLM call. A client that disconnects does not cancel the work: the
conversion runs to the end in its thread and then frees its slot. The MCP tools
keep the plain routes.

### `GET /usage` (ADR-058)

CPU usage for the UI's meter. No job slot; default rate limit.

```json
{
  "period_start": "2026-11-01T00:00:00Z",
  "vcpus": 1.0,
  "allowance_vcpu_seconds": 180000.0,
  "deployment": {"source": "cloud_monitoring", "billable_instance_seconds": 25260.0,
                 "vcpu_seconds": 25260.0, "as_of": "2026-11-12T03:00:00Z"},
  "process": {"cpu_seconds": 412.3, "busy_seconds": 530.1, "uptime_seconds": 3600.0, "jobs": 7}
}
```

`deployment` is Cloud Run's `run.googleapis.com/container/billable_instance_time`
for this service (`K_SERVICE`) since the first of the month (UTC), summed over
all revisions and multiplied by `WISEAU_VCPUS`, read from the Cloud Monitoring
API with the metadata server's token and cached for five minutes (ten after a
failure). When it cannot be read it is `{"source": null, "reason": "..."}`.
`process` is this container since it started: `time.process_time()`, the
seconds with at least one job running, and finished jobs. It resets on every new
instance. `/ping` also reports `"streaming": true`.

### `POST /keywords`
- **Purpose:** rank what an already-converted document is *about*, with the
  evidence behind each term (§17, ADR-032). A **second call**, not a flag on the
  convert routes: keywords are decided on after seeing the Markdown, so asking
  must not mean re-converting.
- **Rate limit:** `20/minute` per IP. Takes a job slot like any heavy work —
  `keybert` is CPU inference (invariant #4).
- **Request:** JSON — `markdown` (required), plus optional `source` (a label,
  echoed back; never fetched), `methods`, `top_k` (1-100, default 20),
  `language`, and `prepend_table`.
- **Constraints:** `markdown` ≤ `MAX_KEYWORD_CHARS` (default 2 000 000). Beyond
  `WISEAU_KEYWORD_MAX_CHARS` (400 000) only the leading portion is *analysed*,
  and the response's `note` says so.
- **200 response:** `KeywordResponse` (see §3). Returned even when nothing
  ranked — an empty list with a `note` is an answer a caller can act on.
- **Errors:** `400` empty `markdown`, or a `methods` name this build has never
  heard of; `413` past `MAX_KEYWORD_CHARS`; `422` `top_k` out of range or no
  `markdown` field; `429` rate limited; `502` the extraction itself failed.

### `POST /keywords/batch`
- **Purpose:** the keywords of several already-converted documents in one
  request (§18, ADR-033) — the companion to `POST /convert/batch`.
- **Rate limit:** `5/minute` per IP — tighter than the single-document route,
  because one request buys up to `MAX_KEYWORD_BATCH_DOCS` extractions. Each
  document takes its own job slot.
- **Request:** JSON — `documents` (a list of `{markdown, source}`), plus the same
  optional `methods`, `top_k`, `language` and `prepend_table` as `/keywords`.
- **Constraints:** at most `MAX_KEYWORD_BATCH_DOCS` documents (default 20); each
  document ≤ `MAX_KEYWORD_CHARS`; the batch as a whole ≤
  `MAX_KEYWORD_BATCH_CHARS` (default 8 000 000 characters).
- **200 response:** `KeywordBatchResponse` (see §3) — returned whenever the
  *request* was valid, even if every document in it failed.
- **Errors:** `400` no documents, more than `MAX_KEYWORD_BATCH_DOCS`, or an
  unknown `methods` name; `413` the batch exceeds `MAX_KEYWORD_BATCH_CHARS`;
  `422` no `documents` field or `top_k` out of range; `429` rate limited. A
  *document* that cannot be analysed is **not** an error status: it is an entry
  with `status: "error"` inside a 200.

> **The `methods` parameter (ADR-032).** Any of `frequency` (built in, always
> available), `yake`, `spacy`, `keybert` — or `["auto"]`/omitted for this
> deployment's `WISEAU_KEYWORD_METHODS`, or `["all"]` for everything it can run.
> `GET /ping` reports both (`keyword_methods`, `default_keyword_methods`), so a
> client offers only the choices that will work. Two failure modes are
> deliberately **different**: a name this build does not know is a **400** (a
> caller mistake, like an unknown `engine`), while a name it knows but cannot run
> — an optional package that is not installed, or a method that raised — is
> reported in `methods_skipped` and the rest still answer. Read `methods_used`,
> never assume. It applies identically to `POST /keywords/batch`.

---

> **The `engine` parameter (ADR-025).** Optional on all three convert endpoints:
> `pymupdf` (fast and deterministic — what `WISEAU_PDF_ENGINE` defaults to,
> ADR-027), `docling` (highest fidelity, far slower on free CPU), or `auto` —
> the parameter's default — which defers to this deployment's
> `WISEAU_PDF_ENGINE`. `GET /ping` reports which engine that is
> (`default_engine`). An unknown value is a **400**, never a silent
> substitution. Requesting `docling` does **not** disable ADR-014's automatic
> fallback: if docling is unavailable the deterministic parser still answers, so
> choosing fidelity cannot cost resilience. The response does not report which
> engine actually ran; `GET /metrics` does (§12).

---

## 3. Data model

`MarkdownResponse` (returned by both conversion endpoints):

| Field      | Type   | Meaning                                             |
| ---------- | ------ | --------------------------------------------------- |
| `source`   | string | The URL or original filename that was converted.    |
| `markdown` | string | The cleaned, normalized Markdown.                   |
| `length`   | int    | `len(markdown)` — a convenience for clients.        |
| `chapters` | array \| null | The document split into chapters, or `null` when the split was not requested; `[]` when it was and nothing chapter-like was found (§15). |
| `chapter_detection` | string \| null | Which signal produced the chapters — `toc`, `headings`, `markers`, `none`, or `error` (the split failed; the conversion did not) — or `null` when the split was not requested. |

Each element of `chapters` is a `Chapter`:

| Field      | Type   | Meaning                                             |
| ---------- | ------ | --------------------------------------------------- |
| `title`    | string | The chapter's title as the document gives it.       |
| `level`    | int    | Heading depth of its opening (1-6); `0` for the material before the first chapter. |
| `filename` | string | Suggested filename, zero-padded so chapters sort in reading order (`03-the-reckoning.md`). |
| `markdown` | string | That chapter's Markdown, normalized like any other output. |
| `length`   | int    | `len(markdown)`.                                    |

Keep this shape additive: new fields may be appended, but existing fields must
not change type or meaning without a version bump (§6). `chapters` and
`chapter_detection` are `null` unless asked for, so a client that predates them
sees the response it always saw.

`BatchResponse` (returned by `POST /convert/batch`, ADR-031):

| Field       | Type   | Meaning                                            |
| ----------- | ------ | -------------------------------------------------- |
| `count`     | int    | How many documents were submitted.                  |
| `succeeded` | int    | How many converted.                                 |
| `failed`    | int    | How many did not. `succeeded + failed == count`.    |
| `results`   | array  | One `BatchItem` per document, **in the order they were sent**. |

Each element of `results` is a `BatchItem` — a `MarkdownResponse` plus three
fields:

| Field      | Type   | Meaning                                             |
| ---------- | ------ | --------------------------------------------------- |
| `status`   | string | `ok` or `error`, for this document alone.           |
| `filename` | string \| null | What to save it as, from the uploaded name and made unique within the batch (`annual-report.md`, `annual-report-2.md`). **Null on failure**, so a save loop over the items with a filename can never write an empty file in place of a document. |
| `error`    | string \| null | Why it failed — the message the equivalent single-document request would have returned. Null on success. |

`KeywordResponse` (returned by `POST /keywords`, ADR-032):

| Field             | Type   | Meaning                                       |
| ----------------- | ------ | --------------------------------------------- |
| `source`          | string | The label the caller sent, or `"document"`.   |
| `keyword_count`   | int    | `len(keywords)`.                              |
| `keywords`        | array  | The ranked keywords, best first.              |
| `methods_used`    | array  | The methods that **actually ran**, in canonical order. Read this rather than assuming the requested set ran. |
| `methods_skipped` | object | Requested method → why it did not run (not installed, or it raised). The request still succeeds. |
| `language`        | string | The language code the language-aware methods used. |
| `note`            | string \| null | Why the answer looks as it does when the list alone does not say: the document was too short to characterise, it was truncated at the analysis ceiling, or nothing ranked. Null otherwise. |
| `markdown`        | string \| null | The document with the keyword table prepended. **Null unless `prepend_table`** — a caller that did not ask gets the response it always got. |

Each element of `keywords` is a `Keyword`:

| Field         | Type   | Meaning                                           |
| ------------- | ------ | ------------------------------------------------- |
| `term`        | string | The keyword, in the form the document writes it (not its stemmed matching key). |
| `score`       | float  | Relative weight in `(0, 1]`, where the top-ranked keyword is exactly `1.0`. Fused across methods **by rank**, because their own scores are on incomparable scales. |
| `rank`        | int    | 1-based position in the fused ranking.            |
| `kind`        | string | `entity` when a method recognized it as a named entity, else `phrase`. |
| `occurrences` | int    | How often the term occurs in the document. Can be `0` for a term a method inferred rather than counted. |
| `agreement`   | int    | How many of the methods that ran found this term — the confidence signal. |
| `methods`     | object | Method name → `{rank, score}`: where that method placed the term and what it scored it **on its own scale** (a YAKE cost, a cosine similarity, a weighted count). |

`KeywordBatchResponse` (returned by `POST /keywords/batch`, ADR-033):

| Field       | Type   | Meaning                                            |
| ----------- | ------ | -------------------------------------------------- |
| `count`     | int    | How many documents were submitted.                  |
| `succeeded` | int    | How many were analysed.                             |
| `failed`    | int    | How many were not. `succeeded + failed == count`.   |
| `results`   | array  | One `KeywordBatchItem` per document, **in the order they were sent**. |

Each element of `results` is a `KeywordBatchItem` — a `KeywordResponse` plus
three fields:

| Field      | Type   | Meaning                                             |
| ---------- | ------ | --------------------------------------------------- |
| `status`   | string | `ok` or `error`, for this document alone.           |
| `filename` | string \| null | The `.md` these keywords belong to, derived from `source` by the rule `/convert/batch` uses — so the two sets of results line up by filename. **Null on failure**, so a client pairing them can never file an empty keyword list under a real document's name. |
| `error`    | string \| null | Why it failed. Null on success.                |

A failed item carries `markdown: ""` and `length: 0`; `chapters` and
`chapter_detection` are always `null` in a batch (§16).

---

## 4. Module responsibilities

The backend is deliberately small and layered. Each module has one job.

| Module | Responsibility | Must not |
| ------ | -------------- | -------- |
| `main.py` | HTTP surface: routing, validation, CORS, rate limiting (decorator limits **and** `SlowAPIMiddleware` for the defaults), concurrency ceiling, streamed upload limits, error → HTTP mapping, per-request timing/logging. | Contain extraction logic; read a whole upload before checking its size. |
| `observability.py` | Structured (JSON) log formatting and the in-process metrics registry read by `GET /metrics`. Imported by `main.py` *and* the parsers. | Affect extraction output in any way; add a runtime dependency; record URLs, filenames, or content into `/metrics`. |
| `parsers/__init__.py` | Public entrypoints: `url_to_markdown`, `file_to_markdown`, `resolve_engine`, `default_engine`, `split_into_chapters`, `markdown_filename`, `unique_filenames`, `extract_keywords`, `resolve_methods`, `default_methods`, `available_methods`, `keyword_table`, `prepend_keyword_table`. | — |
| `parsers/browser.py` | Build a stealth headless Chrome driver; download a URL's raw bytes *through that driver's session* (`fetch_bytes`), so WAF clearance/cookies carry over. | Know about Markdown; raise on a failed download (return `None`). |
| `parsers/url_parser.py` | Refuse non-public addresses (§13), then render → Trafilatura extract → (markdownify fallback) → clean. Detect a direct-PDF response and route its bytes to the document pipeline instead. | Contain per-site CSS selectors; trust a `.pdf` URL without verifying the magic bytes; start the browser before the address is vetted. |
| `parsers/file_parser.py` | Select the conversion engine (the request's `engine`, else `WISEAU_PDF_ENGINE`, default `pymupdf`): PyMuPDF4LLM (legacy mode) + per-page OCR / Mammoth, or docling when it is selected — with automatic fallback to the local parsers. Dispatch by extension; then clean. Validate a caller's engine choice (`resolve_engine`); report the deployment default (`default_engine`). | Hard-depend on docling; return unnormalized text; inline a DOCX image as a base64 data URI (ADR-024); use PyMuPDF4LLM's unstable layout/OCR engine in the fallback. |
| `parsers/docling_client.py` *(Phase 6)* | Thin HTTP client to docling-serve (`WISEAU_DOCLING_BASE`): document bytes → Markdown, images requested as placeholders (ADR-024). Bounded timeout; typed errors so the caller can tell "docling down" from "bad document". | Contain conversion logic itself; retry forever; leak the token. |
| `parsers/ocr.py` | Pluggable OCR engines (default MuPDF-Tesseract, opt-in EasyOCR): page image → text. Used by the *fallback* PDF path. | Introduce nondeterminism. |
| `parsers/borders.py` | Find solid scanner bands at a scanned page's edges and cover them with white before OCR (ADR-041). Pure pixel arithmetic. | Touch a page with no band, a printed bar with white margin at both ends, or a hairline edge strip. |
| `parsers/photo_regions.py` | Find photograph regions on a scanned page image, and tell OCR noise inside them from real words (ADR-037). Pure pixel arithmetic. | Drop a line outside a photo region, or one that reads as words. |
| `parsers/reading_order.py` | Put a multi-column OCR page's lines back in column order from their bounding boxes (ADR-035). Pure geometry. | Guess when unsure: return `None` (keep MuPDF's order) unless real text columns are found. |
| `parsers/tesseract_layout.py` | Read a scanned page with Tesseract's own layout analysis (psm 3), stitching side-by-side table cells back into rows (ADR-038). Pure geometry over Tesseract's TSV. The CLI runs on one thread (`OMP_THREAD_LIMIT=1`), and the guard compares *plausible* word counts (ADR-042). | Stitch prose columns; return text when the CLI fails (return `None`, so the caller uses the ADR-035/037 guard). |
| `parsers/document.py` | The canonical document IR (ADR-043): elements in reading order, each with type, page, box (when the engine reports one), source engine and its text as read; table rows; OCR lines; relations; deterministic JSON (`to_dict`). | Edit an element's `text` (inferred structure goes in its own fields, with `signal`/`confidence`); invent a confidence; depend on docling. |
| `parsers/tables.py` | Opt-in (`WISEAU_TABLES=tatr`, ADR-046): Table Transformer finds table regions on an OCR'd page and their rows/columns; psm 3's words fill the cells; a region whose cells average more than 2.5 words is refused as prose; accepted regions replace their words in the page's elements with one `table` element. Models pinned by revision; fixed CPU threads. | Re-read, add or drop a word (the words are partitioned exactly); import PyTorch unless enabled; run on the guard text's page (only on psm 3's reading, whose words it reuses). |
| `parsers/layout.py` | Opt-in (`WISEAU_LAYOUT=ppdl`, ADR-048): PP-DocLayoutV3 (a detector, pinned revision) finds an OCR'd page's layout regions; each OCR line moves to the region holding ≥ half its area, and each region becomes one element typed by its category (`paragraph_title` → heading level 2, `doc_title` → title level 1, `figure_title`/`vision_footnote` → caption, `header`/`footer`/`number` → page furniture, `footnote`, formulas → equation, `image`/`chart` → figure (an empty one when no line sits in it), the rest text), in the detector's reading order. The serializer writes its headings and titles as `##` / `#`; other types change only the IR. Fixed CPU threads. | Change, add or drop a word (lines move whole, text unchanged); split or reorder a Table Transformer or ADR-038 stitched table (they move whole); run on a born-digital page; import PyTorch unless enabled. |
| `parsers/recover.py` + `headings.py`, `furniture.py`, `continuation.py`, `captions.py`, `footnotes.py`, `cross_tables.py` | Opt-in (`WISEAU_STRUCTURE`, §20, ADR-049..054): structure recovery over the IR (heading levels, page furniture, paragraph continuation, caption links, footnotes, continued tables), each inference with its signal. | Edit an element's text; invent a confidence; draw a relation the rule did not fire on; import a model. |
| `parsers/figures.py` | The bundle's images (ADR-052): text-layer pages' placed images become FIGURE elements; figures and tables without real cells are rendered to PNG crops. | Embed an image in Markdown (ADR-024); move an element. |
| `parsers/text_layer.py` | Boxes for text-layer blocks (ADR-044): align each PyMuPDF4LLM block's words with `page.get_text("words")` and give it the union box, its page lines, `bbox_signal` and `bbox_coverage`. | Touch the Markdown; give a box below `MIN_COVERAGE` (0.5); place a one-word block on one of several candidates. |
| `parsers/serializer.py` | IR → Markdown, deterministically (`to_markdown`); split an engine's Markdown into typed top-level blocks (`split_markdown`). Its output, normalized, is byte-for-byte what each path returned before the IR (ADR-043). | Change output without its own ADR (the neutrality gate); split inside a code fence; introduce nondeterminism. |
| `parsers/cleaner.py` | Deterministic Unicode/whitespace/typography normalization; elide base64 data-URI payloads (ADR-024). | Introduce nondeterminism; remove content (it edits payloads, not text). |
| `parsers/chapters.py` *(Phase 10)* | Split converted Markdown into chapters: read the document's contents page, else its heading structure, else plain-text chapter markers; name and number each chapter's file (§15). | Extract or convert anything; drop or duplicate content; return a split it is not confident in (say `none` instead); introduce nondeterminism. |
| `parsers/keywords.py` *(Phase 12)* | Rank the keywords of already-converted Markdown across four methods and fuse the rankings; render the result as a Markdown table and prepend it to a document (§17). | Convert or extract anything; hard-depend on an optional method; let one method's failure fail the request; return a ranking for a document too short to characterise. |
| `parsers/naming.py` *(Phase 11)* | The one filename rule, shared by chapter splitting, bulk conversion and batch keyword extraction: slug a title or an uploaded name into a `.md` file, and make a batch's names unique in order (§16). | Emit a name containing a path component; depend on anything but its input (it must stay deterministic). |

### Extraction pipelines

**URL (HTML):** `initialize_driver()` renders the page (45s load timeout) →
`page_source` → `trafilatura.extract(..., output_format="markdown",
favor_precision=True)` → if empty, `markdownify(html, heading_style="ATX")` →
`clean_markdown()`. Trafilatura output additionally passes through
`_drop_repeated_run`, which removes the duplicated body Trafilatura emits for
pages under its 250-character threshold (ADR-020). It only drops an **exact,
adjacent** repeat of **40–250 characters** — the upper bound being Trafilatura's
own `MIN_EXTRACTED_SIZE`, so a repeat too large for the upstream bug to have
produced is left alone no matter how short the document (ADR-022). The block cap
bounds the scan's cost, not what it may touch.

**URL (direct PDF):** the address guard (§13) runs first for every URL. If the
rendered DOM is Chrome's PDF viewer (`<embed
type="application/pdf">`) *or* the URL path ends in `.pdf`, `browser.fetch_bytes`
downloads the URL from inside the already-navigated page (so the session's
cookies/WAF clearance apply). The bytes are accepted only if they start with
`%PDF-`; then they go through **`file_to_markdown`** — the same
engine-selected document pipeline as an upload — under a filename
derived from the URL path. Bytes that aren't a PDF fall through to the HTML path;
an unmistakable viewer whose bytes are unreachable raises (→ 502) rather than
return the empty viewer shell. See ADR-017.

**PDF:** `pymupdf.open(stream=...)` → per-page: native pages via
`pymupdf4llm.to_markdown` (legacy mode), scanned pages via the OCR engine (§10) →
document IR in page order (§19) → `serializer.to_markdown()` → `clean_markdown()`.
A fully digital PDF keeps the single whole-document PyMuPDF4LLM call (with
`page_chunks=True`, so each page's Markdown stays apart; heading sizes are still
judged across the whole document).

**DOCX:** `mammoth.convert_to_html(..., convert_image=<no payload>)` →
`markdownify(..., heading_style="ATX")` → `clean_markdown()`. Mammoth's *default*
image handler inlines every picture as a base64 data URI; ours emits the image
element without a source, so a screenshot cannot add tens of thousands of
unreadable characters to the output (ADR-024).

**Image** (`.png`/`.jpg`/...): re-wrap as a one-page PDF → OCR engine (§10) →
`clean_markdown()`.

### `clean_markdown()` guarantees
Given identical input it returns identical output: **base64 data-URI payloads
elided** (see below), NFC Unicode normalization, CRLF/CR → LF,
no-break space → space, zero-width space and BOM removed, trailing
whitespace stripped, runs of ≥3 blank lines collapsed to one blank line,
**words broken by a hyphen at a line end rejoined** (below), exactly one trailing
newline. A second pass changes nothing.

**Line-end hyphens are rejoined (ADR-060, API 0.19.0).** A word a line end broke
(`con-` / `versations`) is written whole (`conversations`). A compound that falls
at a line end keeps its hyphen (`long-` / `term` → `long-term`). The decision, in
`parsers/hyphenation.py`, takes the first of these that decides:
1. a soft hyphen (U+00AD) is always joined solid;
2. the document itself, if only one of the two forms appears elsewhere in it;
3. the word list inside Tesseract's English model (`WISEAU_WORDLIST`);
4. two listed words of four or more letters, the second not a suffix, stay
   hyphenated;
5. otherwise the word is joined solid.

A kept compound keeps the hyphen character printed (`-` or `‐`). Only the plain
shape is joined: letters and a hyphen ending a line, the next line starting
(after indentation) with a lower-case letter. A capital, digit, list marker,
quote mark, heading, table row or blank line leaves the text as printed, as does
anything in a fenced code block. The joined word moves up to the first line with
any punctuation stuck to it; the rest of the second line keeps its own line and
indentation. A hyphen inside a line is printed punctuation and is never touched
(ADR-039). Before 0.19.0 line-end hyphens were kept as printed.

**Printed punctuation is kept (ADR-039, API 0.14.0).** Curly quotes (‘ ’ “ ”),
en and em dashes (– —) and the ellipsis (…) pass through exactly as the source
printed them; the normalizer neither flattens them to ASCII nor "smartens"
straight quotes and hyphens. Before 0.14.0 they were rewritten to `' " - -- ...`.
Only characters a reader cannot see are rewritten. A consumer that wants ASCII
punctuation applies that mapping itself; no `simplified` option exists yet.

**Inlined images (ADR-024).** Any `data:<media-type>;base64,<payload>` becomes
`data:<media-type>;base64,...`, wherever it occurs — Markdown image syntax, an
HTML attribute, or bare text. So `![Figure 1](data:image/png;base64,iVBORw0…)`
survives as `![Figure 1](data:image/png;base64,...)`: the document still records
that a PNG was there, without carrying a blob that can be far larger than the
text around it. This is payload-only — no image, link, or paragraph is removed,
and there is no size threshold, so the rule stays deterministic. Sources are
fixed too (the DOCX handler above; `image_export_mode=placeholder` on docling
requests), and this is the backstop for anything else.

---

## 5. Configuration

All backend configuration is via environment variables (12-factor).

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `PORT` | `7860` | Listen port. The default matches Hugging Face Spaces; Cloud Run and Render inject their own and the image binds whatever is set (ADR-029). Also the port `mcp_server`'s loopback calls target. |
| `WISEAU_MCP_MOUNT` | `1` | Serve the MCP endpoint from this app (ADR-029). `0` leaves only the REST API; a checkout without the optional MCP SDK degrades to the same, with a warning. |
| `WISEAU_MCP_PATH` | `/mcp` | Path of that endpoint. An unguessable value makes the connector URL a shared secret — obscurity, not authentication. |
| `WISEAU_MCP_ALLOWED_HOSTS` | unset (check off) | Comma-separated hostnames whose `Host` header the MCP endpoint accepts. Unset or `*` disables the check, which is what a public deployment needs; naming hosts enforces them (ADR-029). |
| `WISEAU_API_BASE` | `http://127.0.0.1:$PORT` | Where the MCP tools reach the API. The default is this process, over loopback. |
| `MAX_CONCURRENT_JOBS` | `4` | Global concurrency ceiling for heavy jobs. |
| `MAX_UPLOAD_BYTES` | `26214400` | Upload size limit (25 MB), per document. |
| `MAX_BATCH_FILES` | `20` | Most documents one `POST /convert/batch` may carry (ADR-031). This, not memory, is what bounds how long one caller can occupy the queue — lower it on a deployment behind a proxy with a short idle timeout, especially if batches use `engine=docling`. |
| `MAX_BATCH_BYTES` | `52428800` | Total upload bytes one batch may carry (50 MB). Exceeding it mid-batch is a request-level 413. |
| `CHROME_BIN` | — | Path to Chromium binary (set in Docker image). |
| `CHROMEDRIVER_PATH` | — | Path to chromedriver (set in Docker image). |
| `WISEAU_OCR_MODE` | `auto` | `auto` (OCR pages that need it), `force` (OCR every page), or `off` (native text only). |
| `WISEAU_OCR_ENGINE` | `tesseract` | OCR backend: `tesseract` (default) or `easyocr` (opt-in neural, handwriting). |
| `WISEAU_OCR_DPI` | `300` | Rasterization DPI for OCR (fixed for reproducibility). |
| `WISEAU_OCR_LANG` | `eng` | OCR language(s); Tesseract 639-2/T code(s), `+`-joined. |
| `WISEAU_TABLES` | unset in code; **`tatr` in the Docker image** (ADR-047) | `tatr` turns on the Table Transformer pass on OCR'd pages (ADR-046). Needs `requirements-tables.txt` (PyTorch); without it, or if the models fail to load, the pass is skipped, never an error. Empty switches it off. |
| `HF_HUB_OFFLINE` / `HF_HOME` | `1` / `/opt/hf` in the image | The table models are fetched at build time into `HF_HOME`; the container never reaches Hugging Face. |
| `WISEAU_TABLE_THREADS` | `1` | CPU threads for that pass's inference. Fixed per deployment so the arithmetic, and so the output, is the same on every run. |
| `WISEAU_LAYOUT` | unset in code; **`ppdl` in the Docker image** (ADR-048) | `ppdl` turns on the PP-DocLayoutV3 layout pass on OCR'd pages: headings, block boundaries, captions and page furniture from regions, every word unchanged. Needs `requirements-tables.txt` (PyTorch, transformers 5.x, OpenCV); without it, or if the model fails to load, the pass is skipped, never an error. Empty switches it off. |
| `WISEAU_LAYOUT_THREADS` | `WISEAU_TABLE_THREADS`, else `1` | CPU threads for the layout pass. torch's thread count is process-wide, so keep it equal to `WISEAU_TABLE_THREADS`. Fixed per deployment so the output is the same on every run. |
| `WISEAU_OCR_OVERLAP` | `auto` | Run a scanned page's independent stages side by side (ADR-056): Tesseract psm 3 and both model passes' inference beside MuPDF's OCR. Page images are still rendered on the calling thread and results are combined in the same order, so the Markdown is byte-identical either way. `auto` overlaps when 2+ CPUs are available (affinity, capped by a cgroup v2 quota); `1` forces it, `0` runs the stages in sequence. 4 CPUs: 11.7 → 8.3 s a scanned page; 1 CPU: overlap would cost ~6%. |
| `WISEAU_STRUCTURE` | unset in code; **`all` in the Docker image** (ADR-055) | Structure-recovery passes over the IR (§20, roadmap Tier 3): a comma list of `headings`, `furniture`, `continuation`, `captions`, `footnotes`, `tables`, or `all`. Pure IR passes: no model, no extra dependency, deterministic. Unset, the output is unchanged. |
| `WISEAU_WORDLIST` | unset in code; **`/usr/local/share/wiseau/words-eng.txt` in the Docker image** (ADR-060) | Word list (one word a line) that decides whether a word broken at a line end is one word or a hyphenated compound. The image writes it at build time from Tesseract's English model. Unset, the list is extracted once per process from the machine's Tesseract English model with Tesseract's own tools (`combine_tessdata`, `dawg2wordlist`); empty, or with no Tesseract, only the document's own words decide. |
| `WISEAU_FURNITURE` | `keep` | The deployment's default for a request that sends no `reader` field. `drop` is **reader mode**: page furniture the `furniture` pass detected is left out of the Markdown, and a continued table's repeated header row is written once. `keep` writes every word as read (faithful). |
| `WISEAU_PDF_ENGINE` | `pymupdf` | **Default** document engine: `pymupdf` (the accurate, deterministic local parser — ADR-027), `fast` (the same parser with a lighter OCR stage for scans — ADR-059), `docling` (via docling-serve; experimental, ADR-059), or `glm-ocr` (via the GLM-OCR service, for scans — ADR-034). A request's `engine` field overrides it per conversion (ADR-025). |
| `WISEAU_FAST_OCR_DPI` | `300` | *(ADR-059)* The fast engine's OCR resolution. 200 dpi saved 0.3 s a page for +40% word errors on the 72 scored scans, and 150 dpi saved 0.5 s for +78%, so 300 stays the default. Fixed per deployment, so the output is the same on every run. |
| `WISEAU_DOCLING_BASE` | — | *(Phase 6)* Base URL of the internal docling-serve service (HF Space #2). Unset ⇒ docling is skipped even when it is selected. |
| `WISEAU_DOCLING_TOKEN` | — | *(Phase 6)* Sent as `Authorization: Bearer` — the *platform gateway* credential (an HF token when Space #2 is private). |
| `WISEAU_DOCLING_API_KEY` | — | *(Phase 6)* Sent as `X-Api-Key` — docling-serve's *own* guard, matching its `DOCLING_SERVE_API_KEY`. A different mechanism from the bearer token; either, both, or neither may be in use (ADR-018). |
| `WISEAU_DOCLING_TIMEOUT` | `120` | *(Phase 6)* Seconds to wait on docling before falling back (generous, to absorb cold starts). |
| `WISEAU_DOCLING_PATH` | `/v1/convert/file` | *(Phase 6)* docling-serve convert endpoint path; override only if a server version moves it. |
| `WISEAU_GLM_OCR_BASE` | — | *(ADR-034)* Base URL of the GLM-OCR service (`glm-ocr/`). Unset ⇒ GLM-OCR is skipped even when selected, and is absent from `/ping`'s `available_engines`. |
| `WISEAU_GLM_OCR_TOKEN` | — | Sent as `Authorization: Bearer` — the platform gateway credential (an HF token for a private Space). |
| `WISEAU_GLM_OCR_API_KEY` | — | Sent as `X-Api-Key` — the service's own guard, matching its `GLM_OCR_API_KEY`. |
| `WISEAU_GLM_OCR_TIMEOUT` | `300` | Seconds to wait on GLM-OCR before falling back. Higher than docling's because CPU inference costs minutes per page (ADR-034); the service's own page cap (`GLM_OCR_MAX_PAGES`, default 20) refuses long documents up front with a 413, which falls back immediately. |
| `WISEAU_GLM_OCR_PATH` | `/v1/convert/file` | GLM-OCR convert path. |
| `MAX_KEYWORD_CHARS` | `2000000` | Longest document `POST /keywords` accepts, in characters (ADR-032). The body is text in JSON, not an upload, so the streaming upload guard cannot bound it. Exceeding it is a 413. |
| `MAX_KEYWORD_BATCH_DOCS` | `20` | Most documents one `POST /keywords/batch` may carry (ADR-033). |
| `MAX_KEYWORD_BATCH_CHARS` | `8000000` | Total characters one keyword batch may carry. Bounds the *work*, not the memory — a JSON body is already parsed by the time the route runs. |
| `WISEAU_KEYWORD_METHODS` | unset (`frequency,yake`) | Default keyword methods for this deployment: a comma-separated list, `auto` (the cheap pair), or `all` (everything installed). A request's `methods` overrides it. Names that are not installed are dropped; if nothing is left, `frequency` runs. |
| `WISEAU_KEYWORD_LANG` | `en` | Language code the language-aware methods assume when a request names none. |
| `WISEAU_KEYWORD_MAX_CHARS` | `400000` | How much of a document any keyword method reads. A cap, not a refusal: a longer document still extracts, and the response's `note` says it was truncated. |
| `WISEAU_SPACY_MODEL` | `en_core_web_sm` | spaCy pipeline for the `spacy` method. Must be installed (`requirements-keywords.txt`). |
| `WISEAU_KEYBERT_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformer for the `keybert` method. Weights download on first use. |
| `WISEAU_ALLOW_PRIVATE_URLS` | unset (off) | Allow `/convert/url` to fetch loopback/private/link-local addresses. Off by default (ADR-021); set to `1` for a self-hosted deployment that converts its own intranet. |
| `WISEAU_LOG_FORMAT` | `json` | Log rendering: `json` (one object per line, for aggregators) or `text` (human-readable, for local work). |
| `WISEAU_LOG_LEVEL` | `INFO` | Root log level. |

Rate limits are code-level constants in `main.py` (`60/min` + `1000/day` default;
`20/min` on the single-document convert routes and on `/keywords`, `5/min` on
`/convert/batch` and `/keywords/batch`, each of which buys up to its own
document cap per token). Promote them to env
vars only if a real tuning need arises — record the change in `decisions.md`.

> **Do not remove `SlowAPIMiddleware`.** slowapi enforces a route's decorator limit
> from the decorator, but the `default_limits` *only* from that middleware. Without
> it the defaults bind nothing, every undecorated route (`/metrics`,
> `/openapi.json`, `/docs`) goes unlimited, and `@limiter.exempt` stops meaning
> anything — silently, since the convert routes keep working. `test_api.py` pins
> all three behaviours.

Frontend configuration is the single `window.MARKDOWN_API_BASE` in
`frontend/config.js`.

---

## 6. Versioning & change control

API **0.15.0** (2026-11-11): `POST /convert/bundle` added (ADR-052). Additive.
API **0.16.0** (2026-11-11): optional `reader` field on `/convert/file`,
`/convert/batch` and `/convert/bundle` (ADR-055). Additive.
API **0.17.0** (2026-11-12): `POST /convert/{url,file,batch}/stream` (NDJSON
progress), `GET /usage`, and `streaming` on `/ping` (ADR-058). Additive.
API **0.18.0** (2026-11-12): `engine="fast"` on every convert route and MCP tool
(ADR-059), listed in `/ping`'s `engines` and `available_engines`; `fast` is also
accepted as `WISEAU_PDF_ENGINE`. Additive.
API **0.19.0** (2026-12-06): the normalizer rejoins words broken by a hyphen at a
line end (ADR-060), on every path. No field changes, but the default Markdown
changes for every consumer, as in 0.14.0.


- The API `version` lives in `main.py` (`FastAPI(version=...)`) and is echoed by
  `/ping`. Bump it when the contract changes.
- **Additive** changes (new optional field, new endpoint) → patch/minor bump.
- **Breaking** changes (removed/renamed field, changed error semantics) → major
  bump **and** an ADR in `decisions.md` explaining why.
- Update this spec in the same commit as any contract change.

---

## 7. Error handling & edge cases

- **Render/extraction failure** (dead URL, timeout, driver crash) → `502` with a
  clean `detail` message; the exception is logged server-side, never leaked as a
  stack trace to the caller.
- **Unsupported file type** → `415`; **oversized** → `413` (raised mid-stream, so
  the body is never fully buffered); **empty** → `400`.
- **Non-public target address** → `400` with the refusing detail (§13). A caller
  error, deliberately distinct from the `502` a genuine render failure gets.
- **Rate limit** → `429` (handled by `slowapi`); **concurrency overflow** →
  requests *queue* on the semaphore rather than erroring.
- **Content drift:** monitoring/diff pipelines must treat legitimate page changes
  as expected. Determinism is per-input, not across time.

---

## 8. Deployment topology

```
GitHub Pages ──HTTPS──► service #1: FastAPI + Chromium ──HTTP──► service #2: docling-serve
 static frontend         backend + MCP endpoint, guards            PyTorch converter
                         16 GB / 2 vCPU                            16 GB / 2 vCPU  (Phase 6)
      any LLM ──MCP/HTTPS──►  (same URL, /mcp)
```

Service #1 is one container serving three audiences from one port: the REST API
the frontend calls, the OpenAPI schema a function-calling agent reads, and the
MCP connector URL an LLM is given (ADR-029). It runs on any host that can build a
Dockerfile and give it a public HTTPS URL — Hugging Face Spaces (the repo carries
the Space card), Google Cloud Run, or Render. [`hosting.md`](hosting.md) is the
click-by-click guide; the notes below are what a host has to satisfy.

- Backend image version-locks Chromium + Python via the `Dockerfile`; runs as
  non-root UID 1000 (Hugging Face requirement) and binds `$PORT`, defaulting to
  7860 — so a host that injects its own port (Cloud Run's 8080, Render's 10000)
  needs no change. It also installs `requirements-mcp.txt`, because the deployed
  container serves the MCP endpoint itself. Sizing: ~2 GiB of memory, since
  headless Chromium plus a PDF parse will exceed 512 MB. A Docker Space takes
  its configuration from YAML frontmatter in the Space repo's `README.md`, so
  `backend/README.md` (like `docling/README.md`) carries a Space card declaring
  `sdk: docker` and `app_port: 7860`; deploying means pushing the contents of
  `backend/` to the Space repo root.
- Frontend is served as static files; the only per-deployment edit is
  `config.js` → `MARKDOWN_API_BASE` pointing at the Space #1 URL. It is published
  by `.github/workflows/deploy-frontend.yml` rather than Pages' branch setting,
  which can only serve a repository root or `/docs` — and `/docs` is this
  documentation. That workflow rewrites the `MARKDOWN_API_BASE` assignment in the
  *uploaded* copy when the repository variable of the same name is set, so the
  deployed site can point at a Space with no commit and the committed default
  stays `localhost` (ADR-023).
- **docling-serve (Phase 6, ADR-015/018)** runs as a *second* HF Space, called
  only by the backend over `WISEAU_DOCLING_BASE` and not exposed to the public.
  Its image (`docling/Dockerfile`) is the upstream `docling-serve-cpu`, tag- and
  digest-pinned, with the model weights already baked in; re-homed for Spaces as
  UID 1000 on port 7860, one worker sharing one copy of the models, writable
  state under `/tmp`. Two independent guards, both optional and both supplied at
  deploy time: a private Space (bearer `WISEAU_DOCLING_TOKEN`) and docling-serve's
  own `DOCLING_SERVE_API_KEY` (`WISEAU_DOCLING_API_KEY`). Deployment steps are in
  [`docling/README.md`](../docling/README.md).
- **GLM-OCR (ADR-034)** is an optional *third* service, built from
  `glm-ocr/Dockerfile`: the GLM-OCR SDK pipeline (PP-DocLayoutV3 layout +
  region recognition) behind `POST /v1/convert/file`, with the 0.9B model served
  by `transformers` on CPU in the same container and both weights baked in at
  pinned revisions. Same two optional guards as docling (private Space bearer
  token; `GLM_OCR_API_KEY` as `X-Api-Key`). It is never reached by the public,
  and a deployment without it simply does not list `glm-ocr` as available.
- Cold-start is mitigated by the Space's long inactivity timeout; docling
  cold-starts are additionally absorbed by `WISEAU_DOCLING_TIMEOUT` + the automatic
  fallback (a cold docling Space yields the PyMuPDF result, not an error).

---

## 9. Agent integration (Phase 4)

The agent-facing surface is documented in full in [`mcp.md`](mcp.md). Summary of
the contract-level guarantees:

- **MCP server** (`backend/mcp_server.py`) wraps `/convert/url`, `/convert/file`,
  and `/ping` as MCP tools (`convert_url`, `convert_file`, `ping`). It is a thin
  HTTP adapter over the running backend — every tool call is an HTTP request, so
  the tools reuse the exact `MarkdownResponse` shape and inherit the rate limiter
  and concurrency ceiling unchanged (invariant #4). No in-process bypass. Its
  only backend coupling is `WISEAU_API_BASE`, mirroring the frontend's
  `MARKDOWN_API_BASE` (ADR-009).
- **How a client reaches those tools** is a transport choice, not a contract
  change. The deployed backend serves them over HTTP at `WISEAU_MCP_PATH`
  (default `/mcp`), so a hosted LLM gets a connector URL and there is no second
  service to run (ADR-029); the same module also runs standalone over `stdio` for
  an agent on the operator's own machine, or over its own HTTP port (ADR-028).
  In the hosted case `WISEAU_API_BASE` points at loopback — the guards are
  preserved precisely because the call is still HTTP. One consequence to know:
  all hosted MCP traffic then shares the loopback address's rate-limit bucket.
- **OpenAPI** is emitted at `/openapi.json` with explicit, clean operation IDs
  (`convert_url`, `convert_file`, `ping`) and per-route summaries so the schema
  reads well as a function-calling tool definition. Setting operation IDs is a
  fixed part of the contract now — do not let them regress to FastAPI's
  auto-generated `*_post` names.
- **Autonomous ingestion** (`backend/monitor.py`) consumes the same
  route (`POST /convert/url`) as a thin, stdlib-only HTTP client, so it inherits
  the same guards. It snapshots each URL's Markdown and diffs fresh conversions
  against the last, treating content drift as an expected `changed` outcome rather
  than an error (§7); only a failure to reach/render is an `error`. See
  [`mcp.md`](mcp.md) §3 and ADR-010.

See [`roadmap.md`](roadmap.md) for the task breakdown and [`mcp.md`](mcp.md) for
client wiring.

---

## 10. OCR (scanned & handwritten documents)

Born-digital PDFs carry a text layer that is read directly. Scanned and
handwritten PDFs are page *images* with no text layer, so they are OCR'd. Image
uploads are OCR'd the same way. This is handled in `parsers/file_parser.py` +
`parsers/ocr.py`; see **ADR-012** for the full rationale.

**Detection & assembly.** Detection is per page: a page with `< 16` non-whitespace
characters of embedded text is treated as image-only and OCR'd; so is a **scan
whose only text is an invisible OCR layer** (every character in PDF text render
mode 3, and one image covering ≥ 90% of the page): that layer is an earlier OCR
engine's guess (e.g. Acrobat Paper Capture), and it is not trusted (ADR-040).
Other pages take the fast native path. The document is then assembled in page order. A fully
digital PDF keeps the exact pre-OCR fast path (`pymupdf4llm.to_markdown(doc)`); a
fully scanned PDF is entirely OCR'd; a mixed PDF interleaves.

**Determinism (invariant #1).** Two deliberate choices keep output byte-stable:
1. `pymupdf4llm.use_layout(False)` — the 1.28 layout engine accumulates cross-call
   state that non-deterministically drops content; the legacy extractor is stable.
2. OCR uses MuPDF's own primitive (`Page.get_textpage_ocr`), **not**
   PyMuPDF4LLM's OCR integration, which has the same instability.
OCR DPI is a fixed constant (300). All OCR output still ends in `clean_markdown()`
(invariant #3) and runs under the concurrency + rate-limit guards (invariant #4).

**Engines (pluggable, `parsers/ocr.py`).**
- `tesseract` (default) — MuPDF's built-in Tesseract. System binary only (no extra
  Python dependency); deterministic; strong on printed/scanned text; weak on
  cursive handwriting. Installed in the Docker image (`tesseract-ocr` +
  `tesseract-ocr-eng`); tessdata is auto-discovered (no `TESSDATA_PREFIX` needed).
  **Reading order (ADR-035):** MuPDF returns the OCR'd lines grouped across
  columns, so `parsers/reading_order.py` re-orders them by position.
  - It finds column gutters, which at most 5% of lines may cross.
  - It keeps a gutter only if every column is ≥ 25% of the text width and has
    continuous rows (median row density ≥ 0.7). That rules out tables.
  - It reads each band between full-width lines column by column, with a blank
    line at paragraph gaps.
  - A page with no qualifying gutter (single column, table) keeps MuPDF's text
    unchanged.
  **Photographs and rows (ADR-037):**
  - Before ordering, `parsers/photo_regions.py` finds large mid-tone regions
    (photographs) on the page image. An OCR line lying mostly inside one is
    dropped, unless it reads as real words (banner text).
  - Rows are rendered grouped by line centre, so an over-tall OCR box cannot
    chain lines together.
  - Both are deterministic. `ocr.SKIP_PHOTO_REGIONS` and
    `reading_order.ROWS_BY_CENTRE` switch them off.
  **Tesseract's own layout (ADR-038, the default since 2026-11-06):** the text
  above is now the *guard*, and the page is read a second time by
  `parsers/tesseract_layout.py`:
  - The `tesseract` CLI reads the 300 dpi render with its own page
    segmentation (`--psm 3`, TSV output), so mixed table-and-prose pages keep
    their blocks.
  - Side-by-side blocks that look like table cells (median ≤ 4 words per line,
    ≤ 40% of the text width, ≤ 20% of the text width apart, ≥ 60% of the smaller
    block's lines matching a same-height line at the same height) are stitched
    back into one table and read row by row. Prose columns have long lines and
    are never stitched.
  - Lines inside photo regions (ADR-037) are dropped first.
  - If the layout text has fewer than 85% of the guard's words (psm 3 can
    discard a column of dates as an image), or the CLI fails, the guard text is
    returned. This costs a second OCR pass (~8 s/page instead of ~4).
  - Deterministic for fixed pixels. `ocr.TESSERACT_LAYOUT = False` restores the
    ADR-037 path.
  **Scanner bands (ADR-041):** before any of the above, `parsers/borders.py`
  looks for solid black bands a scanner leaves at a page's edge. A band is a
  connected region of near-black 2 mm cells that spans ≥ 50% of the page, lies
  wholly in the outer 18% margin, runs off the page at one end, and reaches ≥ 4%
  in from the edge (so hairline edge strips and printed header bars are left
  alone). Each band is covered by white vector rectangles on a copy of the page
  (never a re-rasterised image), and every OCR pass reads that copy. Pages with
  no band are untouched. `ocr.BORDER_CLEANUP = False` switches it off.
- **The fast engine (ADR-059, `engine="fast"`).** The same `tesseract` reading
  of a scanned page, lightened. It runs scanner-band cleanup, the photo mask,
  psm 3 and row stitching as above, but **no layout or table model**, even where
  the deployment turns them on. Its guard is cheap:
  - MuPDF's OCR at `ocr.FAST_GUARD_DPI` (100) is counted against psm 3 with the
    same 85% plausible-word rule (ADR-042).
  - A page that passes gives psm 3's reading. A page that fails runs the full
    300 dpi guard and the default path's rule, so it gets exactly what the
    default path's OCR stage would give it.
  - psm 3 at its own DPI, `WISEAU_FAST_OCR_DPI` (default 300; 200 and 150 were
    measured and lose words, ADR-059).
  - Text-layer pages, DOCX and URLs are read exactly as by `pymupdf`. The
    structure passes (`WISEAU_STRUCTURE`) still run.
  - Deterministic. On sets A–F and L (72 scans, 4 CPUs) it gave the default
    path's words exactly at 2.8 s a scanned page, against 7.7 s for the image's
    default path (4.9 against 11.3 s on 1 CPU), and 0.44 GB peak memory against
    2.2 GB. It writes no heading levels on scans and tables as rows of text.
- **psm 3 is launched before MuPDF's OCR runs (ADR-059).** MuPDF's OCR holds
  Python's GIL for its whole run, so psm 3 is started as a process on the
  calling thread, image in and TSV out through temporary files. It then runs on
  its own core while the guard reads. The TSV is byte-identical to the stdin path.
- `easyocr` (opt-in) — a neural engine that handles handwriting and noisy
  captures. Enabled with `WISEAU_OCR_ENGINE=easyocr` after
  `pip install -r requirements-ocr.txt`. PyTorch is heavy, so it is kept out of
  the default image; determinism holds for fixed model weights on CPU.

For a predominantly handwritten corpus, EasyOCR is the recommended engine; a
dedicated handwriting model (e.g. TrOCR) could be added as a further engine
behind the same `OcrEngine` interface. Configuration: see §5
(`WISEAU_OCR_MODE`/`ENGINE`/`DPI`/`LANG`).

---

## 11. Extraction engine selection & fallback (Phase 6)

> **Default (ADR-027):** the engine layer below is unchanged, but the *default*
> engine is now `pymupdf`, not `docling`. docling is selected per deployment
> (`WISEAU_PDF_ENGINE=docling`) or per request (`engine="docling"`).

> **Status: the whole backend half is implemented & unit-tested (ADR-014/016/017)
> — the docling client, engine-selection/fallback in `file_parser.py`, and
> direct-PDF `/convert/url` routing, all covered by a mocked-transport /
> faked-driver suite, plus a loopback HTTP stub that exercises the client's real
> `urllib` transport (endpoint, multipart body, both credentials) and the
> end-to-end fallback. The docling Space image is written and digest-pinned
> (ADR-018) but has never been built or deployed, so nothing below has been
> verified against *real* docling-serve — only against a stub that speaks its
> response shape.**

Document conversion — `/convert/file`, and `/convert/url` when the URL serves a
PDF (ADR-017) — runs the **fast local parser by default**, with docling
available on request and **automatic fallback** whenever docling is chosen:

1. `file_parser.py` takes the request's `engine` if it named one (ADR-025),
   otherwise `WISEAU_PDF_ENGINE` (default `pymupdf` — ADR-027). A caller's value
   is validated in `main.py` first — unknown ⇒ 400 — and `auto` resolves to "no
   opinion" rather than to a guessed engine name.
2. If `docling` **and** `WISEAU_DOCLING_BASE` is set: `docling_client.py` POSTs the
   document bytes to `POST /v1/convert/file` on docling-serve (credentials as in
   §5), requesting `md` output, within `WISEAU_DOCLING_TIMEOUT`.
3. **Fall back** to the local parser (PyMuPDF4LLM + OCR for PDF/image; Mammoth for
   DOCX) whenever docling is unset/`pymupdf` — including when the *request* asked
   for docling explicitly; fidelity is a preference, not a promise — times out, returns a 5xx or
   connection error, returns empty/non-JSON, refuses the *request* (401/403/429),
   or **rejects the document** with another 4xx. The client raises typed errors so
   the two cases are logged apart — `DoclingUnavailable` (infrastructure:
   down/asleep/timeout/5xx/empty, plus auth/rate-limit refusals, which say nothing
   about the document — ADR-018) vs `DoclingBadDocument` (a 4xx verdict on the
   input) — both subclass `DoclingError`, which `file_parser` catches to fall
   back. Every fallback is
   logged so silent docling outages are visible (feeds the observability backlog).
   The client is stdlib-`urllib`, not `httpx`, so the backend image gains no new
   runtime dependency and cannot fail to import if an HTTP library is absent
   (ADR-016).
4. Whichever engine answers, the result flows through `clean_markdown()`
   (invariant #3) inside the `_job_semaphore` (invariant #4). The public
   `MarkdownResponse` shape is **unchanged** — this is an engine swap behind the
   contract, so no response-shape version bump. (Which engine served a request is
   logged for observability; it is not part of the contract.)

**GLM-OCR reads only image-only PDF pages (ADR-036).** With `glm-ocr` selected
and configured, a PDF's pages are classified by the same text-layer test as §10
(< 16 characters, or an invisible OCR layer over a scan (ADR-040) ⇒ image-only):
- **No image-only pages:** GLM-OCR is skipped (reason `no_image_pages`), and the
  local parser answers.
- **All pages image-only:** one request.
- **Mixed:** text pages are read from their text layer, and each consecutive run of
  image-only pages is sent to GLM-OCR as its own small PDF. The parts are joined in
  page order.

A run that fails falls back to the local OCR engine for those pages only.
`WISEAU_OCR_MODE=force` sends every page to GLM-OCR. Image uploads still go to it
whole.

DOCX takes the same engine selection as everything else: with `docling` selected
*and* a base configured, a DOCX goes to docling too, and falls back to Mammoth on
any failure. Mammoth serves it whenever docling is unselected (the default —
ADR-027), unset, or unreachable — which is the common case, and cheap and
deterministic when it happens.

Determinism note (ADR-013, as amended by ADR-027): the docling path is
best-effort and may vary run-to-run; the default local path is deterministic. So
the *same* document can yield different Markdown depending on which engine served
it — intended, not a bug — but a deployment that never selects docling is
deterministic end to end.
Which engine served a request is visible in `GET /metrics` (§12) — the only way
to tell a working docling from one that has been quietly falling back for weeks.

---

## 12. Observability (ADR-019)

A side channel, in both directions: nothing here may change a byte of extracted
Markdown, and nothing here is part of the conversion contract.

**Structured logs.** `observability.configure_logging()` installs a JSON-lines
formatter (`WISEAU_LOG_FORMAT=text` opts out). One object per record; callers add
fields with `extra={"wiseau": {...}}` rather than formatting them into the
message. Every request produces exactly one access line — uvicorn's own access
log is switched off in the `Dockerfile` CMD and in `main.__main__` so it does not
duplicate it — carrying `request_id`, `method`, `path`, `status`, `duration_ms`,
and `client`. The same `request_id` is returned to the caller as `X-Request-ID`
(exposed through CORS), so a user-reported problem can be found in the log.

**Metrics.** `GET /metrics` returns the process's counters:

| Group | Contents | Answers |
| ----- | -------- | ------- |
| `requests` | Count by **route template** (never an arbitrary caller-supplied path — a path is only accepted as a label when this app registers it, so nothing else can inflate the table; everything else buckets to `unmatched`) and by status; duration count/mean/p50/p95/max per route. A request the rate-limit middleware rejects never reaches the router, so it is attributed by that registered-path check rather than lost to `unmatched`. | Is anything erroring? |
| `jobs` | `in_flight`, `max_in_flight`, semaphore queue-wait and run-duration series. | What should `MAX_CONCURRENT_JOBS` be? Is anything queuing? |
| `conversions` | `url.ok` / `url.error` / `file.ok` / `file.error`. | Success rate per surface. |
| `engines` | Count per engine that actually produced Markdown: `docling`, `glm-ocr`, `pymupdf`, `mammoth`, `ocr`, `trafilatura`, `markdownify`. Each parser records its own, so a PDF with **any** OCR'd page counts as `ocr` rather than `pymupdf` — one engine per conversion, and the OCR path stays visible. | **Is docling serving anything?** |
| `docling` | `attempts` / `successes` / `fallbacks` / `skipped`, `reasons` (`DoclingUnavailable`, `DoclingBadDocument`, `not_configured`, `engine_not_selected`), and call durations. | Is the Space down, misconfigured, or just slow? |
| `glm_ocr` | The same shape for GLM-OCR (ADR-034): reasons `GlmOcrUnavailable`, `GlmOcrBadDocument` (including the service's page-cap 413), `not_configured`, `engine_not_selected`, `unsupported_type` (a DOCX, which GLM-OCR cannot read), and `no_image_pages` (a PDF with a text layer on every page, read locally instead — ADR-036). Successes and fallbacks count *calls*: a mixed PDF makes one call per run of image-only pages. | Is GLM-OCR serving anything, or refusing everything as too long? |
| `chapters` | `requested` / `split` / `sections` and `by_method` (`toc`, `headings`, `markers`, `none`). | Is chapter detection actually finding chapters, and by which signal? |
| `batches` | `requested` / `files` / `failed` / `largest` (ADR-031). | What bulk conversion actually costs — thirty documents and one document are both a single request in `by_route`, so `files` is what sizes `MAX_BATCH_FILES`, and a climbing `failed` means callers are sending something unreadable. |
| `keywords` | `requested` / `keywords` / `empty`, plus `by_method`, `skipped`, and `batches` (`requested`/`documents`/`failed`/`largest`, ADR-033). | Which methods are *actually* running — a deployment that installed the optional extras but never set `WISEAU_KEYWORD_METHODS` looks busy while only ever running the cheap pair. `skipped` is the only place a missing optional package shows, since it degrades the answer silently by design. |
| `memory` | `peak_rss_mb` (getrusage) and `rss_mb` (Linux `/proc/self/statm`). | Headroom against the Space's limit. |

Constraints that keep it honest: **aggregates only** — no URLs, filenames, or
document content, because the endpoint is public. Counters are per-process and
reset on restart; percentiles come from a bounded window of recent samples, so
memory use is fixed. Recording is thread-safe, because the parsers record from
the worker threads `asyncio.to_thread` runs them in. Adding a Prometheus client
or an exporter was rejected (ADR-019): stdlib only, no new runtime dependency.

---

## 13. Fetch-target policy (ADR-021)

`/convert/url` is public, unauthenticated, and fetches the host it is given from
*inside* the container — so without a check it is a server-side request forgery
primitive. `url_parser.assert_url_allowed` runs before the browser starts and
refuses the request when:

- the scheme is not `http`/`https` (so `file:`, `ftp:`, `chrome:` are out — the API
  layer's `HttpUrl` also blocks these, but the parser is reachable from
  `monitor.py` and the tests), or
- **any** address the host resolves to is loopback, private, link-local, reserved,
  multicast or unspecified. Every record must be public: a name answering with both
  a public and a private address must not be a coin flip on which one Chrome picks.

Refusal is a `BlockedUrlError` → **400** with the reason. An unresolvable host is
*allowed* through, so DNS failure surfaces as an ordinary `502` render error rather
than a misleading `400`.

`WISEAU_ALLOW_PRIVATE_URLS=1` disables the address check (not the scheme check) for
a self-hosted deployment that converts its own intranet. The live-browser tests set
it, because their fixtures are served over loopback.

**Known limits — do not describe this as airtight.** Chrome follows redirects
itself, so a public URL that redirects to a private one still reaches it, and a DNS
rebind between the lookup and the render wins. Closing those requires a
proxy/egress control at the network layer, which is where it belongs. This closes
the direct case, which is the only one a caller can trivially aim.

---

## 14. Frontend behaviour (ADR-026)

The UI is still a static, dependency-free bundle (`index.html` + `style.css` +
`app.js` + `markdown.js` + `zip.js` + `config.js` + `favicon.svg`) served
straight from GitHub Pages. No framework, no build step, no third-party script
(ADR-004).

**Engine picker.** Three options — *Auto* / *Fastest (PyMuPDF / Mammoth)* /
*Highest fidelity (docling — slow)* — sent as the request's `engine` (§2).
*Fastest* is listed first because it is what a standard deployment defaults to
(ADR-027), and the panel says so; it also states plainly what docling costs
(tens of seconds to minutes on free CPU, longer on a cold Space) and that it
falls back automatically. `GET /ping` advertises both the accepted names and the
deployment's `default_engine`, so the list and the *Auto* label are read off the
backend rather than assumed.

**Reader mode and the bundle (ADR-055).** A *Reader mode* checkbox under *Long
documents* sends `reader=true|false` with every upload, single or batch, so the
box means what it shows whatever the deployment's default. After a single PDF
converts, *Save with figures (.zip)* appears beside *Download*: it sends the same
file, engine and reader choice to `POST /convert/bundle` (a second conversion,
with the progress bar) and saves the ZIP as `<name>.zip`. It is hidden after a
batch, a URL or a failure. The page never unpacks the ZIP: the Markdown on show
is `/convert/file`'s.

**Progress is an approximation, and says so.** The API has no progress channel —
a conversion is one blocking call — so the bar is estimated client-side from the
source type, the file size, and the chosen engine (`ESTIMATES` in `app.js`:
~9 s for a URL render; ~2 s + 1.5 s/MB for PyMuPDF; ~8 s + 6 s/MB when a PyMuPDF
job is an image, i.e. OCR; ~30 s + 20 s/MB for docling; `auto` is estimated as
whichever of those `/ping` reports as `default_engine`, falling back to the fast
profile if the ping never answered). The fill follows
`1 - e^(-3t/estimate)`: 95% at the estimate, capped at 99%, so it keeps moving
instead of parking at "done"; past 1.3× the estimate the label says it is still
working and why. The response, not the timer, ends it.

**Viewer.** The output panel has *Preview* (rendered) and *Raw* (source)
modes. Rendering is `markdown.js`, a small renderer covering what this engine
emits. Converted content is untrusted: every fragment is HTML-escaped before any
markup is added (so raw HTML in the Markdown shows as text), link targets are
restricted to `http(s)`/`mailto`/relative, and `data:` images render as a
placeholder chip rather than being fetched (ADR-024). Raw view is the source of
truth; it is what Copy and Download return.

**Download.** Opens a dialog pre-filled with the document's own title — the first
`#` heading, or the first `##` if there is no `#`, or the source name as a last
resort — which the user may amend before confirming. The title becomes the
filename (path-illegal characters and whitespace → `-`, capped at 80 characters,
`.md` appended), previewed live in the dialog.

**Chapters.** A *Split into chapters* checkbox sends `split_chapters` (§2). When
the response carries chapters, a panel above the output lists them — title,
suggested filename, size — and says which signal found them ("found on the
document's contents page" reads differently from "found from the document's
headings", and the reader should be able to weigh that). Each row can **View**
the chapter in the output panel (Copy and Download then act on that chapter) or
**Save** it as its own `.md`; *Whole document* goes back. **Download all (.zip)**
builds the archive in the browser with `zip.js` — stored entries, no compression,
a fixed 1980-01-01 timestamp so the same conversion yields byte-identical
archives. One archive rather than *n* saves, because browsers block a burst of
downloads. A requested split that found nothing says "no chapters detected" in
the caption and leaves the document whole.

**Keywords.** A *Keywords* button sits with Copy and Download, and is enabled
only once there is Markdown — the feature is deliberately post-conversion
(§17), so there is nothing about it in the input column. Clicking it calls
`POST /keywords` for whatever the output panel is showing and opens a panel with
the ranked table: term, weight (as a number and a bar), occurrences, and the
methods that found it, with each row's tooltip carrying every method's own rank
and score. Method chips are built from `/ping`'s `keyword_methods`, ticked from
`default_keyword_methods`, and re-extract on change; unticking the last one is
refused rather than sending an empty set. **Download .json** saves the API's own
answer minus the document as `<title>.keywords.json` — no timestamp, so two
extractions of a document produce identical files, the same reason `zip.js`
pins its dates. **Add to Markdown** swaps in the annotated document the same
response already carried (`prepend_table` is always requested, so the button
costs no round-trip), and becomes **Remove from Markdown**; Copy, Download, a
chapter's Save and the archive all follow it. Because keywords describe the
*shown* document, switching chapter or conversion clears the panel rather than
leaving a stale ranking attached to something else.

When the panel is showing a **batch**, the button instead reads *Keywords (12)*
and extracts for every document in one request (§18). The table then follows the
document selected in the results list — clicking another switches it with no
further request — while *Download all .json* saves one combined sidecar and *Add
to Markdown* rewrites every document, so the archive and each row's *Save* carry
their own table.

---

## 15. Chapter splitting (ADR-030)

A long PDF converts to one long Markdown string, which is the wrong shape for the
reader who wanted one file per chapter. `parsers/chapters.py` slices the
*converted* Markdown — it runs after extraction and after `clean_markdown`, so it
is engine-independent: docling, PyMuPDF, Mammoth, and OCR output all arrive the
same way.

**Opt-in.** `split_chapters` defaults to `false` on `/convert/url` and
`/convert/file` and on their two MCP tools. It roughly doubles the response, and
most documents have no chapters, so it is asked for rather than charged to
everyone. It is **not available on `/convert/batch`** at all — bulk conversion
and chapter splitting are mutually exclusive for now (§16, ADR-031).

**How chapters are found**, in order of how much the document itself tells us:

1. **`toc` — the contents page.** A chaptered document nearly always prints its
   chapters in a table of contents, and that page survives extraction as a run of
   "title ..... 12" lines (or a table, or a list of links). Those entries are the
   *author's* list of chapters, so they are tried first: parse the entries, take
   the shallowest depth (sub-sections indent, or number as `1.1`), then find each
   entry again in the body, strictly **forward** — each match must come after the
   previous one. Matching is exact on a normalized title first (case, markup,
   punctuation and leading numbering removed), then fuzzy (difflib ≥ 0.86) over
   heading-like lines. The block is believed only if **at least half** its
   top-level entries are found that way, and at least two. That gate is what
   rejects a back-of-book index: its entries do not reappear in order below it.
2. **`headings` — the heading structure.** The shallowest level occurring more
   than once, unless a deeper level is visibly the chapter level (≥60% of its
   headings read as "Chapter 4" / "Part II" / "Appendix A" / "3. Findings").
3. **`markers` — plain-text chapter openings.** Scans and single-font PDFs arrive
   with no heading markup, so a bare line reading "CHAPTER FOUR" is the last
   signal worth using.
4. **`none`.** Nothing chapter-like, or the result looks like fragments rather
   than chapters (median chapter under 200 characters, or more than 500 of them).
   The document is returned whole; an article is not a book.

**Guarantees.** The chapters **partition** the document: concatenating them in
order reproduces the input, modulo the whitespace normalization each chapter goes
through. Nothing is dropped and nothing is duplicated — material before the first
chapter (title page, the contents page itself) becomes a leading section at
`level: 0`, unless it is shorter than 100 characters, in which case it opens the
first chapter rather than becoming an almost-empty file. Filenames are
zero-padded to the width of the largest number, so alphabetical order is reading
order. And the split is **deterministic**: no model, only text, so the same
Markdown always yields the same chapters, titles, and filenames (invariant #1).

**Failure is contained.** The document already converted — sometimes after a
minute of docling — and the split is an extra on top of it, so an exception in
the heuristics returns `chapters: []` with `chapter_detection: "error"`, logs the
traceback, and counts the method as `error`. It never turns a good conversion
into a 502, and it is never silent.

**Cost.** Line-scanning and normalization, single-pass. Measured: ~160 ms for a
0.7 MB / 400-chapter book, ~1 s worst case (a contents page whose entries match
nothing, over 40 000 short lines). It runs via `asyncio.to_thread` *inside* the
job slot, so it queues behind the same concurrency ceiling as the conversion
(invariant #4).

---

## 16. Bulk conversion (ADR-031)

Converting a folder of documents through `/convert/file` costs one rate-limit
token each, so a thirty-file job is throttled halfway through and the user is
left with a partial result. `POST /convert/batch` is the same conversion, N times,
behind one request — and the client turns the answer into one archive.

**It is not a new kind of conversion.** Each document takes exactly the path
`/convert/file` would take it through — same parsers, same engine selection, same
`clean_markdown` (invariant #3) — one at a time, **each taking its own slot** in
the concurrency ceiling. Per document rather than per batch is deliberate:
holding the ceiling for a whole twenty-file run would starve every other caller
for minutes, so a large batch queues fairly alongside them (invariant #4).

**Partial success is the normal case.** The response is 200 whenever the
*request* was valid, with per-document outcomes inside it. A document that cannot
be read carries the message the single-document endpoint would have returned
(unsupported type, empty upload, a parse failure) and the rest still convert —
one bad file in a folder must not cost the other twenty-nine. A failed item has
**no `filename`**, which makes "write every item that has a filename" the whole
of a correct save loop.

**Filenames** come from the backend, via `parsers/naming.py`, which chapter
splitting uses too — one rule, one place. An uploaded `Annual Report 2025.pdf`
becomes `annual-report-2025.md`; a second document of the same name becomes
`annual-report-2025-2.md`, deduplicated in upload order so the naming stays
deterministic. Directory components are stripped and every non-word character
becomes a hyphen, so a suggested filename can never be a path: the *uploader*
chooses that string and the client writes a file under it.

**The ZIP is built by the client**, not the API (`frontend/zip.js`, from ADR-030).
The API's job is the contract: a JSON response is inspectable, diffable, and
directly usable by an agent, where an archive is bytes that must be unpacked
before anything can read them. The browser already had a deterministic ZIP writer
for chapters, and a batch is the same list-of-files problem.

**Bounds.** One request buys up to `MAX_BATCH_FILES` conversions, so the batch
needs guards of its own or it *is* the way around the fair-use limits:
`5/minute` per IP, at most `MAX_BATCH_FILES` (20) documents, at most
`MAX_BATCH_BYTES` (50 MB) in total, each document still under
`MAX_UPLOAD_BYTES`. Documents are read and converted one at a time, so peak
memory is one document. Exhausting the batch budget is a request-level **413**
(nothing after that point could have converted either); one outsized document
among ordinary ones is that document's own error.

### Mutually exclusive with chapter splitting

Bulk conversion and chapter splitting (§15) **cannot be combined** — for now, by
decision rather than by accident, because there is no good answer yet to what an
archive of twelve documents' chapters should look like. It is enforced in three
places, so lifting it later has to be deliberate:

- **API** — `split_chapters=true` on `/convert/batch` is a **400**, never a
  silently dropped flag. `chapters` and `chapter_detection` are always `null` in
  a batch result.
- **MCP** — `convert_batch` has no `split_chapters` parameter at all. An agent
  chooses a tool by its parameters, so offering one the backend refuses would be
  a promise it cannot keep.
- **UI** — selecting a second file disables the *Split into chapters* checkbox,
  **unticks** it, and says why. A checkbox left ticked while being ignored is how
  a user comes to believe they asked for chapters and got none.

The UI expresses the same thing structurally: the chapter list and the batch's
document list are **one panel**, because only one of them can ever be showing.

---

## 17. Keyword extraction (ADR-032)

A conversion says what a document *contains*; `parsers/keywords.py` says what it
is *about*. It runs on already-extracted Markdown, after `clean_markdown`, so it
is engine-independent — docling, PyMuPDF, Mammoth, OCR and Trafilatura output
all arrive the same way, exactly like chapter splitting (§15).

**A second call, not a flag.** `POST /keywords` takes the Markdown itself. That
is the whole design: keywords are something a reader wants having *seen* the
document, so a `keywords: true` on the convert routes would mean re-converting —
up to a minute of docling on a scanned report — every time someone changed their
mind about the method set. Taking the document instead means a second opinion
costs the extraction alone, and works equally on Markdown from anywhere.

**Four methods, different in kind.** The point is not to pick a winner; it is to
see where independent signals agree.

| Method | What it sees | Ships in | Cost |
| ------ | ------------ | -------- | ---- |
| `frequency` | Candidate phrases between stopwords, weighted by **where** they appear — the title and headings outweigh a paragraph. The only method that reads the document's structure. | built in, no dependency | milliseconds |
| `yake` | YAKE!'s statistical features: casing, position, dispersion. Score is a **cost** — lower is better. | `requirements.txt` | milliseconds |
| `spacy` | Noun chunks and **named entities** — people, organisations, statutes, places: the terms a frequency count under-ranks because they are rare. | `requirements-keywords.txt` | ~1s + model load |
| `keybert` | Semantic relevance: cosine similarity between a candidate and the document's own embedding. The only method that can rank a term the document barely repeats but is entirely about. | `requirements-keywords.txt` | seconds to a minute on free CPU, plus a first-use model download |

`frequency` is the floor: it needs nothing, so the endpoint always answers even
on the leanest deployment (ADR-014's rule — never hard-depend on an optional
component). `WISEAU_KEYWORD_METHODS` sets the deployment default; a request's
`methods` overrides it (ADR-025's shape).

**Fusion is by rank, never by score.** The four scores are mutually
incomparable — a YAKE cost of 0.04, a cosine of 0.61 and a count of 17 cannot be
averaged, and normalizing them against each other invents a relationship that is
not there. So each method's output is used only for the **order** it produces,
and the orders combine by Reciprocal Rank Fusion: a term scores
`Σ 1/(60 + rank)` over the methods that ranked it. Scale-free, needs no tuning,
and a method that is unavailable contributes nothing while the rest still rank.
The reported `score` divides that sum by the winner's, so the top term is `1.00`
and the rest read as relative weights. Ties break on the term itself.

**Terms are matched canonically, displayed as written.** `"The Climate Changes"`
and `"climate change"` key to the same term — lowercased, boundary words
trimmed, plurals folded by a conservative S-stemmer — so four phrasings of one
idea fuse into one keyword instead of competing for four rows. What is
*displayed* is the surface form the document actually uses, so a document about
"Analytics" never shows "analytic". A single word whose every occurrence sits
inside a better-ranked phrase is dropped ("climate" under "climate change");
one that also stands alone keeps its row. A **document's own section names** — "Executive summary",
"Findings", "Recommendations" — get no heading prominence: they appear in
headings in every report regardless of subject, so crediting them there makes
them the top keywords of everything. They can still rank on genuine repetition
in the body, which is what a document actually *about* its recommendations
supplies.

**Two text-preparation rules earn their place**, both found by driving real PDFs:

- A **single newline is not a phrase boundary.** Extracted PDF text is
  hard-wrapped, so "the Green\nClimate Fund" is one phrase crossing a line.
  Treating every line end as a break reported zero occurrences for it and kept
  `frequency` from proposing the one entity the document was about. Only
  punctuation and **blank** lines separate phrases.
- **Every block-final line is terminated with a full stop.** A blank line is not
  a sentence boundary to the tokenizers these methods use, and most scanned or
  single-font PDFs extract with no heading markup — so a bare "Executive
  summary" ran into the paragraph below it and YAKE returned "Pacific Executive
  summary" as a top keyword. Headings, list items and one-line paragraphs are
  closed; a wrapped paragraph's interior line breaks are left alone.

**`keybert` is a re-ranker, not a fifth candidate generator.** It receives the
candidates the other methods pooled, so the fusion measures agreement over a
shared vocabulary rather than comparing disjoint lists, and scoring a bounded
candidate set is a bounded amount of inference. Two things about it are not
obvious and must not be "simplified" back:

- It is given an **explicit `CountVectorizer`**. KeyBERT's default one lowercases
  the document but not the supplied vocabulary, defaults to unigrams, and strips
  English stopwords before forming n-grams — so every capitalized term, every
  phrase, and every "X of Y" was dropped *silently*, producing a shorter list
  rather than an error.
- Its **document embedding is the mean of embeddings sampled across the whole
  document**. A sentence-transformer truncates at a few hundred tokens, so the
  obvious call ranks every candidate against the report's cover page.

**It says how sure it is, and refuses rather than guesses** (§15's rule). Every
keyword carries `agreement` and the rank and native score each method gave it, so
a term all four found is visibly different from one a single method liked. A
document under 200 characters of text returns **no** keywords and a `note`
saying why, rather than promoting whichever noun occurred twice. A method that
is not installed, or that raises, is reported in `methods_skipped` while the
others still answer — so a caller reads `methods_used`, never assumes.

**Deterministic** (invariant #1). Every method is deterministic for fixed inputs,
`keybert` included: fixed weights, CPU inference, pinned seed — the bargain
`ocr.py` strikes for EasyOCR. Nothing here is ordered by a dict.

**Annotating the document.** `prepend_table` returns the document with the
keywords as a Markdown table, inserted **after its own opening heading** where it
has one and at the very top otherwise — a file whose first line is `## Keywords`
has lost its title to a summary of itself, and every downstream reader takes the
first heading as what the document *is*. The block is fenced in HTML comments
(`<!-- wiseau:keywords -->`), with blank lines around the table so it is
well-formed Markdown in its own right. Those markers make the operation
**idempotent**: prepending twice replaces the block, and extraction run on an
annotated document analyses the document rather than its own output. The
frontend's renderer skips HTML comments, so the markers are never displayed.

**Cost and bounds.** `frequency` + `yake` answer a report in tens of
milliseconds; all four, warm, in a few seconds; `keybert` cold pays a model
download. It runs via `asyncio.to_thread` *inside* the job slot, so it queues
behind the same concurrency ceiling as a conversion (invariant #4), under
`20/minute`, with `MAX_KEYWORD_CHARS` as a 413 and `WISEAU_KEYWORD_MAX_CHARS` as
the analysis ceiling.

**In the UI**, keywords describe **whatever the output panel is currently
showing**: the whole document, one chapter, or — for a batch — every document at
once (§18). Switching what is shown clears the panel, unless the extraction
already covers what was switched to.

---

## 18. Batch keyword extraction (ADR-033)

Having converted a folder in one request (§16), "and what are these about?"
should also be one request. `POST /keywords/batch` is `POST /keywords`, N times,
behind one token — the same relationship `/convert/batch` has to `/convert/file`.

**It is not a new kind of extraction.** Each document takes exactly the path
`POST /keywords` would take it through — same methods, same fusion, same
refusals — one at a time, **each taking its own slot** in the concurrency
ceiling. Per document rather than per batch, for the ADR-031 reason: holding the
ceiling for a twenty-document run would starve every other caller.

**Partial success is the normal case.** 200 whenever the *request* was valid,
with per-document outcomes inside. A document that cannot be analysed carries the
message the single-document endpoint would have returned and the rest still come
back. A failed item has **no `filename`**.

**Filenames are the join.** Each result's `filename` is derived from its `source`
by `parsers/naming.py` — the rule `/convert/batch` already uses. Pass back the
filenames a batch conversion returned and the two sets of results line up
one-to-one, which is what makes "write each document's table into its own file"
and "collect the lot into one sidecar" both a plain zip of two lists.

**Two outputs, per the ask.** `prepend_table` puts each document's *own* table
into that document. The JSON sidecar is **one file** (`keywords.json`), an array
of entries each keyed by the `.md` it describes — a twenty-document run should be
one click and one thing to open, and each entry already names its file. The
sidecars are deliberately *not* put inside the `.zip`: that archive is the
documents, and mixing metadata into it means a client unpacking Markdown has to
filter.

**In the UI**, the *Keywords* button reads "Keywords (12)" when a batch is
showing and extracts for all of them in one request. The panel then shows the
keywords of whichever document is selected in the results list, and clicking
another document switches the table with **no further request**. *Add to
Markdown* rewrites every document, so **Download all (.zip)** and each row's own
*Save* carry their own table.

**Chapters are deliberately unchanged.** A chaptered document is one document
split up, and "keywords for this book" is what a reader wants there — not twelve
per-chapter rankings. The button keeps acting on whatever the panel is showing.

**Bounds.** `5/minute` per IP (against `20/minute` for one document), at most
`MAX_KEYWORD_BATCH_DOCS` (20) documents, at most `MAX_KEYWORD_BATCH_CHARS`
(8 000 000) characters in total, each document still under `MAX_KEYWORD_CHARS`.
That total bounds the *work*, not the memory: unlike an upload, a JSON body is
already parsed by the time the route runs, so there is no streaming guard to lean
on — a deployment that cares should bound the request body at its proxy. With
`keybert` selected a batch is tens of seconds *per document*, which will outlast
a gateway's idle timeout long before it outlasts the document cap; the UI's
progress estimate sums the per-document estimates so it at least reads honestly,
but bulk keyword work wants the fast default methods.

## 19. Document IR (ADR-043)

Every document conversion (`file_to_markdown`, and through it the URL path's
direct-PDF branch) now builds an intermediate representation first:
`parsers.file_parser.file_to_document()` returns a `parsers.document.Document`,
and `file_to_markdown` is `clean_markdown(serializer.to_markdown(doc))`. The IR
is **internal**: no endpoint returns it yet, so the API contract is unchanged
(version stays 0.14.0). The benchmark harness writes it per page
(`benchmarks/bakeoff/outputs/pymupdf/<page>.json`).

**Shape** (`schema` `"0.1"`):

```json
{"schema": "0.1",
 "pages": [{"number": 1, "method": "ocr", "source": "tesseract", "size": [612.0, 792.0]}],
 "elements": [
   {"id": "e1", "type": "text", "page": 1, "bbox": [72.0, 70.1, 540.2, 120.9],
    "source": "tesseract-psm3", "text_format": "plain", "text": "…",
    "lines": [{"bbox": […], "text": "…"}]},
   {"id": "e2", "type": "table", "page": 1, "bbox": […], "source": "tesseract-psm3",
    "text_format": "plain", "text": "Name No.\nRose 12",
    "rows": [[{"text": "Name", "bbox": […]}, {"text": "No.", "bbox": […]}], …],
    "lines": […], "signal": "tesseract-row-stitch", "confidence": null}],
 "relations": []}
```

* `pages[].method`: `text-layer` (PyMuPDF4LLM read the page's own text), `ocr`
  (the OCR engine read its pixels), `remote` (a GLM-OCR run covered it).
* `elements` are in reading order; `id` is `e<n>` in that order; `page` is 1-based,
  or `null` for Markdown from an engine that answers for the whole document
  (docling, GLM-OCR, Mammoth).
* `source`: `pymupdf4llm`, `tesseract-psm3` (ADR-038's layout),
  `tesseract-geometric` (MuPDF's OCR lines in ADR-035 column order), `mupdf-ocr`
  (MuPDF's OCR text in its own order), `mammoth`, `docling`, `glm-ocr`, or an OCR
  engine's name.
* `text` is what that engine produced, never edited; `text_format` says whether it
  is `plain` (OCR) or a `markdown` fragment. Types inferred from it carry the
  `signal` that inferred them (`markdown-syntax` for a block typed by its leading
  Markdown; `tesseract-row-stitch` for ADR-038's tables) and a `confidence`, which
  is `null` because neither signal is calibrated.
* `bbox` is in PDF points, origin top-left; `null` where the engine reports none
  (remote engines). Coordinates are rounded to 0.01 in JSON.
* Text-layer elements get their box by aligning their words with the page's
  (ADR-044): they carry `bbox_signal: "text-layer-alignment"` and
  `bbox_coverage`, the share of their words located, plus the page `lines` those
  words sit on. Below 0.5 coverage the box stays `null` and the coverage is still
  reported. An element whose box came from its engine has no `bbox_signal`.
* A table's `rows` hold `Cell`s (`text`, `bbox`, `row_span`, `col_span`, and
  `header: true` for column-header cells). Tables from the Table Transformer pass
  (ADR-046) carry `signal: "tatr"` and `score`, the detector's own probability
  (uncalibrated, so not a `confidence`); their cells are real columns. Tables
  from ADR-038's row stitching carry `signal: "tesseract-row-stitch"`; their
  "cells" are Tesseract line fragments.
* Types in use: `text` (an OCR block whose role is unknown), `paragraph`,
  `heading` (with `level`), `list`, `table`, `code`, `figure`, `rule`; the layout
  pass (ADR-048) adds `title`, `caption`, `page_header`, `page_footer`,
  `page_number`, `footnote`, `equation`, and `figure` for picture regions (empty
  when no OCR line sits in it). The structure passes (§20) add relations and the
  fields `level_signal`, `role_signal` and `asset`; relations carry a `signal`.

**Serialization rules** (behaviour-neutral, ADR-043; tables ADR-045): an element
renders as its `text`; a table whose cells are real columns (`signal` `tatr`) as a
**pipe table** when its first row is all header cells and nothing spans, else as
an **HTML `<table>`** (`<th>` for header cells, `colspan`/`rowspan` for spans;
`|` escaped in pipe cells, `& < >` in HTML ones); any other table with `rows`
(ADR-038's stitched rows) row by row, cells joined by spaces, as before; a page's elements
are joined by a blank line and the page stripped; blank pages are skipped; pages
(and the unpaged group) are joined by a blank line. A whitespace-only document
normalizes to `""` rather than `"\n"`; both are "no text" to every caller.


## 20. Structure recovery (roadmap Tier 3, ADR-049..054)

`parsers/recover.py` runs deterministic passes over the IR after a document is
extracted, when `WISEAU_STRUCTURE` names them. They infer what a reader sees on
top of the words. Rules they all keep (ADR-030, ADR-043): **text is never
edited** (a pass changes a type or a level, adds a relation, or splits a block
at line boundaries so that the parts concatenate back to it); **every inference
names its signal** (`level_signal`, `role_signal`, `Relation.signal`; no
`confidence` is invented); **refuse rather than guess**. They run in this order:

| Pass | Module | What it does | Signals | Markdown effect |
|---|---|---|---|---|
| `headings` (3.1) | `headings.py` | Levels headings: PDF outline titles matched on their page; else numbering (`PART`/`APPENDIX`/`CHAPTER` > `1.` > `1.1` > lettered) and printed size (OCR line height, scaled up for lines with no descender; tiers within 0.25 of the body size) then capitals. Refuses with < 2 headings or one style; text-layer headings only through the outline. | `pdf-outline`, `heading-typography` | `#`…`######` from `level` |
| `furniture` (3.2) | `furniture.py` | In the top/bottom 10% band: page numbers; text repeated (digits masked) on ≥ 3 pages and ≥ ¼ of them; on text-layer pages a lone one-line top head with a number (not a section title). Layout-typed furniture outside the outer 12% is returned to text. | `furniture-number`, `-repeat`, `-head`, `-outside` | none; dropped in reader mode |
| `continuation` (3.3) | `continuation.py` | `continues_from` (later → earlier) when a prose block (≥ 3 words) ends without `. ! ? :` or a closing bracket (or ends in a hyphen), the next prose block starts lower-case, only figures/captions/furniture/edge noise lie between, and it is a column change (right and higher) or the next page. | `continuation-column`, `continuation-page` | column breaks written as one paragraph (line break between); page breaks recorded only |
| `captions` (3.4) | `captions.py` | `caption_of` from each caption to the nearest table/figure directly above or below (≥ 30% horizontal overlap, ≤ 8% of page height, only captions between); blocks starting `Table`/`Fig.`/`Photo`/`(* =` that attach become captions. | `caption-geometry`, `caption-pattern` | a re-typed heading is written as text; bundle alt text |
| `footnotes` (3.5) | `footnotes.py` | Text-layer pages only: `<sup>n</sup>` markers; a block of ≥ 2 notes starting with those numbers in order is split into FOOTNOTE elements, each `footnote_for` the blocks citing it. | `footnote-marker` | `[^n]` markers and `[^n]: …` notes |
| `tables` (3.6) | `cross_tables.py` | `continues_table` between a table and a side-by-side panel or the next page's first table, when headers match (≥ 2 cells, words ≥ 0.8 alike, against the earlier piece's first two rows), or widths match and the later piece starts with data, or a "continued" caption sits above it. | `table-panel`, `table-page` | none; reader mode writes a repeated header row once |

Failures inside the passes are logged and the unrecovered document is returned.
Evidence: `docs/benchmarks/2026-11-11-structure-recovery.md` (set S development,
set T held out, six whole documents audited).

## 21. Streaming progress and the CPU meter (ADR-058)

- **Side channel.** `parsers/progress.py` holds a `ContextVar` listener.
  `report()` is a no-op without one, which covers every plain route, the MCP
  tools and the tests. A listener that raises is logged and ignored. The
  streaming routes set the listener in the task that awaits `asyncio.to_thread`,
  so reports from the worker thread reach it. Reports come from the
  conversion's own thread only: `pdf_to_document`'s page loop,
  `_add_native_document`, `image_to_document`, `_call_remote`,
  `file_to_document`, `file_to_markdown`, `url_to_markdown`; plus `_job_slot`
  (`queued`/`started`), `_split_or_none` (`chapters`) and the batch loop
  (`document`). Output is unchanged: the tests compare each stream's `result`
  with the plain route's body.
- **Frontend.** When `/ping` says `streaming`, the UI uses the `/stream`
  routes. Uploads are still measured with XHR. Stages drive the pipeline view
  (`wiseauPipeline.live`). For OCR, progress is pages done and the time left is
  the remaining pages at the server's achieved rate. Other stages fall back to
  the estimate, with a floor per stage. A batch scales by document. A fallback
  is drawn on the engine's node. Without `streaming`, the plain routes and
  ADR-057's estimate apply.
- **Meter.** The header shows this month's billable vCPU-minutes against
  `allowance_vcpu_seconds` when `deployment.source` is set. Otherwise it shows
  the server CPU this browser's streamed conversions reported (the sum of
  `cpu_s`, in localStorage). The panel lists all three figures. `/usage` is
  fetched on load, after each conversion and when the panel opens, never on a
  timer: each call wakes the service.
