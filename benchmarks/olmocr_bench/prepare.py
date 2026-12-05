"""Prepare a public OCR benchmark: olmOCR-Bench pages as image-only scans.

olmOCR-Bench (AllenAI, 2025; ODC-BY; https://huggingface.co/datasets/allenai/olmOCR-bench)
is 1,403 single-page PDFs with 7,010 machine-checkable unit tests: "this sentence
is present", "this sentence comes before that one", "this cell is left of that
one". We use the four categories that match the problem wiseau exists for:

  multi_column    231 pages, 884 reading-order tests
  tables          188 pages, 1,020 table-cell tests
  old_scans        98 pages, 526 tests (Library of Congress letters and typescripts)
  long_tiny_text   62 pages, 442 tests (dense small print, mostly Internet Archive scans)

Most multi_column and tables pages are born-digital. A text-layer extractor would
read their text without any OCR, so to compare *OCR* every page is turned into an
image-only scan first, and wiseau and Adobe Acrobat are given the identical file:
each page is rendered at 300 dpi in greyscale, binarised with Otsu's threshold and
stored as CCITT G4, i.e. a 300 dpi black-and-white office scan, the format of the
user's own scanned journals (1-bit, 300 dpi, JBIG2). Invisible OCR layers (old
Internet Archive scans carry them) are not drawn, so none survives.

A scan page (one image covering most of the page) whose declared size puts that
image under 150 dpi is first rescaled to an 11 in long side, a letter page. The
benchmark stores old_scans at 96 dpi, i.e. as 23x30 in "pages"; without this,
300 dpi would be a 3x upsampling rather than a real scan's resolution.

Writes (all under --out, default benchmarks/olmocr_bench/data, gitignored):
  bench/*.jsonl, bench/pdfs/<cat>/*.pdf   the benchmark as published (pinned revision)
  image_only/<cat>/*.pdf                  one image-only PDF per benchmark page
and, for Acrobat, multi-page batches in seeded random order (so any prefix of a
category's batches is a random sample) with a manifest:
  pdf-test/olmocr-bench/<cat>-<k>.pdf, benchmarks/olmocr_bench/acrobat_manifest.json

  python benchmarks/olmocr_bench/prepare.py            # download + convert + batches
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import random
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
REPO = "allenai/olmOCR-bench"
REVISION = "54a96a6fb6a2bd3b297e59869491db4d3625b711"   # dataset commit, 2026-02-19
CATEGORIES = {   # pdf folder -> test file
    "multi_column": "multi_column.jsonl",
    "tables": "table_tests.jsonl",
    "old_scans": "old_scans.jsonl",
    "long_tiny_text": "long_tiny_text.jsonl",
}
DPI = 300
BATCH_MB = 12.0          # Acrobat's output must stay under GitHub's 25 MB web-upload limit
SEED = 20261205


def _url(path: str) -> str:
    return f"https://huggingface.co/datasets/{REPO}/resolve/{REVISION}/bench_data/{path}"


def _fetch(path: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(_url(path), timeout=180) as r:
                dest.write_bytes(r.read())
            return
        except Exception:   # noqa: BLE001 - retried, then raised
            if attempt == 4:
                raise
            import time
            time.sleep(15 * (attempt + 1))


def download(bench: Path) -> dict[str, list[str]]:
    """Fetch the test files and every PDF they name; return category -> pdf names."""
    names: dict[str, list[str]] = {}
    for cat, jsonl in CATEGORIES.items():
        _fetch(jsonl, bench / jsonl)
        pdfs = sorted({json.loads(line)["pdf"] for line in (bench / jsonl).read_text().splitlines() if line.strip()})
        names[cat] = pdfs
        with cf.ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda p: _fetch(f"pdfs/{p}", bench / "pdfs" / p), pdfs))
    return names


def _otsu(gray: np.ndarray) -> int:
    hist = np.bincount(gray.ravel(), minlength=256).astype(np.float64)
    total = hist.sum()
    levels = np.arange(256)
    w0 = np.cumsum(hist)
    m0 = np.cumsum(hist * levels)
    w1 = total - w0
    with np.errstate(divide="ignore", invalid="ignore"):
        between = (m0[-1] * w0 / total - m0) ** 2 / (w0 * w1)
    between[~np.isfinite(between)] = 0
    return int(np.argmax(between))


def _scan_scale(page: pymupdf.Page) -> float:
    """1.0, or the factor that makes an under-150-dpi scan 'page' a letter-sized one."""
    infos = page.get_image_info()
    if not infos:
        return 1.0
    big = max(infos, key=lambda i: i["width"] * i["height"])
    bbox = pymupdf.Rect(big["bbox"]) & page.rect
    if bbox.is_empty or bbox.get_area() < 0.9 * page.rect.get_area():
        return 1.0                      # a born-digital page with a picture on it
    dpi = max(big["width"] / (bbox.width / 72), big["height"] / (bbox.height / 72))
    if dpi >= 150:
        return 1.0
    return (11 * 72) / max(page.rect.width, page.rect.height)


def image_only(src: Path, dest: Path, cat: str) -> dict:
    """Write ``src``'s first page as a one-image, 300 dpi bilevel PDF; return what was done."""
    page = pymupdf.open(src)[0]
    scale = _scan_scale(page)
    zoom = scale * DPI / 72
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False)
    gray = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]
    threshold = _otsu(gray)
    im = Image.fromarray(np.where(gray > threshold, 255, 0).astype(np.uint8)).convert("1")
    buf = io.BytesIO()
    im.save(buf, "TIFF", compression="group4", dpi=(DPI, DPI))
    out = pymupdf.open()
    new = out.new_page(width=pix.width * 72 / DPI, height=pix.height * 72 / DPI)
    new.insert_image(new.rect, stream=buf.getvalue())
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(dest, garbage=4, deflate=True)
    return {"pixels": [pix.width, pix.height], "scale": round(scale, 4),
            "otsu": threshold, "bytes": dest.stat().st_size}


def batches(names: dict[str, list[str]], image_dir: Path, out_dir: Path) -> dict:
    """Seeded-random multi-page PDFs per category, each at most BATCH_MB."""
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {"seed": SEED, "dpi": DPI, "batches": {}}
    for cat, pdfs in names.items():
        order = list(pdfs)
        random.Random(f"{SEED}-{cat}").shuffle(order)
        groups: list[list[str]] = [[]]
        size = 0.0
        for name in order:
            mb = (image_dir / name).stat().st_size / 1e6
            if groups[-1] and size + mb > BATCH_MB:
                groups.append([])
                size = 0.0
            groups[-1].append(name)
            size += mb
        for k, group in enumerate(groups, 1):
            doc = pymupdf.open()
            for name in group:
                doc.insert_pdf(pymupdf.open(image_dir / name))
            fname = f"{cat}-{k}.pdf"
            doc.save(out_dir / fname, garbage=4, deflate=True)
            manifest["batches"][fname] = group
            print(f"{fname}: {len(group)} pages, {(out_dir / fname).stat().st_size / 1e6:.1f} MB", flush=True)
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=HERE / "data")
    ap.add_argument("--batches", type=Path, default=ROOT / "pdf-test" / "olmocr-bench")
    args = ap.parse_args()
    bench = args.out / "bench"
    names = download(bench)
    image_dir = args.out / "image_only"
    jobs = [(name, cat) for cat, pdfs in names.items() for name in pdfs]
    log = {}
    with cf.ProcessPoolExecutor(4) as pool:
        futures = {pool.submit(image_only, bench / "pdfs" / name, image_dir / name, cat): name for name, cat in jobs}
        for fut in cf.as_completed(futures):
            log[futures[fut]] = fut.result()
    (args.out / "image_only.json").write_text(json.dumps(dict(sorted(log.items())), indent=1) + "\n")
    for cat, pdfs in names.items():
        mb = sum(log[p]["bytes"] for p in pdfs) / 1e6
        print(f"{cat}: {len(pdfs)} pages, {mb:.1f} MB image-only", flush=True)
    manifest = batches(names, image_dir, args.batches)
    manifest["revision"] = REVISION
    (HERE / "acrobat_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")


if __name__ == "__main__":
    sys.exit(main())
