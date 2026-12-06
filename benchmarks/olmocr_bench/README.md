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
| `renormalize.py` | Runs only the current normalizer over a committed candidate (`fast` → `fast-adr060`): what a normalizer change gives, without running the OCR again. `--check OLD NEW` verifies that shortcut on documents converted both ways. |
| `dehyphenate_probe.py` | Sized ADR-060 before it shipped: rejoins line-end hyphens in copies of the outputs (Acrobat's too) and scores them into `probes/dehyphenate/`. |
| `run_contender.py` | Runs a leaderboard contender (`marker`, `paddlevl`, `paddlevl-v1`) over the same scans, configured as the benchmark's own runners configure it, on the CPU or (`--device cuda`) a GPU. `--sample 40` takes the same seeded 40 pages a category for every contender. |
| `kaggle/` | `push_contenders.sh` and `contenders_kernel.py`: the contenders on all 579 pages on a free Kaggle T4 (see below). |
| `cpu-probe/<contender>/` | The contenders' first pages on a 4 vCPU CPU, kept for their timings: the reason the full runs use a GPU. Not scored. |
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
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py accurate acrobat26 fast fast@published
```

Name the candidates: with none, `score.py` scores every folder in `outputs/`,
and each candidate's bootstrap interval depends on which others share the run.
The scores reproduce exactly. The published intervals came from a bootstrap
that was not yet seeded (fixed 2026-12-06), so a re-run moves them by up to
0.004; runs since then are byte-identical. Later candidates are scored into
their own files with `--tag`:

```bash
backend/.venv/bin/python benchmarks/olmocr_bench/renormalize.py fast accurate --tag adr060
```

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py --tag adr060 fast-adr060 accurate-adr060
```

```bash
HF_HOME=$HOME/hf backend/.venv/bin/python benchmarks/olmocr_bench/timing.py fast accurate --per-category 10
```

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/report.py
```

The scorer imports `playwright` for its math tests. None of the categories here
has a math test, so no browser needs to be installed.

## Leaderboard contenders (Marker, PaddleOCR-VL)

Each contender gets its own environment; their pins conflict with the backend's
and with each other's:

```bash
python -m venv ~/bench-venvs/marker && ~/bench-venvs/marker/bin/pip install marker-pdf==1.10.1 six
```

```bash
python -m venv ~/bench-venvs/paddle && ~/bench-venvs/paddle/bin/pip install paddlepaddle==3.2.2 "paddleocr[doc-parser]==3.8.0"
```

PaddleOCR fetches its models from Hugging Face with `PADDLE_PDX_MODEL_SOURCE=huggingface`.
Where the proxy refuses Hugging Face's Xet storage (`cas-server.xethub.hf.co`),
`HF_HUB_DISABLE_XET=1` makes it download over plain HTTPS.

On a CPU a page takes minutes (Marker: 7 to 24 minutes a page on 4 vCPU), so the
full set runs on a free Kaggle T4. It needs a Kaggle account and API credential
(`docs/kaggle-gpu-guide.md`, Part 1):

```bash
KAGGLE_USERNAME=<user> benchmarks/olmocr_bench/kaggle/push_contenders.sh
```

```bash
KAGGLE_USERNAME=<user> benchmarks/olmocr_bench/kaggle/push_contenders.sh fetch
```

`fetch` puts each contender's pages in `outputs/<contender>/`, where `score.py`
finds them, and the kernel log and GPU memory samples in `kaggle/runs/<date>/`.
Commit them straight away, then score them beside wiseau as it now stands:

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py --tag contenders accurate-adr060 acrobat26 fast-adr060 marker paddlevl paddlevl-v1
```

If the run was cut short, score the seeded sample every contender finished:
`score.py --subset paddlevl` scores every candidate on the pages `paddlevl` has.

## Attribution

olmOCR-Bench © Allen Institute for AI, ODC-BY 1.0
(<https://huggingface.co/datasets/allenai/olmOCR-bench>, revision
`54a96a6fb6a2bd3b297e59869491db4d3625b711`). The source documents' copyright and
terms stay with their publishers.
