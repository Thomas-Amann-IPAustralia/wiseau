"""Clean per-page timings for wiseau on a seeded sample of the benchmark pages.

run_wiseau.py ran its engines side by side to finish sooner, so its seconds are
inflated by sharing four CPUs. This times a seeded random sample of pages per
category again, one page at a time, one engine at a time, on a quiet machine,
in a warm process (a one-page warm-up first, as a deployed server is warm), and
checks that each page's Markdown is byte-identical to the main run's: the
default and fast paths are deterministic (ADR-013), so any difference is a bug.

  python benchmarks/olmocr_bench/timing.py fast accurate --per-category 15

Writes outputs-timing.json: per engine and category, the pages, mean and median
seconds, CPU seconds, peak memory, and the byte-identity check.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CATEGORIES = ("multi_column", "tables", "old_scans", "long_tiny_text")
SEED = 20261205


def _cpu() -> float:
    own = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + kids.ru_utime + kids.ru_stime


def sample(per_category: int) -> dict[str, list[Path]]:
    out = {}
    for cat in CATEGORIES:
        pdfs = sorted((HERE / "data" / "image_only" / cat).glob("*.pdf"))
        out[cat] = sorted(random.Random(f"{SEED}-timing-{cat}").sample(pdfs, min(per_category, len(pdfs))))
    return out


def run_engine(engine: str, per_category: int) -> dict:
    sys.path.insert(0, str(HERE))
    import run_wiseau
    name, env = run_wiseau.ENGINES[engine]
    os.environ.update(env)
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    sys.path.insert(0, str(ROOT / "backend"))
    from parsers import file_parser
    if engine == "accurate":
        from parsers import layout, tables
        tables._load()
        layout._load()
    warm = sorted((HERE / "data" / "image_only" / "tables").glob("*.pdf"))[-1]
    file_parser.file_to_markdown(warm.read_bytes(), warm.name, engine=name)
    result = {}
    for cat, pdfs in sample(per_category).items():
        secs, cpus, same = [], [], 0
        for pdf in pdfs:
            cpu0, t0 = _cpu(), time.perf_counter()
            md = file_parser.file_to_markdown(pdf.read_bytes(), pdf.name, engine=name)
            secs.append(time.perf_counter() - t0)
            cpus.append(_cpu() - cpu0)
            main = HERE / "outputs" / engine / cat / f"{pdf.stem}_pg1_repeat1.md"
            same += main.exists() and main.read_text(encoding="utf-8") == md
        result[cat] = {"pages": len(pdfs), "mean_s": round(statistics.mean(secs), 2),
                       "median_s": round(statistics.median(secs), 2),
                       "mean_cpu_s": round(statistics.mean(cpus), 2),
                       "byte_identical_to_main_run": f"{same}/{len(pdfs)}"}
        print(engine, cat, result[cat], flush=True)
    rss = max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024
    result["_run"] = {"cpus": os.cpu_count(), "peak_rss_mb": round(rss)}
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("engines", nargs="+")
    ap.add_argument("--per-category", type=int, default=15)
    ap.add_argument("--one", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one:
        print("RESULT " + json.dumps(run_engine(args.one, args.per_category)), flush=True)
        return
    path = HERE / "outputs-timing.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    for engine in args.engines:   # one process per engine, one after the other
        proc = subprocess.run([sys.executable, __file__, engine, "--one", engine,
                               "--per-category", str(args.per_category)],
                              capture_output=True, text=True, check=True)
        line = next(l for l in proc.stdout.splitlines() if l.startswith("RESULT "))
        results[engine] = json.loads(line[len("RESULT "):])
        path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
        print(engine, "done", flush=True)


if __name__ == "__main__":
    main()
