"""Run a leaderboard contender over the same scans wiseau and Acrobat were given.

Each contender runs in its own virtual environment (their dependencies conflict
with the backend's and with each other's), configured exactly as the benchmark's
own runners in `olmocr/bench/runners/` configure them, so a score here is
comparable with the public leaderboard's except for the input:

  marker     marker-pdf 1.10.1 (Datalab): Surya OCR, layout and table models,
             force_ocr on, use_llm OFF (as run_marker.py: "plain marker"), with
             Marker's own batch sizes instead of run_marker.py's (see load_marker)
  paddlevl   PaddleOCR-VL 1.8 (PaddlePaddle; PaddleOCR 3.8's default pipeline):
             PP-DocLayoutV4 layout detection, then a 0.9B vision-language model
             reads each region, with run_paddlevl.py's defaults
  paddlevl-v1  the same with pipeline_version="v1" (PP-DocLayoutV2 and the
             original PaddleOCR-VL-0.9B), the release on the public leaderboard

Input is data/image_only/<cat>/<name>.pdf, the 300 dpi bilevel G4 scans of
prepare.py. Writes outputs/<contender>/<cat>/<name>_pg1_repeat1.md and
timings/<cat>.json, in the same layout as run_wiseau.py, and resumes where it
stopped. A page that raises is written empty and its error recorded.

--sample N takes a seeded random N pages per category (seed `SAMPLE_SEED`), the
same pages for every contender, so all candidates can be scored on that subset
(score.py --subset). --device cuda runs on the first GPU (the Kaggle T4 run,
kaggle/contenders_kernel.py); the default is the CPU. The device changes speed,
not what the benchmark measures: both libraries pick their own precision and
batch sizes per device, as they do for the leaderboard.

  /home/user/bench-venvs/marker/bin/python benchmarks/olmocr_bench/run_contender.py marker --sample 40
"""
from __future__ import annotations

import argparse
import json
import os
import random
import resource
import time
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data" / "image_only"
OUT = HERE / "outputs"
CATEGORIES = ("multi_column", "tables", "old_scans", "long_tiny_text")
SAMPLE_SEED = 20261206


def sample(cat: str, n: int | None) -> list[Path]:
    pdfs = sorted((DATA / cat).glob("*.pdf"))
    if n is None or n >= len(pdfs):
        return pdfs
    return sorted(random.Random(f"{SAMPLE_SEED}-{cat}").sample(pdfs, n))


def _cpu() -> float:
    own = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + kids.ru_utime + kids.ru_stime


def load_marker(device: str):
    # Surya reads TORCH_DEVICE when its settings are first imported
    os.environ["TORCH_DEVICE"] = device
    from marker.config.parser import ConfigParser
    from marker.converters.pdf import PdfConverter
    from marker.models import create_model_dict
    from marker.output import text_from_rendered

    # olmocr/bench/runners/run_marker.py's settings, except its batch sizes
    # (recognition 256, layout 48, ...): those are sized for a large GPU, and on
    # a 15 GB CPU machine they took the process past 13.9 GB and it was killed.
    # Batch size sets throughput and memory, not what is read, so Marker's own
    # per-device defaults are used on the CPU and the T4 alike.
    config = {
        "force_ocr": True,
        "use_llm": False,
        "disable_tqdm": True,
    }
    converter = PdfConverter(artifact_dict=create_model_dict(),
                             config=ConfigParser(config).generate_config_dict())

    def convert(pdf: Path) -> str:
        text, _, _ = text_from_rendered(converter(str(pdf)))
        return text
    return convert


def load_paddlevl(device: str, version: str | None = None):
    from paddleocr import PaddleOCRVL

    # run_paddlevl.py's defaults; the device is named so the CPU probe is explicit
    pipeline = PaddleOCRVL(device="gpu:0" if device == "cuda" else "cpu",
                           **({"pipeline_version": version} if version else {}))

    def convert(pdf: Path) -> str:
        output = pipeline.predict(str(pdf))
        return next(iter(output)).markdown["markdown_texts"]
    return convert


LOADERS = {"marker": load_marker, "paddlevl": load_paddlevl,
           "paddlevl-v1": lambda device: load_paddlevl(device, "v1")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("contender", choices=sorted(LOADERS))
    ap.add_argument("--categories", nargs="*", default=list(CATEGORIES))
    ap.add_argument("--sample", type=int, default=None, help="seeded pages per category (default: all)")
    ap.add_argument("--limit", type=int, default=None, help="first N of those (smoke runs)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = ap.parse_args()

    convert = LOADERS[args.contender](args.device)
    out_root = OUT / args.contender
    warm = sorted((DATA / "tables").glob("*.pdf"))[-1]   # model loading and first-call costs, not timed
    t0 = time.perf_counter()
    convert(warm)
    print(f"{args.contender} warm-up {time.perf_counter() - t0:.1f}s", flush=True)

    for cat in args.categories:
        timing_path = out_root / "timings" / f"{cat}.json"
        timing_path.parent.mkdir(parents=True, exist_ok=True)
        timings = json.loads(timing_path.read_text()) if timing_path.exists() else {}
        pdfs = sample(cat, args.sample)[: args.limit]
        for i, pdf in enumerate(pdfs, 1):
            dest = out_root / cat / f"{pdf.stem}_pg1_repeat1.md"
            if dest.exists() and pdf.name in timings:
                continue
            cpu0, t0 = _cpu(), time.perf_counter()
            try:
                md, error = convert(pdf), None
            except Exception as exc:   # noqa: BLE001 - a failed page is scored as empty
                md, error = "", f"{type(exc).__name__}: {exc}"[:500]
            wall, cpu = time.perf_counter() - t0, _cpu() - cpu0
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(md or "", encoding="utf-8")
            timings[pdf.name] = {"s": round(wall, 2), "cpu_s": round(cpu, 2), **({"error": error} if error else {})}
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
            timings["_run"] = {"cpus": os.cpu_count(), "device": args.device, "peak_rss_mb": round(rss),
                               "sample": args.sample, "sample_seed": SAMPLE_SEED}
            timing_path.write_text(json.dumps(dict(sorted(timings.items())), indent=1) + "\n")
            print(f"{args.contender} {cat} {i}/{len(pdfs)} {wall:.1f}s{' ERROR ' + error if error else ''}",
                  flush=True)


if __name__ == "__main__":
    main()
