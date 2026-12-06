"""Score every candidate in outputs/ with the official olmOCR-Bench checks.

Uses AllenAI's own scorer (`olmocr.bench`, pip package `olmocr==0.4.27`), so a
pass here means exactly what it means on the public leaderboard: the same fuzzy
text-presence, reading-order and table-cell tests, the same per-page "baseline"
test (some text, no runaway repetition), and a category's score is the share of
its tests passed. Only the inputs differ (see prepare.py): every page is a
300 dpi bilevel scan, so the scores are OCR scores, not text-layer ones.

The scorer needs its own environment (it pins packages the backend does not):

  python -m venv /tmp/benchvenv && /tmp/benchvenv/bin/pip install --no-deps olmocr==0.4.27 \
      && /tmp/benchvenv/bin/pip install beautifulsoup4 fuzzysearch pypdf rapidfuzz tqdm numpy
  /tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py [CANDIDATE ...]   # default: all
  /tmp/benchvenv/bin/python benchmarks/olmocr_bench/score.py --subset marker     # sampled pages only

Writes results.json (score, 95% bootstrap interval and per-type scores per
candidate and category, plus the macro mean over the categories every candidate
has) and tests.jsonl (every test with each candidate's pass/fail and the
scorer's explanation), from which the examples in the write-up are drawn.

With --subset CAND, only the pages CAND has an output for are scored, for every
candidate that has those pages: a contender run on a seeded sample
(run_contender.py --sample) is compared with the others on the same pages. That
writes results-subset-CAND.json and tests-subset-CAND.jsonl instead, so the
full-benchmark results are left as they are.
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

from olmocr.bench.benchmark import evaluate_candidate
from olmocr.bench.tests import BaselineTest, load_tests
from olmocr.bench.utils import calculate_bootstrap_ci

HERE = Path(__file__).parent
BENCH = HERE / "data" / "bench"
OUT = HERE / "outputs"
CATEGORIES = {
    "multi_column": "multi_column.jsonl",
    "tables": "table_tests.jsonl",
    "old_scans": "old_scans.jsonl",
    "long_tiny_text": "long_tiny_text.jsonl",
}


def main() -> None:
    random.seed(0)   # the bootstrap's resampling
    args = sys.argv[1:]
    subset = None
    if args[:1] == ["--subset"]:
        subset, args = args[1], args[2:]
    candidates = args or sorted(p.name for p in OUT.iterdir() if p.is_dir())
    results: dict[str, dict] = {}
    rows: dict[str, dict] = {}
    for cat, jsonl in CATEGORIES.items():
        tests = load_tests(str(BENCH / jsonl))
        pdfs = sorted({t.pdf for t in tests})
        if subset:
            have = {p.name for p in (OUT / subset / cat).glob("*_pg1_repeat1.md")}
            pdfs = [p for p in pdfs if f"{Path(p).stem}_pg1_repeat1.md" in have]
            if not pdfs:
                continue
            tests = [t for t in tests if t.pdf in set(pdfs)]
        tests += [BaselineTest(id=f"{pdf}_baseline", pdf=pdf, page=1, type="baseline")
                  for pdf in pdfs if not any(t.type == "baseline" and t.pdf == pdf for t in tests)]
        for cand in candidates:
            folder = OUT / cand
            if not (folder / cat).is_dir():
                continue
            cwd = os.getcwd()
            os.chdir(folder)   # the scorer matches files relative to the candidate folder
            try:
                _, _, errors, _, by_type, _, per_pdf = evaluate_candidate(".", tests, pdfs)
            finally:
                os.chdir(cwd)
            if errors:
                raise SystemExit(f"{cand}/{cat}: {errors[:3]}")
            passed = {t.id: ok for pages in per_pdf.values() for page in pages.values() for t, ok, _ in page}
            why = {t.id: expl for pages in per_pdf.values() for page in pages.values() for t, _, expl in page}
            main_tests = [t for t in tests if t.type != "baseline"]
            scores = [1.0 if passed[t.id] else 0.0 for t in main_tests]
            base = [1.0 if passed[t.id] else 0.0 for t in tests if t.type == "baseline"]
            lo, hi = calculate_bootstrap_ci(scores, n_bootstrap=1000, ci_level=0.95)
            results.setdefault(cand, {})[cat] = {
                "score": round(sum(scores) / len(scores), 4),
                "ci95": [round(lo, 4), round(hi, 4)],
                "tests": len(scores),
                "pages": len(pdfs),
                "baseline": round(sum(base) / len(base), 4),
                "by_type": {k: round(sum(v) / len(v), 4) for k, v in sorted(by_type.items())},
            }
            for t in tests:
                row = rows.setdefault(t.id, {"id": t.id, "category": cat, "pdf": t.pdf, "type": t.type,
                                             "test": {k: v for k, v in vars(t).items()
                                                      if k in ("text", "before", "after", "cell", "up", "down",
                                                               "left", "right", "top_heading", "left_heading")
                                                      and v}})
                row[cand] = {"pass": passed[t.id], "why": "" if passed[t.id] else why[t.id][:300]}
            print(f"{cand:>22} {cat:<15} {results[cand][cat]['score']:.3f} "
                  f"[{lo:.3f}, {hi:.3f}] n={len(scores)} base={results[cand][cat]['baseline']:.3f}", flush=True)
    scans = [cand for cand in results if "@" not in cand]   # the image-only runs, not @published
    shared = [c for c in CATEGORIES if all(c in results[cand] for cand in scans)]
    for cand, cats in results.items():
        cats["_macro_shared"] = {"categories": shared,
                                 "score": round(sum(cats[c]["score"] for c in shared) / len(shared), 4)}
    tag = f"-subset-{subset}" if subset else ""
    (HERE / f"results{tag}.json").write_text(json.dumps(results, indent=1) + "\n")
    with open(HERE / f"tests{tag}.jsonl", "w", encoding="utf-8") as f:
        for row in rows.values():
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("shared categories:", shared)


if __name__ == "__main__":
    main()
