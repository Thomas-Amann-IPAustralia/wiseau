# CLAUDE.md

Guidance for Claude Code instances working in this repository. **Read this first,
then read [`STATUS.md`](STATUS.md) to see where the project currently stands.**

This project is built by a *series* of Claude Code instances handing work off to
one another. You are one link in that chain. The documents listed below are the
shared memory that keeps the chain on-spec — keep them accurate.

## What this project is

**wiseau** — "Oh hi Mark(down)" — is the **Universal Markdown Ingestion Engine**:
a self-hosted service that converts web URLs, PDFs, DOCX, and images into clean,
structured Markdown. It serves two consumers from one contract: humans (via a
static web UI) and LLM/agents (via the HTTP API + OpenAPI schema).

> **Direction (2026-07-24, amended 2026-07-30).** The project prioritises
> **fidelity** — the most faithful Markdown of real-world documents (complex,
> multi-column, and scanned government PDFs) — and accepts a **stochastic** ML
> extractor to get it. **docling** runs as an internal microservice alongside the
> PyMuPDF/Mammoth path, which is also its **automatic fallback**. This is the
> Phase 6 work; the decisions are on record in ADR-013/014/015 and the task list
> is in `roadmap.md` Phase 6.
>
> **ADR-027 (2026-07-30) changed which engine is the *default*:** the fast local
> parser, not docling. Free-tier docling costs tens of seconds to minutes and most
> documents do not need it, so fidelity is now **opted into** — per deployment
> (`WISEAU_PDF_ENGINE=docling`) or per request (`engine="docling"`, ADR-025) —
> rather than charged to every conversion. The values below reflect this.

The design values, in priority order:

1. **Faithful first** — produce the most accurate Markdown of the source, even
   when that means a *stochastic* ML extractor (docling). Determinism is not the
   top goal: the default paths (the normalizer, the PyMuPDF/Mammoth parsers,
   Trafilatura URL extraction) stay deterministic, but the opt-in docling path may
   vary run-to-run **by design** (ADR-013 — do not "fix" it). Still favour
   algorithmic/model extraction over per-site CSS selectors.
2. **Fast by default** — the engine that runs when nobody chose one is the fast
   local parser (`WISEAU_PDF_ENGINE` defaults to `pymupdf`; ADR-027). A minute of
   ML inference is a deliberate per-deployment or per-request choice, never the
   price of every conversion.
3. **Resilient** — docling on the free tier is slow and cold-starts, so whenever
   docling *is* selected there is an **automatic fallback** to the deterministic
   parsers: the service degrades to a working result rather than failing (ADR-014).
4. **Decoupled** — static frontend, backend, and the docling converter talk only
   over HTTP. The backend's only knowledge of docling is `WISEAU_DOCLING_BASE`.
5. **Memory-aware** — headless browsing and ML extraction are heavy; each service
   is sized (16 GB HF Space) and rate-limited to avoid OOM. docling and the browser
   live in *separate* Spaces so neither starves the other.
6. **Agent-native** — the API is a first-class integration surface.
7. **Open but protected** — the API is public; fair-use rate limiting and a
   concurrency ceiling guard it, not origin locks.

## The document map

| Document | Purpose | Update cadence |
| -------- | ------- | -------------- |
| [`CLAUDE.md`](CLAUDE.md) | This file — entry point & working rules. | Rarely; only when conventions change. |
| [`STATUS.md`](STATUS.md) | Live snapshot: what's done, in progress, next. | **Every session that changes anything.** |
| [`docs/project-brief.md`](docs/project-brief.md) | The vision / "why". Stable north star. | Rarely; scope changes only. |
| [`docs/tech-spec.md`](docs/tech-spec.md) | The detailed "how": API contracts, modules, config, errors. | When behaviour/contract changes. |
| [`docs/roadmap.md`](docs/roadmap.md) | Phased task backlog with checkboxes. | As tasks start/finish. |
| [`docs/decisions.md`](docs/decisions.md) | ADR log — decisions and their rationale. | When a non-trivial decision is made. |
| [`docs/mcp.md`](docs/mcp.md) | Agent integration: MCP tools + function-calling surface. | When the agent-facing surface changes. |
| [`docs/hosting.md`](docs/hosting.md) | Click-by-click deployment + connecting an LLM to it. | When the deploy path or the hosted surface changes. |
| [`docs/agent-workflow.md`](docs/agent-workflow.md) | How instances pick up, execute, and hand off work. | Rarely. |

If you're unsure where a piece of information belongs: *facts about current
state* → `STATUS.md`; *how the system should behave* → `tech-spec.md`; *why we
chose something* → `decisions.md`; *what's left to do* → `roadmap.md`.

## Repository layout

```
wiseau/
├── CLAUDE.md               # you are here
├── STATUS.md               # live project state
├── README.md               # public-facing one-liner
├── docs/                   # all project documentation (see map above)
├── backend/                # FastAPI microservice — HF Space #1 (backend + Chrome)
│   ├── main.py             # routing, CORS, rate limiting, concurrency ceiling,
│   │                       #   and the hosted MCP endpoint at /mcp (ADR-029)
│   ├── mcp_server.py       # MCP tool surface (thin HTTP adapter over the API)
│   ├── parsers/            # extraction pipeline
│   │   ├── browser.py      # Selenium-stealth headless Chrome (render + in-session download)
│   │   ├── url_parser.py   # Trafilatura extraction; direct-PDF URLs -> file_parser
│   │   ├── file_parser.py  # engine select: PyMuPDF/Mammoth default, docling opt-in
│   │   ├── docling_client.py  # [Phase 6] thin HTTP client to docling-serve
│   │   ├── ocr.py          # pluggable OCR engines (Tesseract / EasyOCR)
│   │   ├── reading_order.py  # column order for OCR'd lines (ADR-035/037)
│   │   ├── tesseract_layout.py  # psm 3 layout + table-row stitching (ADR-038)
│   │   ├── photo_regions.py  # drop OCR noise read out of photographs (ADR-037)
│   │   ├── document.py     # the document IR: elements, boxes, provenance (ADR-043)
│   │   ├── serializer.py   # IR -> Markdown, byte-neutral (ADR-043)
│   │   ├── text_layer.py   # boxes for text-layer blocks by word alignment (ADR-044)
│   │   ├── tables.py       # opt-in: Table Transformer tables on scans (ADR-046)
│   │   ├── layout.py       # opt-in: PP-DocLayoutV3 regions -> headings/blocks on scans (ADR-048)
│   │   ├── recover.py      # opt-in structure passes over the IR (WISEAU_STRUCTURE; ADR-049..054):
│   │   │                   #   headings, furniture, continuation, captions, footnotes, cross_tables
│   │   ├── figures.py      # figure/table images for POST /convert/bundle (ADR-052)
│   │   ├── cleaner.py      # regex/Unicode normalization (always runs)
│   │   ├── hyphenation.py  # the normalizer's line-end hyphen rejoining (ADR-060)
│   │   ├── chapters.py     # split converted Markdown into chapters (ADR-030)
│   │   ├── keywords.py     # rank a document's keywords across methods (ADR-032/033)
│   │   └── naming.py       # the one filename rule: chapters + batches (ADR-031)
│   ├── Dockerfile          # version-locks Chromium + Python; table + layout passes on (TABLES=0 for lean)
│   ├── fetch_table_models.py  # build-time fetch of the pinned models (ADR-047/048)
│   ├── requirements.txt
│   ├── requirements-keywords.txt  # opt-in keyword methods: spaCy, KeyBERT
│   └── requirements-tables.txt    # opt-in model passes: PyTorch, transformers 5.x, timm, OpenCV
├── docling/                # [Phase 6] docling-serve converter — HF Space #2
│   ├── Dockerfile          # upstream docling-serve-cpu image, tag+digest pinned
│   └── README.md           # HF Space card + deployment/verification steps
└── frontend/               # static UI (GitHub Pages target)
    ├── index.html
    ├── style.css
    ├── app.js              # state + fetch calls, engine picker, progress estimate
    ├── markdown.js         # dependency-free renderer behind the Preview mode
    ├── zip.js              # dependency-free ZIP writer (chapters + batches)
    ├── favicon.svg         # site icon
    └── config.js           # per-deployment: MARKDOWN_API_BASE
```

## How to build, run, and check

**Backend (local):**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 7860
# Chromium + chromedriver must be on PATH, or set CHROME_BIN / CHROMEDRIVER_PATH.
```

**Backend (Docker — matches production):**
```bash
cd backend
docker build -t markdown-engine .
docker run -p 7860:7860 markdown-engine
```

**Frontend (local):**
```bash
cd frontend
python -m http.server 8000   # then open http://localhost:8000
```

**Quick manual smoke checks:**
```bash
curl localhost:7860/ping
curl -X POST localhost:7860/convert/url \
     -H 'Content-Type: application/json' \
     -d '{"url":"https://example.com"}'
open localhost:7860/docs          # interactive OpenAPI docs
```

**Run the tests:**
```bash
cd backend
pip install -r requirements-dev.txt
pytest                          # browserless suite (URL worker mocked)
WISEAU_LIVE_BROWSER=1 pytest    # also runs the opt-in live-Chromium tests

# The optional keyword methods are not in requirements-dev.txt on purpose: the
# suite must pass without them (that is the degradation ADR-032 promises), and
# their tests skip themselves. Install them to exercise those three tests too:
pip install -r requirements-keywords.txt
```

> **Note:** CI (`.github/workflows/backend-tests.yml`) runs the browserless suite
> plus a Docker build that renders a live URL in-container. Phase 6 (docling) tests
> run against a **mocked** docling-serve transport, so they need no live docling
> Space — see `docs/roadmap.md`. Still verify what you change and record it
> honestly in `STATUS.md`.

## Working rules for this repo

- **Fidelity is the product; determinism where it's free (ADR-013).** The goal is
  the most faithful Markdown of the source. The docling path is stochastic **on
  purpose** — do not "fix" run-to-run variation there. But keep the paths that
  *are* deterministic deterministic — which since ADR-027 includes the **default**
  path: never add a timestamp, random value, or dict-iteration-ordered output to
  the normalizer, the PyMuPDF/Mammoth parsers, or the URL path. Still prefer
  algorithmic/model extraction over per-site selectors.
- **Document conversion defaults to the fast local parser (ADR-027), and docling
  always has an automatic fallback (ADR-014).** A new
  document parser slots into the engine-selection layer and must fall back cleanly
  when docling is unavailable — never make the service hard-depend on the docling
  Space.
- **A heuristic says how sure it is, and refuses rather than guesses (ADR-030).**
  Chapter detection is the first feature here that *infers* structure rather than
  extracting it. It reports which signal fired (`chapter_detection`), its output
  partitions the document so a wrong boundary can never lose text, and it returns
  `none` when the result looks implausible. Anything similar added later should
  keep those three properties.
- **Bulk conversion and chapter splitting are mutually exclusive — on purpose
  (ADR-031).** Both turn one conversion into several saveable files, and there is
  no answer yet for what an archive of twelve documents' chapters should look
  like. The exclusion is enforced in three places — a **400** on `/convert/batch`,
  no `split_chapters` parameter on the batch MCP tool, and a UI checkbox that
  disables *and unticks* itself for a multi-file selection — so lifting it later
  has to be deliberate. Never make it a silently ignored flag.
- **Analysis is a second call over converted Markdown, not a flag on conversion
  (ADR-032).** Keyword extraction takes the document as its *input* rather than
  re-running the conversion, because it is something a reader asks for having
  seen the result — and because a flag would price it into every conversion.
  Anything else that *reads* an already-converted document (summaries, entities,
  classification) should hang the same way, and should follow the same three
  rules: report what actually ran (`methods_used` / `methods_skipped`), never
  hard-depend on an optional package, and combine incomparable signals by rank
  rather than by inventing a shared scale. **And it gets a batch form the same
  shape as `/convert/batch` (ADR-033)** — one request, one result per document in
  send order, each carrying the `.md` filename it belongs to via
  `parsers/naming.py`, so the two sets of results always line up.
- **Documents go engine → IR → serializer → normalizer (ADR-043).** A new
  document adapter builds `document.Element`s (text as the engine produced it,
  never edited; inferred structure in its own fields with a `signal`), and only
  `serializer.py` writes Markdown. A change to the serializer's output is a
  behaviour change: it needs its own ADR and the whole-document gate
  (`benchmarks/bakeoff/whole_docs.py`).
- **All extracted output flows through `cleaner.clean_markdown()`.** Don't return
  Markdown from any parser (docling included) without running it through the shared
  normalizer.
- **No machine payload in the Markdown (ADR-024).** The output is for humans and
  LLMs to read, so no extractor may inline an image as a base64 data URI. Configure
  the upstream tool not to produce one; the normalizer elides any that slips
  through.
- **The API contract is shared by humans and agents.** Both consume the same
  `MarkdownResponse` JSON. Don't fork the contract per consumer. Contract changes
  go in `tech-spec.md` and bump the API `version` in `main.py`.
- **Respect the fair-use guards.** Heavy work belongs inside the `_job_semaphore`
  and behind the rate limiter. Don't add an endpoint that bypasses them.
- **Keep the layers decoupled.** The frontend reaches the backend only over HTTP
  via `MARKDOWN_API_BASE`; the backend reaches docling only over HTTP via
  `WISEAU_DOCLING_BASE`. No build-time coupling; docling-serve is internal (never
  called by the public directly).
- **Match the surrounding style.** Python: type hints, module docstrings, `from
  __future__ import annotations`. JS: vanilla, no framework, no build step.
- **Leave the campsite documented.** End every working session by updating
  `STATUS.md` (and `roadmap.md` checkboxes / `decisions.md` if relevant).

## Git & branch discipline

- Development branch for documentation/scaffolding work is set per task; do not
  push to `main` without explicit permission.
- Commit in coherent, self-describing units. Reference the phase/task where it
  helps (e.g. "Phase 4: add MCP server wrapping /convert endpoints").
- Never commit secrets, `.env`, or `.venv/` (see `.gitignore`).
