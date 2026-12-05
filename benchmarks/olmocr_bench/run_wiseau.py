"""Run wiseau over the olmOCR-Bench pages and write the benchmark's candidate layout.

Each page is one `file_to_markdown` call, as the API makes it, in one warm process
per engine (a one-page warm-up first, so model loading is not counted). Engines
are exactly those of `benchmarks/bakeoff/acrobat_timing.py`:

  fast       engine="fast" (ADR-059): Tesseract psm 3, the cheap guard, no models
  accurate   engine="pymupdf" with the Docker image's passes: Table Transformer
             tables, PP-DocLayoutV3 layout, structure recovery (the default path)

Inputs (`--input`):
  image-only   data/image_only/<cat>/<name>.pdf, the 300 dpi bilevel scans that
               Acrobat is also given (prepare.py). This is the OCR comparison.
  published    data/bench/pdfs/<cat>/<name>.pdf, the benchmark's own files. Born-
               digital pages are read from their text layer (no OCR), as Marker
               or MinerU read them on the public leaderboard.

Writes outputs/<engine>[@published]/<cat>/<name>_pg1_repeat1.md (the file name the
official scorer expects) and timings/<cat>.json beside them (seconds and CPU
seconds per page), so runs over different categories can go side by side. Pages
already written are skipped, so a run can be resumed.

  python benchmarks/olmocr_bench/run_wiseau.py fast
  python benchmarks/olmocr_bench/run_wiseau.py accurate --input published
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DATA = HERE / "data"
OUT = HERE / "outputs"
CATEGORIES = ("multi_column", "tables", "old_scans", "long_tiny_text")
ENGINES = {
    "fast": ("fast", {"WISEAU_STRUCTURE": "all"}),
    "accurate": ("pymupdf", {"WISEAU_TABLES": "tatr", "WISEAU_LAYOUT": "ppdl", "WISEAU_STRUCTURE": "all",
                             "WISEAU_TABLE_THREADS": "1", "WISEAU_LAYOUT_THREADS": "1"}),
}


def _cpu() -> float:
    own = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + kids.ru_utime + kids.ru_stime


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("engine", choices=sorted(ENGINES))
    ap.add_argument("--input", choices=("image-only", "published"), default="image-only")
    ap.add_argument("--categories", nargs="*", default=list(CATEGORIES))
    ap.add_argument("--limit", type=int, default=None, help="pages per category (smoke runs)")
    ap.add_argument("--side-by-side", action="store_true",
                    help="record that other runs shared the machine, so the seconds are not clean timings")
    args = ap.parse_args()

    name, env = ENGINES[args.engine]
    os.environ.update(env)
    # As in the image: the models come from the local cache (fetch_table_models.py),
    # never from the network mid-run.
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    sys.path.insert(0, str(ROOT / "backend"))
    from parsers import file_parser
    if args.engine == "accurate":
        # A model pass that cannot load is skipped silently by design; here that
        # would score a different engine, so load both models up front and fail.
        from parsers import layout, tables
        tables._load()
        layout._load()

    src_root = DATA / ("image_only" if args.input == "image-only" else "bench/pdfs")
    label = args.engine + ("" if args.input == "image-only" else "@published")
    out_root = OUT / label

    warm = sorted((src_root / "tables").glob("*.pdf"))[0]
    file_parser.file_to_markdown(warm.read_bytes(), warm.name, engine=name)

    for cat in args.categories:
        timing_path = out_root / "timings" / f"{cat}.json"
        timing_path.parent.mkdir(parents=True, exist_ok=True)
        timings = json.loads(timing_path.read_text()) if timing_path.exists() else {}
        pdfs = sorted((src_root / cat).glob("*.pdf"))[: args.limit]
        for i, pdf in enumerate(pdfs, 1):
            key = pdf.name
            dest = out_root / cat / f"{pdf.stem}_pg1_repeat1.md"
            if dest.exists() and key in timings:
                continue
            data = pdf.read_bytes()
            cpu0, t0 = _cpu(), time.perf_counter()
            try:
                md = file_parser.file_to_markdown(data, pdf.name, engine=name)
                error = None
            except Exception as exc:   # noqa: BLE001 - a failed page is scored as empty
                md, error = "", f"{type(exc).__name__}: {exc}"
            wall, cpu = time.perf_counter() - t0, _cpu() - cpu0
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(md, encoding="utf-8")
            timings[key] = {"s": round(wall, 2), "cpu_s": round(cpu, 2), **({"error": error} if error else {})}
            if i % 10 == 0 or i == len(pdfs):
                rss = max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024
                timings["_run"] = {"cpus": os.cpu_count(), "peak_rss_mb": round(rss),
                                   "side_by_side": args.side_by_side}
                timing_path.write_text(json.dumps(dict(sorted(timings.items())), indent=1) + "\n")
                print(f"{label} {cat} {i}/{len(pdfs)} last {wall:.1f}s", flush=True)


if __name__ == "__main__":
    main()
