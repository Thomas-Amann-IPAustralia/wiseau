# Roadmap & Task Backlog

The execution tracker. Phases follow the [project brief](project-brief.md); this
file breaks them into checkable tasks and records progress. **Update the
checkboxes as you start and finish work, and mirror significant state changes in
[`STATUS.md`](../STATUS.md).**

Checkbox key: `[ ]` open · `[~]` in progress · `[x]` done & verified.

A task is only `[x]` when it has been *verified* (run, tested, or deployed) — not
merely written. Written-but-unverified is `[~]` with a note.

---

## Phase 1 — Backend API (Python engine)

- [~] Endpoints `GET /ping`, `POST /convert/url`, `POST /convert/file` — *code
  written in `main.py`, not yet run.*
- [~] Permissive CORS for public browser access — *written.*
- [~] Per-IP rate limiting via `slowapi` — *written.*
- [~] Global concurrency ceiling (semaphore) + upload size cap — *written.*
- [x] Boot the app and confirm all routes respond as specified. — *verified via
  FastAPI `TestClient`: `/ping`, `/convert/file` (real PDF), and `/convert/url`
  (browser worker mocked) all respond per contract; app imports cleanly with all
  parsers loaded.*
- [x] Pin dependency versions in `requirements.txt` (reproducibility). — *all
  direct deps pinned to verified versions; test tools in `requirements-dev.txt`.*

## Phase 2 — Algorithmic scraper integration

- [~] `initialize_driver()` with selenium-stealth + hardened Chrome args — *written.*
- [x] Trafilatura extraction with markdownify fallback — *exercised end-to-end by
  the opt-in live-browser test.*
- [x] Deterministic Markdown polish (`cleaner.py`) — *unit-tested (ADR-006) and
  re-confirmed through the live render path.*
- [x] Verify a live URL renders and extracts end-to-end. — *verified: with a
  version-matched Chromium + chromedriver, `url_to_markdown` launches headless
  Chrome, renders the DOM, and Trafilatura → cleaner emit clean Markdown. Codified
  as `tests/test_browser_live.py` (opt-in, `WISEAU_LIVE_BROWSER=1`) against a
  self-contained `data:` URL. Fetching arbitrary **external** URLs is blocked in
  this sandbox by its authenticated egress proxy — not a code issue; works with
  direct egress (Docker/Spaces). See ADR-007.*
- [x] Confirm determinism: same URL snapshot → identical Markdown across runs. —
  *`test_live_render_is_deterministic` asserts identical output across two runs.*

## Phase 3 — Static frontend (JS/CSS)

- [~] Responsive layout: URL tab, file drop zone, output pane — *written.*
- [~] `app.js` state management + `fetch` to backend — *written.*
- [~] Server-status badge pinging `/ping` on load — *written.*
- [x] Load the UI against a running backend and confirm URL + file conversion work. —
  *verified: drove the shipped UI with headless Chromium against a live `uvicorn`
  backend. Status badge → `online`; URL conversion (headless-Chrome render →
  Trafilatura → cleaner) against a locally-served article; PDF **and** DOCX upload
  conversion all render into the output pane. See ADR-008.*
- [x] Confirm copy/download of output and error states render sensibly. —
  *verified: Copy writes the markdown to the clipboard and flips to "Copied!";
  Download emits `converted.md`; a backend 415 renders the styled error state with
  the server's `detail`, and the empty-URL client guard shows its message. 18/18
  UI checks passed (ADR-008).*

## Phase 4 — AI & agentic integration

- [x] OpenAPI schema — *reviewed and refined: explicit clean operation IDs
  (`convert_url`, `convert_file`, `ping`) and per-route summaries set in
  `main.py`, so `/openapi.json` reads well as a function-calling tool definition.
  Verified via `app.openapi()`; API version bumped to `0.2.0` (ADR-009).*
- [x] MCP server wrapping `/convert/url` and `/convert/file` as tools (same contract). —
  *`backend/mcp_server.py` exposes `convert_url`, `convert_file`, and `ping` as
  MCP tools (FastMCP). Thin HTTP adapter over the backend, so the tools reuse the
  exact `MarkdownResponse` contract and inherit the rate-limit + concurrency
  guards (invariant #4). Verified end-to-end against a live `uvicorn` backend:
  `ping`, a real PDF through `convert_file`, and the 415 error path all confirmed;
  6 mocked-transport unit tests added (37 pass + 2 skipped total). See ADR-009.*
- [x] Document the function-calling / MCP integration for external agents. —
  *`docs/mcp.md`: tool table, config (`WISEAU_API_BASE`), how to run, Claude
  Desktop client wiring, and the OpenAPI/function-calling path. tech-spec §9
  rewritten to describe the built surface.*
- [x] Autonomous ingestion example: scheduled diff-checking against saved snapshots. —
  *`backend/monitor.py`: a zero-dependency (stdlib-only) thin HTTP client over
  `POST /convert/url` that snapshots each URL's Markdown and diffs fresh
  conversions against the last one. Statuses: `new`/`unchanged`/`changed` (unified
  diff; content drift is expected, not an error, per §7) / `error`. CLI does a
  single pass or `--watch --interval N`. Inherits the backend's rate-limit +
  concurrency guards (invariant #4). Verified: 16 unit tests plus a real end-to-end
  run against a stdlib stub server (new → unchanged → changed-with-diff → error);
  see ADR-010. This closes Phase 4.*
- [x] *(2026-07-30 addendum)* MCP server reachable by remote/hosted clients, not
  just local ones. — `mcp_server.py` gained `--transport streamable-http`
  alongside the existing `stdio` default, so any MCP client that speaks HTTP —
  not only one that can spawn the process locally — can use wiseau as a
  connector. Same tool surface and contract; see ADR-028 and `docs/mcp.md`.

## Phase 9 — One deployable service any LLM can connect to (2026-07-30)

Design & rationale: **ADR-029** (amends ADR-028). Guide: `docs/hosting.md`.

- [x] **The backend serves the MCP endpoint itself.** `mcp_server.hosted_routes()`
  is grafted onto the FastAPI app and its session manager driven from the app
  lifespan, so one container answers the REST API *and* `POST /mcp` on one port —
  no second service to deploy on hosts that expose exactly one. Grafted rather
  than mounted so the exact `/mcp` a connector is given answers instead of
  redirecting; sessions stateless for scale-to-zero hosts; tools still call the
  API over loopback HTTP, keeping invariant #4. *Verified: a real MCP handshake +
  `tools/list` + a `convert_file` tool call converting a real PDF, driven over a
  socket against a live uvicorn from a public-looking Host header, and separately
  through the **official MCP client SDK** (default path, secret path, and mount
  disabled). 28 new tests.*
- [x] **The endpoint is rate-limited like any other route.** slowapi identifies a
  route by `endpoint.__name__`, which an ASGI object lacks — without a shim the
  middleware raised before checking any limit and every MCP request was a 500.
  *Found by the live check, not the unit suite; now pinned by a test.*
- [x] **The Host check no longer blocks a real deployment.** `WISEAU_MCP_ALLOWED_HOSTS`
  unset (or `*`) disables it — loopback-only was right for a local process and
  wrong for an endpoint meant to be reached at a public hostname; naming hosts
  enforces them.
- [x] **`WISEAU_MCP_PATH`** moves the endpoint to an unguessable path, the only
  access control every MCP client can express. `GET /ping` reports it as
  `mcp_endpoint` so a client discovers rather than guesses. API `0.7.0 → 0.8.0`.
- [x] **The image is deployable anywhere.** It installs `requirements-mcp.txt` and
  binds `$PORT`, so Cloud Run (8080) and Render (10000) work unchanged alongside
  Spaces (7860). CI's `docker-build` job now runs an MCP handshake against the
  built container.
- [x] **`docs/hosting.md`** — click-by-click deployment (Cloud Run, with Render and
  Spaces as alternatives), cost guards, verification, per-client connector setup,
  and an honest account of what is and isn't protected.
- [ ] **Deploy it.** Account work; the guide is the checklist. Then confirm a real
  LLM client round-trips a tool call against the live URL — the one thing no
  session so far has been able to prove.

## Phase 5 — Containerization & deployment

- [x] `Dockerfile` version-locking Chromium + Python — *built and run this
  session; pinned deps resolve, image boots, `/ping` serves `v0.2.0`. Also built
  in CI (`docker-build` job). See ADR-011.*
- [x] Build the image and confirm Chromium launches inside the container. —
  *verified: the image builds from the committed `Dockerfile`; inside the
  container Chromium **150** + ChromeDriver **150** launch and a real external URL
  renders end-to-end through `POST /convert/url` (example.com → clean Markdown;
  a Wikipedia article → ~30 KB structured Markdown; byte-identical SHA-256 across
  two runs → deterministic). This also closes Phase 2's live *external*-URL
  gap — headless Chrome rendered arbitrary internet pages, not just a `data:` URL.
  The CI `docker-build` job now re-proves this on every backend change. ADR-011.*
- [x] Prepare both deployments so nothing but account work is left (ADR-023). —
  *`backend/README.md` now carries the HF Space card frontmatter (`sdk: docker`,
  `app_port: 7860`) a Docker Space reads its configuration from, without which
  Space #1 would not have built; `.github/workflows/deploy-frontend.yml`
  publishes `frontend/` to Pages, which branch publishing cannot do (it serves a
  repo root or `/docs`, and `/docs` is the documentation). Written, not run —
  no Space and no Pages site exist yet.*
- [ ] Deploy the backend to a public host. *Any host that can build the
  Dockerfile and give it an HTTPS URL: Cloud Run, Render, or a Hugging Face Space
  (push the contents of `backend/` to the Space repo root). Click-by-click in
  `docs/hosting.md`; Space-specific steps in `backend/README.md`. Since ADR-029
  this one service also carries the MCP connector URL.*
- [ ] Point the frontend at the live Space: set the `MARKDOWN_API_BASE`
  **repository variable** (the Pages workflow writes it into the published
  `config.js`), or edit `frontend/config.js` for a non-Pages host.
- [ ] Deploy frontend via GitHub Pages: set **Settings → Pages → Source** to
  *GitHub Actions*, then run the **Deploy frontend** workflow.
- [ ] Confirm the deployed UI talks to the deployed backend end-to-end.

## Phase 6 — Higher-fidelity extraction via docling (selectable engine)

Design & rationale: **ADR-013** (fidelity outranks strict determinism where
fidelity is asked for), **ADR-014** (the docling engine + automatic
PyMuPDF/Mammoth fallback), **ADR-015** (docling-serve as an internal
microservice; free two-Space topology), **ADR-027** (the *default* engine is the
fast local parser; docling is selected per deployment or per request). Goal: a
live paste/upload → convert experience that can use docling for faithful Markdown
of complex/scanned government documents, degrading gracefully to the existing
parsers when docling is unavailable. The deploy tasks below extend Phase 5.

> **Amended 2026-07-30 (ADR-027).** The tasks below were written when docling was
> the default engine and are ticked as they were built; the engine layer is
> unchanged. What changed is which engine `WISEAU_PDF_ENGINE` names when nobody
> sets it: `pymupdf`. Read "docling-first" below as "docling when selected".

**Backend — docling client + engine selection**
- [x] `parsers/docling_client.py` — thin HTTP client to docling-serve
  (`WISEAU_DOCLING_BASE`), bearer `WISEAU_DOCLING_TOKEN`. Sends document bytes,
  requests `md`, returns Markdown. Bounded timeout (`WISEAU_DOCLING_TIMEOUT`) and
  typed errors (`DoclingUnavailable` vs `DoclingBadDocument`) so the caller can
  distinguish "docling down" from "bad document". *Built on stdlib `urllib` (not
  `httpx`) so the runtime image gains no dependency — ADR-016. Verified: 18 tests
  over a mocked transport (success, request shape, auth header, and every failure
  mode's typed error).*
- [x] Engine selection in `parsers/file_parser.py` — `WISEAU_PDF_ENGINE`
  (default `docling`; `docling` | `pymupdf`). Tries docling first (only when
  selected **and** `WISEAU_DOCLING_BASE` is set); on any `DoclingError`
  (connection error / timeout / 5xx / empty / 4xx), **logs and falls back** to
  PyMuPDF4LLM+OCR (PDF/image) or Mammoth (DOCX). Output still flows through
  `clean_markdown()`. *Verified: 6 engine-selection tests (docling chosen by
  default; skipped when unconfigured; `pymupdf` pins the local path; fallback on
  both error kinds; unsupported-type 415 preserved). With no base set — the
  default — behaviour is byte-identical to pre-Phase-6, so the existing suite is
  unaffected.*
- [x] Keep the docling call inside `main.py`'s `_job_semaphore` (invariant #4)
  — no new endpoint or entrypoint was added: docling runs inside the existing
  `file_to_markdown`, which `/convert/file` still calls inside `_job_semaphore`
  (unchanged in `main.py`). The guard wraps the new path unchanged.
- [x] PDF-typed **URL** fetches: when the headless browser retrieves a PDF (many
  government links are direct PDFs), route those bytes to docling too; HTML pages
  stay on the browser-render → Trafilatura path. *Done (ADR-017): Chrome's PDF
  viewer DOM (or a `.pdf` path) triggers `browser.fetch_bytes`, which downloads
  from inside the already-navigated page so the WAF clearance carries over; bytes
  are accepted only if they start with `%PDF-`, then handed to `file_to_markdown`
  (docling-first, auto-fallback, cleaned). Verified two ways: 20 tests over a faked
  driver, **and a live run** — real headless Chromium against a locally served PDF
  recovered its full text (reproducibly), while an HTML page on the same server
  stayed on the Trafilatura path.*
- [x] Isolate deps: the wiseau image needs **no torch** — the docling client is
  stdlib-only (`urllib`), so **`requirements.txt` is untouched** (no docling, no
  PyTorch, and no new `httpx` runtime dep). See ADR-016.

**docling-serve — the converter Space**
- [~] `docling/Dockerfile` (or the official `docling-serve` image) pinning
  docling-serve **and the model revision**; pre-download weights at build
  (`docling-tools models download`); run as UID 1000 on port 7860 (HF Spaces).
  *Written (ADR-018): `FROM ghcr.io/docling-project/docling-serve-cpu:v1.27.0@sha256:a70cd391…`
  — the upstream CPU image already bakes the weights in, so no boot-time download.
  Re-homed for Spaces (port 7860, UID 1000, writable state under `/tmp`).
  **Not built** — no Docker daemon in the session that wrote it; only the digest
  was checked against the registry.*
- [~] Own low concurrency cap (1–2) sized for 2 vCPU / 16 GB; reject/queue rather
  than OOM. Health endpoint for the warm-ping. *Written: one worker sharing one
  copy of the models (`ENG_LOC_NUM_WORKERS=1`, `ENG_LOC_SHARE_MODELS=true`),
  `LOAD_MODELS_AT_BOOT`, page/size caps, and `MAX_SYNC_WAIT=100` so docling's 504
  precedes the backend's 120s timeout. `/health` is wired as the HEALTHCHECK.
  Unverified until the image is built.*
- [x] Internal-auth check: require `WISEAU_DOCLING_TOKEN` (bearer) and/or make the
  Space private so only the wiseau backend can call it. *Both layers supported and
  unit-tested: `WISEAU_DOCLING_TOKEN` → `Authorization: Bearer` (private-Space
  gateway) and `WISEAU_DOCLING_API_KEY` → `X-Api-Key` (docling-serve's own
  `DOCLING_SERVE_API_KEY`, which ADR-015 had missed). Neither secret is baked into
  the image; 401/403/429 now classify as `DoclingUnavailable` (ADR-018).*

**Tests (stay browserless + docling-serve-less in default CI)**
- [x] `tests/test_docling_client.py` over a mocked HTTP transport: success →
  Markdown; timeout / 5xx / empty / non-JSON → `DoclingUnavailable`; 4xx →
  `DoclingBadDocument`; auth header sent; request shape (endpoint, multipart body,
  `to_formats=md`) asserted. 18 tests.
- [x] Engine-selection tests in `test_file_parser.py`: docling path chosen by
  default; skipped when unconfigured; `pymupdf` pins the local path; fallback on
  simulated docling failure (both error kinds); `clean_markdown()` still applied;
  unsupported-type 415 preserved. 6 tests.
- [x] `tests/test_url_parser.py` over a faked driver: an HTML page keeps the
  Trafilatura path (and is never probed for a download); Chrome's PDF-viewer DOM
  and `.pdf` URLs route into the document pipeline; URL-fetched PDFs get the
  docling-first treatment *and* fall back when docling is down; non-PDF bytes fall
  through to HTML; an unreachable viewer PDF raises; download failures
  (script error / undecodable / empty) degrade to `None`; the driver is always
  released; filename derivation is sanitized and bounded. 20 tests.

**Config, docs, deploy**
- [x] tech-spec: env vars in §5, topology in §8, and §11 "Extraction engine
  selection & fallback" — all present; §11's status banner now reflects the built
  backend. `mcp.md` unchanged (the contract is unchanged, so the agent surface is
  unaffected). Module table (§4) already lists `docling_client.py`.
- [ ] Deploy HF Space #2 (docling-serve); set `WISEAU_DOCLING_BASE` +
  `WISEAU_DOCLING_TOKEN` on Space #1. Verify **live**: a paste (HTML article), an
  **upload of a table-heavy / scanned government PDF** (docling fidelity vs the
  old path), and **fallback** (stop Space #2 → PyMuPDF still returns a result).
- [x] A log/metric of docling-vs-fallback usage so silent outages are visible. —
  *done as part of the observability work: `GET /metrics` reports
  `engines.docling` against `engines.pymupdf`/`mammoth` plus docling
  `successes`/`fallbacks`/`skipped` and the typed reason for each fallback, and
  every fallback also emits a structured WARNING. Verified live against both a
  stub docling-serve and a dead one. See ADR-019 and tech-spec §12.*
- [ ] Optional: a warm-ping (frontend or monitor) to keep the docling Space awake.
  *Deferred until Space #2 exists — the right interval can only be set against a
  real cold-start time.*

---

## Phase 7 — Usability pass: engine choice, progress, viewer, downloads

Driven by real use of the deployed-shaped UI. Design & rationale: **ADR-024**
(inlined base64 images), **ADR-025** (per-request engine), **ADR-026** (UI).

- [x] **Per-request engine selection.** `engine` (`docling` | `pymupdf` | `auto`)
  on both convert endpoints — JSON field on `/convert/url`, form field on
  `/convert/file` — plus an argument on both MCP tools; `GET /ping` advertises
  the accepted names. Unknown value ⇒ **400**, never a silent substitution.
  `WISEAU_PDF_ENGINE` remains the deployment *default*. API `0.5.0 → 0.6.0`
  (additive). *Verified: 14 backend tests (validation/normalization, override in
  both directions, an explicitly requested docling still falling back, 400s
  before any conversion starts, the OpenAPI surface, the MCP forwarding), and
  live in the browser — the chosen engine arrives on both endpoints.*
- [x] **Engine picker in the UI, with the slowness stated.** Three options and a
  note that docling takes tens of seconds to minutes on free CPU (longer cold)
  and falls back automatically. *Verified in a real browser.*
- [x] **Loading animation.** The API has no progress channel (one blocking call),
  so the bar is **approximated** client-side from source type, file size, and
  engine, on an asymptotic curve that never claims to be finished, with an
  elapsed timer and a "still working" message past 1.3× the estimate (ADR-026,
  tech-spec §14). *Verified: the bar appears, advances, and clears on both
  success and error.*
- [x] **Preview / raw viewer.** `frontend/markdown.js` — a ~200-line
  dependency-free renderer for the subset this engine emits; untrusted content is
  escaped before any markup is added, link schemes are restricted, and `data:`
  images render as a placeholder chip. *Verified in a real browser: headings,
  bold, lists, tables, code blocks, blockquotes, safe links, the placeholder
  chip, and that an embedded `<script>` renders as text and does not execute.*
- [x] **Favicon** (`frontend/favicon.svg`, linked from `index.html`) — served by
  the Pages workflow with the rest of `frontend/`. *Verified: fetched 200 and
  linked from the page.*
- [x] **Title-first download.** The Download button opens a dialog pre-filled
  from the document's first `#` (or first `##`) heading, editable, with a live
  filename preview and a *Confirm download*. *Verified: H1 title, H2 fallback,
  an amended title changing the saved filename, cancel not downloading.*
- [x] **Inlined base64 images no longer bloat the output.** Fixed at the source
  (a DOCX image handler that emits no data URI; `image_export_mode=placeholder`
  on docling requests) and at the exit (`clean_markdown` elides any base64
  data-URI payload, keeping the media type). *Verified: 8 cleaner tests, a
  DOCX-with-picture round trip, the docling request shape, and end-to-end through
  the real backend + UI — an illustrated DOCX converts to 103 characters with no
  payload in sight.*

---

## Phase 8 — Fast by default (2026-07-30)

Design & rationale: **ADR-027** (amends ADR-013/014).

- [x] **`WISEAU_PDF_ENGINE` defaults to `pymupdf`.** The fast, deterministic local
  parser is what an unconfigured deployment runs; docling is selected per
  deployment (`WISEAU_PDF_ENGINE=docling`) or per request (`engine="docling"`,
  ADR-025), with ADR-014's automatic fallback unchanged in both cases. *Verified:
  a configured-but-unselected docling is never called (new test), the metric reads
  `engine_not_selected`, and live through a real uvicorn with
  `WISEAU_DOCLING_BASE` pointed at a dead port — the default upload converted
  immediately via `pymupdf` with no docling attempt, while the same upload with
  `engine=docling` attempted docling and fell back.*
- [x] **`GET /ping` reports `default_engine`.** "Auto" resolves server-side, so a
  client can no longer assume what it means; `/ping` now says which engine will
  run, reported as behaviour (anything but `docling` ⇒ `pymupdf`). API
  `0.6.0 → 0.7.0` (additive field; the bump also marks the behaviour change).
  *Verified: 5 tests (the endpoint under both settings, `default_engine()` over
  unset/`docling`/`pymupdf`/nonsense) + the live `/ping` above.*
- [x] **The UI leads with the fast engine.** *Fastest* is listed ahead of
  *Highest fidelity*, the note says which is the default and when to reach for
  docling, and the *Auto* option is labelled from `/ping`'s `default_engine` —
  which also sizes the progress estimate, instead of always assuming docling.

---

## Phase 10 — One file per chapter (2026-08-06)

Design & rationale: **ADR-030**. Contract: `tech-spec.md` §15.

- [x] **`parsers/chapters.py` — chapter detection.** Splits *converted* Markdown
  (so it works the same for docling, PyMuPDF, Mammoth, and OCR output) with a
  cascade: the document's **contents page** first — the author's own list of
  chapters, matched forward into the body and believed only at ≥50% coverage —
  then **heading structure**, then plain-text **"Chapter N" markers**, then
  **nothing**. Deterministic: regexes and difflib, no model. *Verified: 30 unit
  tests, one per document shape, including the ones that must **not** split (an
  article, a back-of-book index, headings inside a code fence, a page of
  fragments).*
- [x] **The chapters partition the document.** Concatenating them reproduces the
  input, so a wrong boundary can misplace text but never lose it; front matter
  (title page + contents) is its own leading section unless it is a bare title
  line. *Verified: a partition test in the unit suite and again on a real
  26-page book PDF through a live server.*
- [x] **`split_chapters` on both convert endpoints** (default false; `chapters` +
  `chapter_detection` are `null` unless asked for, so an existing client sees an
  unchanged response). Each chapter carries a zero-padded `filename`, so saving
  one file per chapter is a loop. API `0.8.0 → 0.9.0` (additive). *Verified: 6
  API tests + a real 26-page PDF through uvicorn — 9 chapters via `toc`, lossless,
  byte-identical across two requests.*
- [x] **The same flag on both MCP tools**, so an agent asked to "split this book
  into files" gets the chapters and their filenames rather than having to invent
  boundaries. *Verified: 4 tests + a live call against a running backend.*
- [x] **A broken split cannot lose a good conversion.** An exception in the
  heuristics returns the document with `chapter_detection: "error"` (logged,
  counted) instead of a 502, and the split runs inside the job slot so it queues
  behind the same concurrency ceiling as the conversion. *Verified by a test that
  makes the splitter throw.*
- [x] **`GET /metrics` counts splits by method** (`toc`/`headings`/`markers`/
  `none`), because a heuristic that quietly stops finding anything looks exactly
  like nobody asking.
- [x] **The UI: a chapter panel and a ZIP.** *Split into chapters* checkbox; a
  panel listing every chapter with its filename, size, and what found it; **View** a
  chapter (Copy/Download then act on it), **Save** one, or **Download all
  (.zip)**. The archive is built in the browser by a new dependency-free
  `frontend/zip.js` (stored entries, fixed 1980 timestamp ⇒ byte-identical
  archives), keeping ADR-004. *Verified: 25 checks in headless Chromium against a
  stub, then the real UI against a live backend uploading the 26-page book — the
  downloaded ZIP passes `unzip -t` and every entry is byte-identical to the API's
  chapter.*
- [x] **Unblocked CI** (not part of the feature). The `docker-build` job's
  ADR-020 regression check counted a phrase from `example.com`'s old copy; the
  site rewrote it, so the job had been failing on `main` since 2026-07-31. It now
  counts a paragraph taken from the response itself. *Verified by running the
  step's script against a real response, a duplicated one, and an empty one.*
- [ ] **Watch it against real documents.** The heuristics are tuned on generated
  and hand-written fixtures. The next instance with real scanned government PDFs
  should check `/metrics`'s `by_method` against what those documents actually
  are, and tune `_MIN_TOC_MATCH_RATIO` / `_MIN_MEDIAN_CHAPTER_CHARS` if `none` is
  the usual answer.

---

## Phase 11 — Bulk upload, one archive out (2026-08-06)

Design & rationale: **ADR-031**. Contract: `tech-spec.md` §16.

- [x] **`POST /convert/batch` — several documents, one request.** Repeated
  `files` parts in, `{count, succeeded, failed, results[]}` out, one entry per
  document **in the order they were sent**, each with the `filename` to save it
  as. Not a new kind of conversion: every document takes exactly the path
  `/convert/file` would take it through. API `0.9.0 → 0.10.0` (additive).
  *Verified: 19 API tests plus a real 3-document batch through a live uvicorn,
  byte-identical across two requests.*
- [x] **One bad document does not fail the batch.** A document that cannot be
  read carries the message the single-document endpoint would have returned and
  the rest still convert; a failed entry has **no `filename`**, so "write every
  item that has a filename" is a complete save loop and no empty file can land
  where a document should have been. *Verified by tests for an unsupported type,
  an empty upload, and a parser that throws mid-batch.*
- [x] **A batch cannot be the way around the fair-use guards** (invariant #4).
  `5/minute` on the route against `20/minute` for a single document,
  `MAX_BATCH_FILES` (20), `MAX_BATCH_BYTES` (50 MB), and **one job slot per
  document** rather than one for the whole run, so a large batch queues fairly
  instead of holding the engine for minutes. Documents are read and converted one
  at a time, so peak memory is one document. *Verified: rate-limit, file-count,
  batch-size and per-document-slot tests, plus live 400/413 refusals.*
- [x] **`parsers/naming.py` — one filename rule**, now shared with chapter
  splitting: slug an uploaded name to `annual-report.md`, dedupe a batch's
  repeats in order, and never emit a path component (the *uploader* chooses that
  string). *Verified: 14 unit tests, including the traversal cases.*
- [x] **`convert_batch` on the MCP surface**, so an agent asked to convert a
  folder makes one request instead of one per file. Unreadable paths are reported
  before any conversion runs. *Verified: 5 tests + a live call against a running
  backend.*
- [x] **`GET /metrics` counts batches** (`requested`/`files`/`failed`/`largest`),
  because a batch's real cost is invisible in a request count.
- [x] **The UI: multi-select, a document list, and a ZIP.** The picker and drop
  zone take several files; the results panel — *the same panel* the chapters use,
  which is what mutual exclusivity should look like — lists each document with
  its `.md` name, View/Save per document, and **Download all (.zip)** via the
  existing `frontend/zip.js`. Failures are shown in place with their reason and
  offer nothing to save. *Verified: 32 checks driving the real UI against a real
  backend in headless Chromium, including that the downloaded ZIP passes
  `unzip -t` and every entry is byte-identical to the API's Markdown.*
- [x] **Bulk and chapter splitting stay mutually exclusive**, enforced in three
  places so lifting it later is deliberate: a **400** on the API, no
  `split_chapters` parameter on the batch MCP tool, and a UI checkbox that
  disables *and unticks* itself when a second file is selected. *Verified in the
  API tests, an MCP signature test, and the browser.*
- [x] **A 429 now says what it was** (not part of the feature). The UI read only
  `detail` off an error body, but slowapi writes its own with `error`, so every
  rate-limit rejection showed as "Request failed (HTTP 429)". The batch's
  `5/minute` is the limit a user is likeliest to meet, so it now reads both.
  *Verified in the browser by tripping the limit against a live backend.*
- [ ] **Decide what bulk + chapters should mean.** Deliberately deferred, and the
  only open question in this phase: an archive of twelve documents' chapters
  needs a shape (nested folders? flat with document prefixes?) and a story for
  the response size before the exclusion can be lifted.
- [ ] **Watch `batches.largest` and `failed` against real use.** `MAX_BATCH_FILES`
  (20) and `MAX_BATCH_BYTES` (50 MB) are chosen, not measured. A deployment
  behind a proxy with a short idle timeout may need a lower file cap — especially
  for batches that ask for `engine=docling`, which costs tens of seconds to
  minutes *per document*.

---

## Phase 12 — Keywords, after the fact (2026-08-27)

Design & rationale: **ADR-032**. Contract: `tech-spec.md` §17.

- [x] **`POST /keywords` — a second call, not a flag.** Takes the Markdown a
  conversion already produced, plus `methods`, `top_k`, `language` and
  `prepend_table`; returns a ranked list where every keyword carries `score`,
  `rank`, `kind`, `occurrences`, `agreement`, and the rank *and native score*
  each method gave it. A flag on the convert routes was the obvious shape and is
  the wrong one: keywords are decided on after seeing the document, so it would
  mean re-converting — a minute of docling on a scan — to change your mind about
  the method set. API `0.10.0 → 0.11.0` (additive). *Verified: 17 API tests plus
  live requests through uvicorn.*
- [x] **Four methods, different in kind, fused by rank.** `frequency` (built in,
  structural, no dependency), `yake` (statistical, in the base requirements),
  `spacy` (noun chunks + named entities) and `keybert` (semantic) — the last two
  opt-in via `requirements-keywords.txt`, the bargain `ocr.py` strikes for
  EasyOCR. Their scores are incomparable (a cost, a cosine, a count), so only
  the **orders** are combined, by Reciprocal Rank Fusion; the reported weight is
  relative to the top term. *Verified: on a real report, 7 of the top 10 terms
  had all four methods agreeing.*
- [x] **It always answers, and says what it actually did.** `frequency` needs
  nothing, so a lean deployment still extracts. A named-but-uninstalled method
  is reported in `methods_skipped` and the rest still rank (ADR-014's rule); a
  method name this build has never heard of is a **400** (`resolve_engine`'s
  split). `/ping` publishes `keyword_methods` and `default_keyword_methods` so a
  client offers only what works. *Verified: the whole suite passes in a venv with
  neither optional package installed — only the three optional-method tests skip.*
- [x] **It refuses rather than guesses** (ADR-030's rule). Under 200 characters
  of text returns no keywords and a `note` saying why. A single word whose every
  occurrence sits inside a better-ranked phrase is dropped. And a document's own
  section names ("Executive summary", "Findings") get no heading prominence —
  they head every report whatever it is about — so they rank only on genuine
  repetition in the body.
- [x] **Two text-preparation fixes found by driving real PDFs.** A single newline
  is a *wrap*, not a phrase boundary — treating it as one reported zero
  occurrences for "Green Climate Fund" and kept `frequency` from proposing the
  one entity the document was about. And every block-final line is terminated,
  because a blank line is not a sentence boundary to these tokenizers, so a bare
  "Executive summary" ran into the paragraph below and YAKE returned "Pacific
  Executive summary" as a top keyword. *Both regression-tested.*
- [x] **`keybert` is a bounded re-ranker over the pooled candidates.** With an
  explicit `CountVectorizer` (its default lowercases the document but not the
  vocabulary, defaults to unigrams, and strips stopwords before forming n-grams —
  dropping every capitalized term, every phrase and every "X of Y" *silently*),
  and a document embedding meaned across the whole document (an encoder truncates
  at a few hundred tokens, so the obvious call ranks against the cover page).
  *Regression-tested.*
- [x] **JSON sidecar and/or a table in the document.** `prepend_table` returns
  the document with the table under its own opening heading, fenced in HTML
  comments so re-running replaces the block and extraction on an annotated
  document analyses the document. `markdown.js` now skips HTML comments, so the
  markers never render. *Verified by driving the real UI.*
- [x] **UI: an extra option after the conversion.** A *Keywords* button beside
  Copy/Download, enabled only once Markdown exists; a panel with the ranked
  table, method chips built from `/ping`, **Download .json** (no timestamp — the
  `zip.js` rule) and **Add to Markdown** / **Remove from Markdown**. Keywords
  describe whatever the output panel is showing, so switching chapter, batch
  document or conversion clears the panel. *Verified: 26 assertions driving the
  real UI in Chromium against a live backend, in light and dark.*
- [x] **MCP + observability.** `extract_keywords` on the agent surface, with the
  slow method flagged in its docstring so an agent does not reach for it on every
  document. `GET /metrics` grows a `keywords` block (`requested`/`keywords`/
  `empty`, `by_method`, `skipped`) — which methods are *actually* running is
  invisible in a request count.
- [x] **Bulk keyword extraction (ADR-033).** `POST /keywords/batch` takes
  `{documents: [{markdown, source}], …}` and returns one result per document in
  send order, each with the `.md` **filename** its keywords belong to — derived
  by the same rule `/convert/batch` uses, so passing back a batch conversion's
  filenames makes the two sets line up one-to-one. Not a new kind of extraction:
  each document takes the `/keywords` path, one at a time, **one job slot each**.
  Own bounds: `5/minute`, `MAX_KEYWORD_BATCH_DOCS` (20), `MAX_KEYWORD_BATCH_CHARS`
  (8 000 000). API `0.11.0 → 0.12.0`. *Verified: 16 API tests plus live runs.*
- [x] **Both outputs, per document.** `prepend_table` puts each document's *own*
  table into that document, so the existing archive and each row's Save carry it;
  the JSON sidecar is **one** combined `keywords.json`, each entry keyed by the
  `.md` it describes — a twenty-document run should be one click and one thing to
  open. Sidecars stay *out* of the `.zip`: that archive is the documents.
- [x] **UI: one button, one request.** The *Keywords* button reads
  *Keywords (12)* when a batch is showing and extracts for all of them at once.
  The table follows the document selected in the results list, switching with **no
  further request**. Chapters are deliberately unchanged — a chaptered document is
  one document split up, so "keywords for this book" is what a reader wants there.
  *Verified: 27 assertions driving the real UI against a live backend, including
  the downloaded archive and sidecar.*
- [x] **`extract_keywords_batch` on the MCP surface**, with the
  `convert_batch` → `extract_keywords_batch` chain spelled out in its docstring
  and an entry with no `markdown` refused *before* anything is sent.
- [ ] **Language detection.** `language` is a parameter with an `en` default;
  nothing infers it. A non-English document extracts with English stopwords in
  `frequency` unless the caller says otherwise.

---

## Phase 13 — Scanned-page fidelity without paid APIs (2026-11)

Design & rationale: **ADR-035, ADR-036, ADR-037, ADR-038**. Evidence: the bake-off
harness (`benchmarks/bakeoff/`) and its write-ups in `docs/benchmarks/2026-11-0*.md`.
No paid API is used for this work unless the user says otherwise.

- [x] **Column order for OCR'd pages** (ADR-035, 2026-11-03).
- [x] **GLM-OCR reads only image-only pages** (ADR-036, 2026-11-03).
- [x] **Drop photo noise; rows by line centre** (ADR-037, held out on set C).
- [x] **Held-out set D** (2026-11-06): 12 blind-transcribed scans from Vol 5 No 1
  and No 3, the journals the user supplied for it.
- [x] **Tesseract's own layout + table-row stitching as the scan default**
  (ADR-038): designed on sets A–C, frozen, then held out on set D (wer 0.279 →
  0.072). 38-scan wer 0.190 → 0.056.
- [ ] **Don't stitch across a text-column gutter.** Short address lines in a
  left column were stitched to a directory in the right one (set D, V5N3 p24).
  Needs a fresh held-out set (E) before it ships.
- [ ] **Side-by-side tables.** Two tables next to each other are read across
  both (V5N1 p18; psm 3 alone does the same, so it predates stitching).
- [ ] **Scans with a hidden OCR text layer** (Vol 1 No 3, Acrobat Paper
  Capture). The text-layer test reads them natively, trusting Acrobat's OCR. On
  its table page that layer reads columns top to bottom. Needs references to say
  whether re-OCR would be better.
- [ ] **Photos on near-black backgrounds** are not caught by ADR-037.
- [ ] **UI progress estimate under `glm-ocr`** still assumes minutes for any PDF.
- [ ] **GLM-OCR runs over 20 scanned pages** are not chunked to the service cap.

## Phase 14 — OCR methodology and document structure (in progress, 2026-11-08)

- [x] **0.1 The normalizer keeps printed punctuation (ADR-039).** Curly quotes,
  en/em dashes and `…` now pass through as printed; NBSP/zero-width/BOM rows kept.
  `keywords.py` folds ’ → ' in its matching key. API `0.13.0 → 0.14.0`.
  *Verified: 509 passed, 8 skipped; Vol 16 No 3 and Vol 20 No 4 keep ~4,300
  typographic characters that were flattened before.*
- [x] **0.3 Harness metrics.** `score.py`: cer, line reading-order error, printed
  punctuation (strict and folded); `run_engines.py`: peak RSS and failures per page
  (`runs.json`). *Verified: earlier metrics unchanged on all 530 page scores.*
  Write-up: `docs/benchmarks/2026-11-08-tier0.md`.
- [x] **0.4 Keep docling's JSON** (experiments only, no contract change).
- [x] **1.1b Held-out PBR set F**: 14 pages (Vol 4 No 1, Vol 2 No 2), blind
  references frozen before any engine ran (`1be3ded`).
- [x] **1.1 Set E**: 12 pages (2 per patent/WO PDF), blind references frozen
  (`8247cc8`). Plus **set L**, a random 8-page audit of the Acrobat-OCR'd PBR
  journals (Vol 1 No 3, Vol 2 No 2), frozen in the same commit.
- [x] **0.2 Text-layer trust check (ADR-040).** A scan whose only text is an
  invisible OCR layer is now OCR'd, not read from the layer. Set L: wer 0.370 →
  0.042, number recall 0.666 → 0.960; held-out set F (V2N2): 0.057 → 0.045; set E
  patents neutral (0.094 → 0.092). *Verified: 519 passed, 8 skipped; old default
  reproduced byte for byte as `trust-layer`.* Write-up:
  `docs/benchmarks/2026-11-08-layer-audit.md`.
- [x] **1.2 (part) Border cleanup (ADR-041).** Solid scanner bands at a page's
  edges are painted out before OCR (`parsers/borders.py`). Fires only on the 1985
  patent's pages. P85 p6 wer 0.110 → 0.053; set E 0.084 → 0.079; the other 74
  scored pages byte-identical. *Verified: 529 passed, 8 skipped.*
- [x] **ADR-038 guard counts plausible words (ADR-042).** P85 p5's line is back.
  Across all 336 scanned test pages the choice flips on 11 (8 better, 3 marginally
  worse junk-only pages); no scored page changes; P85 vs its own layer wer 0.440 →
  0.417. Found on the way: the OpenMP `tesseract` CLI timed out under load, so the
  output depended on machine load; it now runs on one thread (byte-identical text).
  *Verified: 532 passed, 8 skipped; all 76 scored pages byte-identical.* Write-up:
  `docs/benchmarks/2026-11-09-guard-and-threads.md`.
- [x] **1.2 rest: deskew, normalise, Sauvola, denoise — none ships.** Through the
  default path on all 72 scored scans against a pixel-exact control: wer +0.016,
  +0.041, +0.051, +0.003. Rotation by 0.1–0.3° breaks psm 3's table blocks;
  binarising hides photos from the ADR-037 mask. No per-page rule found on the
  development sets holds on E and F. Write-up:
  `docs/benchmarks/2026-11-09-preprocessing-ablation.md`.
- [x] **1.3 Recogniser and table bake-off — nothing ships.** PP-OCRv6 small and
  English PP-OCRv5 as line recognisers lose (+0.110, +0.078: they drop the spaces in
  table rows); re-reading Tesseract's word boxes, PP-OCRv6 gains 0.004 for 4× the
  time and 2.7 GB, and doesn't hold on set E; no help on typewriter faces. Table
  Transformer fixes V5N1 p18's side-by-side tables (0.327 → 0.062) but calls
  two-column prose pages tables (+0.101 overall, held out +0.134), and no gate tried
  separates the cases: lead for 3.7. PP-StructureV3 on the 20 table pages: wer 0.332 against the
  default's 0.090, loses text, merges side-by-side tables, 8–10.6 GB a page. Write-up: `docs/benchmarks/2026-11-09-recogniser-and-table-bakeoff.md`.

- [~] **2.1–2.2 Document IR and byte-neutral serializer (ADR-043).** Done
  2026-11-09: `parsers/document.py` (elements with type, page, box, source engine,
  unedited text, OCR lines, table rows; deterministic JSON) and
  `parsers/serializer.py`; every document path now builds the IR and serializes
  it. Gate passed: byte-for-byte identical on all 15 test PDFs whole (859 pages),
  a mixed-path PDF and every scored page. Open:
  docling-JSON adapter, URL path, and the explicit Markdown dialect (its own ADR).
  Write-up: `docs/benchmarks/2026-11-09-ir-neutrality.md`.
  Text-layer boxes done 2026-11-09 (ADR-044).
- [x] **2.2 (dialect) and 3.7 (tables) — ADR-045, ADR-046.** Tables with real cells
  are written as pipe/HTML tables; an opt-in Table Transformer pass
  (`WISEAU_TABLES=tatr`, `requirements-tables.txt`) reads scanned tables into
  cells and refuses prose. Set S TEDS 0.258 → 0.558, no word changes, +26% time
  per scanned page. On in the Docker image since ADR-047 (user accepted); off in code.
  Write-up: `docs/benchmarks/2026-11-09-tables.md`.
- [x] **2.3 Structural gold set (set S) and `structure.py`.** 12 documents, 20
  pages, frozen blind; block/type/heading/table/emphasis/relation metrics. The
  default path scores hd_r 0, TEDS 0.26, em_r 0 on scans; GLM-OCR TEDS 0.72;
  docling and GLM-OCR level every heading `##`. Write-up:
  `docs/benchmarks/2026-11-09-structure-gold-set.md`.

- [x] **Tier 3 structure recovery (3.1–3.6), ADR-049..054.** Done 2026-11-11 as
  opt-in IR passes (`WISEAU_STRUCTURE`; `parsers/recover.py`): heading levels,
  page furniture (reader mode `WISEAU_FURNITURE=drop`), paragraph continuation,
  caption links, footnotes (text-layer pages), continued tables; plus
  `POST /convert/bundle` (API 0.15.0: Markdown + IR + figure images). Held out on
  set T: heading level accuracy 0.530 → 0.850, caption links 0 → 7/13, words
  unchanged; cross-page items audited on six whole documents. Write-up:
  `docs/benchmarks/2026-11-11-structure-recovery.md`. **ADR-055:** on in the
  image (`WISEAU_STRUCTURE=all`), `reader` per request (API 0.16.0), the bundle
  in the UI. Open: contents-page nesting, footnotes on scans (both need a gold
  set with such documents first), merging continued tables.
- [x] **GPU, end to end (2026-11-11), ADR-056.** Kaggle T4, CPU vs GPU on one
  machine, whole conversions (`benchmarks/bakeoff/kaggle/e2e*.py`): default path
  15.1 → 10.4 s a scanned page (3/42 pages differ on GPU), docling 41.9 → 6.5 s
  (wer 0.27 either way), GLM-OCR 12.4 s with vLLM (wer 0.085), default path wer
  0.063. **No GPU work until an engine is more faithful than the default path.**
  Instead the CPU stages of a scanned page now overlap (`WISEAU_OCR_OVERLAP`,
  `auto`): 11.7 → 8.3 s on 4 CPUs, byte-identical. Write-up:
  `docs/benchmarks/2026-11-11-gpu-e2e.md`. Open: a gold set of complex
  born-digital documents, to see whether docling (or another engine) beats the
  default path where a GPU would then matter; raising `WISEAU_TABLE_THREADS`.
- [x] **A fast engine (2026-11-12), ADR-059, API 0.18.0.** `engine="fast"` reads
  scans with Tesseract psm 3 alone, plus a cheap 100 dpi guard that escalates to
  the full guard. It takes 2.8 s a scanned page against 7.7 s on 4 CPUs (4.9
  against 11.3 s on 1 CPU) and keeps the same words. It has no heading levels or
  rebuilt tables on scans. 200 and 150 dpi lose words for 0.3–0.5 s, so it stays
  at 300 dpi. psm 3 now really overlaps the guard on both engines (a GIL fix).
  The UI picker is Fast / Accurate / docling (experimental). Write-up:
  `docs/benchmarks/2026-11-12-fast-engine.md`. Open: the speed-up on Cloud Run's
  CPUs; handwriting.

Started 2026-11-08. Tiered plan, gates and rationale in
[`roadmap-ocr-and-structure.md`](roadmap-ocr-and-structure.md), drawn from the two
external reviews in `docs/`. Headline order: Tier 0 quick fixes (cleaner keeps
printed punctuation — done, ADR-039; text-layer trust check; harness CER /
order / cost metrics; keep docling JSON) → Tier 1 evidence (set E from other
publications; preprocessing ablation; Table Transformer / PP-StructureV3 /
PP-OCRv6 bake-off) → Tier 2 canonical document IR + byte-neutral serializer +
structural gold set → Tier 3 structure recovery (headings, furniture,
continuation, figure assets, footnotes, cross-page tables, region routing).

---

## Phase 15 — A public benchmark and the leaderboard contenders (2026-12)

- [x] **olmOCR-Bench against Adobe Acrobat 26** (2026-12-05). Four categories,
  579 pages as 300 dpi black-and-white scans, AllenAI's own scorer. Write-up:
  `docs/benchmarks/2026-12-05-olmocr-bench-acrobat.md`.
- [x] **Rejoin words broken by a hyphen at a line end (ADR-060, API 0.19.0).**
  The cheapest gap the benchmark showed: an eighth of the multi-column checks
  failed on a line-end hyphen alone. In the normalizer, so every path gets it;
  Tesseract's English word list keeps real compounds' hyphens.
- [~] **Marker 1.10.1 and PaddleOCR-VL on the same scans.** On 4 vCPU neither is
  usable (Marker 24 minutes and 11 GB for one page; PaddleOCR-VL over 16 minutes
  for one). `benchmarks/olmocr_bench/kaggle/push_contenders.sh` runs both, and
  PaddleOCR-VL v1 (the leaderboard's release), on a free Kaggle T4; the user runs
  it from their own computer (Path A), then the outputs are scored here.
- [ ] **Adopt or improve**, once they are scored: a contender as an opt-in engine
  behind HTTP with automatic fallback (as docling, ADR-014; Marker's code is GPL-3.0
  and its weights need a commercial licence above US$2M in revenue or funding;
  PaddleOCR-VL is Apache-2.0), or the next
  wiseau gaps: OCR language chosen per page (a quarter of the multi-column checks
  are not English), narrow newspaper columns split at a printed rule, and page
  orientation.

---

## Cross-cutting backlog (not phase-bound)

- [ ] **Job IDs for conversions longer than one request (follow-up to ADR-058).**
  Submit → ID → poll → fetch, with uploads straight to Cloud Storage. It is
  needed for documents beyond Cloud Run's 60-minute request ceiling or its
  32 MB request body. Costs (ADR-058's context): "CPU always allocated" billing,
  shared job state across instances, unguessable IDs with result expiry, and an
  MCP polling pattern. Not started; the user chose streaming first.

- [x] **OCR for scanned / handwritten documents.** Image-only PDF pages and image
  uploads (`.png/.jpg/.tif/...`) are OCR'd; detection is per-page so mixed PDFs use
  native text where possible and OCR only scanned pages, assembled in order.
  Default engine is MuPDF's built-in Tesseract (deterministic, system-binary only);
  a neural handwriting engine (EasyOCR) is opt-in via `WISEAU_OCR_ENGINE=easyocr` +
  `requirements-ocr.txt`. Determinism preserved by pinning `pymupdf4llm`'s legacy
  extractor and driving MuPDF's OCR primitive directly (the 1.28 layout/OCR engine
  drops content non-deterministically across calls). Verified: 13 OCR tests (real
  Tesseract, in-memory scanned/image fixtures, stable across repeated runs) + HTTP
  round-trip; CI installs Tesseract and OCRs a page inside the built image. API
  `0.2.0 → 0.3.0`. See ADR-012 and tech-spec §10.

- [~] **Test suite.** Browser-free deterministic units (53 passing, 2 skipped):
  `cleaner` normalization/determinism, `file_parser` dispatch + real PDF **and
  DOCX** round-trips, request validation & error codes, `/convert/url` with a
  mocked driver, PDF/DOCX HTTP happy-paths, the **MCP tool surface**
  (`test_mcp_server.py`: contract round-trip, multipart forwarding, error-detail
  surfacing, tool registration — over a mocked HTTP transport), and the
  **autonomous-ingestion monitor** (`test_monitor.py`: new/unchanged/changed/error
  state machine, snapshot round-trip, diff determinism, real `urllib` request
  building, bounded watch loop). An opt-in live-browser test
  (`WISEAU_LIVE_BROWSER=1`) covers the real render→extract→clean pipeline, and the
  CI `docker-build` job renders a live **external** URL through the container.
  *Remaining:* none — both the Docker image build step in CI and live
  external-URL verification are done (ADR-011).
- [x] **CI.** GitHub Actions (`.github/workflows/backend-tests.yml`) has two jobs:
  `test` installs deps and runs `pytest` on `backend/**` changes (browserless), and
  `docker-build` builds the image, boots the container, and renders a live external
  URL end-to-end (Chromium runs for real on the Docker-capable, direct-egress
  runner). Docker image build step is done (ADR-011).
- [x] **Dependency pinning** across `requirements.txt`.
- [x] **Observability.** `backend/observability.py` + `GET /metrics` (API
  `0.3.0 → 0.4.0`). Structured JSON request logging with a correlation id
  (returned as `X-Request-ID`; uvicorn's duplicate access log switched off), job
  queue-wait/duration/peak-concurrency and process RSS for sizing
  `MAX_CONCURRENT_JOBS`, and **engine attribution** so a silent docling outage is
  visible: every conversion is counted against the engine that produced it, with
  docling's successes / fallbacks-by-reason / skips counted apart. Stdlib-only,
  no new runtime dependency (ADR-019). Verified: 19 registry tests + 8 HTTP tests
  + 4 attribution tests, and live — real requests through uvicorn, a real
  fallback with docling pointed at a dead port, and the JSON log lines. CI now
  asserts the metrics surface inside the built image. tech-spec §12.
- [x] **Trafilatura duplicates the body of very small documents.** Root-caused and
  repaired (ADR-020). Not a size quirk: when Trafilatura's extraction yields under
  `MIN_EXTRACTED_SIZE` (250 chars), `extract_content` calls `recover_wild_text`,
  which *extends* the already-populated body with every `<p>`/`<table>` it finds —
  re-adding what was already extracted. `url_parser._drop_repeated_run` drops the
  exact adjacent repeat, guarded to short documents and substantial runs so a
  healthy page is untouched. Verified live: the same headless-Chromium render of a
  short notice page returns the body twice before the repair and once after; 8
  tests, plus a CI assertion on the real example.com render. **Guard corrected
  (ADR-022):** the original bound was a block count, which does not track the
  250-char extraction the bug actually needs — an 851-char document lost a
  legitimately repeated paragraph. The repair is now bounded by the size of the
  *repeat* (40–250 chars), which is what the upstream rescue can produce.
- [x] **Code-review pass: fix the guards that were not guarding.** Six defects
  found by reading the backend against its own spec, all fixed and regression-tested
  (API `0.4.0 → 0.5.0`). (1) `Limiter(default_limits=...)` bound *nothing* —
  slowapi enforces the defaults only from `SlowAPIMiddleware`, so `/metrics` and
  every other undecorated route were unlimited and `@limiter.exempt` was a no-op
  (invariant #4). (2) The short-page repair could delete legitimate content from
  documents the upstream bug cannot affect (ADR-022). (3) `monitor.check_url`
  crashed the watch loop on a read timeout instead of reporting `error`, because
  urllib does not wrap that in `URLError`. (4) Oversized uploads were fully
  buffered in memory before the 413. (5) A scanned PDF was attributed to
  `pymupdf`, hiding the OCR path from `/metrics` entirely. (6) The PDF round-trip
  test's 14-char fixture sat under the 16-char OCR threshold, so it silently tested
  OCR rather than native extraction. Suite 147 → 176 (181 with the live-browser
  opt-in).
- [ ] **Abuse controls beyond rate limiting** (per-IP daily quota, optional API
  key tier) — only if fair-use limiting proves insufficient (see brief §7).
- [x] **SSRF exposure on `/convert/url`.** The public endpoint rendered any host
  from inside the container — loopback, RFC-1918, and `169.254.169.254` included.
  Addresses are now resolved and vetted before the browser starts; refusal is a
  400, and `WISEAU_ALLOW_PRIVATE_URLS=1` opts a self-hosted intranet deployment
  back in. Redirect-to-private and DNS rebinding remain open by design and need a
  network-layer egress control (ADR-021, tech-spec §13).

---

## How to use this file

1. Pick the next open (`[ ]`) task, preferring the "Suggested next actions" in
   `STATUS.md`.
2. Mark it `[~]` and note you're on it.
3. When done **and verified**, mark it `[x]`, update `STATUS.md`, and record any
   decision made along the way in `decisions.md`.
