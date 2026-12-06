"""Re-run only the normalizer over a committed candidate: what a normalizer change gives.

ADR-060 changed `clean_markdown()` alone (line-end hyphens rejoined). The
normalizer is the last step of every conversion and the steps before the new
one are idempotent, so `clean_markdown(old output)` is the new output: no OCR has
to run again. `--check DIR_OLD DIR_NEW` verifies that on documents converted
both ways (benchmarks/bakeoff/whole_docs.py); it was run on the 15 test PDFs.

Writes outputs/<candidate>-<tag>/ with the same file layout (timings/ copied:
the normalizer's milliseconds are not measured). Run with the backend's Python:

  backend/.venv/bin/python benchmarks/olmocr_bench/renormalize.py fast accurate --tag adr060
  backend/.venv/bin/python benchmarks/olmocr_bench/renormalize.py --check OLD_DIR NEW_DIR
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "backend"))
from parsers.cleaner import clean_markdown  # noqa: E402


def renormalize(cand: str, tag: str) -> None:
    src, dst = HERE / "outputs" / cand, HERE / "outputs" / f"{cand}-{tag}"
    shutil.rmtree(dst, ignore_errors=True)
    changed = 0
    for f in sorted(src.rglob("*")):
        target = dst / f.relative_to(src)
        if f.is_dir():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == ".md":
            old = f.read_text(encoding="utf-8")
            new = clean_markdown(old) if old else old    # a failed page stays empty
            changed += new != old
            target.write_text(new, encoding="utf-8")
        else:
            shutil.copy(f, target)
    print(f"{dst.name}: {changed} pages changed", flush=True)


def check(old_dir: Path, new_dir: Path) -> None:
    files = sorted(old_dir.glob("*.md"))
    bad = [f.name for f in files if clean_markdown(f.read_text(encoding="utf-8"))
           != (new_dir / f.name).read_text(encoding="utf-8")]
    print(f"{len(files) - len(bad)} of {len(files)} documents: new == clean_markdown(old)")
    if bad:
        raise SystemExit(f"differ: {bad}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("candidates", nargs="*")
    ap.add_argument("--tag", default="adr060")
    ap.add_argument("--check", nargs=2, type=Path, metavar=("OLD_DIR", "NEW_DIR"))
    args = ap.parse_args()
    if args.check:
        check(*args.check)
    for cand in args.candidates:
        renormalize(cand, args.tag)


if __name__ == "__main__":
    main()
