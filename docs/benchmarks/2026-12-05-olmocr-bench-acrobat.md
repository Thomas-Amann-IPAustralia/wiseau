# wiseau's OCR against Adobe Acrobat 26 on a public benchmark (2026-12-05)

The user asked for wiseau's OCR to be benchmarked on public standards and
compared with Adobe Acrobat's, for a demonstration of generative AI solving a
mundane problem. The benchmark is **olmOCR-Bench** (Allen Institute for AI,
2025), scored with its authors' own scorer. Acrobat 26 and wiseau were given
the same pixels. No production code changed. No paid APIs were used.

**Verdict.**
[VERDICT]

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

Both are deterministic. [DETERMINISM]

**Scoring.** `score.py` runs `olmocr.bench` (pip `olmocr==0.4.27`), so a pass
means what it means on the public leaderboard. The 95% intervals are the
scorer's own bootstrap (1,000 resamples).

## Results

| Category | Adobe Acrobat 26 | wiseau Fast | wiseau Accurate |
|---|---|---|---|
[RESULTS_TABLE]

- **Tables.** A text layer has no tables, so Acrobat scores zero by
  construction: the words are there, but not which cell they belong to.
  Fast does not rebuild tables either (a table appears on 1% of its pages).
  [ACC_TABLES_LINE]
- **Dense small print.** Fast passes 11 points more than Acrobat, outside
  both intervals. Fast does better on 28 of 62 pages, Acrobat on 11, and 23
  tie. [ACC_LTT_LINE]
- **Multi-column.** Level. The 2-point gap is inside the intervals, and page
  by page Fast does better on 38 pages, Acrobat on 28, and 165 tie.
- **Old letters.** Fast passes 18%. Acrobat was not run on them. The checks
  here are mostly exact sentences from typed and handwritten letters, which
  Tesseract does not read.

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
[CAUSES_TABLE]

Reading order alone fails about 1% of checks for every candidate. Most
failures are words not read exactly, and an eighth of the checks fail only
because a word was hyphenated at a line end.

**A quarter of the multi-column checks are not English.** 213 of the 884
checks, on 82 of the 231 pages, contain accented letters: French, Spanish,
German, Maltese and others. Both tools were set to English. On the 671
plain-ASCII checks:

| Category (ASCII checks only) | Acrobat 26 | Fast | Accurate |
|---|---|---|---|
[ASCII_TABLE]

On the accented checks, Acrobat passes 15% and Fast 21%.

**Hyphenation.** With line-end hyphenation rejoined, Fast's multi-column
score would be 63.9% (from 51.5%) and Acrobat's 61.0% (from 49.4%).
[ACC_DEHYPH]

## Examples

**Tables: the words survive, the table does not.** A Kansas wheat table
(`tables/0953927d…_pg20`) has nine districts in a 3 × 3 grid. Acrobat's
layer reads District 30 as `Jagger, 27.0, TAM 110, 20.4, 2137, Ike,
TAM 107, 11.6, 9.0, 6.3`, one per line: which variety had 9.0% is lost.
Accurate writes a Markdown table with every variety beside its share
(`| Ike | 9.0 | AgriPro Coronado | 1.4 | AgriPro Coronado | 2.6 |`). It is
not perfect: it reads District 10's 7.5 as 75 and splits two district
headings across cells. [ACC_WHEAT]

**Small print: fewer misread letters.** On an encyclopedia page
(`long_tiny_text/15d_pg1`), Acrobat passes none of 7 checks and Fast all 7.
Acrobat's first line reads `1oes. 1seue fties. houseflies. and ocher
nuisaac:e insects.` where Fast reads `toes, tsetse flies, houseflies, and
other nuisance insects,`. Fast is not perfect on the page either ("Larval
feateres").

**Columns: level overall, different by layout.** On a US patent page
(`multi_column/07c14b47…_page_9`), Acrobat's text switches between the two
columns 13 times, a few lines at a time; Fast reads column 1, then column 2.
Over the patent's three pages Fast passes 10 of 13 checks and Acrobat 1. A
French regional magazine (12 pages) goes the same way (Fast 15 of 49,
Acrobat 4).

**Where Acrobat wins: narrow newspaper columns.** On a newspaper letters page
(`long_tiny_text/20_pg18`), Fast reads two narrow columns straight across,
line by line (`Eurocrats has been My two least`), and passes none of 11
checks; Acrobat passes 8. [ACC_NEWS]

**Sideways pages.** Acrobat turned 3 of the 481 pages upright. wiseau does
not detect page orientation, and reads such a page as noise.

## Speed

[SPEED]

## Context: the public leaderboard

The benchmark's README lists GPU vision-language models on its own published
PDFs (rendered in colour at their own resolution, not our bilevel scans):

| Category | Leaderboard range (8 systems) | olmOCR v0.4.0 |
|---|---|---|
| Multi-column | 66.4 – 84.2 | 83.7 |
| Tables | 60.6 – 88.0 | 84.9 |
| Old scans | 29.3 – 50.4 | 47.7 |
| Long tiny text | 77.1 – 93.0 | 81.9 |

[PUBLISHED]

These systems are what "send the scan to an LLM" means in practice: they
are vision-language models run on a GPU or bought as an API, their output
may differ from run to run, and every page costs GPU time or a fee. wiseau runs on a CPU, gives the same output every time,
and costs nothing per page.

## What this means

[MEANING]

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
