# wiseau's OCR against Adobe Acrobat 26 on a public benchmark (2026-12-05)

The user asked for wiseau's OCR to be benchmarked on public standards and
compared with Adobe Acrobat's, for a demonstration of generative AI solving a
mundane problem. The benchmark is **olmOCR-Bench** (Allen Institute for AI,
2025), scored with its authors' own scorer. Acrobat 26 and wiseau were given
the same pixels. No production code changed. No paid APIs were used.

**Verdict.**
On the same 300 dpi black-and-white scans, wiseau does better than the
searchable PDF that Acrobat's Recognize Text makes on **tables** (Accurate
passes 40.5% of the cell checks; Acrobat's text layer has no tables and
passes none) and on **dense small print** (both wiseau engines 60.6%,
Acrobat 49.3%, intervals apart). It is **level on multi-column** pages
(Fast 51.5%, Accurate 50.4%, Acrobat 49.4%, intervals overlapping). Acrobat
is faster, turns sideways pages upright, and wins on narrow newspaper
columns, where wiseau reads straight across the gap. GPU vision-language
models on the public leaderboard score well above both, at the price of a
GPU or a per-page fee.

**Update (2026-12-06).** Since this was written, wiseau rejoins words
broken by a hyphen at a line end (ADR-060, API 0.19.0). On the same scans Fast
now passes **64.5%** of the multi-column checks (from 51.5%) and 64.5% of the
small-print checks (from 60.6%); Accurate 63.6% and 64.5%. Tables are
unchanged. See [After this write-up](#after-this-write-up-line-end-hyphens-rejoined).
The rest of this document reports the 2026-12-05 run as it was.

![Scores by category](img/2026-12-05-olmocr-bench-scores.png)

## Material and method

**The benchmark.** olmOCR-Bench (ODC-BY 1.0, revision `54a96a6`) is 1,403
single-page PDFs with 7,010 pass/fail checks, written as unit tests rather
than an edit-distance score: "this sentence is on the page", "this sentence
comes before that one", "this table cell is left of that one". Matching is
fuzzy within a stated number of character edits, Markdown syntax is ignored,
and quotes, dashes and Unicode forms are normalised. A category's score is
the share of its checks passed. Four categories match wiseau's problem:

| Category | Pages | Checks | What a check asks |
|---|---|---|---|
| Multi-column | 231 | 884 | sentence A comes before sentence B |
| Tables | 188 | 1,020 | a cell's neighbour above, below, left or right |
| Dense small print (`long_tiny_text`) | 62 | 442 | an exact sentence is present |
| Old letters (`old_scans`, Library of Congress) | 98 | 526 | present, absent and order checks |

Every page also has a baseline check (some text, no runaway repetition).
Every candidate passed it on every page, except Fast on one old letter.

**Same pixels for both tools.** Most multi-column and table pages are
born-digital, so a text-layer reader would not be doing OCR at all.
`prepare.py` therefore renders every page at 300 dpi in greyscale, binarises
it with Otsu's threshold and stores it as a CCITT G4 image with no text
layer: a 300 dpi black-and-white office scan, the format of the user's own
scanned journals. Old letters stored at 96 dpi are first rescaled to an
11-inch long side, so 300 dpi is a real scan's resolution rather than a 3×
upsampling.

**Adobe Acrobat (64-bit) 26.** The user ran Scan & OCR → Recognize text
(English, default output) on six batch PDFs (481 pages) on an i7-1185G7
laptop, timed each with a stopwatch, and uploaded them to
`pdf-test/olmocr-bench/acrobat/`. The old-letters batch, mostly handwriting,
was not run. `acrobat.py` reads Acrobat's hidden text layer as stored
(`page.get_text()`), as the 2026-11-12 comparison did, and checks every page
against the page it came from. Acrobat deskews, resamples and turns sideways
pages upright, so the check allows 6% of aspect drift either way up.

**wiseau.** `run_wiseau.py` makes one `file_to_markdown` call per page, as
the API does:
- **Fast** — `engine="fast"` (ADR-059): Tesseract with its own layout
  analysis, no models.
- **Accurate** — the Docker image's default scan path: Tesseract with the
  column reading order, Table Transformer tables (ADR-046) and PP-DocLayoutV3
  layout regions (ADR-048), structure recovery on.

Both are deterministic. `timing.py` ran a seeded sample of 10 pages per category again
for each engine, one page at a time: every page's Markdown was byte-identical
to the main run's, 80 of 80.

**Scoring.** `score.py` runs `olmocr.bench` (pip `olmocr==0.4.27`), so a pass
means what it means on the public leaderboard. The 95% intervals are the
scorer's own bootstrap (1,000 resamples).

## Results

| Category | Adobe Acrobat 26 | wiseau Fast | wiseau Accurate |
|---|---|---|---|
| Multi-column (884 checks) | 49.4 [46.2, 52.6] | 51.5 [48.0, 54.6] | 50.4 [47.2, 53.8] |
| Tables (1,020) | 0.0 | 0.3 [0.0, 0.7] | **40.5** [37.5, 43.5] |
| Dense small print (442) | 49.3 [44.6, 54.1] | **60.6** [56.1, 64.9] | **60.6** [55.9, 65.4] |
| Old letters (526) | not run | 18.1 [14.8, 21.7] | 18.1 [14.8, 21.7] |
| Mean of the three shared categories | 32.9 | 37.5 | 50.5 |

Percent of checks passed, with the 95% interval; bold marks a lead outside
the intervals. The mean weights the three categories Acrobat ran equally,
so tables count for a third of it.

- **Tables.** A text layer has no tables, so Acrobat scores zero by
  construction: the words are there, but not which cell they belong to.
  Fast does not rebuild tables either (a table appears on 1% of its pages).
  Accurate passes 40.5%: the Table Transformer model finds the grid and
  wiseau writes a Markdown table, which appears on 121 of the 188 pages. It
  passes every check on 30 pages and none on 77, and does better than
  Acrobat on 111 pages. It never does worse, because Acrobat passes nothing.
- **Dense small print.** Fast passes 11 points more than Acrobat, outside
  both intervals. Fast does better on 28 of 62 pages, Acrobat on 11, and 23
  tie. Accurate scores the same 60.6%: its Markdown differs in headings and
  structure, but it passes the same checks on all but 2 of the 442, one
  each way, and wins and loses the same number of pages against Acrobat.
- **Multi-column.** Level. The 1- and 2-point gaps are inside the
  intervals. Page by page, Fast does better than Acrobat on 38 pages and
  worse on 28 (165 tie); Accurate does better on 39 and worse on 34 (158
  tie).
- **Old letters.** Both wiseau engines pass 18%. Acrobat was not run on
  them. The checks here are mostly exact sentences from typed and
  handwritten letters, and Tesseract does not read handwriting.

## What the scores hide

These are diagnostics. None is the benchmark's score.

**Why multi-column checks fail.** A failed order check was put in the first
of these that applies: a sentence was misread (a word in it is not in the
output at all); it was split by layout (every word was read, but not in one
run, as when columns interleave mid-sentence); it was broken by
hyphenation (it is found once words broken at a line end are rejoined); or
both sentences were found in the wrong order.

| Candidate | Passed | Misread | Hyphenation | Split by layout | Wrong order |
|---|---|---|---|---|---|
| Adobe Acrobat 26 | 49.4 | 31.1 | 11.8 | 6.7 | 1.0 |
| wiseau Fast | 51.5 | 28.1 | 12.6 | 7.1 | 0.8 |
| wiseau Accurate | 50.4 | 28.3 | 12.8 | 7.6 | 0.9 |

Percent of the 884 multi-column checks; each row adds up to 100, give or
take rounding.

Reading order alone fails about 1% of checks for every candidate. Most
failures are words not read exactly, and an eighth of the checks fail only
because a word was hyphenated at a line end.

**A quarter of the multi-column checks are not English.** 213 of the 884
checks, on 82 of the 231 pages, contain accented letters: French, Spanish,
German, Maltese and others. Both tools were set to English. On the 671
plain-ASCII checks:

| Category (ASCII checks only) | Acrobat 26 | Fast | Accurate |
|---|---|---|---|
| Multi-column (671 checks) | 60.4 | 61.1 | 59.6 |
| Tables (943) | 0.0 | 0.3 | **43.6** |
| Dense small print (429) | 50.6 | **61.3** | **61.3** |

On the 213 accented checks, Acrobat passes 15%, Fast 21% and Accurate 22%.

**Hyphenation.** With line-end hyphenation rejoined, Fast's multi-column
score would be 63.9% (from 51.5%) and Acrobat's 61.0% (from 49.4%).
Accurate's would be 63.0% (from 50.4%).

## Examples

**Tables: the words survive, the table does not.** A Kansas wheat table
(`tables/0953927d…_pg20`) has nine districts in a 3 × 3 grid. Acrobat's
layer reads District 30 as `Jagger, 27.0, TAM 110, 20.4, 2137, Ike,
TAM 107, 11.6, 9.0, 6.3`, one per line: which variety had 9.0% is lost.
Accurate writes a Markdown table with every variety beside its share
(`| Ike | 9.0 | AgriPro Coronado | 1.4 | AgriPro Coronado | 2.6 |`). It is
not perfect: it reads District 10's 7.5 as 75 and splits two district
headings across cells. On this page Accurate passes 13 of the 14 cell
checks; Acrobat and Fast pass none.

**Small print: fewer misread letters.** On an encyclopedia page
(`long_tiny_text/15d_pg1`), Acrobat passes none of 7 checks, and Fast and Accurate all 7.
Acrobat's first line reads `1oes. 1seue fties. houseflies. and ocher
nuisaac:e insects.` where Fast reads `toes, tsetse flies, houseflies, and
other nuisance insects,`. Fast is not perfect on the page either ("Larval
feateres").

**Columns: level overall, different by layout.** On a US patent page
(`multi_column/07c14b47…_page_9`), Acrobat's text switches between the two
columns 13 times, a few lines at a time; Fast reads column 1, then column 2.
Over the patent's three pages Fast and Accurate each pass 10 of 13 checks
and Acrobat 1. A
French regional magazine (12 pages) goes the same way (Fast 15 of 49,
Acrobat 4).

**Where Acrobat wins: narrow newspaper columns.** On a newspaper letters page
(`long_tiny_text/20_pg18`), Fast reads two narrow columns straight across,
line by line (`Eurocrats has been My two least`), and passes none of 11
checks; Acrobat passes 8. Accurate, which uses the same Tesseract layout analysis for its text,
stitches the same lines and passes 1.

**Sideways pages.** Acrobat turned 3 of the 481 pages upright. wiseau does
not detect page orientation, and reads such a page as noise.

## Speed

Seconds per page (mean):

| Category | Adobe Acrobat 26 | wiseau Fast | wiseau Accurate |
|---|---|---|---|
| Multi-column | **1.29** | 3.47 | 8.99 |
| Tables | **1.92** | 3.19 | 7.65 |
| Dense small print | **2.60** | 5.31 | 11.40 |
| Old letters | not run | 1.68 | 4.27 |

Acrobat's figures are the user's stopwatch time for each batch, divided by
its pages, on an i7-1185G7 laptop (4 cores, 8 threads, 32 GB). wiseau's come
from `timing.py`: 10 seeded pages per category, one page at a time, in a warm
process, on a 4 vCPU cloud machine; peak memory was 0.55 GB for Fast and
2.4 GB for Accurate. The machines differ, so the ratios are rough: Acrobat is
about 2–3 times as fast as Fast and 4–7 times as fast as Accurate. That
matches the 2026-11-12 comparison on the user's own scans (Acrobat 2.1–2.3 s
a page, Fast 2.9–3.1, Accurate 7.8–8.5). The main runs, which ran the engines
side by side, are slower and are not used here.

## Context: the public leaderboard

The benchmark's README lists GPU vision-language models on its own published
PDFs (rendered in colour at their own resolution, not our bilevel scans):

| Category | Leaderboard range (8 systems) | olmOCR v0.4.0 |
|---|---|---|
| Multi-column | 66.4 – 84.2 | 83.7 |
| Tables | 60.6 – 88.0 | 84.9 |
| Old scans | 29.3 – 50.4 | 47.7 |
| Long tiny text | 77.1 – 93.0 | 81.9 |

These numbers are not comparable with ours: the leaderboard systems read
the original PDFs, in colour, and most multi-column and table pages are
born-digital. For context only, Fast was also run on the published PDFs
(`fast@published`: born-digital pages go through the text layer, scanned ones
through OCR). It passes 62.3% on multi-column, 22.6% on tables, 21.7% on old
scans and 50.4% on long tiny text. Two things hold that run back and were
not investigated further: wiseau keeps a born-digital page's links as
Markdown `[text](url)`, which breaks an exact-sentence check that runs
through a link, and 15 pages (10 multi-column, 4 tables, 1 old letter) came
back with no text and failed the baseline check.

These systems are what "send the scan to an LLM" means in practice: they
are vision-language models run on a GPU or bought as an API, their output
may differ from run to run, and every page costs GPU time or a fee. wiseau runs on a CPU, gives the same output every time,
and costs nothing per page.

## What this means

For the problem wiseau exists to solve, turning scanned government and
journal PDFs into Markdown that a person or an LLM can use without a second
conversion, the benchmark says this:

- **If a document has tables, Acrobat's searchable PDF is the wrong
  starting point.** The words survive but the table does not, and an LLM
  asked to rebuild it from the text would be guessing which number belongs
  to which row. wiseau Accurate keeps two in five cell relationships on a
  hard public set, and 13 of 14 on the wheat table.
- **On dense print, wiseau reads more words exactly**, by 11 points.
- **On columns, neither tool is reliably better; the layout decides.** Both
  lose most checks to misread and hyphenated words rather than to order.
  That gives wiseau two cheap next steps: rejoin words hyphenated at a line
  end in the normaliser, and choose the OCR language per page.
- **Narrow newspaper columns and sideways pages are wiseau's clearest
  losses**, and the next layout work: split columns at a printed rule, and
  detect page orientation.
- **GPU vision-language models still score higher.** wiseau's case is not
  that it beats them, but that it is free, local and gives the same output
  every time.

## After this write-up: line-end hyphens rejoined

The cheapest gap above, words split by a hyphen at a line end, was closed the
next day (ADR-060). The normalizer rejoins such a word. Real compounds keep
their hyphen: the document's own spelling decides first, then the word list
inside Tesseract's English model, which wiseau already installs.

The OCR is unchanged, so the committed pages were put through the new
normalizer (`renormalize.py`). That shortcut was checked against full
conversions of the 15 test PDFs. The new pages are scored in `results-adr060.json`.

| Category | Fast before → after | Accurate before → after |
|---|---|---|
| Multi-column (884) | 51.5 → **64.5** | 50.4 → **63.6** |
| Dense small print (442) | 60.6 → **64.5** | 60.6 → **64.5** |
| Old scans (526) | 18.1 → 19.0 | 18.1 → 19.0 |
| Tables (1,020) | 0.3 → 0.3 | 40.5 → 40.5 |

Fast gains 137 checks and Accurate 138; neither loses a check it passed
before. Acrobat's text layer, put through the same rule
(`dehyphenate_probe.py`), would rise from 49.4 to 61.4 on multi-column. The
rule is not tuned to wiseau's output.

## Not done

- Acrobat's **Export to Word**, which can rebuild tables, was not measured.
  The comparison is of the searchable PDF that Recognize Text produces.
- The **old letters** were not run through Acrobat.
- The machines differ: Acrobat ran on the user's laptop, wiseau on a 4 vCPU
  cloud machine.
- Both tools were run in English only. The benchmark's non-English pages
  measure that setting, not either tool's best.
- The olmOCR-Bench checks were drafted partly by LLMs and reviewed by
  people. Any wrong check costs every candidate the same.

## Reproduce

See [`benchmarks/olmocr_bench/README.md`](../../benchmarks/olmocr_bench/README.md).
Every candidate's Markdown is committed under
`benchmarks/olmocr_bench/outputs/`, so the scores can be checked again
without re-running any engine:

```bash
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py
/tmp/benchvenv/bin/python benchmarks/olmocr_bench/report.py
```
