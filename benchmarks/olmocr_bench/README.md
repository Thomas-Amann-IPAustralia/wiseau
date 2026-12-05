# olmOCR-Bench: wiseau's OCR against Adobe Acrobat 26

Scripts and outputs behind
[`docs/benchmarks/2026-12-05-olmocr-bench-acrobat.md`](../../docs/benchmarks/2026-12-05-olmocr-bench-acrobat.md).
They run a public OCR benchmark, **olmOCR-Bench** (Allen Institute for AI, 2025,
ODC-BY), on image-only scans. wiseau's two engines and Adobe Acrobat 26 get the
same pixels, and AllenAI's own scorer marks them.

| File | What it does |
|---|---|
| `prepare.py` | Downloads the benchmark at a pinned revision. Turns each page of four categories into a 300 dpi bilevel (CCITT G4) image-only PDF, and builds the batch PDFs for Acrobat in `pdf-test/olmocr-bench/`. |
| `acrobat_manifest.json` | Maps each page of the Acrobat batches back to its benchmark file. |
| `run_wiseau.py` | Runs `fast` or `accurate` over the pages, one `file_to_markdown` call a page, and writes the scorer's file layout. `--input published` reads the benchmark's own PDFs instead. |
| `acrobat.py` | Reads Acrobat's text layer from the OCR'd batches (`pdf-test/olmocr-bench/acrobat/`) and writes one candidate file per page, after checking each page against the page it came from. |
| `score.py` | Scores every candidate with `olmocr.bench` (pip `olmocr==0.4.27`). Writes `results.json` (scores and 95% bootstrap intervals) and `tests.jsonl` (every test with each candidate's pass/fail and the scorer's reason). |
| `timing.py` | Times a seeded sample of pages per engine on a quiet machine, and checks that the Markdown is byte-identical to the main run. Writes `outputs-timing.json`. |
| `report.py` | Computes the diagnostics and the speed summary, and draws the chart. Writes `summary.json` and `docs/benchmarks/img/2026-12-05-*.png`. |
| `outputs/<candidate>/<category>/*.md` | Every candidate's output, committed so the scores can be checked again without re-running anything. `timings/` holds each run's per-page seconds. |

`data/` (the benchmark download and the image-only pages, about 250 MB) is
gitignored. `prepare.py` rebuilds it byte for byte.

## Reproduce

From the repository root, with the backend's environment set up as in
`CLAUDE.md`, plus the model passes:

```bash
backend/.venv/bin/pip install -r backend/requirements-tables.txt
```

Fetch the pinned models once (as the Docker image does) into a local cache:

```bash
cd backend && cp parsers/tables.py pinned_tables.py && cp parsers/layout.py pinned_layout.py && HF_HOME=$HOME/hf ../backend/.venv/bin/python fetch_table_models.py pinned_tables.py:2 pinned_layout.py:1; rm pinned_tables.py pinned_layout.py; cd ..
```

Download the benchmark and make the scans:

```bash
backend/.venv/bin/python benchmarks/olmocr_bench/prepare.py
```

Run wiseau (on 4 vCPU, Fast takes about 35 minutes and Accurate about 80, one at a time; a run resumes where it stopped):

```bash
backend/.venv/bin/python benchmarks/olmocr_bench/run_wiseau.py fast
```

```bash
HF_HOME=$HOME/hf HF_HUB_OFFLINE=1 backend/.venv/bin/python benchmarks/olmocr_bench/run_wiseau.py accurate
```

Turn Acrobat's OCR'd batches into candidates (see `pdf-test/olmocr-bench/README.md`
for the Acrobat steps):

```bash
backend/.venv/bin/python benchmarks/olmocr_bench/acrobat.py
```

Score, time and report. The scorer pins packages the backend does not, so it
gets its own environment:

```bash
python -m venv /tmp/benchvenv && /tmp/benchvenv/bin/pip install --no-deps olmocr==0.4.27 && /tmp/benchvenv/bin/pip install beautifulsoup4 fuzzysearch pypdf rapidfuzz tqdm numpy pillow pypdfium2 playwright matplotlib
```

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py
```

```bash
HF_HOME=$HOME/hf backend/.venv/bin/python benchmarks/olmocr_bench/timing.py fast accurate --per-category 10
```

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/report.py
```

The scorer imports `playwright` for its math tests. None of the categories here
has a math test, so no browser needs to be installed.

## Attribution

olmOCR-Bench © Allen Institute for AI, ODC-BY 1.0
(<https://huggingface.co/datasets/allenai/olmOCR-bench>, revision
`54a96a6fb6a2bd3b297e59869491db4d3625b711`). The source documents' copyright and
terms stay with their publishers.
