"""Summary numbers and charts for the olmOCR-Bench comparison (after score.py).

Reads results.json and tests.jsonl (score.py), the per-page timings of
run_wiseau.py and timing.py, and Acrobat's stopwatch times
(pdf-test/olmocr-bench/acrobat/timing.txt), and writes:

  summary.json                         every number the write-up and the deck quote
  docs/benchmarks/img/2026-12-05-*.png the charts (2x, for slides)

Diagnostics beside the official score, which the official score does not show
(none of them is the benchmark's score):
  - why each multi-column order test failed: wrong order (both sentences found),
    split by layout (every word read, but not in one run: columns interleaved
    mid-sentence), hyphenation (found once words broken at a line end are
    rejoined), or misread (a word is not read correctly);
  - the score on plain-ASCII tests only, since a quarter of the multi-column
    tests are accented French, Spanish, German or Maltese text and both tools
    were run with English recognition;
  - the score with line-end hyphenation rejoined;
  - pages won, lost and tied against Acrobat, and pages with any table output.

Runs in the scorer's environment, plus matplotlib:
  /tmp/benchvenv/bin/pip install matplotlib
  /tmp/benchvenv/bin/python benchmarks/olmocr_bench/report.py
"""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

from fuzzysearch import find_near_matches
from olmocr.bench.tests import load_tests, normalize_text

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
IMG = ROOT / "docs" / "benchmarks" / "img"
CATS = ("multi_column", "tables", "long_tiny_text", "old_scans")
LABEL = {"multi_column": "Multi-column", "tables": "Tables", "long_tiny_text": "Dense small print",
         "old_scans": "Old letters (LoC)"}
CANDS = ("acrobat26", "fast", "accurate")
NAME = {"acrobat26": "Adobe Acrobat 26", "fast": "wiseau Fast", "accurate": "wiseau Accurate"}
COLOR = {"acrobat26": "#f47230", "fast": "#00b894", "accurate": "#6a4ce2"}   # validated (dataviz)
JSONL = {"multi_column": "multi_column.jsonl", "tables": "table_tests.jsonl",
         "old_scans": "old_scans.jsonl", "long_tiny_text": "long_tiny_text.jsonl"}


def _dehyphenate(text: str) -> str:
    return re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1\2", text)


def _md(cand: str, pdf: str) -> str:
    cat = pdf.split("/")[0]
    return (HERE / "outputs" / cand / cat / f"{Path(pdf).stem}_pg1_repeat1.md").read_text(encoding="utf-8")


def _ascii(row: dict) -> bool:
    return all(ord(ch) < 128 for v in row["test"].values() for ch in v)


def _cause(test, raw: str) -> str:
    """Why a failed multi-column order test failed (see the module docstring)."""
    md, mdd = normalize_text(raw), normalize_text(_dehyphenate(raw))
    words = set(re.findall(r"\w+", mdd))
    kinds = []
    for s in (test.before, test.after):
        if find_near_matches(s, md, max_l_dist=test.max_diffs):
            kinds.append("found")
        elif find_near_matches(s, mdd, max_l_dist=test.max_diffs):
            kinds.append("hyphenation")
        elif all(w in words for w in re.findall(r"\w+", s)):
            kinds.append("split by layout")
        else:
            kinds.append("misread")
    for kind in ("misread", "split by layout", "hyphenation"):
        if kind in kinds:
            return kind
    return "wrong order"


def diagnostics(results: dict) -> dict:
    rows = [json.loads(line) for line in (HERE / "tests.jsonl").read_text().splitlines()]
    mc = {t.id: t for t in load_tests(str(HERE / "data" / "bench" / JSONL["multi_column"])) if t.type == "order"}
    out: dict = {}
    for cand in results:
        d = out.setdefault(cand, {})
        order = [r for r in rows if r["category"] == "multi_column" and r["type"] == "order" and cand in r]
        if order:
            causes = {"pass": 0, "wrong order": 0, "split by layout": 0, "hyphenation": 0, "misread": 0}
            for r in order:
                causes["pass" if r[cand]["pass"] else _cause(mc[r["id"]], _md(cand, r["pdf"]))] += 1
            d["multi_column_causes"] = {"tests": len(order), **{k: round(v / len(order), 4) for k, v in causes.items()}}
        for cat in CATS:
            sub = [r for r in rows if r["category"] == cat and r["type"] != "baseline" and cand in r]
            if not sub:
                continue
            plain = [r for r in sub if _ascii(r)]
            d.setdefault("ascii_only", {})[cat] = {"tests": len(plain),
                                                    "score": round(sum(r[cand]["pass"] for r in plain) / len(plain), 4)}
            if cand != "acrobat26" and "acrobat26" in results and cat in results["acrobat26"]:
                pages: dict = {}
                for r in sub:
                    p = pages.setdefault(r["pdf"], [0, 0])
                    p[0] += r[cand]["pass"]
                    p[1] += r["acrobat26"]["pass"]
                d.setdefault("pages_vs_acrobat", {})[cat] = {
                    "won": sum(a > b for a, b in pages.values()), "lost": sum(a < b for a, b in pages.values()),
                    "tied": sum(a == b for a, b in pages.values())}
        for cat in ("multi_column", "long_tiny_text", "old_scans"):
            if cat not in results[cand]:
                continue
            tests = [t for t in load_tests(str(HERE / "data" / "bench" / JSONL[cat])) if t.type != "baseline"]
            ok = sum(t.run(_dehyphenate(_md(cand, t.pdf)))[0] for t in tests)
            d.setdefault("dehyphenated", {})[cat] = round(ok / len(tests), 4)
        if "tables" in results[cand]:
            pdfs = sorted({r["pdf"] for r in rows if r["category"] == "tables"})
            has = sum(bool(re.search(r"^\s*\|.*\|\s*$|<table", _md(cand, pdf), re.M)) for pdf in pdfs)
            d["tables_pages_with_a_table"] = round(has / len(pdfs), 4)
    return out


def speed() -> dict:
    out: dict = {"acrobat26": {}}
    text = (ROOT / "pdf-test" / "olmocr-bench" / "acrobat" / "timing.txt").read_text()
    for cat, mm, ss, pages in re.findall(r"^(\w+?)-\d+_AA-OCR\s*=\s*(\d+):(\d+)\s*\((\d+) pages\)", text, re.M):
        d = out["acrobat26"].setdefault(cat, {"pages": 0, "seconds": 0})
        d["pages"] += int(pages)
        d["seconds"] += int(mm) * 60 + int(ss)
    for d in out["acrobat26"].values():
        d["s_per_page"] = round(d["seconds"] / d["pages"], 2)
    clean = HERE / "outputs-timing.json"
    if clean.exists():
        for eng, cats in json.loads(clean.read_text()).items():
            out[eng] = {c: v for c, v in cats.items() if not c.startswith("_")}
            out[eng]["_run"] = cats.get("_run")
    for eng in ("fast", "accurate"):
        for cat in CATS:
            path = HERE / "outputs" / eng / "timings" / f"{cat}.json"
            if path.exists():
                pages = {k: v for k, v in json.loads(path.read_text()).items() if not k.startswith("_")}
                secs = [v["s"] for v in pages.values()]
                out.setdefault(eng, {}).setdefault(cat, {})["side_by_side_median_s"] = round(statistics.median(secs), 2)
                out[eng][cat]["errors"] = sum("error" in v for v in pages.values())
    return out


def chart_scores(results: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cats = [c for c in CATS if any(c in results.get(k, {}) for k in CANDS)]
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=200)
    width = 0.26
    for i, cand in enumerate(CANDS):
        if cand not in results:
            continue
        for j, cat in enumerate(cats):
            r = results[cand].get(cat)
            x = j + (i - 1) * width
            if r is None:
                ax.text(x, 1.5, "not run", ha="center", va="bottom", fontsize=9, color="#666666", rotation=90)
                continue
            v = r["score"] * 100
            lo, hi = (r["ci95"][0] * 100, r["ci95"][1] * 100)
            ax.bar(x, v, width - 0.03, color=COLOR[cand], label=NAME[cand] if j == 0 else None, zorder=2)
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor="#444444", elinewidth=1, capsize=3, zorder=3)
            ax.text(x, hi + 1.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=10, color="#191919")
    ax.set_xticks(range(len(cats)), [LABEL[c] for c in cats], fontsize=11)
    ax.set_ylabel("olmOCR-Bench tests passed (%)", fontsize=10, color="#444444")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color="#e6e6e6", zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", colors="#666666", length=0)
    ax.legend(frameon=False, loc="upper right", fontsize=10, ncols=3)
    ax.set_title("Same 300 dpi scans, official olmOCR-Bench checks (95% bootstrap intervals)",
                 fontsize=11, color="#444444", loc="left")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def main() -> None:
    results = json.loads((HERE / "results.json").read_text())
    summary = {"scores": results, "diagnostics": diagnostics(results), "speed": speed()}
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    chart_scores(results, IMG / "2026-12-05-olmocr-bench-scores.png")
    print(json.dumps(summary["diagnostics"], indent=1))
    print(json.dumps(summary["speed"], indent=1))


if __name__ == "__main__":
    main()
