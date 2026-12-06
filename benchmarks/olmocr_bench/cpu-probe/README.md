# The contenders on a CPU (2026-12-06)

One olmOCR-Bench page each, on the 4 vCPU / 15 GB cloud machine wiseau's own
runs used, through `run_contender.py --sample 40 --limit 2` (stopped by hand
after the first timed page). These pages are not scored; they record why the
full runs use a GPU (`../kaggle/`).

| Contender | Warm-up (model load + first page, a table page) | First timed page (multi-column) | Peak memory |
|---|---|---|---|
| Marker 1.10.1 (`force_ocr`, no LLM) | 418 s | 1,430 s (4,857 CPU-seconds) | 11.2 GB |
| PaddleOCR-VL 1.8 (PaddlePaddle 3.2.2 CPU) | 1,194 s | 326 s (332 CPU-seconds) | 9.2 GB |

For scale, wiseau on the same machine: Fast 1.7–5.3 s and Accurate 4.3–11.4 s
a page (`../outputs-timing.json`), under 2.2 GB.

Marker ran on all four CPUs; PaddleOCR-VL on about one. PaddleOCR-VL's model
download needed `HF_HUB_DISABLE_XET=1`: this machine's proxy refuses Hugging
Face's Xet storage host.
