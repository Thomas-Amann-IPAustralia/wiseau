# olmOCR-Bench pages as scans, for Adobe Acrobat

These seven PDFs hold 579 pages of the public **olmOCR-Bench** (AllenAI, 2025).
Each page was converted to a 300 dpi black-and-white image with no text layer, so
any tool has to OCR it. wiseau is benchmarked on exactly these pixels. Built by
`benchmarks/olmocr_bench/prepare.py`. `benchmarks/olmocr_bench/acrobat_manifest.json`
maps each page back to its benchmark file.

| File | Pages | Benchmark category |
|---|---|---|
| `multi_column-1.pdf`, `-2`, `-3` | 92 + 93 + 46 | multi-column layouts (reading-order tests) |
| `tables-1.pdf`, `-2` | 146 + 42 | tables (cell-relationship tests) |
| `old_scans-1.pdf` | 98 | Library of Congress letters and typescripts |
| `long_tiny_text-1.pdf` | 62 | dense small print |

Pages are in a seeded random order, so the first file of a category is a random
sample of it.

## Acrobat steps (as for the Plant Varieties journals)

1. Open each file in Acrobat, choose **Scan & OCR → Recognize text → In this file**
   (English, the default output), and save it with `_AA-OCR` added to its name,
   e.g. `tables-1_AA-OCR.pdf`. Timing each file with a stopwatch is welcome but optional.
2. Optional, for the table and multi-column comparison: **Export PDF → Microsoft
   Word (.docx)** from each OCR'd `multi_column` and `tables` file, e.g.
   `tables-1_AA-OCR.docx`.
3. Upload the results to `pdf-test/olmocr-bench/acrobat/` on the branch
   `claude/magical-allen-ztpw83` (GitHub: *Add file → Upload files*; each file must
   be under 25 MB). Put any times in `pdf-test/olmocr-bench/acrobat/timing.txt`.

## Attribution

olmOCR-Bench © Allen Institute for AI, licensed under ODC-BY 1.0
(<https://huggingface.co/datasets/allenai/olmOCR-bench>, revision
`54a96a6fb6a2bd3b297e59869491db4d3625b711`). The source documents' own copyright
and terms remain with their publishers. Only the rendering to bilevel images is ours.
