"""Turn Adobe Acrobat's OCR of the benchmark batches into scorer candidates.

The user OCR'd the batch PDFs of `pdf-test/olmocr-bench/` with Adobe Acrobat
(64-bit) 26 Paper Capture ("Recognize text", English, default output) and
uploaded them to `pdf-test/olmocr-bench/acrobat/<batch>_AA-OCR.pdf`. Acrobat
writes an invisible text layer under each page image. This reads that layer as
stored (`page.get_text()`, Acrobat's own order, no Markdown), exactly as the
earlier comparison did (`hidden-layer@acrobat26`,
docs/benchmarks/2026-11-12-acrobat-comparison.md), and writes one candidate file
per benchmark page:

  outputs/acrobat26/<cat>/<name>_pg1_repeat1.md

Each output page is checked against the page it came from (same page count per
batch, image aspect within 6% either way up), so a reordered or dropped page
fails loudly instead of being scored against the wrong tests. Acrobat deskews
and resamples the image (pixel sizes differ by a few percent, with padding where
it straightened a page), and it turns pages it finds sideways upright.

  python benchmarks/olmocr_bench/acrobat.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pymupdf

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
ACROBAT = ROOT / "pdf-test" / "olmocr-bench" / "acrobat"
OUT = HERE / "outputs" / "acrobat26"


def main() -> None:
    manifest = json.loads((HERE / "acrobat_manifest.json").read_text())
    pixels = json.loads((HERE / "data" / "image_only.json").read_text())
    done = {}
    for batch, names in manifest["batches"].items():
        path = ACROBAT / batch.replace(".pdf", "_AA-OCR.pdf")
        if not path.exists():
            print(f"{batch}: no Acrobat output, skipped")
            continue
        doc = pymupdf.open(path)
        if len(doc) != len(names):
            raise SystemExit(f"{path.name}: {len(doc)} pages, expected {len(names)}")
        for page, name in zip(doc, names):
            w, h = pixels[name]["pixels"]
            img = max(page.get_image_info(), key=lambda i: i["width"] * i["height"])
            aspect = img["width"] / img["height"]
            if min(abs(aspect - w / h) / (w / h), abs(aspect - h / w) / (h / w)) > 0.06:
                raise SystemExit(f"{path.name} p{page.number + 1}: image {img['width']}x{img['height']} "
                                 f"does not match {name} ({w}x{h})")
            cat, stem = name.split("/")[0], Path(name).stem
            dest = OUT / cat / f"{stem}_pg1_repeat1.md"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(page.get_text(), encoding="utf-8")
        done[batch] = len(names)
        print(f"{path.name}: {len(names)} pages", flush=True)
    print(f"{sum(done.values())} pages from {len(done)} batches")


if __name__ == "__main__":
    main()
