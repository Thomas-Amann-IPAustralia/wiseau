# STATUS

> **Live snapshot of where the project stands.** This is the first thing to read
> after [`CLAUDE.md`](CLAUDE.md) and the first thing to update before you end a
> session. Keep it honest — "scaffolded but untested" is more useful than a
> green checkmark that lies.

**Last updated:** 2026-12-06 (sixteenth session: line-end hyphens rejoined in the normalizer, ADR-060, API 0.19.0; the leaderboard contenders Marker and PaddleOCR-VL probed on CPU and set up for a Kaggle T4 run; fifteenth session: olmOCR-Bench against Acrobat 26, benchmark and demo deck only; fourteenth session: Acrobat 26 comparison, benchmark only; thirteenth session: a fast engine, the picker relabelled Fast / Accurate / docling, a GIL fix to the OCR overlap, ADR-059, API 0.18.0; twelfth session: streaming progress + CPU meter, ADR-058, API 0.17.0; eleventh session: frontend redesign as **Wiseau**, animated pipeline, page-aware progress, ADR-057; tenth session: GPU worth it? end-to-end Kaggle T4 runs, verdict no; ADR-056 overlaps a scanned page's CPU stages, 11.7 → 8.3 s; ninth session: roadmap Tier 3 structure recovery, ADR-049..055, `POST /convert/bundle`, per-request reader mode, API 0.16.0; eighth session: Kaggle T4 run of OvisOCR3, experiment closed; seventh session: 3.7b layout-region spike, CPU leg, held-out set T, then ADR-048 shipping the layout detector in the image; sixth session: planning only, OvisOCR3/TeleOCR assessment; fifth session: ADR-047, table pass on in the Docker image; MuPDF OCR concurrency fix)

**Build note (2026-12-06, ADR-060, API 0.19.0; contenders prepared):** The user asked to make wiseau competitive with the olmOCR-Bench contenders, or adopt one, starting with PaddleOCR-VL and Marker 1.10.1.
- **Shipped: words broken by a hyphen at a line end are rejoined** (`parsers/hyphenation.py`, called by `clean_markdown()`, so every path). The user chose "yes, by default". Rules, first that decides: soft hyphen → solid; the document's own spelling; the word list inside Tesseract's English model (196,999 words; the image writes it at build time, `WISEAU_WORDLIST`; elsewhere it is extracted once per process with Tesseract's own tools; none → document only); two listed words of 4+ letters, the second not a suffix → hyphenated; else solid. Capitals, digits, list markers, quotes, headings, table rows, blank lines and fenced code are left as printed. API 0.18.0 → 0.19.0 (default output changed, as ADR-039).
- **olmOCR-Bench, same scans** (`renormalize.py`, `results-adr060.json`): Fast multi-column 51.5 → **64.5**, small print 60.6 → **64.5**, old scans 18.1 → 19.0; Accurate 50.4 → **63.6**, 60.6 → 64.5, 18.1 → 19.0; tables unchanged. +137 / +138 checks, none lost. Sized first by `dehyphenate_probe.py` (Acrobat's layer, rewritten the same way, 49.4 → 61.4).
- **Gate (ADR-043):** 15 test PDFs converted whole before and after: 310 words rejoined in 13 of them, 41 with the hyphen kept, nothing else changed (each new document equals the new normalizer applied to the old one). Audit of 40 solid joins: all right for the text as read; of 40 kept hyphens, 37 right, 2 wrong ("will-appear", OCR's "pere-mitted"), one OCR fragment. Time 1,672 → 1,657 s.
- **Verified:** 673 tests pass, 8 skipped (27 new, `tests/test_hyphenation.py`). The Dockerfile step and the new CI check (word list present, a compound kept) were run as plain shell here; no Docker daemon, so the image itself was not built in this session.
- **Harness fixes:** `score.py` seeds numpy and sorts tests before the bootstrap. The published intervals had moved by up to 0.004 between runs; scores never did. `--tag NAME` writes results-NAME.json, so the published results.json stays as it was.
- **Contenders on CPU (4 vCPU):** Marker 1.10.1 took 1,430 s and 11.2 GB for one page; PaddleOCR-VL 1.8 took 326 s for one page (1,194 s for its warm-up table page) and 9.2 GB. Neither fits wiseau's CPU deployment (`benchmarks/olmocr_bench/cpu-probe/`). PaddleOCR-VL's model download needed `HF_HUB_DISABLE_XET=1` here.
- **Ready for the user to run (Path A, their own computer):** `benchmarks/olmocr_bench/kaggle/push_contenders.sh` runs Marker, PaddleOCR-VL 1.8 and PaddleOCR-VL v1 (the leaderboard's release) on all 579 scans on a free Kaggle T4. Every contender does the same seeded 40 pages per category first, so a time cut still leaves a fair comparison. `fetch` puts the pages in `outputs/<contender>/`. Dry-run here against a fake Kaggle CLI (push, kernel unpack and archive, fetch); never run on Kaggle. The user needs `data/image_only/` (run `prepare.py` once) and a Kaggle API token.
- **Next:** score the Kaggle run (`score.py --tag contenders ...`, README), then decide adopt vs improve (roadmap Phase 15): a contender as an opt-in engine behind HTTP with fallback (Marker: GPL-3.0 code, weights need a licence above US$2M; PaddleOCR-VL: Apache-2.0), or wiseau's next gaps: OCR language per page, narrow columns, orientation.

**Build note (2026-12-05, olmOCR-Bench against Acrobat 26, no production change):** For a talk on generative AI solving a mundane problem, the user asked for wiseau's OCR to be benchmarked on a public standard against Adobe Acrobat. Write-up: [`docs/benchmarks/2026-12-05-olmocr-bench-acrobat.md`](docs/benchmarks/2026-12-05-olmocr-bench-acrobat.md). Harness and every candidate's Markdown: [`benchmarks/olmocr_bench/`](benchmarks/olmocr_bench/README.md). A Slides deck for the talk was published as a private artifact.
- **Method:** olmOCR-Bench (AllenAI, ODC-BY), scored with its own scorer (`olmocr==0.4.27`). Four categories: multi-column, tables, long tiny text, old scans (579 pages, 2,872 checks). Every page was rasterised to a 300 dpi bilevel G4 scan with no text layer, so both tools OCR the same pixels. The user ran Acrobat 26 Recognize Text on every batch but the old letters; `acrobat.py` reads its hidden text layer.
- **Scores (% of checks, Acrobat / Fast / Accurate):** tables 0.0 / 0.3 / **40.5**; long tiny text 49.3 / **60.6** / **60.6**; multi-column 49.4 / 51.5 / 50.4 (level, intervals overlap); old scans not run / 18.1 / 18.1.
- **Diagnostics:** multi-column failures are mostly misread words (a quarter of the checks are non-English, and both tools ran in English) and line-end hyphenation (an eighth); order alone fails about 1%. Acrobat wins narrow newspaper columns (wiseau reads across the gap) and turned 3 of 481 sideways pages upright.
- **Speed (s a page):** Acrobat 1.3–2.6 on the user's i7 laptop; Fast 1.7–5.3 and Accurate 4.3–11.4 on a 4 vCPU cloud machine (`timing.py`, 10 seeded pages per category). A re-run of those 80 pages was byte-identical to the main run on every page.
- **Not done:** Acrobat's Export to Word (which can rebuild tables) was not measured. The old letters were not run through Acrobat. A context run of Fast on the published PDFs (`fast@published`) returned no text on 15 pages; not investigated.
- **Next steps suggested by the failures (not started):** rejoin line-end hyphens in the normaliser; choose the OCR language per page; split narrow columns at a printed rule; detect page orientation.

**Build note (2026-11-12, README, docs only):** `README.md` was a two-line stub. It is now a full front page: what the service does, the engines (Auto / Fast / Accurate / docling), quick start, API table, MCP use, deployment, tests, and a map of the docs. It was written from `CLAUDE.md`, `backend/README.md`, `frontend/README.md`, `docs/mcp.md`, `docs/hosting.md` and `main.py`'s routes. No code ran or was changed; the commands in it are copied from those docs, not re-run.

**Build note (2026-11-12, Acrobat comparison, no production change):** The user OCR'd five test PDFs with Adobe Acrobat 26, stopwatch-timed them (`pdf-test/acrobat-pdf/`), and asked for a comparison with our OCR. Write-up: [`docs/benchmarks/2026-11-12-acrobat-comparison.md`](docs/benchmarks/2026-11-12-acrobat-comparison.md).
- **Accuracy (set D, 12 referenced scans):** Acrobat's layer has word recall 0.964 and number recall 0.943, against 0.981 and 0.973 for both Fast and Accurate. Its wer is 0.206, against 0.044 for Accurate, because it reads tables out of order. Acrobat wins printed punctuation (0.886 against 0.721); folded to ASCII, the two are level. ADR-040 (re-OCR invisible layers) is confirmed against the current Acrobat.
- **Speed:**
  - On pure scans, Acrobat takes 2.1–2.3 s a page on the user's i7 laptop, Fast 2.9–3.1 and Accurate 7.8–8.5 on our 4 vCPU Xeon (different machines).
  - On Vol 2 No 2, Acrobat took 281 s, Fast 128 s and Accurate 297 s.
  - On the born-digital Vol 20 No 4 (371 pages), Acrobat took 17 min 23 s, mostly OCR-ing logos into junk, against 32 s for both our engines.
- Our OCR of Acrobat's deskewed pixels is slightly worse than of the original scan.
- Harness: `run_engines.py --acrobat`, `acrobat_timing.py`.
- Not done: Vol 2 No 2's Acrobat output was not supplied (12 references are waiting for it); Vol 6 No 1's original scan is not in `pdf-test/`.

**Build note (2026-11-12, ADR-059, API 0.18.0):** The user asked for an "Extra Fast" CPU mode and asked how much more accurate the slow engine is. The existing benchmarks said docling is *less* accurate. The user then chose: a new fast engine running psm 3 only, the current path kept as the default under the name "Accurate", and a lower DPI to be measured. The amendments they accepted were to keep a guard and keep docling, labelled experimental. Write-up: [`docs/benchmarks/2026-11-12-fast-engine.md`](docs/benchmarks/2026-11-12-fast-engine.md).

What was built:
- **`engine="fast"`** (`ocr.FastTesseractEngine`; also accepted as `WISEAU_PDF_ENGINE`):
  - scans are read by Tesseract psm 3 with band cleanup, the photo mask and row stitching, and no layout or table model;
  - a cheap guard: MuPDF's OCR at 100 dpi counted with the 85% rule, and the full 300 dpi guard only for a page that fails;
  - `WISEAU_FAST_OCR_DPI`, default 300;
  - text-layer pages, DOCX and URLs are read exactly as by `pymupdf`, and the structure passes still run.
- **A GIL fix for both engines:** MuPDF's OCR holds the GIL, so psm 3's worker could not launch Tesseract until the guard was done, and the "overlapped" stages ran one after the other. psm 3 is now launched first, through temporary files (`tesseract_layout.start_tsv`). The TSV is byte-identical.
- **UI:** the picker is Auto / Fast / Accurate (`pymupdf`) / docling ("Experimental · slow"). Fast is shown only when `/ping` lists it. The Fast route draws "OCR · Tesseract only", with no layout stage. "Highest fidelity" claims are removed from the UI, the API description, the MCP tools and the docs.
- **Harness:**
  - `run_engines.py image-default` (the image's path exactly), `fast-GUARD-DPI`, and `ENGINE@LABEL`;
  - `fast_guard.py` (survey of 336 scanned pages);
  - `score.py` and `structure.py` know the new engines.

Results on 72 scored scans and set S (4 CPUs, quiet box):
- **Speed:** Fast 2.77 s a scanned page against Accurate's 7.70 s; on 1 CPU, 4.9 against 11.3 s.
- **Memory:** 0.44 GB peak against 2.2 GB.
- **Words:** identical word and number recall to Accurate on every page. Fast's wer is lower (0.056 against 0.068), because Accurate's regrouping counts as order error against line-based references.
- **Structure lost:** no heading levels on scans (heading recall 0 against 0.765), and tables as rows of text (TEDS 0.26 against 0.57).
- **Lower DPI rejected:**
  - 200 dpi: +40% wer for 0.3 s;
  - 150 dpi: +78% wer for 0.5 s.
- **The guard is needed:** psm 3 alone loses 47% of V4 p32's words. The 100 dpi check caught every page where psm 3 loses 37+ words, out of 336, with no needless full-guard run. It can miss losses of up to 34 words, mostly on covers.
- **Accurate as shipped beats docling on structure on set S:** block F1 0.817 against 0.732, heading levels 0.73 against 0.30, TEDS 0.57 against 0.51. docling wins only heading recall (0.865 against 0.765). This answers the user's "how much more accurate is Slow".

Verified:
- 646 tests pass, 8 skipped (13 new: `tests/test_fast_engine.py`, plus psm 3 launch tests).
- **Accurate's outputs are byte-identical before and after the GIL fix** (76 pages, Markdown and IR), 7.7 s against 8.2 s a scanned page.
- **Fast is byte-identical** across its two runs and between 1 and 4 CPUs.
- The real UI was driven in headless Chromium against a local backend: options, Auto hint, the Fast route, a 2-page scan converted, no console errors, 390 px without overflow.

Not verified:
- the speed-up on Cloud Run's CPUs;
- the Docker image (no daemon here);
- handwriting (`fast` always uses Tesseract);
- other corpora.

The UI's Fast estimate (7 s a scanned page) is a starting point; calibration corrects it per deployment.

**Build note (2026-11-12, ADR-058, API 0.17.0):** The user asked to convert very large documents, asked why the timeout was 300 s, and asked about job IDs.
- The 300 s was only the hosting guide's copy of the Cloud Run default, never a product decision.
- The user chose the middle option, progress streamed over the same request, and asked for a persistent graphic of CPU minutes used.

What was built:
- **`POST /convert/{url,file,batch}/stream`** answer in NDJSON: `queued`, `started`, `document`, `stage`, `page`, `fallback`, `heartbeat`, then one `result` (the plain route's body plus `elapsed_s` and `cpu_s`) or one `error`.
- **`parsers/progress.py`**: a `ContextVar` side channel that the parsers report into. It is a no-op on the plain routes.
- **`GET /usage`** (`backend/usage.py`):
  - this month's Cloud Run billable instance time × `WISEAU_VCPUS`, from Cloud Monitoring with the service's own identity (needs `roles/monitoring.viewer`), cached for 5 minutes;
  - plus the process's own CPU and busy seconds.
- `/ping` now reports `streaming: true`.
- **UI:**
  - uses the stream routes when `/ping` reports `streaming`;
  - progress for local OCR is real, page by page, with time left from the server's achieved rate;
  - pipeline nodes follow the server's stages, and a docling fallback is drawn;
  - a ring meter in the header shows vCPU-minutes this month against `WISEAU_FREE_VCPU_SECONDS` (default 180,000). Without Monitoring access it shows this browser's tally. A panel lists all three figures.
- **Hosting guide:** the request timeout is now **3600 s** (Cloud Run's maximum), and there is a "CPU meter" setup section. **The live service still has whatever timeout it was given:** raising it is a console change for the user, and `window.WISEAU_REQUEST_TIMEOUT_S` in `frontend/config.js` should match.

Verified:
- 633 tests pass, 9 skipped, 0 failed, with 20 new in `tests/test_streaming.py`. Tesseract was installed in the session to run the OCR tests.
- The stream's `result` equals the plain route's body (file and batch).
- Real uvicorn with a 3-page scan from Vol 4 No 1: events arrived live, at 3.7 s, 6.8 s and 14.1 s.
- Headless Chromium against that backend: the label read "OCR — page 2 of 3", the time left corrected from 52 s to 11 s, the conversion finished, the tally recorded `cpu_s`, and there were no console errors.
- The meter panel was checked against a mock with Monitoring data.

Not verified:
- the Cloud Monitoring query against real GCP (it is unit-tested with a fake metadata server and API; the metric name and units come from the Cloud Run docs as I understand them, so check `/usage` after deploying);
- streaming through Cloud Run's frontend (Cloud Run supports streamed responses; there is a heartbeat every 10 s);
- the Docker image.

Open:
- job IDs for documents beyond 60 minutes or 32 MB (roadmap, cross-cutting backlog);
- a text-layer PDF still reports its pages in one burst.

**Build note (2026-11-12, ADR-057, frontend only, no API change):** The user asked for three things. Each was done:
- a custom animation of the process each source type and option follows;
- a loading bar that matches the real timing (a large upload looked like a hang);
- a more professional look, named **Wiseau**, with "Oh hi Mark(down)" as the tagline.

What was built:
- **Redesign.** New header (gradient mark, *Wiseau* wordmark, tagline, API-docs link, status pill with the version), hero line, cards, segmented tabs, engine cards with speed meters, toggle switches, refreshed dark/light themes and favicon. All element IDs that `app.js` uses are unchanged.
- **`frontend/pipeline.js`.** An animated route for the current choice: web page, PDF link, digital/scanned/unknown PDF, Word, image, or mixed batch; the engine, with docling's and GLM-OCR's fallback drawn; reader mode; chapters. While idle it walks through each stage and explains it; hovering a stage shows its description. While converting it is the progress view.
- **`frontend/pdfprobe.js`.** Reads page count and scanned-or-digital in the browser. The new estimate is per page and per engine, and it calibrates per deployment in localStorage.
- **Progress.** Uploads now go through XHR, so the upload is measured. A shimmering bar keeps moving. The label shows "≈ left", then "over estimate". There is an up-front warning when the estimate exceeds the host's request limit (`window.WISEAU_REQUEST_TIMEOUT_S`, default 300 s, Cloud Run's). A timeout or dropped connection is reported specifically instead of as "Failed to fetch".

Finding: the likely cause of the "hang". The old size-based estimate gave a 36-page scan about 9 s. The bar then sat at 99% for many minutes, and a document past Cloud Run's 300 s timeout can never finish in one request.

Verified:
- The probe was run under Node on all 15 PDFs in `pdf-test/` against PyMuPDF ground truth. Page counts were exact (one off by one). 15/15 scan/digital calls were correct, including the patent specs with invisible OCR layers.
- The page was driven in headless Chromium against a mock backend: URL, single scan, docling, a batch of 2, reader mode, the chapters lock for batches, light/dark, and 390 px mobile. There were no console errors.

Not verified:
- against the live Cloud Run backend;
- the per-page starting costs on the live service (calibration is meant to correct them);
- how the probe behaves on encrypted or unusual PDFs (it returns null and the estimate falls back to size).

Open: real progress, and conversions longer than the request limit, need a job API (ADR-026 declined that). Proposed as a follow-up.

**Live check (2026-11-11, after PR #35 merged):**
- Cloud Run redeployed from `main` about 8½ minutes after the merge; `/ping` reports **0.16.0**. GitHub Pages updated within a minute (Reader mode and Save with figures present).
- Checks against the live service:
  - **Faithful vs reader mode** on a 4-page PDF: faithful kept all 4 running heads, reader mode dropped them with the body intact.
  - **`/convert/bundle`** returned `journal.zip` holding `document.md`, `document.json` and `assets/figure-001.png`.
  - **MCP `initialize`** answered.
- **A real scan, V4N1 p7, through tables + layout + structure:** heading levels came back as `#` Applications, `##` a) Descriptions Finalised, `###` Diagnosis, ...; the table came back as a pipe table. It took 54 s the first time (model load) and **22 s warm**, against ADR-048's 13 s on 4 vCPU, so the service likely has fewer CPUs.

**Deployment fact (2026-11-11, corrects older notes below that say nothing is deployed):** The backend is live on **Google Cloud Run**: `https://wiseau-backend-959916124433.europe-west1.run.app`. `/ping` answered `ok`, version 0.14.0, `available_engines` `["docling","pymupdf"]`. The web UI is live on GitHub Pages: `https://thomas-amann-ipaustralia.github.io/wiseau/`, with `config.js` pointing at that Cloud Run URL. Both follow `main`. Check `/ping`'s `version` after a merge to see whether a redeploy has landed. Memory and environment settings of the Cloud Run service are not visible from a session.

**Build note (2026-11-11, ADR-056, no API change):** The user asked whether running part of the processing on a GPU, opt-in, is worth it, measured end to end. It isn't, on these documents. [`docs/benchmarks/2026-11-11-gpu-e2e.md`](docs/benchmarks/2026-11-11-gpu-e2e.md).

Kaggle T4, CPU then GPU on one machine, the backend's real conversion on sets A–D (42 pages) and whole journals:
- **Default path:** 15.1 → 10.4 s a scanned page. On the GPU 3 of 42 pages move a heading or paragraph.
- **docling:** 41.9 → 6.5 s a scanned page, wer 0.27 either way.
- **GLM-OCR:** 12.4 s with vLLM, wer 0.085.
- **Default path accuracy for comparison:** wer 0.063. No page fell back. v3 replicated v2 within 2%.

Then the user asked for the CPU-side work. **A scanned page's stages now overlap** (`parsers/ocr.py`, `WISEAU_OCR_OVERLAP`, default `auto` = 2+ CPUs):
- psm 3 and both models' inference run beside MuPDF's OCR;
- 11.7 → 8.3 s a scanned page on 4 CPUs, 12.0 → 8.8 on 2, Vol 4 No 1 430 → 308 s.

Verified:
- **Byte-identical to `main` (`21ba98d`):**
  - 42/42 pages and the 36-page document;
  - 1 and 2 CPUs, overlap on and off;
  - 8 pages converted 4 at a time from a cold start.
- 614 tests pass, 8 skipped.

Found and fixed: concurrent model loads (transformers 5.x meta init) left the layout model broken for the process; loads now share `parsers/model_lock.py`, and the engine loads models before any inference.

Not verified:
- whether `auto` sees Cloud Run's CPU quota (the hosting guide says to set `0` on 1 vCPU);
- memory under concurrent load;
- the Docker image (no daemon here).

Harness changes: `glm-ocr/` gained opt-in `GLM_OCR_DEVICE`, `GLM_OCR_LAYOUT_DEVICE` and float16 (defaults unchanged).

**Build note (2026-11-11, ADR-055, API 0.16.0):** The user accepted the recommendation after Tier 3:
- **The image now sets `WISEAU_STRUCTURE=all`**, the lean build included. Faithful mode is still the default.
- **`reader` is an optional request field** on `/convert/file`, `/convert/batch` and `/convert/bundle`, and on the MCP `convert_file` / `convert_batch` tools. It is passed to the converter only when sent.
- **The UI** has a *Reader mode* checkbox and *Save with figures (.zip)* after a single PDF.

Verified:
- 609 tests pass, 8 skipped.
- A new CI step checks the image's passes and bundle in-container. Its script was run locally; no Docker daemon here, so the image itself was not built.
- 9 UI checks pass, driving the real page in headless Chromium against a live backend.

Open:
- The URL path takes no `reader`.
- The bundle is not on MCP, by design.

**Build note (2026-11-11, Tier 3, ADR-049..054, API 0.15.0):** The user asked for the Tier 3 work. No paid APIs. Write-up: [`docs/benchmarks/2026-11-11-structure-recovery.md`](docs/benchmarks/2026-11-11-structure-recovery.md); behaviour in tech-spec §20.

What was built:
- **Six deterministic passes over the IR, opt-in through `WISEAU_STRUCTURE`** (`parsers/recover.py`; off in code *and in the image*, and turning them on is the user's call):
  - `headings`: levels from the outline, then numbering, then printed size;
  - `furniture`: running heads and page numbers. Reader mode `WISEAU_FURNITURE=drop` leaves them out; by default every word is kept;
  - `continuation`: `continues_from`; a paragraph broken by a column is written as one paragraph;
  - `captions`: `caption_of` by geometry;
  - `footnotes`: text-layer `<sup>` markers, notes split out, `[^n]`;
  - `tables`: `continues_table` for side-by-side panels and next-page pieces.
- **`POST /convert/bundle`** returns a ZIP: `document.md` with figure links, `document.json` (the IR), and `assets/*.png` (figures, plus an image of each table without cells).
- `layout.py` now types picture regions as figures (their text is kept).
- Harness: `benchmarks/bakeoff/recover_eval.py` (passes over saved IR, relation scoring) and `whole_ir.py`.

Evidence (set S development, set T held out):
- Heading level accuracy: T 0.530 → 0.783 alone, 0.850 with the caption pass; S 0.344 → 0.667.
- Caption links: T 0 → 7/13 (9 drawn); S 12/32 (13 drawn).
- Furniture R/P: S 0.52/1.00 → 0.68/0.89.
- Cross-page continuations: S 3/3. Footnotes: S11 5/5 (block F1 0.40 → 0.84). Table panel: S01 found.
- S block F1 0.761 → 0.799. Words unchanged on every page.

Set T has no cross-page gold, so continuations, footnotes and tables were also audited on six whole documents converted with the image's path:
- 32 of 33 sampled continuations right, one plausible;
- running heads and page numbers right on samples;
- 6 table continuations right, after a header-matching rule replaced width-only matching (which had linked different varieties' tables).

Honest limits:
- T is not held out for two fixes: the furniture margin rule (T's furniture was seen first) and continuation's ≥ 3-word rule (made after T14 failed).
- The outline signal never fires on this corpus: its bookmarks are navigation labels.
- Not built: contents-page nesting, footnotes on scans, merged Markdown tables, the bundle in the UI or MCP.

Tests: 606 passed, 8 skipped (25 new).

**Byte gate passed (passes off).**
- Default path: all 15 test PDFs, whole, `main` (62a6eeb) vs this branch, byte-identical (`whole_docs.py`).
- Image path (tables + layout on): V4N1 (36 scanned pages) and the WO publication, byte-identical.

**Build note (2026-11-11, Kaggle T4 leg, no production change):** The user provided Kaggle credentials (proxy-injected) and asked for the GPU test. It ran on a free T4 (`thomasamann/wiseau-layout-spike-run` v3, private). [`docs/benchmarks/2026-11-11-ovisocr3-kaggle-t4.md`](docs/benchmarks/2026-11-11-ovisocr3-kaggle-t4.md). OvisOCR3 at fp16 is correct: valid JSON on 26/26 pages, every region matches the CPU fp32 reference (IoU ≥ 0.9, same category), and the set S regroup scores are identical to the CPU row. But it takes mean 50.3 s and median 52.8 s a page (3.6 GB VRAM), against the guide's <10 s bar. bf16 OOMs, and fp32 is no faster. PP-DocLayoutV3 takes 0.14 s a page on the same GPU. **Per the guide's Part 5, OvisOCR3 gets no opt-in and the experiment is closed.** The fused linear-attention kernels and vLLM were not tried. Fix: `kernel.py` now accepts the tree Kaggle extracts from the uploaded tar (the first two pushes stopped at setup). Raw outputs are in `benchmarks/bakeoff/outputs/kaggle-20261111/`.

**Build note (2026-11-10, ADR-048):** The user asked to deploy the CPU detector only (OvisOCR3 waits for a GPU test) and for a Kaggle setup guide. **The Docker image now ships a layout pass** (`parsers/layout.py`, `WISEAU_LAYOUT=ppdl`, off in code). On OCR'd pages, PP-DocLayoutV3 regions regroup the lines already read: headings become `##`/`#`, merged blocks are split, captions and page furniture are typed in the IR. Tables move whole, and no word changes. **Both model passes now run on transformers 5.22.1.** Two fixes in `tables._load` (no `use_pretrained_backbone` keyword; `dilation: null` → false) make TATR byte-identical to 4.57.6 on all 96 scored pages. The production pass reproduces the validated set S/T scores exactly. Built and run offline as UID 1000: image 4.44 GB; the pass costs ~3.6 s per scanned page on one thread (V4N1 p7 13.1 s warm vs 10.1 s off); four concurrent scans OK, peak 2.24 vs 1.46 GiB. CI checks headings in the image and their absence in the lean one. 581 tests pass. The hosting guide is updated (Cloud Run 4 GiB, or both passes off at 2 GiB; Render off). Kaggle guide: [`docs/kaggle-gpu-guide.md`](docs/kaggle-gpu-guide.md). Nothing is deployed to a live Space yet.
**Build note (2026-11-10, set T, no production change):** The user asked for the layout result to be tested on other pages before deciding on deployment. New held-out structural gold set T (`benchmarks/bakeoff/structure-t/`: 14 single pages, seeded draw `13061d7`, blind gold frozen `fec2071`, 4 of them patent/WO). The code and a pre-declared v2 variant were frozen (`4ca2853`) before the set was run, then it was scored once. [`docs/benchmarks/2026-11-10-layout-regions-set-t.md`](docs/benchmarks/2026-11-10-layout-regions-set-t.md). PP-DocLayoutV3 regroup over `tables-tatr`: blk_f 0.668 → 0.830, typ_f 0.537 → 0.765, merge 0.238 → 0.051, hd_r 0 → 0.78 (hd_p 0.95), ord 0.007 → 0.003, TEDS and words unchanged; it holds on the patent pages. OvisOCR3: same blocks, better labels (hd_r 0.93, htree 0.76, captions 8 vs 4 of 13), so it is no longer dropped. Its cost still rules it out on CPU, and the Kaggle leg is now worth running. v2 changes only captions. Scorer fix: a shadowed variable in `layout_regions.score`; set S reproduces. Deployment blocker: PP-DocLayoutV3 needs transformers 5.x, while TATR is pinned to 4.57.6.
**Build note (2026-11-10, 3.7b spike, no production change):** The user asked for what can be done before Kaggle credentials exist; no paid APIs. [`docs/benchmarks/2026-11-10-layout-regions.md`](docs/benchmarks/2026-11-10-layout-regions.md). New harness: `benchmarks/bakeoff/layout_models.py` (PP-DocLayoutV3 or OvisOCR3 via Transformers; raw output kept), `layout_regions.py` (regions applied to the default IR's lines, relabel or regroup, words checked unchanged, set S scored), `structure.py` `matched_blocks()` (scores unchanged), `kaggle/` (T4 leg, not run). Result: OvisOCR3 runs on CPU but takes 150 s/page (5.2 GB) against the detector's 0.82 s (1.6 GB) for nearly the same boxes, so OvisOCR3 and TeleOCR are dropped. Regrouping by PP-DocLayoutV3 over `tables-tatr` is a real candidate: set S blk_f 0.649 → 0.766, hd_r 0.10 → 0.75, htree 0.08 → 0.50, TEDS unchanged, ord slightly worse, one regressing document (S06). Next for it: an ADR, fresh structure pages (set S has now been looked at), the S06 / `vision_footnote` fixes, the serializer gate. Environment: `apt-get install -y tesseract-ocr`, backend requirements; a scratch venv with CPU torch 2.15.0, transformers 5.22.1, accelerate 1.15.0, pymupdf 1.28.0, opencv-python-headless 5.0.0.93.
**Planning note (2026-11-09, OvisOCR3/TeleOCR):** No code changed and nothing ran. The user asked for `Alt-solution-investigation.md` to be read and considered; the assessment is [`docs/assessment-2026-11-09-ovisocr3-teleocr.md`](docs/assessment-2026-11-09-ovisocr3-teleocr.md). Verdict: accept an isolated spike with OvisOCR3's layout-only mode first. Tier 2.1–2.3 already exist, so it is scored on set S now: regions are filled with Tesseract words and scored with `structure.py`. It is also timed on CPU, because the deploy target is a CPU Space and a T4 result alone can't settle cost. It is compared against a CPU layout detector. Rejected: the cross-page table HTML (the model regenerates text) and community GGUF builds as a primary route. TeleOCR is deferred: it has no documented layout output, and its pins are torch 2.8 / vLLM 0.11. Model-card corrections: OvisOCR3 documents only a vLLM 0.22.1 route (no Transformers example), and TeleOCR's card says ~1.2B. New roadmap item 14.3.7b. Nothing ships without the user's go-ahead and a set S gain.
**Hand-over (2026-11-10):** start with [`docs/handover-2026-11-10.md`](docs/handover-2026-11-10.md); earlier hand-overs ([`2026-11-09e`](docs/handover-2026-11-09e.md), [`2026-11-09d`](docs/handover-2026-11-09d.md), [`2026-11-09c`](docs/handover-2026-11-09c.md), [`2026-11-09b`](docs/handover-2026-11-09b.md), [`2026-11-09`](docs/handover-2026-11-09.md), [`2026-11-08c`](docs/handover-2026-11-08c.md), [`2026-11-08b`](docs/handover-2026-11-08b.md), [`2026-11-08`](docs/handover-2026-11-08.md), [`2026-11-06`](docs/handover-2026-11-06.md), [`2026-11-03`](docs/handover-2026-11-03.md)) hold the benchmark procedure, environment rebuild steps and pitfalls. No paid API use until the user says otherwise.
**Build note (2026-11-09, ADR-047):** The user accepted the recommendation and asked for a PR. **The Docker image now ships the table pass on**: build arg `TABLES=1` (default) installs CPU PyTorch 2.15.0 + `requirements-tables.txt` and fetches the two pinned models at build time (`fetch_table_models.py`); `WISEAU_TABLES=tatr`, `HF_HUB_OFFLINE=1`. `--build-arg TABLES=0` gives the lean 2.0 GB image (full: 3.9 GB). Built and run here with no network: `/ping`, OCR, a scanned table returned as a pipe table, as UID 1000; V5N1 p18 over HTTP 14.7 s cold, 10.8 s warm. **Load-testing found a pre-existing bug**: MuPDF's `get_textpage_ocr` is not thread-safe, so concurrent scanned uploads failed (502, "Leptonica from 2 threads at once") on any image; `ocr.py` now serialises that call; four at once all succeed (peak 1.9 GB). The pass now degrades to the default if its models fail. CI builds both images and checks each. Hosting guide: Spaces nothing to do; Cloud Run 4 GiB or `WISEAU_TABLES` empty; Render empty. 568 tests pass, 8 skipped. Nothing is deployed yet (unchanged).
**Build note (2026-11-09, ADR-045 + ADR-046):** The user asked for the dialect and the Table Transformer work, a clear breakdown of TATR and a recommendation (a PyTorch dependency is acceptable only for a noticeable gain at a tolerable speed cost). No paid APIs. (1) **ADR-046, opt-in `WISEAU_TABLES=tatr`** (`parsers/tables.py`, `requirements-tables.txt`): TATR detection + structure on OCR'd pages; psm 3's words fill the cells (word-level membership, rows per Tesseract line, stacked records split into rows, no spanning cells); a region averaging > 2.5 words a cell is refused as prose. Chosen on development sets from a cached run (`tatr_eval.py`). **Set S table structure TEDS 0.258 → 0.558** (docling 0.513, GLM-OCR 0.717; S01 0.23 → 0.96). **No word changes** (identical word multisets on every page); order moves: set D wer 0.072 → 0.052 (V5N1 p18 0.299 → 0.024), others +0.001 to +0.007. Held out: all 8 accepted regions harmless, all 7 damaging regions refused. Cost: 7.1 → 9.0 s per scanned page on one thread (+26%; whole Vol 5 No 1 +20%), peak memory 0.28 → 1.17 GB, +1.9 GB of image; deterministic across runs and thread counts. (2) **ADR-045, the dialect**: tables with real cells are written as pipe tables (header row, no spans) or HTML; ADR-038's stitched rows stay plain. With the pass off, all 15 test PDFs and every scored page are byte-identical. The user accepted the recommendation: see ADR-047's note above. `docs/benchmarks/2026-11-09-tables.md`.
**Build note (2026-11-09, ADR-044 + set S):** The user asked for the hand-over's first two items and added a review of a blind frontier-model transcription check (`docs/Frontier-transcription-check.md`: text recognition is good enough; structure, headings, tables and emphasis, is what is missing). No paid APIs. (1) **ADR-044: text-layer blocks get boxes** (`parsers/text_layer.py`): each PyMuPDF4LLM block's words are aligned with the page's own words (difflib, repeated passes for blocks emitted out of order); union box, page lines, `bbox_signal`, `bbox_coverage`; no box below 0.5 coverage. 99.3% of V16/V20's 4,605 blocks boxed; 0.11% of same-page box pairs overlap (repeated caption text, PyMuPDF4LLM's split table rows). Markdown byte-identical; time within noise. (2) **Roadmap 2.3: set S, the structural gold set** (`benchmarks/bakeoff/structure/`): 12 documents, 20 pages, 399 blocks, 43 relations, including all five pages of the user's review, a contents page and a footnote page; annotated blind from page images with text from the frozen references; frozen in `fb08ab2` before scoring. `structure.py` scores block F1, types, split/merge, order, headings (F1, relative level, tree edit distance), TEDS per logical table, emphasis and relations; `--self-check` verifies it. On the 8 documents three engines share: default path hd_r 0, TEDS 0.26, em_r 0 on scans; docling TEDS 0.51, GLM-OCR 0.72; both find headings but write every one as `##`; no engine marks emphasis on scans or states a relation. Scoring the default path's IR barely helps tables (0.258 → 0.269): its stitched cells are line fragments, not columns. 555 tests pass, 8 skipped. No API contract change. (`docs/benchmarks/2026-11-09-structure-gold-set.md`.)
**Build note (2026-11-09, Tier 2 + ADR-043):** **Every document conversion now goes engine → document IR → serializer → normalizer** (user asked for Tier 2; no paid APIs; `docs/benchmarks/2026-11-09-ir-neutrality.md`). `parsers/document.py` is the IR: pages (number, size, text-layer/ocr/remote, source engine) and elements in reading order, each with type, page, box in PDF points (when the engine gives one), source engine, its text exactly as read (never edited), OCR lines, table rows of cells, and the `signal`/`confidence` behind any inferred type (confidence `null`: nothing is calibrated). `parsers/serializer.py` renders it. Adapters: PyMuPDF4LLM's Markdown split into typed blocks per page (no boxes yet; the fast path still makes one whole-document call, now `page_chunks=True`); the Tesseract path as psm 3 text blocks and ADR-038's stitched tables with every line's box, or ADR-035 paragraphs, or MuPDF's own OCR text; Mammoth/docling/GLM-OCR Markdown as unpaged blocks. **Gate passed: byte-for-byte identical** on all 15 test PDFs converted whole (859 pages: 382 OCR'd, 477 text layer; fast, mixed and all-OCR paths), a synthetic interleaved mixed PDF, and all 76 scored pages; time unchanged. One documented edge: a whitespace-only document normalizes to `""` not `"\n"` (both "no text" to every caller). The IR is internal (no endpoint; API stays 0.14.0); the harness writes it per page (`outputs/pymupdf/<page>.json`, committed for the 76 scored pages) and `whole_docs.py` is the whole-document gate. 548 tests pass, 8 skipped. **Open in Tier 2:** box-bearing text-layer adapter, docling-JSON adapter, URL path, the explicit Markdown dialect (changes output: own ADR), and 2.3.
**Build note (2026-11-09, Tier 1 + ADR-042):** **Tier 1 of the OCR roadmap is finished** (user asked for all of it this session; no paid APIs). (1) **ADR-042, default path:** the ADR-038 guard now counts *plausible* words, so speckle can no longer make a junkier guard text win (P85 p5's lost address line is back); across all 336 scanned test pages the choice flips on 11 (8 better, 3 marginally worse junk-only pages), no scored page changes, P85 vs its own layer wer 0.440 → 0.417. Found on the way: the OpenMP `tesseract` CLI oversubscribed the CPU under load and hit the 120 s timeout, so **the default's output depended on machine load**; it now runs with `OMP_THREAD_LIMIT=1` (byte-identical text, 2–5 s per psm 3 pass). All 76 scored pages reproduce byte for byte (`docs/benchmarks/2026-11-09-guard-and-threads.md`). (2) **1.2 preprocessing ablation, nothing ships:** deskew, deskew + normalisation, Sauvola and denoise through the default path on 72 scored scans against a pixel-exact control lose by +0.016, +0.041, +0.051, +0.003 wer; rotating by 0.1–0.3° breaks psm 3's table blocks, binarising hides photos from the ADR-037 mask, and no per-page rule from the development sets holds on E/F (`docs/benchmarks/2026-11-09-preprocessing-ablation.md`). (3) **1.3 bake-off, nothing ships:** PaddleOCR recognisers (PP-OCRv6 small, English PP-OCRv5) lose as line readers (they drop spaces in table rows) and gain only 0.004 re-reading Tesseract's word boxes, for 4× the time and up to 2.7 GB, with no help on typewriter faces; Table Transformer **fixes V5N1 p18's side-by-side tables (0.327 → 0.062)** but reads two-column prose pages as tables (+0.101 overall) and no gate tried separates the cases, so it is the lead for roadmap 3.7; PP-StructureV3 is worse than the default on its own table pages (wer 0.332 vs 0.090) and needs 6.3–10.6 GB a page (`docs/benchmarks/2026-11-09-recogniser-and-table-bakeoff.md`). 532 tests pass, 8 skipped. No API contract change.
**Build note (2026-11-08, border cleanup + ADR-041):** **Solid scanner bands at a page's edges are painted out before OCR** (user asked for border cleanup next; no paid APIs; `docs/benchmarks/2026-11-08-border-cleanup.md`). `parsers/borders.py` finds solid black regions (2 mm cells) that span half the page, lie in the outer 18% margin, run off the page and reach ≥ 4% in, and covers them with white vector rectangles on a copy of the page that every OCR pass reads. It fires on 25 of the 1985 patent's 26 pages and on no page of any other test PDF. **P85 p6 wer 0.110 → 0.053; set E 0.084 → 0.079; the other 74 scored pages are byte-identical** (`no-borders` reproduces the old default on all 76). On P85's 23 unreferenced pages, scored against the PDF's own good hidden layer (`silver_layer.py`): wer 0.585 → 0.440, better on 17. Two earlier versions were wrong and are recorded: re-rasterising the page resampled every pixel and moved PBR results at random; removing PBR hairline edge strips lost a heading and a caption. **Known loss: P85 p5 drops a line**, because the ADR-038 guard counts junk as words and now overrides psm 3 there. A guard that counts plausible words only is the next fix. 529 tests pass, 8 skipped.
**Build note (2026-11-08, text-layer audit + ADR-040):** **A scan's invisible OCR layer is no longer trusted: such pages are OCR'd from their pixels** (no paid APIs; `docs/benchmarks/2026-11-08-layer-audit.md`). The user asked for pages already OCR'd by Adobe to be spot-checked. Set L is a seeded *random* draw of 8 such pages (Vol 1 No 3, Vol 2 No 2), blind-transcribed and frozen with set E's 12 patent/WO pages (`8247cc8`) before anything was compared. The Acrobat layer had lost whole tables (V2N2 p23 and p29 kept 4% of their numbers; V1N3 p19's fee column was gone) and misread `1`→`l`, `Lilium`→`ulium`, `St`→`5t`; PyMuPDF4LLM also read one layer right column first. Old default on set L: wer 0.370, word recall 0.841, number recall 0.666. **New default: 0.042 / 0.977 / 0.960**, better on all 8 pages. No reference-free gate separated good layers from bad, so `_page_needs_ocr()` now OCRs any page whose text is all invisible (render mode 3) over a full-page image: exactly the 225 layer pages across the 16 test PDFs. Held out on set F's 8 V2N2 pages: wer 0.057 → 0.045, number recall 0.885 → 0.947. **Do-no-harm on set E's patents: neutral on average (0.094 → 0.092) but 5 of 10 pages worse**: the patents' layer reads 1960s–80s typewriter faces better than Tesseract, and Tesseract reads black scanner bands as junk (P85 p6 0.014 → 0.110), both for roadmap 1.2/1.3. Cost: 5–7 s per such page. `trust-layer` reproduces the old default byte for byte. Sets A–D unchanged (no layer pages). 519 tests pass, 8 skipped. **Next:** Tier 1 (preprocessing ablation with border cleanup; recogniser/table bake-off), held out on set F.
**Build note (2026-11-08, Phase 14 Tier 0):** **The normalizer now keeps printed punctuation (ADR-039, API 0.14.0), and the harness measures more** (no paid APIs; `docs/benchmarks/2026-11-08-tier0.md`). The user approved roadmap item 0.1. `clean_markdown()` keeps ‘ ’ “ ” – — … as printed, and still rewrites only the invisible NBSP, zero-width space and BOM. `keywords.py` folds ’ → ' in its matching key so both spellings are one keyword. Vol 16 No 3 and Vol 20 No 4 keep 2,863 and 1,409 characters that used to be flattened. Re-running the default path on sets A–D changed 41 of 42 outputs **only** by the old mapping (one identical), so OCR stayed deterministic. Item 0.3: `score.py` adds cer, a line reading-order error (`ord`), printed punctuation (`pun_r`/`pun_p`, folded `pun_rf`), peak RSS and failure rate (`runs.json` from `run_engines.py`). Every earlier metric is unchanged on all 530 page scores. Born-digital `pun_r` 0.948 → 1.000. On scans strict `pun_r` fell 0.879 → 0.793 but folded recall held (0.964 → 0.963): the old scanned references typed most curly quotes as straight (checked: Vol 5 No 1 p11 prints ‘Modern), and Tesseract reads printed en dashes as hyphens (a recognition loss that predates ADR-039). Item 0.4: `docling_client.convert_document_full()` and the harness keep docling's JSON; no contract change. The pinned docling (2.113.0) has a heading-level stage, but docling-serve 1.27.0 does not expose it. 513 tests pass, 8 skipped. **Set F** (14 held-out PBR pages from Vol 4 No 1 and Vol 2 No 2, 5 of them tables, half at 150–200 dpi) is drawn, blind-transcribed with printed punctuation and frozen (`1be3ded`); no engine has run on it. **Set E** (12 pages, two from each patent / WO PDF) is drawn (`71cb0aa`) but not transcribed. The survey shows Vol 2 No 2's hidden layer missing most of the text on some pages (p25: 27 of 261 words; p27: 35 of 245), which the default path passes through unchecked: direct evidence for item 0.2. **Next:** transcribe set E, then item 0.2.
**Planning note (2026-11-08):** No code changed. The two external reviews in `docs/` (OCR methodology; document structure) were read in full — the repo copies are truncated at ~80%, so the full texts came from their share pages — and turned into a tiered roadmap, [`docs/roadmap-ocr-and-structure.md`](docs/roadmap-ocr-and-structure.md) (roadmap Phase 14, proposed). First steps: Tier 0 (cleaner keeps printed punctuation — recommended narrowly, awaiting user go-ahead; text-layer trust check; harness metrics; keep docling JSON), then set E. **Set E PDFs supplied** (`pdf-test/Extra-4-Broad-Test/`): 5 patent-specification scans with hidden OCR layers (145 pp) + 1 image-only WO publication (21 pp); not yet surveyed or transcribed. PBR journals stay the primary target, with set E as a do-no-harm check. Both review files in `docs/` now hold their full text. **Two more PBR journals supplied:** `Volume 2 Number 2.pdf` (40 pp, every page a scan with a hidden Acrobat 8 OCR layer; 21 pages at 150 dpi) and `Volume 4 Number 1.pdf` (36 pp image-only; 24 pages at 200 dpi). They are the source for a held-out PBR set; not yet surveyed.
**Build note (2026-11-06, set D + ADR-038):** **Scans are now read with Tesseract's own layout analysis, table rows stitched back, and the held-out set D confirms it** (no paid APIs; `docs/benchmarks/2026-11-06-set-d.md`). The user added four PDFs. Two (Vol 5 No 1, No 3) are image-only scans; set D is 12 pages drawn from them, blind-transcribed and committed (`451a718`) before any engine ran. `parsers/tesseract_layout.py` runs the `tesseract` CLI with psm 3 (TSV), then stitches side-by-side blocks that look like table cells back into rows. The ADR-035/037 text is kept as a guard for when psm 3 drops text (< 85% of its words). Designed on sets A–C only, frozen behind `ocr.TESSERACT_LAYOUT` (`9790218`), then run on set D. **Held out: wer 0.279 → 0.072**, word recall 0.968 → 0.981, number recall 0.962 → 0.973, better on 10 of 12 pages. That beats GLM-OCR (0.095, number recall 0.917) at ~9 s/page against ~122. All 38 scans: 0.190 → 0.056. The flag is now on (`f702b8b`). Re-running the default reproduces the frozen outputs byte for byte, and `tesseract-adr037` reproduces the old default. Adjudication changed no reference. 506 tests pass, 8 skipped. **Costs:** a second OCR pass (~8 s/page instead of ~4). **Losses:** two tables side by side read across both (V5N1 p18, 0.130 → 0.299; psm 3 itself does this), and short address lines in one text column stitched to a directory in the next (V5N3 p24, 0.044 → 0.133). Fixing them needs a set E. **Not benchmarked:** Vol 1 No 3 is scans with a hidden Acrobat OCR layer, which the default path trusts instead of OCRing (an open item). Vol 20 No 4 is born-digital.
**Build note (2026-11-03, set C + ADR-037):** **Two default-path fixes shipped and validated on a held-out set; the set-B router failed its held-out test** (no paid APIs; `docs/benchmarks/2026-11-03-set-c.md`). ADR-037: `parsers/photo_regions.py` drops OCR lines read out of photographs (large mid-tone regions; banner text that reads as words survives), and `reading_order` renders rows by line centre (column validation keeps ADR-035's grouping, because changing it regressed V4 p25 to 0.845). Both sit behind flags, so the `tesseract-adr035` bake-off engine reproduces the old output byte-for-byte. Set C (10 scans, blind-transcribed and committed before the fixes, `1f0986a`): default wer 0.326 → 0.256, no page worse. All 26 scans: 0.209 → 0.149 at the same ~4 s/page. 490 tests pass. **Router:** 0.190 on set C, worse than GLM-OCR (0.100) or Tesseract psm 3 (0.076), because its single-column and table signals misfired, so it should not ship. **Biggest remaining weakness:** ADR-035's geometric layout on mixed pages (a table inside a column: V4 p23 0.932; a table above prose: V4 p19 0.563). Tesseract's own layout analysis (psm 3) beats the fixed default on 18/26 pages, losing only on row-read tables and lists. Over 26 pages psm 3 (0.093, 3 s) ties GLM-OCR (0.092, 98 s). Next design candidate: psm 3 by default, today's path for tables and lists. It needs a better table signal and a held-out set D, but these PDFs are out of unused table pages, so more scanned journals are needed.
**Build note (2026-11-03, set B):** **Ten new scanned pages, blind-transcribed, every local engine re-tested** (no paid APIs; `docs/benchmarks/2026-11-03-set-b.md`). Pages drawn by seeded stratified random sampling. V2's PDF scans four journal pages twice (p15=p5, p16=p6, p17=p13, p18=p14), so two draws were replaced. References were committed before any engine ran (`88b99f4`), and engine-prompted adjudication found **no** transcription errors (`benchmarks/bakeoff/adjudication/log.md`). Results on all 16 scans (wer / num recall / s per page): Tesseract+ADR-035 0.135 / 0.903 / 4; GLM-OCR 0.088 / 0.907 / 94; docling 0.209 / 0.746 / 34; voting 0.063 / 0.883 / 132; **rule router** (≥30% numbers or single column → Tesseract, else GLM-OCR; `benchmarks/bakeoff/route.py`) **0.039 / 0.948 / 58**, within 0.004 of the per-page oracle. Tesseract beats GLM-OCR on tables (V2 p14 0.106 vs 0.407, on an independent reference) and single-column pages; GLM-OCR wins on multi-column pages with photos or data. Found, not fixed: the default path OCRs photographs into garbage, and `reading_order._rows` chains rows through one over-tall line box. **Recommendation:** fix those two bugs; replace ADR-036's "image-only → GLM-OCR" with the per-page router; drop docling and voting for scans; build an untouched set C before shipping the router. None of this is implemented yet.
**Build note (2026-11-03, GLM-OCR per page):** **`engine="glm-ocr"` now sends only a PDF's image-only pages to GLM-OCR (ADR-036).** Pages with a text layer are read by PyMuPDF; each consecutive run of image-only pages is one GLM-OCR request; a failed run falls back to local OCR for just those pages; a fully born-digital PDF skips GLM-OCR (`no_image_pages`). On the bake-off this means born-digital pages under `glm-ocr` go from wer 0.297 at 205 s/page to PyMuPDF's 0.019 at 0.2 s. That follows from the routing, but was **not measured live**: no GLM-OCR service runs in this container, and the scans (single-page, all image) take the same path as before. Tests: 478 passed, 8 skipped (6 new routing tests; 3 confirmed to fail on the old code; 3 GLM tests moved to scanned fixtures). Not done: the UI's progress estimate still assumes minutes for any PDF under `glm-ocr`; long image runs are not chunked to the service's 20-page cap.
**Build note (2026-11-03, reading order):** **Tesseract now reads multi-column scans column by column (ADR-035)** (no paid APIs; `backend/parsers/reading_order.py`, write-up `docs/benchmarks/2026-11-03-tesseract-reading-order.md`). MuPDF's OCR returned lines grouped across columns, so two-column scans came out interleaved. Lines are now re-ordered by geometry, with table-safe guards: column ≥ 25% of the text width, median row density ≥ 0.7, otherwise MuPDF's text is kept. Scans: wer 0.657 → **0.108** (GLM-OCR 0.103) at ~5 s/page vs 106. Born-digital pages and the V2 p17 table are byte-identical. Also fixed `score.py`: its HTML-tag regex spanned lines and ate ~110 words of Tesseract's V4 p11 between stray `<`/`>` specks, which changed 3 committed scores. Voting re-run on the reordered output now beats every single offline engine (wer 0.061 with Tesseract as tie-breaker), but costs ~150 s/page and loses numbers (0.839). Tests: 472 passed, 8 skipped (new `test_reading_order.py` + an end-to-end two-column OCR test, verified to fail without the fix). Still open: Tesseract misreads numbers on V4 p7/p11 (recognition, not order); thresholds tuned on the same 6 pages, so check them on new scanned journals; `engine="glm-ocr"` still sends born-digital pages to GLM-OCR.
**Build note (2026-11-03, latest):** No more paid API use for now (user's call). Post-mortem now records that the 2026-11-01 GPT-5.4/Gemini outputs for all 168 pages were never committed and are lost, plus a rule to commit paid outputs immediately. Routing analysis on committed outputs: "text layer → PyMuPDF, image-only → GLM-OCR" matches the oracle router on every page except V2 p17 (typewriter table, where Tesseract wins 0.036 vs 0.462, and its reference was drafted from Tesseract). That page is 94% of the gap. The sample PDFs split cleanly by text layer (V16: 106 text / 2 image-only; V2, V4: all image-only). Today `engine="glm-ocr"` sends the *whole* PDF to GLM-OCR, born-digital pages included (wer 0.297 vs 0.019, 205 s/page vs 0.2), so making it per-page is the obvious next change (not started).
**Build note (2026-11-03, later):** **Voting over the offline engines does not help** (no paid APIs; `docs/benchmarks/2026-11-03-voting-experiment.md`, `benchmarks/bakeoff/vote.py`). A ROVER-style word vote across PyMuPDF+Tesseract, docling and GLM-OCR is *worse* than GLM-OCR alone on scans (best: wer 0.127 vs 0.103, num recall 0.772 vs 0.895), because two engines that fail together outvote the one that is right (V4 p7). It helps a little only on easy pages, and running all three engines costs ~150 s/page. Picking the best single engine per page (oracle, which cheats) reaches scanned wer 0.028, near Gemini's 0.034 (but num recall 0.947 vs 0.993). Reference-free "pick the engine the others agree with" routers matched the oracle's pick on only 5–6 of 10 pages and both score worse than GLM-OCR alone. Next step if pursued: a page-level router (judges the page, not the outputs) and/or fine-tuning GLM-OCR on Gemini-labelled pages. Caveat: scanned references were drafted from Tesseract, which may flatter Tesseract on V2 p17.
**Build note (2026-11-03):** **Gemini 3.5 Flash scored on the bake-off sample** (user-approved, hard cap $1; ledger $0.72, of which $0.23 is two HTTP 502 failures booked at worst case; see `docs/benchmarks/2026-11-03-gemini-3.5-flash.md`). Scans: wer 0.034, word recall 0.996, number recall 0.993, the best engine tested, ~22 s/page, ~$0.05/page. But it dropped one table row (V2 p17) and silently "corrected" the printed "Alsmeer" to "Aalsmeer". V16 p90 was truncated at the 8,192-token limit (a 16k retry hit a 502). `benchmarks/bakeoff/run_gemini.py` enforces the cap client-side (pre-flight worst-case check via free countTokens, persistent ledger, no retries).
**Build note (2026-11-02, later):** **Bake-off re-scored with the GLM-OCR fix** (no paid APIs; `docs/benchmarks/2026-11-02-bakeoff-rerun.md`). The harness, references, raw outputs and timings are now committed in `benchmarks/bakeoff/`, so runs can be compared directly. Scans: GLM-OCR wer 0.103 / word recall 0.930 / number recall 0.895 (11-01: 0.744), ahead of docling (0.213 / 0.841 / 0.684) and Tesseract (0.648 / 0.930 / 0.845), at ~106 s/page. Born-digital: PyMuPDF stays exact (wer 0.02) at 0.2 s/page. Still weak for both ML engines: the V2 p17 typewriter table (GLM-OCR glues words inside table cells, e.g. `9.4cm`) and V16 p90's side-by-side tables. Also fixed `glm-ocr/Dockerfile`: weights downloaded by hash had no `refs/main`, so the model server could not start with `HF_HUB_OFFLINE=1` (unverified in a real `docker build`).
**Build note (2026-11-02):** **GLM-OCR runaways diagnosed and fixed** (no paid APIs; see `docs/benchmarks/2026-11-02-glm-ocr-diagnosis.md`). The cause was the SDK's `repetition_penalty=1.1`, not bf16 or our transformers server: V16 p11's dotted-leader index looped on `. . .` at 1.1 (bf16 and float32 alike) and finished in 51 s at 1.0. Over the 166 other sample regions, 1.0 never looped and kept periods, spaces and quotes that 1.1 dropped. `glm-ocr/service.py` now defaults to 1.0 (`GLM_OCR_REPETITION_PENALTY`); `model_server.py` reports `finish_reason: "length"` for capped regions. Verified end to end on CPU: V16 p11 in 2 min, complete. Still open: PP-DocLayoutV3 sends V16 p90's two side-by-side tables as one region (rows mis-paired, only 61 of ~100 names); `glm-ocr` image still never built in Docker.
**Build note (2026-11-01):** GLM-OCR added as a third opt-in engine (ADR-034): `backend/parsers/glm_ocr_client.py`, engine selection + fallback + metrics, `/ping` `available_engines`, UI option hidden unless available, `glm-ocr/` service (Dockerfile never built — no Docker daemon). Bake-off results in `docs/benchmarks/2026-11-01-engine-bakeoff.md`; lessons and open items in `docs/postmortem-2026-11-01-glm-ocr-session.md` (read it before any further benchmarking — paid APIs need explicit user permission). Left: the `glm-ocr` radio option in `frontend/index.html`, MCP docstrings, diagnosing GLM-OCR runaways.
**Previous update:** 2026-08-27
**Updated by:** Claude Code (Phase 12: keywords, after the fact — then in bulk)
**Build note (2026-08-27, second session that day):** **A whole batch's keywords
now come back in one request — ADR-033.** ADR-032 shipped with batch keyword
extraction deliberately left open, because the question behind it had no obvious
answer. The user settled it: *"if the user is batch processing stuff they should
be able to create keywords for every document being processed. The user should
then have the option to prepend the keywords to their respective markdown files
and/or download the metadata as a separate JSON."*

*The shape follows ADR-031 exactly*, so a client that handles a batch conversion
handles this: `POST /keywords/batch` returns one result per document in send
order, 200 whenever the *request* was valid, per-document failures inside, and a
failed entry with **no `filename`**. Each result carries the `.md` filename its
keywords belong to, derived by the shared `parsers/naming.py` rule — so passing
back the filenames a batch conversion returned makes the two sets of results line
up one-to-one. That join is what makes both outputs a plain zip of two lists.

*The one genuinely new decision was the sidecar's shape.* One combined
`keywords.json` rather than one file per document: a twenty-document run should
be one click and one thing to open, every entry already names the `.md` it
describes, and twenty downloads is something a browser blocks anyway. The
sidecars stay **out** of the `.zip` — that archive is the documents, and mixing
metadata into it means a client unpacking Markdown has to filter.

*Chapters are deliberately unchanged.* A chaptered document is one document split
up, and "keywords for this book" is what a reader wants there, not twelve
per-chapter rankings — so the button keeps acting on whatever the panel shows.
**Build note (2026-08-27, first session that day):** **A document's keywords can now be extracted from the
Markdown after it exists, ranked across several methods — ADR-032.** The ask:
*"a keyword extraction methodology … as an extra option **after** the markdown was
created"*, mixing YAKE, spaCy and KeyBERT, with weights, a downloadable JSON
sidecar, and/or the keywords prepended to the document as a Markdown table.

*Two decisions are worth not re-deriving.* **Where it hangs.** The obvious shape
was a `keywords: true` flag on the convert routes, mirroring `split_chapters`
(ADR-030) — and the word *after* is why it is wrong. Chapters have to be asked
for up front because the answer depends on the document arriving; keywords are
something a reader decides they want having *seen* the Markdown, and a flag would
mean **re-converting** — up to a minute of docling on a scanned report — every
time someone changed their mind about which methods to run. So `POST /keywords`
takes **the document itself**, and a second opinion costs the extraction alone.
**How four extractors become one list.** Their scores are mutually incomparable:
YAKE's is a *cost* on an unbounded scale, KeyBERT's a cosine in 0-1, spaCy's a
count, the built-in method's a weighted frequency. Averaging or min-max
normalizing them invents a relationship that does not exist. So only the
**orders** are used, combined by Reciprocal Rank Fusion — scale-free, needs no
tuning, and a method that is unavailable simply contributes nothing.

*What that buys.* Every keyword reports `agreement` (how many methods found it)
and the rank *and native score* each one gave it, so a ranking with no ground
truth is judgeable rather than merely presented. On a real report, 7 of the top
10 terms had all four methods agreeing.

*Two bugs found by reading real output, not by tests.* KeyBERT's default
`CountVectorizer` lowercases the document but **not** the supplied vocabulary,
defaults to unigrams, and strips stopwords before forming n-grams — so every
capitalized term, every phrase and every "X of Y" was being dropped **silently**,
producing a shorter list rather than an error. And its document embedding
truncates at a few hundred tokens, so the obvious call ranks every candidate
against the report's cover page; it is now meaned across the whole document.

*Two more found by driving real PDFs.* A single newline is a **wrap**, not a
phrase boundary — treating it as one reported nought occurrences for "Green
Climate Fund" and kept `frequency` from proposing the one entity the document was
about. And every block-final line is now terminated, because a blank line is not
a sentence boundary to these tokenizers: a bare "Executive summary" ran into the
paragraph below and YAKE returned "Pacific Executive summary" as a top keyword.
Both are regression-tested.
**Build note (2026-08-06, second session that day):** **Several documents can now
be converted in one request and downloaded as one archive — ADR-031.** The ask:
*"users may want to upload several documents at once and download each markdown
conversion in a zip"*, with the constraint that **bulk processing and chapter
splitting stay mutually exclusive for the moment.**

*The interesting decision was where the loop goes.* The frontend could have done
all of it alone — pick N files, call `/convert/file` N times, zip the answers with
the `zip.js` ADR-030 already left behind — and that is less code. It is also
wrong three times over: it spends **one rate-limit token per document** against a
`20/minute` route, so a thirty-file folder is throttled halfway through and the
user is left holding a partial archive; it gives **agents nothing**, when "convert
this folder" is exactly the request an agent makes; and it puts **filename policy
in the browser**, where it would drift from the chapter filenames the backend
already produces. So the batch is a backend endpoint, and the ZIP stays in the
browser — the API's job is a contract an agent can read, not bytes it must unpack.

*What was built.* `POST /convert/batch` takes a repeated `files` part and returns
`{count, succeeded, failed, results[]}`, one entry per document in the order sent.
Details worth not re-deriving:
- **It is not a new kind of conversion.** Each document takes exactly the path
  `/convert/file` would take it through, one at a time, **each taking its own job
  slot** — per document, not per batch, because holding the concurrency ceiling
  for a whole twenty-file run would starve every other caller for minutes.
- **Partial success is the normal case.** 200 whenever the *request* was valid;
  a document that cannot be read carries the message the single-document endpoint
  would have returned. A failed entry has **no `filename`**, which makes "write
  every item that has a filename" the whole of a correct save loop — an empty
  file can never land where a document should have been.
- **A batch is N conversions for one token, so it has its own bounds** or it *is*
  the way around the fair-use guards: `5/minute` (against `20/minute`),
  `MAX_BATCH_FILES` (20), `MAX_BATCH_BYTES` (50 MB), documents read and converted
  one at a time so peak memory is one document. Exhausting the byte budget
  mid-batch is a request-level **413**; one outsized document among ordinary ones
  is only that document's error.
- **`parsers/naming.py` holds the one filename rule**, now shared with
  `chapters.py`: `Annual Report 2025.pdf` → `annual-report-2025.md`, a repeat →
  `-2`, and never a path component — the *uploader* picks that string and a client
  writes a file under it.
- **`convert_batch` on the MCP surface**, because an agent converting a folder
  should make one request too. Unreadable paths are refused before any conversion
  runs, so a typo cannot hide inside a result that otherwise looks complete.
- **The UI**: multi-select picker and drop zone, and the chapter panel is now
  *the same panel* the batch's documents use — which is what mutual exclusivity
  should look like in a layout. Failures show in place with their reason and offer
  nothing to save. **Download all (.zip)** is ADR-030's `zip.js`, unchanged.
- **The exclusion is enforced in three places** so lifting it later is deliberate:
  a **400** on the API, no `split_chapters` on the batch MCP tool, and a checkbox
  that disables **and unticks** itself on a multi-file selection (a ticked box
  that is quietly ignored is worse than no box).
- **`GET /metrics` counts batches** (`requested`/`files`/`failed`/`largest`) —
  thirty documents and one document are both a single request in `by_route`.
- **One small fix the tighter limit exposed:** the UI read only `detail` off an
  error body, but slowapi writes its own with `error`, so every 429 had been
  showing as "Request failed (HTTP 429)". It now reads both — the batch's
  `5/minute` is the limit a user is most likely to meet, and "Rate limit
  exceeded: 5 per 1 minute" is the only version of that message worth showing.
- API `0.9.0 → 0.10.0` (additive).

*Verified.* Suite **283 → 321 pass + 7 skipped** (+38, run here: 19 API, 14
naming, 5 MCP). Beyond the unit suite: three generated PDFs through a real
uvicorn — byte-identical responses across two runs, live `400`s for
`split_chapters=true` and for 21 files — the **MCP tool** against that live
backend (3/3 converted, unique filenames, a missing path refused up front), and
**the real UI against that real backend in headless Chromium: 32/32 checks**,
including that the downloaded ZIP passes `unzip -t` and every entry is
byte-identical to what the API returned for the same documents, that a batch
containing an unsupported file still converts the rest, and that single-file
chapter splitting is unchanged. *Not* verified: a batch through **docling** (no
Space, unchanged), and the caps (`MAX_BATCH_FILES` 20, `MAX_BATCH_BYTES` 50 MB)
against real load — they are chosen, not measured.

**The previous build note stands (2026-08-06):** **A long document can now be saved as one file per
chapter — ADR-030.** The ask: *"if the user uploads a long PDF they may want it
separated into its distinct chapters; let them save each chapter as a separate
file."* The interesting part was not the splitting but **what marks a chapter**,
because extraction flattens exactly the signals a human reads: an 18pt chapter
opening becomes `###`, or `**bold**`, or — in a scan — a plain line no different
from body text. Heading structure alone splits a report at its sub-sections and
misses a single-font novel entirely. The user's own hint was the way through: *a
document with chapters almost certainly has a contents page*, and that page
survives extraction well.

*What was built.* `backend/parsers/chapters.py` splits **converted** Markdown
(post-`clean_markdown`, so it is engine-independent) with a cascade — the
**contents page**, then **heading structure**, then plain-text **"Chapter N"
markers**, then **nothing**. Details worth not re-deriving:
- **The contents page is matched forward.** Entries are parsed (dot leaders,
  tables, links, bare lists), the shallowest depth is taken as the chapter level,
  and each entry is then found again *below* the block, each match after the
  previous one. It is believed only at **≥50% coverage**. That single rule is what
  rejects a **back-of-book index** — its entries never reappear in order.
- **Exact-title lookup over every short line**, not just headings, because a
  single-font PDF's chapter openings carry no markup at all; fuzzy matching stays
  restricted to heading-like lines so it cannot run away.
- **The chapters partition the document.** Concatenation reproduces the input, so
  a wrong boundary can misplace text but never lose it. Front matter (title page
  + contents) is its own leading file unless it is a bare title line.
- **It refuses rather than guesses.** A result that looks like fragments (median
  chapter < 200 chars) comes back as `none`, and `chapter_detection` always says
  which signal fired, so a caller can weigh `toc` against `headings`. A *failure*
  in the splitter reports `error` and returns the document intact — the
  conversion is what the caller paid for; a heuristic bug must not cost it.
- **Opt-in** (`split_chapters`, default false, on both convert endpoints and both
  MCP tools): it roughly doubles the response and most documents have no chapters.
  `chapters`/`chapter_detection` are `null` unless asked for, so an existing client
  sees an unchanged response. API `0.8.0 → 0.9.0`.
- **The UI** gets a *Split into chapters* checkbox and a panel listing every
  chapter with its filename, size, and what found it — **View** one, **Save** one,
  or **Download all (.zip)**. The archive is built in the browser by a new
  dependency-free `frontend/zip.js` (stored entries, fixed 1980 timestamp ⇒
  byte-identical archives), keeping ADR-004's no-build-step rule.
- **`GET /metrics` counts splits by method**, because a heuristic that quietly
  stops finding anything looks exactly like nobody asking.

*Verified.* Suite **241 → 282 pass + 7 skipped** (+41, run here). Beyond the unit
suite: a generated **26-page book PDF** (title page, contents page with dot
leaders, 8 chapters over 24 pages) through a real uvicorn — 9 chapters via `toc`,
the partition lossless, byte-identical across two requests, `/metrics` counting
`{"toc": 2}`; the same file through the **MCP tool** against that live backend;
and the **real UI against that real backend** in headless Chromium, where the
downloaded ZIP passes `unzip -t` and every entry is byte-identical to the API's
chapter. Plus 25 UI checks against a stub (the flag on the wire in both request
shapes, the panel, View/Save/Whole-document, a `<script>`-shaped chapter title
rendered as text, and the "no chapters detected" case). *Not* verified: real-world
scanned government PDFs — the heuristics are tuned on generated and hand-written
fixtures, and `/metrics`'s `by_method` is the thing to check against real
documents.

**The previous build note stands (2026-07-30):** **The backend now serves the MCP endpoint itself, so
one free container is the whole product — ADR-029.** The ask was "make it so any
LLM can use wiseau, cheaply, and tell me click by click how". ADR-028 had made a
hosted connector *possible* but only as a **second process on a second port**,
and every free tier the user has (Cloud Run, Render, HF Spaces) exposes exactly
one port per service — so the answer would have been "deploy two services and
wire them together", which is both more expensive and more ways to fail.

*What changed.* `mcp_server.hosted_routes()` builds the streamable-HTTP endpoint;
`main.py` grafts those routes onto the FastAPI app and drives the transport's
session manager from the app lifespan. The deployed container answers the REST
API **and** `POST /mcp` on one port and hostname, so **the service URL is the
connector URL**. Details that matter:
- **Grafted, not `mount()`ed** — a mounted sub-app only matches `/mcp/…`, so the
  exact `/mcp` pasted into a connector would answer 307.
- **Stateless sessions**, for scale-to-zero hosts that may answer two requests of
  one conversation from two instances.
- **The tools still call the API over HTTP**, now via loopback
  (`http://127.0.0.1:$PORT`), so the rate limiter and concurrency ceiling still
  apply (invariant #4). Known consequence, recorded rather than hidden: all MCP
  traffic shares the loopback address's rate-limit bucket — `20/minute` across
  all MCP callers, not each.
- **A real defect found by testing live, not in unit tests:** slowapi identifies
  a route by `endpoint.__name__`, which an ASGI *object* has not got, so the
  middleware raised before checking any limit and **every MCP request was a
  500**. `_name_endpoint_for_limiter` fixes it and a test pins it.
- **The Host check no longer blocks a real deployment.** Unset (or `*`)
  `WISEAU_MCP_ALLOWED_HOSTS` disables it; loopback-only was right for a local
  process and wrong for an endpoint meant to be reached by hostname.
- **`WISEAU_MCP_PATH`** moves the endpoint to an unguessable path — the only
  access control every MCP client can express, since none of their connector
  dialogs accept an auth header. Documented as obscurity, not authentication.
- `/ping` reports **`mcp_endpoint`**; API `0.7.0 → 0.8.0`. The image installs
  `requirements-mcp.txt` and binds `$PORT`, so Cloud Run/Render/Spaces all work
  unchanged.
- **`docs/hosting.md`** is the deliverable the user asked for: click-by-click
  Cloud Run deployment (with Render and Spaces as alternatives), cost guards,
  three ways to verify, per-client connector setup (claude.ai, Claude Code,
  ChatGPT, anything else), and a straight account of what is and is not
  protected.

*Verified.* Suite **213 → 241 pass + 7 skipped** (+28, run here). Beyond the unit
suite: a real uvicorn on a socket, driven from outside with a public-looking
`Host` header — MCP `initialize` at the exact `/mcp` (200, no redirect),
`tools/list` returning all three tools, a `ping` tool call looping back through
the REST API, a `convert_file` call converting a real PDF end-to-end, a backend
400 surfacing verbatim through the tool, `/mcp` absent from `/openapi.json`, and
`/mcp` attributed in `/metrics` (11/11 checks). Then the same server driven by the
**official MCP client SDK** — a real handshake, `tools/list`, and a tool call —
across three configurations (default path, `WISEAU_MCP_PATH=/mcp-s3cr3t`, and
`WISEAU_MCP_MOUNT=0`). CI's `docker-build` job now runs an MCP handshake against
the built container. *Not* verified: an actual **hosted** deployment, and
therefore a real LLM client (a claude.ai connector) round-tripping a tool call
against a public URL — that needs the account work `docs/hosting.md` describes.

**The previous build note stands (2026-07-30):** **The default document engine is now the fast local
parser (PyMuPDF/Mammoth), not docling — ADR-027.** One ask, taken as a deliberate
amendment to ADR-013/014 rather than a config tweak, because those ADRs made
docling the default on purpose.

*Why the reversal.* A default is what applies to every document nobody thought
about, and for the ordinary document — a born-digital PDF, a DOCX with a text
layer — PyMuPDF/Mammoth returns good Markdown in about a second where free-tier
docling costs tens of seconds to minutes, plus cold starts. ADR-014's fallback
does not soften that: waiting out `WISEAU_DOCLING_TIMEOUT` (120s) before falling
back is the *slowest* possible route to the fast parser's output. Since ADR-025
the engine is a per-request choice anyway, so fidelity no longer has to be bought
with the default.

*What changed.* (1) `WISEAU_PDF_ENGINE` defaults to **`pymupdf`**; docling is
selected per deployment (`WISEAU_PDF_ENGINE=docling`) or per request
(`engine="docling"`), with the automatic fallback unchanged in both cases. (2)
`GET /ping` now reports **`default_engine`** — "auto" resolves server-side, so a
client could no longer assume what it means; it is reported as *behaviour*
(anything but `docling` ⇒ `pymupdf`). API `0.6.0 → 0.7.0` (additive field; the
bump also marks the behaviour change). (3) The UI lists *Fastest* ahead of
*Highest fidelity*, says which is the default and when to reach for docling, and
labels *Auto* — and sizes its progress estimate — from `/ping` instead of always
assuming docling.

*Verified.* Suite **207 → 213 pass + 7 skipped** (run here). Live through a real
uvicorn with `WISEAU_DOCLING_BASE` pointed at a dead port: `/ping` reports
`default_engine: pymupdf`, a plain upload converted immediately via `pymupdf`
with **no** docling attempt (`docling.reasons: engine_not_selected`), and the
same upload with `engine=docling` attempted docling and fell back
(`fallbacks: 1`, `DoclingUnavailable`). UI driven in headless Chromium against a
stub backend: option order, the *Auto* label and estimate tracking a stub
reporting `pymupdf` (2s) vs `docling` (30s), and *Highest fidelity* still sending
`engine=docling` on the multipart upload — no page errors. *Not* verified (
unchanged): anything requiring real docling-serve or a live external URL render.

**The previous build note stands (2026-07-29):** **Phase 7 — a usability pass over the UI, plus one
real output defect.** Six items, all verified in a real browser (33/33 UI checks
against a stub backend, plus an end-to-end run against a live `uvicorn`):

1. **Inlined base64 images (ADR-024) — the defect.** A conversion came back with
   an image inlined as a base64 PNG data URI: one unreadable string tens of
   thousands of characters long, dwarfing the document's text. Two *upstream
   defaults* produce it — Mammoth's `data_uri` image handler (every DOCX picture)
   and docling-serve's `image_export_mode=embedded` (every figure). Fixed at both
   ends: the DOCX path now converts images with a handler that emits no source,
   the docling client requests `image_export_mode=placeholder`, and
   `clean_markdown` — the shared normalizer everything already flows through —
   elides the payload of any base64 data URI that still reaches it, keeping the
   media type (`data:image/png;base64,...`). Payload-only and threshold-free, so
   it stays a normalization and stays deterministic. An illustrated DOCX that
   would have carried a blob now converts to **103 characters**, verified through
   the real backend.
2. **The engine is now a per-request choice (ADR-025).** `engine`
   (`docling`/`pymupdf`/`auto`) on both convert endpoints and both MCP tools;
   `WISEAU_PDF_ENGINE` keeps its meaning as the *default*; unknown value ⇒ **400**,
   never a silent substitution. ADR-014's fallback still applies to an explicitly
   requested docling — choosing fidelity must not cost resilience. API
   `0.5.0 → 0.6.0` (additive); `/ping` advertises the accepted names.
3. **The UI can choose it, and says what it costs** — *Auto* / *Highest fidelity
   (docling — slow)* / *Fastest*, with a note that docling means tens of seconds
   to minutes on free CPU and falls back automatically.
4. **A loading indicator (ADR-026).** The API has no progress channel — a
   conversion is one blocking call — so the bar is *approximated* client-side from
   source type, file size, and engine, on a curve that reaches 95% at the estimate
   and never claims to be finished, with an elapsed timer and a "still working"
   note past 1.3× the estimate. It is labelled as an estimate, not measured.
5. **Preview/Raw viewer + favicon.** `frontend/markdown.js` is a ~200-line
   dependency-free renderer (no build step, no CDN — ADR-004 holds). Converted
   content is untrusted, so every fragment is escaped *before* any markup is added,
   link schemes are restricted, and `data:` images render as a placeholder chip —
   verified in the browser, including that an embedded `<script>` renders as text
   and does not execute. `favicon.svg` ships with the rest of `frontend/`.
6. **Title-first download.** Download opens a dialog pre-filled from the document's
   first `#` heading (first `##` if there is no `#`, source name as a last resort),
   editable, with a live filename preview and a *Confirm download*.

Suite **176 → 207 pass + 7 skipped** (the extra skip is local only: no `tesseract`
in this sandbox). *Not* verified here: a live docling conversion (still no Space —
the docling half is exercised against mocks and a loopback stub, unchanged from
before) and a live *external* URL render through the UI (this sandbox's egress
proxy, unchanged from before).

**The previous build note stands (2026-07-26, fifth session that day):** **Everything left to reach
"operational" is now account work.** An audit of what deployment actually requires
found two blockers that were *code*, not accounts, and both would have failed on
the first attempt (ADR-023):

1. **Space #1 had no Space card.** A Hugging Face Docker Space reads its
   configuration from YAML frontmatter in the Space repo's `README.md`.
   `docling/README.md` had one; `backend/README.md` did not — no `sdk: docker`,
   no `app_port: 7860`. Added, plus a deployment section covering what to push
   and how to verify the Space is live.
2. **GitHub Pages could not have served `frontend/`.** Branch publishing serves a
   repository root or `/docs` only, and `/docs` is the project documentation — so
   "activate GitHub Pages" was not a setting anyone could switch on. Added
   `.github/workflows/deploy-frontend.yml` (`upload-pages-artifact` /
   `deploy-pages`, push-to-`main` on `frontend/**` plus manual dispatch).

The workflow also removes the last commit from the deployment path: with the
`MARKDOWN_API_BASE` **repository variable** set, it rewrites that assignment in
the *uploaded* `config.js` only, so the committed default stays `localhost` and a
public repo needn't carry the deployment's URL. A non-absolute value fails the job
rather than publishing a site that silently calls localhost. Verified by extracting
the step from the YAML and running it against a copy of the real `config.js`: unset
→ committed default untouched, set → rewritten with the trailing slash stripped,
malformed → exit 1. **Neither half is proven end-to-end** — no Space and no Pages
site exists, so frontmatter and workflow are written-but-unrun. No backend code
changed this session; the suite was not re-run (deps are not installed in this
sandbox), and the numbers below are the previous session's.

**The previous build note stands:** **A code-review pass over the
backend found six defects and one security exposure; all are fixed, regression-
tested, and verified live.** API `0.4.0 → 0.5.0`. The theme is guards that read as
present but bound nothing:

1. **The default rate limits applied to nothing.** `Limiter(default_limits=...)`
   only reaches undecorated routes through `SlowAPIMiddleware`, which was never
   installed — so `/metrics` (and `/openapi.json`, `/docs`) were completely
   unlimited and `@limiter.exempt` on `/ping` was a no-op, while the decorated
   `20/min` on the convert routes kept working and hid it. tech-spec §2/§5 and
   `backend/README.md` had documented the defaults as live for three sessions.
   Verified through real uvicorn: 60× 200 then 429 on `/metrics`, 70× 200 on
   `/ping`, and a middleware-issued 429 still carrying CORS + `X-Request-ID`.
2. **The short-page repair could delete real content** (ADR-022). Its only size
   guard was a block count, but Trafilatura's bug needs an extraction under 250
   *characters* — so an 851-char document (3.4× over the threshold, i.e. one the
   bug cannot have touched) lost a legitimately repeated paragraph. Now bounded by
   the size of the *repeat* (40–250 chars), which is what the upstream rescue can
   actually produce.
3. **`monitor.py` crashed instead of reporting an error.** urllib does not wrap a
   *read* timeout in `URLError`, so it surfaced as a bare `TimeoutError`, sailed
   past `check_url`'s handler and took the whole `--watch` loop down — on the most
   likely failure of all (a slow render plus a docling cold start). Every failure
   to obtain Markdown is a `MonitorError` again.
4. **Oversized uploads were fully buffered before the 413.** The comment said
   "reject before buffering"; the code read the whole body first. Now streamed
   with the ceiling enforced per chunk.
5. **Scanned PDFs were attributed to `pymupdf`**, so `engines.ocr` was structurally
   incapable of counting a document — the OCR path was invisible in `/metrics`.
   Each parser now records what it actually ran; verified live (a scanned upload
   reports `engines: {"ocr": 1}`).
6. **The PDF round-trip test tested OCR, not PDF extraction.** Its fixture string
   was 14 characters, under the 16-char image-only threshold, so the born-digital
   page was rasterized and OCR'd — passing for the wrong reason, and failing
   outright wherever `tesseract` is absent.

Plus **ADR-021**: `/convert/url` rendered any host from inside the container, which
is an SSRF primitive on a public endpoint (`127.0.0.1`, RFC-1918,
`169.254.169.254`). Addresses are now resolved and vetted before the browser
starts → **400**, with `WISEAU_ALLOW_PRIVATE_URLS=1` for self-hosted intranet use.
Redirect-to-private and DNS rebinding stay open **by design** — they need a
network-layer egress control, and the docs say so rather than overclaiming.

Suite **147 → 176 pass + 6 skipped** (181 with the live-browser opt-in, all 5 of
which were run and passed here against real Chromium 141 + a matched driver,
including a new test proving the guard refuses a real loopback URL). One flake to
know about: `test_live_render_extracts_heading_and_body` failed once on a full
live run and then passed 8 consecutive times (3 full runs + 5 of that module
alone). Not reproduced and not diagnosed — most likely a cold Chrome start
immediately after the browserless suite. Watch it; do not assume it is fixed. Also verified
through a real uvicorn: the rate limits above, the SSRF refusals, a loopback page
converting end-to-end with the short-page repair intact (one body copy), and the
corrected engine attribution. *Not* verified here: rendering an **external** URL —
this sandbox routes egress through a proxy the headless browser is not configured
for, so Chrome gets `ERR_CONNECTION_RESET`. CI's `docker-build` job covers that
path and is unaffected by these changes.

**The earlier build note stands:** **The cross-cutting backlog's
two open code items are done.** (1) **Observability** (ADR-019): structured JSON
logging with a per-request correlation id, and `GET /metrics` (API `0.4.0`)
reporting job timings, peak concurrency, RSS, and — the point of the exercise —
**engine attribution**, so a docling outage that ADR-014 turns into a *successful*
response is finally visible as `engines.docling: 0`. (2) **Trafilatura's
duplicated body** (ADR-020): root-caused to its `recover_wild_text` rescue, which
*extends* an already-populated body, so any page under its 250-char threshold
came back doubled — repaired in `url_parser`, verified live before/after against a
real headless-Chromium render. Both verified beyond unit tests: real requests
through uvicorn, a real docling fallback (docling pointed at a dead port) and a
real docling *success* against a loopback stub — the first time the docling client
has spoken over an actual socket rather than to an injected transport. Suite:
**147 pass + 5 skipped** (151 with the live-browser opt-in, all 4 of which were
run and passed here). The earlier build note stands otherwise:
**Phase 6's code is complete; only deployment is left.** Two things landed. (1) **Direct-PDF URLs** (ADR-017):
`/convert/url` no longer returns near-empty Markdown for a link that resolves to a
PDF — Chrome's PDF-viewer DOM (or a `.pdf` path) triggers a download *from inside
the already-navigated page* (`browser.fetch_bytes`), so the session's WAF
clearance and cookies carry over, and the bytes go through `file_to_markdown`,
i.e. the same docling-first pipeline an upload gets. **Verified live** against
real headless Chromium and a loopback-served PDF (full text recovered,
reproducible; an HTML page on the same server stayed on the Trafilatura path), and
codified as two more opt-in live tests plus 20 faked-driver tests. (2) The
**docling-serve Space** (`docling/Dockerfile` + `docling/README.md`, ADR-018):
the upstream CPU image, tag- *and* digest-pinned, weights already baked in,
re-homed for HF Spaces (UID 1000, port 7860, one worker sharing one model copy,
`MAX_SYNC_WAIT` ahead of the backend's timeout). Reading docling-serve's own docs
turned up an auth mechanism ADR-015 had missed — `DOCLING_SERVE_API_KEY` is an
`X-Api-Key` header, *not* the bearer token — so the client now sends both
credentials from separate env vars, and 401/403/429 are classified as
`DoclingUnavailable` (a deployment problem) rather than "bad document". Full
suite: **106 pass + 5 skipped** (110 with the live-browser opt-in). Still open in
Phase 6: **deployment only** — the docling image has never been built (no Docker
daemon this session; the pinned digest was verified against the registry), and no
Space exists yet. The Phase 5 deployment status is unchanged.
**Overall phase:** Phases 1–4 verified end-to-end, and **Phase 5 now has its
container proven**: the Docker image builds from the committed `Dockerfile`,
Chromium **150** + ChromeDriver **150** launch inside it, and a real *external*
URL renders end-to-end and deterministically through `POST /convert/url`
(example.com → clean Markdown; a Wikipedia article → ~30 KB structured Markdown;
byte-identical SHA-256 across two runs). This closes the biggest standing
blocker — every prior session lacked a Docker daemon / direct egress — and also
retires Phase 2's last "live external-URL" caveat. CI now has a `docker-build`
job that re-proves this on every backend change. **Remaining Phase 5 work is
deployment only** (Hugging Face Space + GitHub Pages), which needs external
accounts/credentials rather than code. See ADR-011.

---

## At a glance

| Area | State | Notes |
| ---- | ----- | ----- |
| Backend API (Phase 1) | 🟢 Verified (browser-free) | Routes, CORS, rate limiting, concurrency ceiling written; app imports cleanly; `/ping`, `/convert/file` (real PDF), `/convert/url` (mocked driver) verified via `TestClient`. Rate limiting enforced on undecorated routes (`SlowAPIMiddleware`) and uploads size-checked while streaming; both verified through a real uvicorn. Both convert endpoints now take an optional **`engine`** (ADR-025) and `/ping` advertises the accepted names **and the deployment's `default_engine`** (ADR-027). Both also take **`split_chapters`** (ADR-030), returning the document as per-chapter files. A third convert route, **`POST /convert/batch`** (ADR-031), converts several uploads in one request with per-document results. A fifth route, **`POST /keywords`** (ADR-032), ranks the keywords of Markdown a conversion already produced, and a sixth, **`POST /keywords/batch`** (ADR-033), does the same for a whole batch in one request. API `v0.12.0`. |
| Scraper / extraction (Phase 2) | 🟢 Verified (incl. external URLs) | Live headless-Chrome render → Trafilatura → cleaner proven end-to-end and codified as an opt-in test; DOCX-body path covered. Fetching arbitrary **external** URLs now proven inside the Docker container (example.com, Wikipedia — deterministic across runs); ADR-011. **Direct-PDF links** now convert as documents rather than yielding the empty PDF viewer — verified live (ADR-017). **Short pages no longer come back with a duplicated body** (ADR-020), verified live before/after. |
| OCR (scanned/handwritten) | 🟢 Verified | Image-only PDF pages + image uploads OCR'd; per-page detection assembles mixed PDFs in order. Default MuPDF-Tesseract (deterministic, in the image); opt-in neural EasyOCR for handwriting. Deterministic by pinning `pymupdf4llm` legacy mode + driving MuPDF's OCR primitive directly (ADR-012). 13 tests + HTTP round-trip verified; API `v0.3.0`. |
| Frontend UI (Phase 3) | 🟢 Verified | Full static UI driven end-to-end with headless Chromium: status badge, URL + PDF + DOCX conversion, copy/download and error states (18/18 checks, ADR-008), plus the **Phase 7** surface — engine picker, approximated progress bar, Preview/Raw viewer, title-first download dialog, favicon (33/33 checks against a stub backend + a live-backend DOCX run) — and the **Phase 11** surface: multi-file selection, the shared results panel, per-document rows and the batch ZIP (32/32 checks against a *live* backend) — and the **Phase 12** surface: the post-conversion *Keywords* panel, its method chips, the JSON sidecar and *Add to Markdown*, for one document or a whole batch (26/26 + 27/27 checks against a live backend, light and dark). Still no build step and no third-party script (ADR-026). |
| Hosted MCP connector (Phase 9) | 🟢 Verified locally, not deployed | The backend serves MCP at `POST /mcp` (ADR-029), so one container's URL is also the connector URL any LLM is given. Grafted route (exact `/mcp`, no redirect), stateless sessions, loopback tool calls that keep the guards, rate-limited like any other route, `WISEAU_MCP_PATH`/`WISEAU_MCP_MOUNT`/`WISEAU_MCP_ALLOWED_HOSTS`. `/ping` reports `mcp_endpoint`; API `v0.8.0`. Verified over a real socket and with the official MCP client SDK; **never verified against a real hosted deployment or a real LLM client**. Guide: `docs/hosting.md`. |
| AI / MCP integration (Phase 4) | 🟢 Complete | MCP server (`mcp_server.py`) exposes `convert_url`/`convert_file`/`convert_batch`/`extract_keywords`/`extract_keywords_batch`/`ping` as tools — thin HTTP adapter, same contract, guards intact; verified end-to-end vs a live backend + 6 unit tests. OpenAPI operation IDs/summaries cleaned (v`0.2.0`); `docs/mcp.md` written. **Autonomous-ingestion monitor** (`monitor.py`) built + verified (16 tests + real end-to-end run) — closes Phase 4. |
| Containerization & deploy (Phase 5) | 🟡 Image proven + deploy prepared, not deployed | Image **builds and runs**: Chromium 150 launches in-container, a live external URL renders end-to-end + deterministically (ADR-011). Both deployments are now prepared in-repo — HF Space card frontmatter on `backend/README.md`, a Pages workflow for `frontend/` (ADR-023) — so what remains is account work only. Nothing deployed to Hugging Face / GitHub Pages yet. |
| Fast by default (Phase 8) | 🟢 Verified | `WISEAU_PDF_ENGINE` defaults to `pymupdf`; docling is chosen per deployment or per request, fallback unchanged. `/ping` reports `default_engine`; API `v0.7.0`. UI leads with *Fastest* and reads *Auto* off `/ping`. ADR-027; tech-spec §1/§2/§11/§14. Verified by 6 new tests, a live uvicorn run (no docling attempt by default; explicit `engine=docling` still falls back), and the UI in headless Chromium. |
| Usability (Phase 7) | 🟢 Verified | Per-request engine choice end-to-end (API + MCP + UI), the approximated loading bar, the Preview/Raw viewer, the title-first download dialog, the favicon, and the base64-image fix. ADR-024/025/026; tech-spec §14. Verified in a real browser; the docling half of the engine choice is still only exercised against mocks (no Space). |
| Bulk conversion (Phase 11) | 🟢 Verified | `POST /convert/batch` converts several uploads in one request — same per-document path as `/convert/file`, one job slot each, per-document results in send order, one bad document never costing the rest. Own guards: `5/minute`, `MAX_BATCH_FILES` (20), `MAX_BATCH_BYTES` (50 MB). Filenames from the shared `parsers/naming.py`; `convert_batch` on the MCP surface; `/metrics` counts batches. UI: multi-select and the same results panel the chapters use, with **Download all (.zip)**. Mutually exclusive with chapter splitting, enforced in three places. ADR-031; tech-spec §16. Verified by 38 tests, live runs through uvicorn (deterministic; the 400/413 refusals), the MCP tool against that backend, and 32 checks driving the real UI in headless Chromium — the downloaded ZIP validates and matches the API byte for byte. |
| Keyword extraction (Phase 12) | 🟢 Verified | `POST /keywords` ranks what an already-converted document is *about* — a **second call** over the Markdown, not a flag on conversion, because keywords are asked for after seeing the result. Four methods, different in kind: `frequency` (built in, structural, no dependency), `yake` (base requirements), `spacy` and `keybert` (opt-in via `requirements-keywords.txt`). Their scores are incomparable, so the **rankings** are fused by RRF and every keyword carries `agreement` plus each method's own rank and score. Refuses on a document too short to characterise; a named-but-uninstalled method is *skipped and reported*, never an error. `prepend_table` returns the document with a keyword table under its own title, fenced in HTML comments so it is idempotent. `extract_keywords`/`extract_keywords_batch` on the MCP surface; `/metrics` counts methods, skips and batches. **`POST /keywords/batch`** (ADR-033) does a whole batch in one request — one result per document in send order, each carrying the `.md` filename its keywords belong to (the shared `naming.py` rule, so it lines up with what `/convert/batch` returned), one job slot each, its own `5/minute` and document caps. UI: a *Keywords* button beside Copy/Download that reads *Keywords (12)* on a batch, a ranked table that follows the selected document with no further request, **Download .json** (one combined sidecar for a batch) and **Add to Markdown** (every document, so the archive carries them). ADR-032/033; tech-spec §17-18. Verified by 82 tests, live requests through uvicorn (all four methods, deterministic across runs), the whole suite passing in a venv with *neither* optional package, and 53 checks driving the real UI in headless Chromium against a live backend — including the downloaded archive and sidecar. |
| Chapter splitting (Phase 10) | 🟢 Verified | `parsers/chapters.py` splits converted Markdown into per-chapter files — contents page first, then headings, then plain-text markers, then `none`. Opt-in via `split_chapters` on both convert endpoints and both MCP tools; each chapter carries a numbered filename. UI: a chapter panel with per-chapter view/save and a browser-built ZIP (`frontend/zip.js`). `/metrics` counts splits by method. ADR-030; tech-spec §15. Verified by 41 tests, a real 26-page book PDF through a live uvicorn (lossless + deterministic), the MCP tool against that backend, and the real UI in headless Chromium (the downloaded ZIP validates and matches the API byte for byte). |
| Higher-fidelity extraction (Phase 6) | 🟡 Code complete, not deployed | docling client + engine selection with automatic fallback (ADR-014/016) — **opt-in since ADR-027, not the default**; plus **direct-PDF URL routing** (ADR-017, verified live) and the **docling Space image** `docling/Dockerfile` (ADR-018, digest-pinned but **never built**). Left: deploy Space #2 and verify against a live docling-serve. Fidelity outranks strict determinism *where it is asked for* (ADR-013 as amended by ADR-027). |
| Observability | 🟢 Verified | Structured JSON logs (one access line per request + `X-Request-ID`), `GET /metrics` with request/job timings, peak concurrency, RSS, **chapter splits by method** (ADR-030), **keyword extractions by method, skips and batches** (ADR-032/033), and **engine attribution** (docling vs the fallback parsers, with typed fallback reasons). Stdlib-only, no new runtime dep. Verified live, incl. a real docling fallback and a real docling success over a socket. ADR-019, tech-spec §12. |
| Automated tests | 🟢 Passing | **532 pass + 8 skipped** (2026-11-09, ADR-042 added 3); earlier: **513 pass + 8 skipped** in default (browserless) runs (2026-11-08, this sandbox; earlier note: the 7th skip is local only — no `tesseract` installed here). **+82 across this day's two sessions** — keyword extraction (41 in `test_keywords.py`, 17 API, 4 MCP) and then batch keyword extraction (**+20**: 16 API tests for `/keywords/batch` — order, the filename join with `/convert/batch`, per-document failures and crashes, annotating every document, the caps, the tighter rate limit, one job slot per document, the metrics — and 4 for the MCP `extract_keywords_batch` tool). **The suite also passes in a venv with neither optional keyword package installed** — only the three optional-method tests skip, which is exactly the degradation ADR-032 promises. Previously +38 (bulk conversion), +41 (chapter detection), +28 (the hosted MCP endpoint), +6 (engine defaults), +31 (base64/engine plumbing), +29 (guards, SSRF, monitor). Covers `cleaner`/PDF/**DOCX**/**OCR**/**docling client & engine selection**/**direct-PDF URL routing**/**keyword extraction**/**observability**/**fair-use guards**/**fetch-target policy**/validation, the MCP tool surface, the **autonomous-ingestion monitor**, plus the live render→extract→clean pipeline. Skips *here*: 5 opt-in live-browser (`WISEAU_LIVE_BROWSER=1` — **not run this session**; they ran and passed in the 2026-07-26 session against a version-matched Chromium 141 + driver), 1 OCR-fixture test needing Pillow, and 1 OCR round-trip needing a `tesseract` binary (installed in CI and in the image, absent from this sandbox). |
| CI/CD | 🟢 Tests + Docker build | `.github/workflows/backend-tests.yml`: a `test` job runs `pytest` (browserless) and a `docker-build` job builds the image, boots it, renders a live external URL through the container, and now also asserts the **short-page repair** on that real render, the **`/metrics` attribution**, and that request logs are structured JSON. Docker-build gap closed (ADR-011). A second workflow, `deploy-frontend.yml`, publishes `frontend/` to GitHub Pages (never run — Pages is not enabled yet; ADR-023). |
| Documentation | 🟢 Established | Brief, tech spec, roadmap, decisions, agent workflow, this file. |

Legend: 🟢 done & verified · 🟡 written but not verified · 🔴 not started/absent

---

## What exists right now

**Backend** (`backend/`)
- `main.py` — `GET /ping`, `GET /metrics`, `POST /convert/url`,
  `POST /convert/file`; permissive CORS; `slowapi` per-IP limits (decorator limits
  **plus** `SlowAPIMiddleware`, without which the defaults bind nothing);
  `asyncio.Semaphore` concurrency ceiling; upload size cap. Heavy work offloaded
  via `asyncio.to_thread`, inside a `_job_slot` wrapper that times the queue wait
  and the work without changing the guard. One structured access log line per
  request, with an `X-Request-ID` correlation id. Uploads are read in chunks with
  the size ceiling enforced mid-stream, so an oversized body is refused without
  being assembled in memory. Explicit OpenAPI operation IDs
  (`ping`/`metrics`/`convert_url`/`convert_file`) + summaries. Both convert
  routes accept an optional `engine` (`docling`/`pymupdf`/`auto`), validated here
  so an unknown name is a 400 (ADR-025); `/ping` lists the accepted names **and
  `default_engine`**, the engine `auto` resolves to on this deployment (ADR-027),
  **and `mcp_endpoint`** (ADR-029). Both convert routes also take
  **`split_chapters`** (ADR-030): with it set, the response carries the document
  split into chapters, each with a numbered filename, alongside the whole
  Markdown. **`POST /convert/batch`** (ADR-031) converts several uploads in one
  request: each document takes the same path `/convert/file` would take it
  through, one at a time and **one job slot each**, and the response carries a
  result per document in send order — with the filename to save it as, or the
  reason it failed and no filename. Its own bounds (`5/minute`,
  `MAX_BATCH_FILES`, `MAX_BATCH_BYTES`) keep a batch from being the way around
  the per-request guards, and `split_chapters` on it is a 400. **`POST /keywords`**
  (ADR-032) ranks the keywords of Markdown a conversion already produced — a
  second call rather than a flag, so changing your mind about the method set
  never re-converts; `methods`/`top_k`/`language`/`prepend_table` in, a ranked
  list with per-method evidence out, bounded by `MAX_KEYWORD_CHARS` and its own
  job slot. **`POST /keywords/batch`** (ADR-033) does the same for a whole
  batch in one request: one result per document in send order, each carrying the
  `.md` filename its keywords belong to — the shared `naming.py` rule, so it
  lines up with what `/convert/batch` returned — one job slot each, and its own
  `5/minute`, `MAX_KEYWORD_BATCH_DOCS` and `MAX_KEYWORD_BATCH_CHARS`.
  `/ping` also reports `keyword_methods` and `default_keyword_methods`.
  Also serves the
  **MCP endpoint** at
  `POST /mcp`: `mcp_server`'s streamable-HTTP route grafted onto this app (not
  mounted — a mount would 307 the exact `/mcp` a connector is given) with its
  session manager driven from the app lifespan, so one container is both the REST
  API and an LLM connector URL. Off via `WISEAU_MCP_MOUNT=0`, moved via
  `WISEAU_MCP_PATH`, and absent-with-a-warning if the optional MCP SDK is not
  installed. API `v0.8.0`.
- `observability.py` — JSON-lines log formatter + the thread-safe in-process
  metrics registry behind `/metrics`. Stdlib only; a pure side channel that
  cannot alter extracted Markdown. ADR-019.
- `mcp_server.py` — MCP tool surface (FastMCP): `convert_url`, `convert_file`,
  `convert_batch`, `ping`. Thin HTTP adapter over the backend (`WISEAU_API_BASE`, defaulting to
  `http://127.0.0.1:$PORT`); reuses the `MarkdownResponse` contract and inherits
  the rate-limit + concurrency guards. Reaches a client three ways: **hosted**
  (`hosted_routes()`, served by `main.py` — the deployment path, ADR-029),
  **stdio** (`python mcp_server.py`, for a local agent), or **its own HTTP port**
  (`--transport streamable-http`, ADR-028). Deps in `requirements-mcp.txt`, now
  also installed into the Docker image.
- `monitor.py` — autonomous-ingestion example (Phase 4): a **stdlib-only** thin
  HTTP client over `POST /convert/url` that snapshots each URL's Markdown and
  diffs fresh conversions against the last (`new`/`unchanged`/`changed`/`error`;
  content drift is a `changed`, not an error — tech-spec §7). Inherits the
  rate-limit + concurrency guards. CLI: single pass or `--watch --interval N`.
  Snapshots under `WISEAU_SNAPSHOT_DIR` (default `.wiseau-snapshots`). ADR-010.
- `parsers/browser.py` — `initialize_driver()` with selenium-stealth + hardened
  Chrome args, env-configurable Chrome/driver paths; `fetch_bytes()` downloads a
  URL *through the driver's own session* (keeps WAF clearance) and returns `None`
  rather than raising on failure.
- `parsers/url_parser.py` — vets the target address first (ADR-021: non-public
  addresses are refused with a 400 unless `WISEAU_ALLOW_PRIVATE_URLS=1`), then
  renders with headless Chrome, extracts with
  Trafilatura, falls back to markdownify, normalizes via cleaner. If the response
  is a **PDF** (viewer DOM or `.pdf` path, confirmed by `%PDF-` magic bytes), the
  bytes go to `file_to_markdown` instead — the docling-first document pipeline
  (ADR-017). Trafilatura output passes through `_drop_repeated_run`, which undoes
  the body duplication Trafilatura emits below its 250-char threshold (ADR-020),
  bounded by the size of the *repeat* rather than of the document (ADR-022).
- `parsers/file_parser.py` — engine selection (`WISEAU_PDF_ENGINE`, **default
  `pymupdf`** — ADR-027): the deterministic parsers by default — PDF via
  PyMuPDF4LLM (legacy mode) with per-page OCR of scanned pages, DOCX via Mammoth +
  markdownify, images via OCR — with docling when it is selected per deployment or
  per request, falling back to the same parsers on any failure. Each parser records
  its own engine attribution, so a scanned PDF counts as `ocr`, not `pymupdf`.
  docling is attempted only when selected **and** `WISEAU_DOCLING_BASE` is set; any
  `DoclingError` logs and falls back. `default_engine()` reports what `auto`
  resolves to, for `/ping`.
- `parsers/docling_client.py` *(Phase 6)* — thin **stdlib-`urllib`** HTTP client
  to docling-serve (`WISEAU_DOCLING_BASE`, `WISEAU_DOCLING_TIMEOUT`, and two
  independent credentials: bearer `WISEAU_DOCLING_TOKEN` for a private Space's
  gateway, `X-Api-Key` `WISEAU_DOCLING_API_KEY` for docling-serve's own guard).
  Sends document bytes as multipart, requests `md`, returns raw Markdown (caller
  cleans). Typed errors: `DoclingUnavailable`
  (down/timeout/5xx/empty/non-JSON/401/403/429) vs `DoclingBadDocument` (other
  4xx), both `DoclingError`. Injectable transport for tests; **no new runtime
  dep** (ADR-016/018).
- `parsers/ocr.py` — pluggable OCR engines: default MuPDF-Tesseract (system binary,
  deterministic), opt-in EasyOCR (neural, handwriting; `WISEAU_OCR_ENGINE=easyocr`).
- `parsers/cleaner.py` — deterministic Unicode/whitespace normalizer (keeps printed punctuation, ADR-039);
  also elides base64 data-URI payloads, keeping the media type (ADR-024).
- `parsers/chapters.py` *(Phase 10)* — chapter detection over **converted**
  Markdown, so it is engine-independent. Cascade: the document's **contents
  page** (entries parsed from dot leaders / tables / links / lists, then matched
  *forward* into the body and believed only at ≥50% coverage — the rule that
  rejects a back-of-book index), then **heading structure** (shallowest repeated
  level, unless a deeper one visibly reads as chapters), then plain-text
  **"Chapter N"** lines, then **`none`**. Returns each chapter with a title,
  level, Markdown, and a zero-padded filename; the chapters partition the
  document. Stdlib only (`re` + `difflib`), deterministic, no new dependency.
- `parsers/keywords.py` *(Phase 12)* — keyword extraction over **converted**
  Markdown (ADR-032). Four methods chosen to be *different in kind* —
  `frequency` (built in, no dependency, and the only one that reads the
  document's structure: a term in the title or a heading outweighs the same term
  in a paragraph), `yake` (statistical, base requirements), `spacy` (noun chunks
  + named entities) and `keybert` (semantic, a bounded re-ranker over the pooled
  candidates) — whose **rankings**, not scores, are fused by Reciprocal Rank
  Fusion, because a YAKE cost, a cosine and an occurrence count cannot be
  averaged. Canonical matching merges four phrasings of one idea while the
  *display* term stays as the document writes it. Also renders the result as a
  Markdown table and prepends it under the document's own opening heading, fenced
  in HTML comments so the operation is idempotent. Deterministic throughout,
  `keybert` included; `frequency` is the floor that makes the endpoint answer on
  a deployment with no optional package installed.
- `parsers/naming.py` *(Phase 11)* — the one filename rule, shared by chapter
  splitting, bulk conversion and batch keyword extraction (ADR-031/033): slug a title or an uploaded name into
  a `.md` file, dedupe a batch's repeats in upload order, and never emit a path
  component — the *uploader* chooses that string and a client writes a file under
  it. Stdlib only, deterministic.
- `Dockerfile` — Python 3.11-slim + system Chromium/chromedriver, non-root user.
- `requirements.txt` — direct dependencies **version-pinned** to verified
  releases; `requirements-dev.txt` — `pytest` + `httpx` for the suite;
  `requirements-keywords.txt` — the opt-in keyword methods (spaCy + its model,
  KeyBERT + sentence-transformers), deliberately *not* in the dev requirements so
  the suite proves the endpoint still works without them.
- `conftest.py` + `pytest.ini` — put `backend/` on `sys.path`; `tests/` dir holds
  `test_cleaner.py`, `test_file_parser.py` (incl. Phase-6 engine selection),
  `test_docling_client.py`, `test_url_parser.py` (direct-PDF routing over a faked
  driver), `test_api.py`, `test_mcp_server.py`, `test_monitor.py`, `test_ocr.py`,
  `test_ocr_engine.py`, `test_observability.py`, **`test_chapters.py`** (30
  document-shaped tests for chapter detection), **`test_keywords.py`** (41 for
  extraction, fusion, the refusals and the annotation), `test_naming.py`,
  `test_mcp_mount.py`, and the opt-in `test_browser_live.py` (also covering a
  loopback-served PDF URL) — **403 pass + 7 skipped** in browserless runs, and
  the same suite passes with neither optional keyword package installed (three
  more skips).

**CI** (`.github/`)
- `workflows/backend-tests.yml` — two jobs on any `backend/**` change:
  - `test`: installs runtime + dev deps and runs `pytest` (no browser
    provisioned; URL worker is mocked).
  - `docker-build`: builds the image from `backend/Dockerfile`, boots the
    container, asserts `/ping`, checks Chromium/ChromeDriver versions, and runs a
    live `POST /convert/url` on `https://example.com` (real headless-Chrome
    render — GitHub runners have Docker + direct egress). ADR-011.
- `workflows/deploy-frontend.yml` — publishes `frontend/` to GitHub Pages on a
  push to `main` (or manual dispatch), via `upload-pages-artifact`/`deploy-pages`.
  Branch publishing could not serve `frontend/` (it serves a repo root or `/docs`,
  and `/docs` is the documentation). If the `MARKDOWN_API_BASE` repository
  variable is set, the workflow writes it into the *uploaded* `config.js`; the
  committed default stays `localhost`. Never run — Pages is not enabled. ADR-023.

**docling converter** (`docling/`) — *written, never built*
- `Dockerfile` — `FROM ghcr.io/docling-project/docling-serve-cpu:v1.27.0@sha256:a70cd391…`
  (tag + digest pinned; weights baked in, so no boot-time model download).
  Re-homed for HF Spaces: port 7860, UID 1000, writable state under `/tmp`, one
  worker sharing one model copy, page/size caps, `DOCLING_SERVE_MAX_SYNC_WAIT=100`
  so docling's 504 precedes the backend's 120s timeout, demo UI and management
  endpoints off. The API key is **not** baked in — it is a deploy-time secret.
- `README.md` — HF Space card frontmatter + local run, deployment, and the
  ordered live-verification steps (health → fidelity → pause Space → fallback).

**Frontend** (`frontend/`)
- `index.html`, `style.css`, `app.js` — tabbed URL/file UI, drop zone, status
  badge, **engine picker** (Auto / Highest fidelity / Fastest, with docling's cost
  stated), **approximated progress bar** (client-side estimate from source type,
  file size, and engine — the API has no progress channel), **Preview/Raw**
  output views, copy, a **download dialog** pre-filled from the document's
  first `#`/`##` heading, and the **results panel** — one panel serving two
  mutually exclusive features. For **one** document (ADR-030): a *Split into
  chapters* checkbox, the chapters with filenames and what found them, per-chapter
  *View*/*Save*, and *Download all (.zip)*. For **several** (ADR-031): the picker
  and drop zone take a multi-file selection, each document is listed with the
  `.md` it saves as, failures show in place with their reason and offer nothing to
  save, and the same *Download all (.zip)* packs the batch. Selecting a second
  file disables **and unticks** the chapter checkbox and says why. Plus the
  **keywords panel** (ADR-032): a *Keywords* button beside Copy/Download, enabled
  only once Markdown exists, which extracts for whatever the output panel is
  showing and lists the terms with weight, occurrences and the methods that found
  them; method chips built from `/ping` re-extract on change; **Download .json**
  saves the API's own answer as a sidecar (no timestamp) and **Add to Markdown**
  swaps in the annotated document the same response already carried. For a
  **batch** (ADR-033) the button reads *Keywords (12)* and extracts for every
  document in one request: the table then follows the document selected in the
  list, switching with no further request, the JSON button saves **one** combined
  sidecar, and *Add to Markdown* rewrites every document so the archive and each
  row's *Save* carry their own table. Light/dark aware, no build step.
- `markdown.js` — the ~200-line dependency-free renderer behind Preview.
  Escape-first (converted content is untrusted), restricted link schemes, a
  placeholder chip for `data:` images, and **HTML comments skipped at block
  level** (a comment ends a paragraph, so the keyword block's own markers are
  never displayed) while a comment inside a code fence still renders as code.
- `zip.js` — a ~140-line dependency-free ZIP writer (stored entries, fixed
  1980 timestamp ⇒ byte-identical archives) behind *Download all (.zip)*, for a
  document's chapters and for a batch's documents alike.
- `favicon.svg` — site icon, linked from `index.html`.
- `config.js` — single per-deployment knob `MARKDOWN_API_BASE` (default
  `http://localhost:7860`).

**Docs** (`docs/` + root) — see the document map in `CLAUDE.md`.

---

## Known gaps / not yet proven

- **The batch caps are chosen, not measured.** `MAX_BATCH_FILES` (20) and
  `MAX_BATCH_BYTES` (50 MB) were picked to bound how long one caller can occupy
  the queue, and nothing has yet run a full-size batch on real hardware.
  Two things to watch once it is deployed: `/metrics`'s `batches.largest` and
  `batches.failed`, and whether a full batch outlives the host's HTTP idle
  timeout — that is the real ceiling, and it bites hardest with
  `engine=docling`, which costs tens of seconds to minutes *per document*. A
  batch through docling has never been run at all (no Space).
- **Bulk + chapters is deferred, not impossible.** The exclusion (ADR-031) is a
  product decision with an open question behind it: what an archive of twelve
  documents' chapters should look like — nested folders, flat with document
  prefixes — and what it does to the response size. It is enforced in three
  places (API 400, absent MCP parameter, UI checkbox), so lifting it is a
  deliberate act rather than something that half-works by accident.
- **Chapter detection has never met a real-world document.** The heuristics
  (ADR-030) are verified against generated PDFs and hand-written fixtures — a
  contents page with dot leaders, one rendered as a table, one of links, one that
  lost its heading, chapter openings with no markup — and against the cases that
  must *not* split (an article, a back-of-book index, a code fence, a page of
  fragments). What no session has tried is the documents this project actually
  cares about: a scanned government PDF, a multi-column report, a real book.
  `GET /metrics`'s `chapters.by_method` is the fastest read on whether `toc` is
  carrying them or everything falls through to `none`. Known limits, from the
  design rather than from a failure: a contents page worded differently from the
  body headings loses coverage and drops to the heading path; running page
  headers can match a chapter a page early; and the *marker* path only knows
  Latin-script "Chapter/Part/Appendix" vocabulary (the contents-page path is
  language-agnostic, since it matches the document's own titles).
- **No deployment** — no live Hugging Face Space, no GitHub Pages activation,
  so `MARKDOWN_API_BASE` still points at localhost. The container is *proven
  deploy-ready* (ADR-011) and both deployments are now prepared in-repo
  (ADR-023), so this is purely account work: create the Spaces, push `backend/`
  and `docling/` to them, set the secrets, set one repository variable, switch
  Pages' source to GitHub Actions. The Space card and the Pages workflow are
  themselves **unrun** — the first deploy is also their first test.
- **MCP server + monitor need a reachable backend.** By design both are HTTP
  clients, so their tools only work when a backend is running at
  `WISEAU_API_BASE`. Verified against a local `uvicorn`/stub; not yet exercised
  against a deployed Space.
- **No real LLM client has ever connected.** The hosted MCP endpoint is verified
  over a real socket and against the official MCP *client SDK* (ADR-029), which
  is as close as a sandbox gets — but a claude.ai/ChatGPT connector round-tripping
  a tool call against a public URL has never happened, because no public URL
  exists. That is the single most valuable thing the next session with an account
  can prove. Steps: `docs/hosting.md`.
- **The base64 fix is proven on the paths that exist here, not on docling.**
  The DOCX handler and `clean_markdown`'s payload elision are verified end-to-end
  (a real DOCX with a picture, through the real backend and the UI), and the
  docling request is verified to *ask* for `image_export_mode=placeholder`. What
  no session can check yet is what real docling-serve returns for that request —
  do it as part of the first live docling conversion (ADR-024).
- **The docling Space image has never been built.** `docling/Dockerfile` is
  written and its base image digest was verified against the ghcr registry API,
  but no session so far has had both a Docker daemon and the ~4.4 GB of pull
  budget it needs. The *client* half is now proven over a real socket (a loopback
  stub speaking docling-serve's response shape: endpoint, multipart body, both
  credentials, 5xx handling, plus end-to-end fallback and success through the
  running API) — but a stub is not docling. Still unproven: any conversion by
  real docling, and therefore any side-by-side fidelity comparison against the
  PyMuPDF path. Build it before trusting it (ADR-018).
- **EasyOCR engine written but not run here.** The default OCR engine
  (MuPDF-Tesseract) is fully verified. The opt-in neural engine
  (`WISEAU_OCR_ENGINE=easyocr`) is implemented and its selection/lang-mapping are
  unit-tested, but the actual EasyOCR recognition path wasn't executed in this
  sandbox (PyTorch/`easyocr` not installed). Exercise it once when deploying with
  handwriting needs.
- *Sandbox note (not a product gap):* a live external **HTTPS** render inside the
  container in *this* sandbox returns the egress gateway's TLS interstitial unless
  the gateway CA is imported into Chromium's NSS store (`~/.pki/nssdb`). This is a
  sandbox artifact only — production and GitHub-runner CI have direct egress and
  render real content with no workaround (confirmed this session).

*Resolved earlier: live external-URL fetch, Chromium-in-container launch, and the
CI Docker-build gap — all proven (ADR-011). Resolved this session: direct-PDF
URLs, which used to convert to an empty PDF-viewer shell (ADR-017).*

---

## Suggested next actions (see `docs/roadmap.md` for the full backlog)

**0. Tier 3 follow-ups (2026-11-11).** The image now ships the passes on, reader
mode is per request, and the UI offers the bundle (ADR-055).
- **Next: deploy (A below).** The structure work is invisible until it runs somewhere.
- **For more structure work, a gold set first:** a deeply nested report, a table
  that repeats its header across pages, and scanned footnotes. These need PDFs
  from the user. Then contents-page nesting and footnotes on scans.

**Phase 6 has no code left in it, the cross-cutting backlog's code items are done,
Phase 7 (the usability pass — ADR-024/025/026), Phase 8 (fast by default —
ADR-027), Phase 10 (chapter splitting — ADR-030), Phase 11 (bulk conversion —
ADR-031) and Phase 12 (keyword extraction — ADR-032, and its batch form ADR-033)
are finished and verified, and both deployments are prepared in-repo (ADR-023).**
Everything remaining in both open tracks needs something this chain of sessions
hasn't had: a Docker daemon with a few GB of pull budget, or external accounts. Once deployed, `GET /metrics` is the fastest way to check the docling
half is actually working (`engines.docling` vs `engines.pymupdf`).

**A. Phase 9 — deploy it, and connect a real LLM (`docs/hosting.md`).** This is
now the highest-value open item: everything else in the product is verified and
this is the one thing that has never been proven end-to-end.
1. Deploy `backend/` to a public host — Cloud Run is the guide's default (the
   user has Google Cloud); Render and HF Spaces are covered too. The image binds
   `$PORT`, so all three work unchanged.
2. Check `GET /ping` reports `"mcp_endpoint":"/mcp"`, then run the two
   verification steps in `hosting.md` §5 (a raw `initialize` over curl, then the
   MCP Inspector).
3. Add `https://<url>/mcp` as a custom connector in a real client and convert
   something. **Record what actually happened in this file** — the click paths in
   §9 are written from documentation, not from having done them, and are the part
   of the guide most likely to have drifted.
4. Set the cost guards in §6 before leaving it running.

**B. Phase 12 — check keyword quality against real documents, and decide about
the extras.** No code is outstanding, but two questions need real corpora rather
than fixtures. *Quality:* run `/keywords` with `methods=["all"]` over a set of
documents someone can judge, and look at where `agreement` is low — a term three
methods found and one missed is usually fine, a top-ranked term only one method
saw is the signal that a dial is wrong. The dials are `_RRF_K`, the prominence
weights in `_run_frequency`, and `_MIN_DOCUMENT_CHARS` in `parsers/keywords.py`;
a new *document shape* belongs in `tests/test_keywords.py` as a fixture, not as a
tweak. *Deployment:* decide whether `requirements-keywords.txt` goes into the
image. It should not by default — `keybert` pulls PyTorch, which is a much larger
image and tens of seconds per request on free CPU — but `spacy` alone is cheap and
adds named entities, which is the signal a statistical method misses most. If it
goes in, set `WISEAU_KEYWORD_METHODS` accordingly and watch `/metrics`'s
`keywords.by_method`. Note the batch interaction (ADR-033): `keybert` is tens of
seconds *per document*, so a twenty-document keyword batch on a deployment that
defaults to it will outlast most gateways' idle timeouts — lower
`MAX_KEYWORD_BATCH_DOCS` there rather than discovering it in production.

**C. Phase 10 — check chapter detection against real documents.** No code is
outstanding, but the heuristics have only ever seen fixtures. Split a real
scanned or government PDF with `split_chapters=true`, read `chapter_detection`,
and compare `/metrics`'s `chapters.by_method` against what those documents
actually are. The dials are `_MIN_TOC_MATCH_RATIO` and
`_MIN_MEDIAN_CHAPTER_CHARS` in `parsers/chapters.py`; a new document *shape*
belongs in `tests/test_chapters.py` as a fixture, not as a tweak. Worth pairing
with a docling conversion of the same file, since a higher-fidelity contents page
should make the `toc` path fire more often.

**B2. Phase 11 — size the batch caps against real use.** No code is outstanding.
Once there is a deployment, read `/metrics`'s `batches.largest`/`failed` and check
whether a full 20-file batch outlives the host's HTTP idle timeout — that, not
memory, is the real ceiling, and it bites hardest with `engine=docling` (tens of
seconds to minutes *per document*, and never yet run as a batch). Lower
`MAX_BATCH_FILES` if it does. The other open item is a *question*, not a task:
what an archive of several documents' chapters should look like, which is what
would let the mutual exclusion be lifted.

**D. Phase 6 — build and deploy the docling Space (ADR-015/018).**
1. **Build `docling/Dockerfile`** (`docker build -t wiseau-docling docling/`) and
   boot it: `/health` must answer, and a `POST /v1/convert/file` with
   `to_formats=md` must return `document.md_content`. This is the first real test
   of the whole docling half — the client is only proven against a mock.
2. **Deploy it as HF Space #2** (private, 16 GB CPU), set `DOCLING_SERVE_API_KEY`
   as a secret, then set `WISEAU_DOCLING_BASE` + `WISEAU_DOCLING_API_KEY`
   (+ `WISEAU_DOCLING_TOKEN` for the private-Space gateway) on Space #1.
   *Needs an external account.* Steps are in `docling/README.md`.
3. **Live verification** — note that docling is no longer the default (ADR-027),
   so ask for it by name: a table-heavy/scanned government-PDF upload with
   `engine=docling` (the UI's picker makes the comparison a two-click job: convert
   the same file as *Highest fidelity* and as *Fastest*), a direct-PDF **URL**
   through `/convert/url` with the same choice, and **fallback** (pause Space #2 → PyMuPDF still returns, with
   a `falling back` line in the log). While you are there, confirm real docling
   honours `image_export_mode=placeholder` and returns no data URIs (ADR-024).

**E. Phase 5 — the frontend half of deployment.** Nothing here needs a commit any more (ADR-023) — only accounts and
settings:
1. Deploy the backend to a Hugging Face Space (free CPU tier): create a **Docker**
   Space and push the *contents of* `backend/` to its repo root (the Space card is
   `backend/README.md`'s frontmatter). The image is proven deploy-ready (ADR-011);
   container listens on `7860`, runs as UID 1000.
2. Set **Settings → Pages → Source** to *GitHub Actions*, set the
   `MARKDOWN_API_BASE` repository variable to the Space URL, and run the **Deploy
   frontend** workflow. (Editing `frontend/config.js` still works, and is the route
   for any non-Pages host.)
3. Confirm the deployed UI talks to the deployed backend end-to-end; re-run the
   MCP + monitor checks against the Space.

---

## Session log

Newest first. One short entry per working session — what changed and what the
next instance should know.

- **2026-11-09 (fifth session) — ADR-047: table pass on in the Docker image; MuPDF OCR made
  concurrency-safe.** Image builds with CPU PyTorch and the pinned models (offline at run
  time); lean build via `TABLES=0`; CI checks both. Found and fixed concurrent scanned
  uploads failing in every image. Hand-over: `docs/handover-2026-11-09e.md`.

- **2026-11-09 (fourth session) — ADR-045 table dialect; ADR-046 opt-in Table Transformer pass.**
  Tables with real cells written as Markdown/HTML tables; TATR reads scanned
  tables into cells from Tesseract's words and refuses prose. TEDS 0.26 → 0.56 on
  set S, no word changes, +26% per scanned page. Off by default pending the
  user's decision. Hand-over: `docs/handover-2026-11-09d.md`.

- **2026-11-09 (third session) — ADR-044 text-layer boxes; set S and `structure.py` (roadmap 2.3).**
  Merged main (the user's `docs/Frontier-transcription-check.md`). Boxes for
  PyMuPDF4LLM blocks by word alignment; a 12-document structural gold set frozen
  blind; a structure scorer. First finding: the default path has no headings,
  tables or emphasis on scans, and the remote engines flatten heading levels.
  Hand-over: `docs/handover-2026-11-09c.md`.

- **2026-11-09 (second session) — Tier 2.1–2.2: the document IR (ADR-043).**
  `parsers/document.py` + `parsers/serializer.py`; every document path builds the
  IR and serializes it, byte-for-byte neutral on 15 whole PDFs, a mixed PDF and
  76 scored pages. `reading_order.order_paragraphs` and
  `tesseract_layout.groups` expose the structure their string functions
  flattened. Harness: `whole_docs.py`; `run_engines.py pymupdf` writes the IR.
  Hand-over: `docs/handover-2026-11-09b.md`.

- **2026-11-09 — Tier 1 of the OCR roadmap finished.** ADR-042 (guard counts
  plausible words; `tesseract` CLI on one thread, because under load it timed out
  and the default's output depended on the machine's load). Preprocessing ablation
  (1.2) and recogniser/table bake-off (1.3): nothing ships; Table Transformer is the
  lead for side-by-side tables but needs a prose-vs-table gate (roadmap 3.7).
  Harness: `preprocess.py`, `ml_engines.py`, `compare.py`, `rule_search.py`,
  `guard_cache.py`/`guard_eval.py`. Hand-over: `docs/handover-2026-11-09.md`.

- **2026-08-27 (second session) — Phase 12 continued: a batch's keywords in one
  request (ADR-033).** ADR-032 shipped with batch keyword extraction deliberately
  left open, because the *shape* of the answer was the part worth asking about.
  The user settled it: *"if the user is batch processing stuff they should be able
  to create keywords for every document being processed. The user should then have
  the option to prepend the keywords to their respective markdown files and/or
  download the metadata as a separate JSON."*

  **The shape follows ADR-031 deliberately**, so a client that already handles a
  batch conversion handles this one unchanged: `POST /keywords/batch` returns one
  result per document **in send order**, 200 whenever the *request* was valid,
  per-document failures inside it, and a failed entry with **no `filename`**.
  Four things a later instance should not have to re-derive:
  (1) **The filename is the join.** Each result carries the `.md` its keywords
  belong to, derived from `source` by `parsers/naming.py` — the same rule
  `/convert/batch` uses. Pass a conversion's filenames back as `source` and the
  two sets of results line up one-to-one, which is what makes both outputs a
  plain zip of two lists. There is a test that pins exactly that.
  (2) **One job slot per document, not one per batch** — holding the ceiling for
  a twenty-document run would starve every other caller (invariant #4).
  (3) **The sidecar is one file, not one per document.** A twenty-document run
  should be one click and one thing to open, every entry already names its `.md`,
  and twenty downloads is something a browser blocks anyway. The sidecars stay
  **out** of the `.zip`: that archive is the *documents*, and mixing metadata
  into it means a client unpacking Markdown has to filter.
  (4) **Chapters are untouched on purpose.** A chaptered document is one document
  split up, and "keywords for this book" is what a reader wants there, not twelve
  per-chapter rankings — so the button keeps acting on whatever the panel shows.
  The one place this bit back during the build: the keyword panel is addressed by
  results-row *index*, so a new result set has to clear it, or one document's
  keywords appear against another's text. `clearResults()` does that now.

  Bounds mirror the conversion batch: `5/minute` against `20/minute` for one
  document, `MAX_KEYWORD_BATCH_DOCS` (20), `MAX_KEYWORD_BATCH_CHARS` (8 000 000).
  Be honest about that last one — it bounds the *work*, not the memory: unlike an
  upload there is no streaming guard on a JSON body, so a deployment that cares
  should cap the request body at its proxy.

  Verified: 410 tests (0 failures, 7 skipped) — 20 new; the same suite passing
  with neither optional package installed; and **27 assertions driving the real
  UI** through the whole flow against a live backend — three PDFs converted, one
  request for all three keyword sets, switching documents without a further
  request, the table landing in *every* document, the downloaded `.zip` carrying
  three distinct tables, and the combined `keywords.json` whose filenames match
  the archive's. API `0.11.0 → 0.12.0`. Still not verified anywhere: a deployed
  instance. Still open: nothing infers `language` (the user has confirmed English
  is fine for now).

- **2026-08-27 (first session) — Phase 12: keywords, after the fact (ADR-032).** The ask: *"a
  keyword extraction methodology … as an extra option **after** the markdown was
  created"*, mixing YAKE, spaCy and KeyBERT, with weights, a JSON download, and/or
  the keywords prepended to the document as a Markdown table. **The decision worth
  not re-deriving is where it hangs.** The obvious shape was a `keywords: true`
  flag on the convert routes, mirroring `split_chapters` — and the word *after* is
  why it is wrong. Chapters must be asked for up front because the answer depends
  on the document arriving; keywords are decided on having *seen* the Markdown, so
  a flag would mean **re-converting** — up to a minute of docling on a scan —
  every time someone changed their mind about the method set. `POST /keywords`
  takes the document itself, so a second opinion costs the extraction alone, and
  it works on any Markdown, not only this engine's. **The second is how four
  extractors become one list.** Their scores are mutually incomparable (a YAKE
  *cost*, a cosine, a count, a weighted frequency); averaging or min-max
  normalizing them invents a relationship that is not there. So only the **orders**
  are combined, by Reciprocal Rank Fusion — scale-free, no tuning, and an
  unavailable method contributes nothing while the rest still rank. That is what
  makes `agreement` meaningful: every keyword says how many methods found it and
  where each placed it, which is the only honest way to present a ranking with no
  ground truth.

  Seven things a later instance should not have to re-learn:
  (1) **`frequency` is the floor.** It is built in, needs no package, and is the
  only method that reads the document's *structure* — a term in the title or a
  heading outweighs the same term in a paragraph. It is why the endpoint answers
  on the leanest deployment, and why a missing optional package can be *reported*
  rather than fatal (ADR-014's rule).
  (2) **Two failure modes are deliberately different.** A method name this build
  has never heard of is a **400** (a caller mistake, `resolve_engine`'s split); a
  name it knows but cannot run is `methods_skipped` and the others still answer.
  So a caller reads `methods_used`, never assumes — and `/ping` publishes
  `keyword_methods`/`default_keyword_methods` so the UI offers only what works.
  (3) **KeyBERT's default `CountVectorizer` was silently eating the input.** It
  lowercases the document but not the supplied vocabulary, defaults to unigrams,
  and strips English stopwords before forming n-grams — so every capitalized
  term, every phrase and every "X of Y" vanished, producing a shorter list rather
  than an error. It is now given an explicit vectorizer. **Do not simplify that
  back.**
  (4) **Its document embedding is meaned across the whole document**, because a
  sentence-transformer truncates at a few hundred tokens and the obvious call
  ranks every candidate against the report's cover page.
  (5) **Two text-preparation rules were found by driving real PDFs, not by
  tests.** A single newline is a *wrap*, not a phrase boundary — treating it as
  one reported nought occurrences for "Green Climate Fund" and kept `frequency`
  from proposing the one entity the document was about. And every block-final
  line is terminated with a full stop, because a blank line is not a sentence
  boundary to these tokenizers: a bare "Executive summary" ran into the paragraph
  below and YAKE returned "Pacific Executive summary" as a top keyword. Both are
  regression-tested; both matter most for scanned and single-font PDFs, which
  extract with no heading markup at all.
  (6) **One curated list earns its place.** A document's own section names
  ("Executive summary", "Findings", "Recommendations") get no heading
  prominence, because they head every report whatever it is about — the CI
  fixture's top keywords were "Executive summary" and "Findings" until they did
  not. They still rank on genuine repetition in the body.
  (7) **The annotation is idempotent by construction.** The table is fenced in
  `<!-- wiseau:keywords -->` markers, so prepending twice replaces the block and
  extracting from an annotated document analyses the document. It goes *under*
  the document's own opening heading, because a file whose first line is
  `## Keywords` has lost its title to a summary of itself. `markdown.js` now
  skips HTML comments at block level (and a comment ends a paragraph — without
  that the closing marker was rendered as the caption's last words).

  Verified: 390 tests (0 failures, 7 skipped) — 62 new; the same suite passing in
  a venv with **neither** optional package installed, where only the three
  optional-method tests skip; live requests through uvicorn with all four methods
  (4.7s warm, deterministic across runs, 7 of the top 10 terms agreed on by all
  four); and 26 assertions driving the real UI in headless Chromium against that
  backend, in light and dark. Not verified: nothing here has run against a
  deployed instance, and `language` is still a parameter with an `en` default —
  nothing infers it. API `0.10.0 → 0.11.0`. Left open on purpose: **bulk keyword
  extraction** — twenty documents is twenty calls against a `20/minute` limit,
  the same problem ADR-031 solved for conversion, deliberately not guessed at.

- **2026-08-06 (second session) — Phase 11: bulk upload, one archive out
  (ADR-031).** The ask: *"users may want to upload several documents at once and
  download each markdown conversion in a zip"*, with bulk and chapter splitting to
  **stay mutually exclusive for now**. **The decision worth not re-deriving is
  where the loop goes.** The frontend could have done the whole thing — pick N
  files, call `/convert/file` N times, zip the answers with ADR-030's `zip.js` —
  and that is less code. It is wrong three times over: one **rate-limit token per
  document** against a `20/minute` route means a thirty-file folder is throttled
  halfway through and the user holds a partial archive; **agents get nothing**,
  though "convert this folder" is exactly the request an agent makes; and
  **filename policy lands in the browser**, where it drifts from the chapter
  filenames the backend already produces. So `POST /convert/batch` is a backend
  endpoint — while the **ZIP stays in the browser**, because the API's job is a
  contract an agent can read, not bytes it must unpack first. Five things to know:
  (1) it is **not a new kind of conversion** — each document takes exactly the
  `/convert/file` path, one at a time, **one job slot each** rather than one for
  the run, so a big batch queues fairly instead of starving everyone for minutes;
  (2) **partial success is normal** — 200 whenever the *request* was valid, with
  per-document errors inside, and a failed entry has **no `filename`** so "write
  every item with a filename" is a complete save loop; (3) a batch is N
  conversions per token, so it has **its own bounds** (`5/minute`,
  `MAX_BATCH_FILES` 20, `MAX_BATCH_BYTES` 50 MB, read and converted one at a time)
  or it *is* the way around the fair-use guards; (4) `parsers/naming.py` now holds
  **one filename rule** for both features, and it can never emit a path component
  — the uploader picks that string; (5) the **mutual exclusion is enforced in
  three places** (API 400, no `split_chapters` on the batch MCP tool, a checkbox
  that disables *and unticks* itself), and the UI says it structurally by making
  the chapter list and the document list **the same panel**. API `0.9.0 →
  0.10.0`. Verified: **321 pass + 7 skipped** (+38), plus a live uvicorn
  (deterministic across two runs, live 400/413 refusals), the MCP tool against
  that backend, and **32/32 UI checks in headless Chromium against the real
  backend** — the downloaded ZIP passes `unzip -t` and matches the API byte for
  byte. Open: the caps are chosen rather than measured, a batch through docling
  has never run, and what bulk + chapters *should* mean is the deferred question.

- **2026-08-06 — Phase 10: one file per chapter (ADR-030).** The ask: *"a long
  PDF should be separable into its distinct chapters, saved as separate files —
  use whatever NLP or heuristics you need; if it has chapters it probably has a
  contents page too."* That last clause was the design. **The hard part is not
  splitting, it is knowing what a chapter is:** extraction flattens the very
  signals a human reads — an 18pt chapter opening becomes `###`, or `**bold**`,
  or (in a scan) a plain line identical to body text — so heading structure alone
  splits a report at its sub-sections and misses a single-font novel completely.
  A contents page, though, survives extraction as a run of "title ..... 88" lines,
  and it is the *author's own* list of chapters, which beats any structural guess.
  So `parsers/chapters.py` cascades: **contents page → headings → plain-text
  "Chapter N" markers → nothing**, over *converted* Markdown (post-cleaner), which
  makes it engine-independent — docling, PyMuPDF, Mammoth, and OCR output all
  arrive the same way. **Five decisions worth not re-deriving.** (1) Contents
  entries are matched **forward** into the body — each after the previous — and
  the block is believed only at **≥50% coverage**; that one rule is what rejects a
  **back-of-book index**, whose entries never reappear in order. (2) Exact-title
  lookup runs over *every* short line, not just headings, because a single-font
  PDF's chapter openings carry no markup at all — with fuzzy matching restricted
  to heading-like lines so it cannot run away (an index over the wide candidate
  set keeps that ~300 ms on a 30 000-line document). (3) The chapters
  **partition** the document, so a wrong boundary can misplace text but never
  lose it, and front matter (title page + contents) is its own file unless it is
  a bare title line. (4) It **refuses rather than guesses**: fragments (median
  chapter < 200 chars) come back as `none`, and `chapter_detection` always reports
  which signal fired. (5) **Opt-in** — `split_chapters` defaults to false on both
  endpoints and both MCP tools, and the two new response fields are `null` unless
  asked for, so an existing client's response is unchanged. API `0.8.0 → 0.9.0`.
  The UI gets a checkbox, a chapter panel (View / Save / *Download all (.zip)*),
  and a new **`frontend/zip.js`** — ~140 lines of ZIP writer rather than JSZip,
  because ADR-004 still says no build step and no third-party script; stored
  entries with a fixed 1980 timestamp, so the archive is byte-identical run to
  run. `/metrics` counts splits by method, since a heuristic that stops finding
  anything looks exactly like nobody asking. **Verified:** suite **282 pass + 7
  skipped** (+41, run here); a generated **26-page book PDF** through a real
  uvicorn (9 chapters via `toc`, partition lossless, byte-identical across two
  requests, `/metrics` counting it); the same file through the **MCP tool**
  against that live backend; and the **real UI against that real backend** in
  headless Chromium, where the downloaded ZIP passes `unzip -t` and every entry is
  byte-identical to the API's chapter — plus 25 UI checks against a stub. Docs:
  ADR-030, tech-spec §2/§3/§4/§12/§14 + new §15, roadmap Phase 10, `docs/mcp.md`,
  both READMEs, CLAUDE.md. **Also fixed, unrelated to the feature:** CI's
  `docker-build` job had been red on `main` since 2026-07-31. Its ADR-020
  regression check counted the literal phrase *"illustrative examples"* in the
  live render of `example.com` — and example.com **rewrote its copy**, so the
  count went to 0 and every branch failed, reporting a duplication bug when what
  had changed was somebody else's website. The check now takes the paragraph to
  count out of the *response itself*, which is what ADR-020 actually asserts (the
  body appears once, whatever the page says). *Verified by extracting the step
  from the YAML and running it against three payloads: today's real response
  (passes), a duplicated body (fails, "2 copies"), and a body-less extraction
  (fails).* **Next instance:** the heuristics are tuned on
  generated and hand-written fixtures, never on a real scanned government PDF.
  When you have one, split it and check `/metrics`'s `by_method` — if `none` is
  the usual answer, `_MIN_TOC_MATCH_RATIO` and `_MIN_MEDIAN_CHAPTER_CHARS` in
  `parsers/chapters.py` are the two dials, and the fixtures in
  `tests/test_chapters.py` are where a new document shape belongs.
- **2026-07-30 — Phase 9: one deployable service any LLM can connect to (ADR-029).**
  The ask: *"make it so any LLM can use wiseau — I think I want an MCP server with
  a hosted connector; tell me click by click, and keep it free."* The MCP tools
  already existed (Phase 4) and the previous session had given them an HTTP
  transport (**ADR-028**), so the surface was there — but only as a **second
  process on a second port**, and every free tier the user actually has (Cloud
  Run, Render, HF Spaces) serves exactly one port per service. Writing the guide
  honestly would have meant "deploy two services and wire them together", so the
  architecture moved instead of the documentation. **The backend now serves the
  MCP endpoint itself:** `mcp_server.hosted_routes()` is grafted onto the FastAPI
  app and its session manager driven from the app lifespan, so one container
  answers the REST API *and* `POST /mcp`, and **the service URL is the connector
  URL**. Four decisions inside that are worth not re-deriving: grafted rather than
  `mount()`ed (a mount only matches `/mcp/…`, so the exact URL pasted into a
  connector would 307); stateless sessions (a scale-to-zero host may answer one
  conversation from two instances); the tools still call `/convert/*` over
  **loopback HTTP**, keeping invariant #4 rather than taking an in-process
  shortcut; and the Host-header check now defaults **off** (loopback-only was
  right for a local process and wrong for an endpoint whose whole purpose is a
  public hostname — it answered 421 to every real client). Plus `WISEAU_MCP_PATH`
  for an unguessable endpoint, which is the only access control every MCP client
  can express, since none of their connector dialogs take an auth header; `/ping`
  reports `mcp_endpoint`; API `0.7.0 → 0.8.0`; the image installs
  `requirements-mcp.txt` and binds `$PORT` so Cloud Run/Render/Spaces all work
  unchanged. **One real defect, found only by testing live:** slowapi identifies a
  route by `endpoint.__name__`, which an ASGI *object* has not got — the
  middleware raised before checking any limit and **every MCP request was a
  500**. The unit suite would not have caught it; a socket did.
  **`docs/hosting.md`** is the user-facing deliverable: click-by-click Cloud Run
  (Render and Spaces as alternatives), the free-tier arithmetic and a budget
  alert, three ways to verify, per-client connector setup, and a straight section
  on what is *not* protected (the endpoint is unauthenticated; real auth means
  OAuth, which this does not do). **Verified:** suite **241 pass + 7 skipped**
  (+28, run here); a real uvicorn driven from outside over a socket with a
  public-looking Host header (11/11 — handshake at the exact `/mcp` with no
  redirect, `tools/list`, a `ping` tool looping back through the API, a
  `convert_file` converting a real PDF end-to-end, a backend 400 surfacing
  verbatim, `/mcp` absent from `/openapi.json`, `/mcp` counted in `/metrics`);
  and the same server driven by the **official MCP client SDK** across three
  configurations (default path, secret path, mount disabled). CI's `docker-build`
  job now runs an MCP handshake against the built container. Docs: ADR-029,
  `docs/hosting.md` (new), `docs/mcp.md`, tech-spec §2/§5/§8/§9, roadmap Phase 9,
  CLAUDE.md doc map, `backend/README.md`. **Next instance:** the guide has never
  been walked. Deploy it, connect a real client, and correct §9's click paths from
  what you actually saw — they are written from documentation, and vendor UIs
  move. Everything else (docling Space, Pages) is unchanged.
- **2026-07-30 — Phase 8: the fast parser is the default engine (ADR-027).**
  One ask — "use the fastest method (PyMuPDF/Mammoth) as the default rather than
  docling" — but it reverses a decision two ADRs made deliberately, so it is
  recorded as an **amendment** (ADR-027 amends ADR-013/014) rather than slipped in
  as a config change. **The argument:** a default applies to every document nobody
  thought about, and the ordinary document (born-digital PDF, DOCX with a text
  layer) converts well in ~1s locally versus tens of seconds to minutes on
  free-tier docling, cold starts on top. ADR-014's fallback does not rescue that —
  waiting out the 120s `WISEAU_DOCLING_TIMEOUT` before falling back is the
  *slowest* possible way to get the fast parser's output. And since ADR-025 the
  engine is a per-request choice, so fidelity no longer has to be bought with the
  default. **Changes:** (1) `_pdf_engine()` defaults to `pymupdf`; docling is
  selected per deployment (`WISEAU_PDF_ENGINE=docling`) or per request
  (`engine="docling"`), fallback unchanged in both. (2) New `default_engine()`,
  published by `GET /ping` as `default_engine` — "auto" resolves server-side, so
  the UI could no longer assume what it means; reported as *behaviour* (anything
  but `docling` ⇒ `pymupdf`), API `0.6.0 → 0.7.0`. (3) The UI lists *Fastest*
  before *Highest fidelity*, states which is the default and when docling is worth
  it, and both labels *Auto* and sizes the progress estimate from `/ping` rather
  than always assuming docling. **One behavioural detail worth knowing:** an
  unconfigured deployment used to record the docling skip as `not_configured`;
  it now records `engine_not_selected`, because selection is checked first.
  **Verified:** suite **213 pass + 7 skipped** (+6, run here); live through a real
  uvicorn with `WISEAU_DOCLING_BASE` pointed at a dead port — `/ping` reports
  `pymupdf`, a default upload converted instantly with no docling attempt, and the
  same upload with `engine=docling` attempted docling and fell back; and the UI
  driven in headless Chromium against a stub backend (option order, *Auto*
  label/estimate tracking a stub reporting `pymupdf` → 2s vs `docling` → 30s,
  *Highest fidelity* still sending `engine=docling`, no page errors). Docs:
  ADR-027 (+ amendment notes on ADR-013/014), CLAUDE.md (values + working rules),
  tech-spec §1/§2/§4/§5/§11/§14, project-brief, roadmap (Phase 6 note + new Phase
  8), `docs/mcp.md`, all three READMEs. **Next instance:** unchanged and still
  external — build `docling/Dockerfile`, deploy both Spaces, run the live checks
  in `docling/README.md`. Just remember docling is now opt-in: send
  `engine=docling` (or set `WISEAU_PDF_ENGINE=docling` on Space #1) when verifying
  the docling half, or you will verify the fallback by accident.
- **2026-07-29 — Phase 7: usability pass, and the base64-image defect fixed.**
  Six asks, taken as one pass over how the engine is *used*. **The defect first:**
  a conversion had inlined an image as a base64 PNG data URI — tens of thousands
  of unreadable characters around a much smaller document. Root cause was two
  upstream *defaults*, not this pipeline: Mammoth inlines every DOCX picture via
  `mammoth.images.data_uri`, and docling-serve's `image_export_mode` defaults to
  `embedded`. Fixed at the source (a DOCX image handler that emits no `src`;
  `image_export_mode=placeholder` on every docling request) **and** at the exit
  (`clean_markdown` elides any base64 data-URI payload, keeping the media type —
  the shared normalizer is where a rule like this belongs, invariant #3). It is
  payload-only and threshold-free, so nothing is removed and determinism holds
  (**ADR-024**). An illustrated DOCX now converts to 103 characters through the
  real backend. **Then the UI.** (1) The engine became a **per-request choice**
  (**ADR-025**): `engine` = `docling`/`pymupdf`/`auto` on both convert endpoints
  and both MCP tools, validated in `main.py` so an unknown name is a **400**, with
  `WISEAU_PDF_ENGINE` keeping its meaning as the default and `/ping` advertising
  the accepted names; API `0.5.0 → 0.6.0`, additive. ADR-014's fallback still
  applies when docling was asked for by name — fidelity is a preference, not a
  promise. (2) The UI offers that choice and **states what docling costs**. (3) A
  **loading bar**: the API converts in one blocking call and has no progress to
  report, so it is *approximated* client-side from source type, file size, and
  engine — an asymptotic curve (95% at the estimate, capped at 99%) with an
  elapsed timer and a "still working" note past 1.3× the estimate, labelled as an
  estimate throughout (**ADR-026**). (4) A **Preview/Raw viewer** backed by a new
  ~200-line `frontend/markdown.js` rather than a library, so the frontend keeps
  its no-build-step, no-third-party-script rule; extracted content is untrusted,
  so it escapes every fragment before adding markup, restricts link schemes, and
  renders `data:` images as a placeholder chip. (5) A **favicon**
  (`frontend/favicon.svg`). (6) **Title-first download**: a dialog pre-filled from
  the first `#` heading (first `##` if absent, source name otherwise), editable,
  with a live filename preview and *Confirm download*. **Verified**, not just
  written: suite **207 pass + 7 skipped** (+31 tests, run here), and the shipped
  UI driven with headless Chromium — 33/33 checks against a stub backend (engine
  reaching both endpoints, the bar appearing/advancing/clearing on success *and*
  error, every rendered block type, an embedded `<script>` shown as text and not
  executed, the H1 and H2 title paths, an amended title changing the saved
  filename, cancel not downloading, the favicon served) plus an end-to-end run
  against a real `uvicorn` uploading a DOCX with a picture. Docs: ADR-024/025/026,
  roadmap Phase 7, tech-spec (§2 engine box, §4 pipelines + `clean_markdown`
  guarantees, §5, §11, new §14), `docs/mcp.md`, both READMEs, CLAUDE.md.
  **Next instance:** unchanged and still external — build `docling/Dockerfile`
  when you have a Docker daemon, then deploy both Spaces and set the variables
  (see `docling/README.md`). Two things this session could not prove and left
  honest: a *real* docling conversion (so the `image_export_mode=placeholder`
  request shape is tested, but its output is not), and a live external-URL render
  through the UI (sandbox egress). When docling is live, check `GET /metrics` for
  `engines.docling` and confirm a docling conversion carries no data URIs.
- **2026-07-26 — Operational readiness: the deployment path no longer needs a commit.**
  Asked what actually remains before wiseau is operational, and audited the answer
  instead of restating it. Both open tracks were on record as "needs external
  accounts, not code" — but two of the steps *were* code, and each would have
  failed at the first attempt (**ADR-023**). **(1) Space #1 had no Space card.** A
  Hugging Face Docker Space reads its configuration from YAML frontmatter in the
  Space repo's `README.md`; `docling/README.md` had one, `backend/README.md` did
  not, so the backend Space had no `sdk: docker` and no `app_port`. Added it,
  mirroring `docling/`, plus a deployment section (push the *contents* of
  `backend/` to the Space root; which env vars matter; how to confirm it is live
  via `/ping` + `/metrics`). **(2) GitHub Pages could not have served
  `frontend/`.** Pages' branch publishing serves a repository root or `/docs`
  only, and `/docs` holds this documentation — so the roadmap's "activate GitHub
  Pages" was not a setting that exists. Added
  `.github/workflows/deploy-frontend.yml`: `configure-pages` →
  `upload-pages-artifact` (path `frontend`) → `deploy-pages`, on pushes to `main`
  touching `frontend/**` and on manual dispatch, with `pages: write` +
  `id-token: write` and a non-cancelling `pages` concurrency group (a half-published
  site is worse than a stale one). The workflow also takes the last commit out of
  the deployment path: when the `MARKDOWN_API_BASE` **repository variable** is set
  it rewrites that one assignment in the *uploaded* `config.js`, leaving the
  committed `localhost` default alone — so a public repo needn't carry the
  deployment URL, and local development is untouched. A value that isn't an
  absolute URL fails the job rather than publishing a site that silently calls
  localhost. **Verified** by pulling the step out of the YAML and running it
  against a copy of the real `config.js`: unset → file untouched, set → rewritten
  with the trailing slash stripped, malformed → exit 1; the YAML itself parses.
  **Not verified, and can't be here:** the Space card and the Pages workflow have
  never run — no HF account, no Pages site — so the first deploy is also their
  first test. No backend code changed and the suite was not re-run (its deps
  aren't installed in this sandbox); the test numbers above are the previous
  session's. Docs: ADR-023, roadmap Phase 5 (a new `[x]` for the preparation; the
  four deploy items now spell out the account steps), tech-spec §8,
  `frontend/README.md`, `frontend/config.js` header. **Next instance:** the
  remaining work is now genuinely account-only — build `docling/Dockerfile` when
  you have a Docker daemon, create both Spaces, set `DOCLING_SERVE_API_KEY` and
  the three `WISEAU_DOCLING_*` vars, then Pages source → *GitHub Actions* +
  the `MARKDOWN_API_BASE` variable. Live checks: `docling/README.md` for the
  docling half, `GET /metrics` to confirm docling is really serving conversions.
- **2026-07-26 — Observability, and the Trafilatura duplication bug root-caused.**
  With no Docker daemon and no external accounts available, took the two open
  *code* items from the cross-cutting backlog. **(1) Observability (ADR-019).**
  New `backend/observability.py`: a JSON-lines log formatter (`WISEAU_LOG_FORMAT=text`
  opts out) and a thread-safe in-process metrics registry, surfaced at a new
  `GET /metrics` (API `0.3.0 → 0.4.0`, additive). Every request now emits exactly
  one structured access line — uvicorn's own access log is switched off in the
  Dockerfile CMD so it doesn't duplicate it — carrying a correlation id that is
  also returned as `X-Request-ID`. The registry records request/job timings, the
  semaphore's queue wait and **peak in-flight** count, and process RSS, i.e. the
  numbers `MAX_CONCURRENT_JOBS` should have been tuned against instead of guessed.
  The part that actually motivated it: **engine attribution**. ADR-014 makes a
  docling outage return a *successful* response, so a dead Space is
  indistinguishable from normal operation — every conversion is now counted
  against the engine that produced it (`docling`/`pymupdf`/`mammoth`/`ocr`/
  `trafilatura`/`markdownify`), with docling's successes, fallbacks *by typed
  reason*, and skips (not selected vs not configured) counted apart. Stdlib-only
  and in-process, consistent with ADR-010/016: **no new runtime dependency**,
  nothing to scrape, aggregates only (the endpoint is public, so no URLs,
  filenames, or content). **(2) Trafilatura's duplicated body (ADR-020).** The
  standing note called it a very-small-document quirk; it is more than that. When
  Trafilatura's extraction yields under `MIN_EXTRACTED_SIZE` (250 chars),
  `extract_content` calls `recover_wild_text`, which **extends** the
  already-populated result body with every `<p>`/`<table>` in the document — so
  *any* short page whose content sits in a recognised container comes back with
  its body twice, and because Trafilatura appends comments after the body, the
  repeat isn't always a suffix. `url_parser._drop_repeated_run` now drops the
  longest exact adjacent repeat, guarded to ≤60-block documents and ≥40-char runs
  so a healthy page (and a legitimately repeated "Yes") is untouched. Rejected
  lowering `MIN_EXTRACTED_SIZE` (the same constant steers justext and
  readability-vs-extraction choices elsewhere), deduplicating in `cleaner.py`
  (shared normalizer, must stay non-lossy), and Trafilatura's `deduplicate=True`
  (a process-wide LRU cache — output would depend on what was converted before
  it). **Verified beyond the unit suite.** Fetched a version-matched chromedriver
  and ran the opt-in live-browser suite (**151 pass, 1 skip**). Drove a real
  uvicorn with real headless Chromium against a locally served short notice page:
  the same live DOM yields the body twice unrepaired and once through the
  endpoint. Then exercised the docling half over a **real socket** for the first
  time — a loopback stub speaking docling-serve's response shape returned
  `md_content` and was attributed to `docling` (and the stub confirmed the client
  really sends `POST /v1/convert/file` with `X-Api-Key`), while pointing
  `WISEAU_DOCLING_BASE` at a dead port produced the deterministic result, one
  WARNING naming `DoclingUnavailable`, and `docling.fallbacks: 1` in `/metrics`.
  Codified 41 new tests (**147 pass + 5 skipped** browserless, verified here),
  including two that drive the docling client's *real* `urllib` transport against
  a loopback stub — previously it had only ever talked to an injected transport.
  CI's `docker-build` job now also asserts the short-page repair on the real
  example.com render, the `/metrics` attribution, and that logs are structured
  JSON — all inside the built image. Docs: tech-spec (new §12, §2/§4/§5/§11),
  roadmap (both backlog items → `[x]`, plus the Phase 6 docling-vs-fallback
  metric), decisions (ADR-019, ADR-020), `backend/README.md`. **Next instance:**
  unchanged and entirely external — build `docling/Dockerfile` the moment you have
  a Docker daemon, then deploy both Spaces (Phase 5 + Phase 6) and run the live
  checks in `docling/README.md`. `GET /metrics` is now the quickest way to confirm
  a deployed docling is really serving conversions.
- **2026-07-26 — Phase 6 finished as code: direct-PDF URLs + the docling Space image.**
  Closed the two remaining code items. **(1) Direct-PDF URLs (ADR-017).** A link
  that resolves to a PDF used to render in Chrome's built-in *viewer*, whose DOM is
  a lone `<embed type="application/pdf">` with no text — so `/convert/url` returned
  near-empty Markdown that looked like a success. Now: after the render, if the DOM
  is the viewer *or* the URL path ends in `.pdf`, `browser.fetch_bytes` downloads
  the URL **from inside the already-navigated page** (`fetch()` via
  `execute_async_script`, base64 back over the bridge) so the session's cookies and
  WAF clearance carry over — a second plain HTTP client would be challenged again,
  which would fail exactly the sites that need the stealth browser. Bytes are
  accepted only if they start with `%PDF-`, then handed to `file_to_markdown`, so a
  URL-fetched PDF gets the same docling-first-with-fallback, `clean_markdown()`-ed
  treatment as an upload. A `.pdf` URL that actually serves HTML falls through to
  the normal path; an unmistakable viewer whose bytes are unreachable raises (→ 502
  telling the caller to upload instead) rather than returning the empty shell.
  **Verified live**, not just with fakes: with a version-matched Chromium 141 +
  chromedriver 141, a loopback-served PDF converted to its full text and did so
  reproducibly, while an HTML page on the same server stayed on Trafilatura — and
  the one question fakes couldn't answer (can the PDF-viewer context `fetch()` its
  own URL?) came back yes, revalidating against the browser cache (`304`) rather
  than re-downloading. Codified as 20 faked-driver tests (`tests/test_url_parser.py`)
  plus 2 new opt-in live tests. **(2) The docling Space (ADR-018).**
  `docling/Dockerfile` + `docling/README.md` (HF Space card + deploy steps): the
  upstream `docling-serve-cpu` image, **tag *and* digest pinned**, chosen over a
  from-source build because it bakes the model weights in — a from-source image
  would download them on the first request after every cold start, i.e. precisely
  the request that then blows past `WISEAU_DOCLING_TIMEOUT` and falls back. Re-homed
  for Spaces (port 7860, UID 1000, writable state under `/tmp`, no `chown -R` layer
  that would double a 4.4 GB image), sized for 2 vCPU/16 GB (one worker sharing one
  model copy — a second worker means a second model copy and an OOM kill), and
  `DOCLING_SERVE_MAX_SYNC_WAIT=100` so docling's own 504 lands *before* the
  backend's 120s client timeout, turning a slow conversion into a clean fallback.
  Reading docling-serve's docs also caught a real gap in ADR-015: its API key is an
  **`X-Api-Key`** header (`DOCLING_SERVE_API_KEY`), *not* the bearer token — two
  different layers (platform gateway vs the app). The client now sends both, from
  separate env vars (`WISEAU_DOCLING_TOKEN`, new `WISEAU_DOCLING_API_KEY`), and
  401/403/429 now classify as `DoclingUnavailable`, since a bad credential or a
  rate limit says nothing about the document and shouldn't be logged as "docling
  rejected it". Suite: **106 pass + 5 skipped** (110 with `WISEAU_LIVE_BROWSER=1`
  and a matching driver), verified here. Docs updated: tech-spec §4/§5/§8/§11,
  roadmap Phase 6 + a new backlog note (Trafilatura duplicates the body of
  one-paragraph documents — reproduced calling it directly, so it's the extractor,
  not us), decisions (ADR-017, ADR-018), `backend/README.md`. **Next instance:**
  there is no Phase 6 code left. Build `docling/Dockerfile` the moment you have a
  Docker daemon (nothing downstream of it is proven — the client has only ever
  talked to a mock), then deploy both Spaces and run the live checks in
  `docling/README.md`. Phase 5 deployment is still the other open track.
- **2026-07-26 — Phase 6 backend: docling client + engine selection (built).**
  Turned the Phase 6 plan into code. Added `backend/parsers/docling_client.py`, a
  thin HTTP client to docling-serve, and wired docling-first engine selection with
  automatic fallback into `backend/parsers/file_parser.py`. **Key decision
  (ADR-016):** the roadmap assumed an `httpx` client "already present", but `httpx`
  is only a *dev/MCP* dependency, not a backend runtime one — a hard import would
  make the whole backend fail to load if it were ever absent, against the
  "never hard-depend on docling / degrade to a working result" rule. So the client
  is **stdlib-`urllib`** (mirroring `monitor.py`, ADR-010) with an **injectable
  transport** for testing: the runtime image gains **no** new dependency
  (`requirements.txt` untouched — still no torch, no httpx). Errors are **typed** —
  `DoclingUnavailable` (down/timeout/5xx/empty/non-JSON) vs `DoclingBadDocument`
  (4xx), both `DoclingError` — so `file_parser` catches the base and falls back
  while logging which happened. Engine selection is gated on
  `WISEAU_PDF_ENGINE=docling` (default) **and** `is_configured()`
  (`WISEAU_DOCLING_BASE` set), so with **no base configured (the default)** docling
  is skipped and behaviour is byte-identical to pre-Phase-6 — the existing suite is
  unaffected. Output still flows through `clean_markdown()` (invariant #3) inside
  the unchanged `_job_semaphore` (invariant #4 — no new endpoint). Added **24 tests**
  (mocked transport, no live Space): `tests/test_docling_client.py` (18 — success,
  request shape/endpoint/multipart/`to_formats=md`, auth header, and every failure
  mode's typed error) and 6 engine-selection tests in `test_file_parser.py`
  (docling by default; skipped when unconfigured; `pymupdf` pins the local path;
  fallback on both error kinds; 415 preserved). Full suite **80 pass + 3 skipped**,
  verified here. Updated tech-spec (§4 module table already listed the client; §11
  status banner + fallback detail; §5/§8 env/topology already present), roadmap
  (Phase-6 backend + test tasks → `[x]`), decisions (ADR-016; ADR-014 status →
  implemented). **Next instance:** the rest of Phase 6 — (1) route PDF-typed
  `/convert/url` fetches to docling (needs a `browser.py`/`url_parser.py` change to
  detect a PDF response and return bytes), (2) the `docling/` docling-serve Space,
  (3) live upload + fallback verification. Phase 5 deployment (HF Space for the
  backend + GitHub Pages) is still open and is the prerequisite for the live
  end-to-end check.
- **2026-07-24 — docling integration plan (Phase 6, planning only).** Recorded a
  decision to adopt **docling** as the *default* document parser for higher-fidelity
  Markdown of complex/scanned government documents, with the existing
  PyMuPDF4LLM+OCR / Mammoth parsers kept as an **automatic fallback** for when
  docling is cold/asleep/down (critical on the free tier). Three ADRs capture the
  reasoning: **ADR-013** relaxes invariant #1 — fidelity now outranks strict
  determinism for the default path, and stochastic docling output is *intended*,
  not a bug (tech-spec §1 amended to say so, so a future instance doesn't "fix"
  it); **ADR-014** makes conversion docling-first with automatic fallback via a
  pluggable engine layer mirroring `parsers/ocr.py` (new `parsers/docling_client.py`
  thin HTTP client at `WISEAU_DOCLING_BASE`, `WISEAU_PDF_ENGINE` default `docling`);
  **ADR-015** sets a $0 topology — static UI on GitHub Pages, wiseau backend +
  headless Chrome (WAF-bypass) on HF Space #1, docling-serve on HF Space #2 (16 GB
  each; Render free's 512 MB can't host either heavy box), internal call guarded by
  `WISEAU_DOCLING_TOKEN`. **No code changed** — `docs/roadmap.md` Phase 6 lists the
  ordered build tasks (docling client + engine selection + fallback, the
  docling-serve Space, tests, deploy/verify). Key caveats on record: CPU inference
  is slow and free Spaces cold-start (fallback + warm-ping mitigate); the datacenter
  IP leaves the **WAF ceiling unchanged** (the `browser.py` stealth upgrade to
  `nodriver`/`undetected-chromedriver` is a *separate* concern, not part of Phase 6).
  **Next instance:** implement Phase 6 top-down — start with `parsers/docling_client.py`
  + the `WISEAU_PDF_ENGINE` selection/fallback in `file_parser.py` (mockable, no live
  docling needed for unit tests), then stand up the docling-serve Space and verify
  live upload + fallback. Phase 5 deployment (HF Space for the wiseau backend +
  GitHub Pages) is still open and is a prerequisite for the live end-to-end check.
- **2026-07-22 — OCR for scanned & handwritten documents.** The engine only read a
  PDF's embedded text layer, so scanned/handwritten PDFs (page images) converted to
  empty Markdown. Added OCR: per-page detection (`< 16` non-whitespace chars ⇒
  image-only) OCRs only the scanned pages and assembles the doc in page order — a
  fully digital PDF keeps the exact fast path, a fully scanned one is all-OCR, mixed
  interleaves. Also added **image uploads** (`.png/.jpg/.tif/...`, re-wrapped as a
  1-page PDF and OCR'd) as new supported input types (API `0.2.0 → 0.3.0`, additive).
  Engine is **pluggable** (`parsers/ocr.py`): default **tesseract** (MuPDF's built-in
  Tesseract via `get_textpage_ocr` — system binary only, no new Python dep,
  deterministic, strong on print) and opt-in **easyocr** (neural, handwriting;
  `WISEAU_OCR_ENGINE=easyocr` + `requirements-ocr.txt`, PyTorch kept out of the
  default image). Env knobs: `WISEAU_OCR_MODE`/`ENGINE`/`DPI`(300)/`LANG`(eng).
  **The hard part was determinism.** `pymupdf4llm` 1.28 *already* auto-OCRs when
  Tesseract is present — but two of its subsystems silently break invariant #1: its
  new **layout engine** (`use_layout(True)`, default) and its **built-in OCR** both
  accumulate cross-call process state that *non-deterministically drops content*
  (words, and even whole native-text pages) once several varied docs pass through
  one worker — reproduced outside pytest. MuPDF's own `Page.get_textpage_ocr` and
  `pymupdf4llm`'s **legacy** extractor are clean and byte-reproducible, so I pinned
  `use_layout(False)` and drive MuPDF's OCR primitive directly, bypassing both traps
  (ADR-012). Dockerfile installs `tesseract-ocr` + `tesseract-ocr-eng`; tessdata is
  **auto-discovered** (dropped an earlier hardcoded `TESSDATA_PREFIX` that could go
  stale across distros). CI `test` job now installs Tesseract so the 13 new OCR tests
  run for real, and `docker-build` OCRs a page **inside the built image** to prove
  the deployed container can. Frontend `accept=` + hint updated for images. Verified:
  full suite **65 pass + 2 skipped** here (OCR tests stable across 3 repeated runs;
  the 6 unchanged MCP tests couldn't collect in this sandbox — `mcp` won't install
  over Debian's `PyJWT` — they run in CI), plus a `TestClient` round-trip (scanned
  PDF + image → recovered text, `.txt` still 415). Updated tech-spec (§2/§4/§5 + new
  §10), roadmap, decisions (ADR-012), both READMEs. **Next instance:** unchanged —
  Phase 5 **deployment** (Hugging Face Space + GitHub Pages) is all that's left, and
  needs external accounts/credentials, not code. If deploying with heavy handwriting
  needs, enable EasyOCR (bake its weights into the image to avoid first-request
  download) and consider bumping `MAX_CONCURRENT_JOBS` down since OCR at 300 DPI is
  memory-heavy.
- **2026-07-22 — Docker image proven end-to-end + CI docker-build.** Cleared the
  blocker every prior session was stuck on: this environment had a working Docker
  daemon *and* direct egress. Built the committed `backend/Dockerfile` and verified
  the full heavy path **inside the container** — `/ping` serves `v0.2.0`, Chromium
  **150** + ChromeDriver **150** launch (matched pair from apt), and `POST
  /convert/url` renders real external URLs end-to-end: example.com → clean
  Markdown, a Wikipedia article → ~30 KB of structured Markdown (tables + links),
  and byte-identical SHA-256 across two runs (determinism holds). This also retires
  Phase 2's last "live external-URL" caveat — headless Chrome rendered arbitrary
  internet pages, not just a `data:` URL. Kept the production Dockerfile **clean**:
  the only reason the plain build failed here was the sandbox proxy CA for pip, so
  verification used a *throwaway* `Dockerfile.verify` (adds CA trust for build
  egress) plus a per-user NSS import of the egress-gateway CA (so Chromium renders
  real content instead of the gateway's TLS interstitial) — both **deleted after
  verification, not committed**. Made it a standing guarantee by adding a
  `docker-build` job to `.github/workflows/backend-tests.yml`: it builds the image,
  boots the container, checks `/ping` + Chromium/ChromeDriver versions, and does a
  live `POST /convert/url` on `https://example.com` asserting the extracted
  `Example Domain` content (GitHub runners have Docker + direct egress → no CA
  workaround needed). Updated roadmap (Phase 5 image-build + Chromium-in-container
  → `[x]`, CI Docker-build → `[x]`), flipped the cross-cutting CI item, and recorded
  ADR-011. **Next instance:** everything left is Phase 5 **deployment** — Hugging
  Face Space for the backend, then `frontend/config.js` → the Space URL and GitHub
  Pages for the frontend. That needs external accounts/credentials, not code; the
  container itself is proven deploy-ready.
- **2026-07-22 — Phase 4 autonomous ingestion (complete).** Built the last Phase 4
  item: `backend/monitor.py`, a scheduled diff-checker. It converts one or more
  URLs to Markdown and diffs each fresh conversion against the last one it saw.
  Like the MCP server, it's a **thin HTTP client** over `POST /convert/url` at
  `WISEAU_API_BASE`, so it inherits the backend's rate-limit + concurrency guards
  unchanged (invariant #4) — no in-process bypass. Deliberately **stdlib-only**
  (`urllib`/`difflib`/`hashlib`/`json`/`argparse`): no new dependency to pin, runs
  anywhere the backend is reachable. `SnapshotStore` persists last-seen Markdown
  as one JSON file per URL under `WISEAU_SNAPSHOT_DIR`; `check_url` returns a typed
  `CheckResult` — `new` (baseline saved) / `unchanged` / `changed` (deterministic,
  dateless unified diff; content drift is a **success**, not an error, per §7) /
  `error` (fetch failed → last good baseline left intact). CLI does a single pass
  (exit 0, or 1 if any check errored) or `--watch --interval N`. Added
  `tests/test_monitor.py` (16 tests: the new/unchanged/changed/error state machine,
  snapshot round-trip, diff determinism, real `urllib` request-building + error
  surfacing, bounded watch loop, CLI formatting/exit codes) — full suite now **53
  pass + 2 skipped**, verified by actually running it. Also **verified end-to-end**
  by running the CLI against a stdlib stub backend: `new` → `unchanged` →
  `changed` (printed a correct unified diff) → `error` (exit 1 when the backend was
  down). Rewrote `docs/mcp.md` §3 to document the built monitor, updated tech-spec
  §9, added a monitor section to `backend/README.md`, recorded ADR-010, and flipped
  the last Phase 4 checkbox. **Next instance:** Phase 4 is done — everything left
  is Phase 5 (Docker image build + in-container Chromium, then Hugging Face Space +
  GitHub Pages deploy), which needs a Docker daemon / direct egress this sandbox
  lacks.
- **2026-07-21 — Phase 4 MCP integration.** Exposed the engine as an agent-native
  tool surface. Added `backend/mcp_server.py` (FastMCP) with three tools —
  `convert_url`, `convert_file`, `ping` — built as a **thin HTTP adapter** over
  the running backend (`WISEAU_API_BASE`, default `:7860`), so the tools reuse the
  exact `MarkdownResponse` contract and inherit the rate-limit + concurrency
  guards unchanged (tech-spec invariant #4; ADR-009) rather than importing the
  parsers in-process. Backend error `detail` is surfaced verbatim. Refined the
  OpenAPI surface for function calling: explicit operation IDs
  (`convert_url`/`convert_file`/`ping`) + per-route summaries in `main.py`, API
  version bumped `0.1.0 → 0.2.0`. New deps isolated in `requirements-mcp.txt`
  (`mcp==1.28.1`, `httpx`); `mcp` also added to `requirements-dev.txt` so CI can
  test the adapter. Added `tests/test_mcp_server.py` (6 tests over a mocked
  `httpx` transport: contract round-trip, multipart+filename forwarding, error
  `detail` surfacing, non-JSON fallback, tool registration) — suite now **37 pass
  + 2 skipped**. **Verified end-to-end against a live `uvicorn` backend:** `ping`
  → 200, a real generated PDF through `convert_file` → correct Markdown, and a
  `.txt` upload → backend's 415 `detail` surfaced through the tool. Documented the
  whole surface in `docs/mcp.md` (tool table, config, run/stdio, Claude Desktop
  wiring, OpenAPI function-calling path); rewrote tech-spec §9; recorded ADR-009;
  flipped the three Phase 4 tasks to `[x]`. **Next instance:** the remaining
  Phase 4 item is the autonomous-ingestion diff-checker; the Docker-image build +
  live *external*-URL check still need a Docker daemon / direct egress.
- **2026-07-21 — Phase 3 frontend end-to-end verification.** Closed both open
  Phase 3 tasks by driving the *shipped* UI with headless Chromium (Playwright)
  against a live stack — `uvicorn` backend on `:7860`, the static frontend on
  `:8000`, and a throwaway fixtures server on `:8001` so the URL path renders a
  *local* article (no external egress needed here). 18/18 UI checks passed: status
  badge → `online`, URL conversion (headless-Chrome render → Trafilatura →
  cleaner), PDF **and** DOCX upload conversion, Copy (clipboard content verified) +
  "Copied!" feedback, Download → `converted.md`, plus error rendering for a backend
  415 (styled, shows the server's `detail`) and the client-side empty-URL guard.
  Backend endpoints were also smoke-tested directly via curl. Practical finding:
  the sandbox ships Chromium 141 (Playwright bundle) but only v147 chromedrivers on
  `PATH`; fetched a matching **141** chromedriver from Chrome-for-Testing and pinned
  it via `CHROMEDRIVER_PATH` — with that, the full suite runs 33/33 (the 2 opt-in
  live-browser tests now execute rather than skip). Recorded ADR-008; flipped the
  two Phase 3 roadmap tasks to `[x]`. **Next instance:** Phase 4 (MCP wrappers over
  the two convert endpoints) is the highest-value pure-code work; the Docker-image
  build + live *external*-URL check still need a Docker daemon / direct egress.
- **2026-07-21 — Live-browser verification & DOCX round-trip.** Proved the
  biggest remaining unknown: the live URL render path. With a version-matched
  Chromium + chromedriver, `url_to_markdown` launches headless Chrome, renders
  the DOM, and Trafilatura → cleaner produce clean, deterministic Markdown —
  confirmed end-to-end and codified as `backend/tests/test_browser_live.py`
  (opt-in via `WISEAU_LIVE_BROWSER=1`, self-contained `data:` URL so it needs no
  network). Learned that chromedriver must match Chrome's *major* version;
  Selenium Manager auto-fetches the matching pair (`browser.py` already honours
  `CHROME_BIN`/`CHROMEDRIVER_PATH`). Fetching arbitrary **external** URLs is
  blocked in this sandbox by its authenticated egress proxy (`ERR_CONNECTION_
  RESET`) — not a code defect; deferred to the Docker/Spaces environment. Also
  closed the DOCX gap: added real DOCX round-trip tests (dispatch, structure,
  determinism, HTTP happy-path) with in-memory `python-docx` fixtures and pinned
  `python-docx==1.2.0` in `requirements-dev.txt`. Suite now 31 pass + 2 skipped.
  Recorded ADR-007; flipped Phase 2 render/determinism tasks to `[x]`.
  **Next instance:** build the Docker image (confirm in-container Chromium launch)
  and verify a real external URL where direct egress is available.
- **2026-07-20 — Test suite, CI & dependency pinning.** Stood up the
  browser-free half of the engine as verified. Installed and resolved all deps,
  confirmed `main` imports cleanly (every parser loads). Added `backend/tests/`
  (28 tests, all passing): `test_cleaner.py` (Unicode/quote/whitespace
  normalization, determinism, idempotence), `test_file_parser.py` (extension
  dispatch, unsupported-type errors, in-memory PDF round-trip), `test_api.py`
  (`/ping`, URL validation → 422, mocked happy/failure paths, empty→400,
  unsupported→415, oversized→413, real-PDF upload, OpenAPI presence). Pinned all
  direct deps in `requirements.txt`; split test tools into `requirements-dev.txt`;
  added `conftest.py` + `pytest.ini`. Wired `.github/workflows/backend-tests.yml`
  to run `pytest` on `backend/**`. Recorded ADR-006; closed ADR-005's pinning
  follow-up. **Next instance:** the live Chromium render path is still the key
  unproven piece — build the Docker image and exercise a real URL.
- **2026-07-20 — Documentation foundation.** Established the doc set for the
  instance chain: `CLAUDE.md`, this `STATUS.md`, `docs/tech-spec.md`,
  `docs/roadmap.md`, `docs/decisions.md`, `docs/agent-workflow.md`. No code
  changed. Assessed existing scaffold as Phases 1–3 written-but-unverified.
