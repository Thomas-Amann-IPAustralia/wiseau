"""What would rejoining line-end hyphens be worth? A probe over the committed outputs.

Not a change to wiseau: the backend keeps a line-end hyphen as printed (ADR-051).
This rewrites copies of the candidates' outputs and scores the copies, to size
the gain before anyone proposes changing that rule.

For a word broken as `a-` at a line end and `b` at the start of the next, the
copy keeps one of "ab" or "a-b", on this evidence, first match wins:

  1. the document: only one of the two forms appears elsewhere in it;
  2. the word list (Tesseract's English model, which wiseau's image already
     ships): only "ab" is listed -> "ab"; "a-b" is listed -> "a-b";
  3. neither listed: "a-b" when both halves are listed words of 4+ letters and
     `b` is not a suffix ("tower-like"), otherwise "ab" ("sukzes-siven").

The joined word stays on the first line; the rest of the second line follows
on a new line, so no other text moves. Each candidate is also rewritten with
step 1 alone, every undecided join "ab" (`+dehyph-simple`), to show what the
word list adds.

Writes probes/dehyphenate/outputs/<cand>+dehyph[-simple]/ and
probes/dehyphenate/results.json and tests.jsonl (the fields of results.json),
through score.py's own scoring.

  /tmp/benchvenv/bin/python benchmarks/olmocr_bench/dehyphenate_probe.py fast accurate acrobat26
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
PROBE = HERE / "probes" / "dehyphenate"
HYPHEN = re.compile(r"(?P<a>[A-Za-zÀ-ÿ]+)[-‐¬]\n[ \t]*(?P<b>[a-zà-ÿ][A-Za-zÀ-ÿ]*)(?P<tail>[^\n]*)")
WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*")
# a second half that is a suffix ("productive-ness") ends one word; it is not a second word
SUFFIX = re.compile(r"(?:ness|ments?|tions?|sions?|ated|ating|ings?|able|ible|ally|ity|ities|ance|ence|less|ship"
                    r"|ful|wards?|ized|ising|izing)", re.I)


def tesseract_words() -> set[str]:
    """The word list inside Tesseract's English model (lstm-word-dawg), lower-cased."""
    found = sorted(Path("/usr/share").glob("tesseract-ocr/*/tessdata/eng.traineddata"))
    if not found:
        raise SystemExit("no eng.traineddata under /usr/share/tesseract-ocr (apt install tesseract-ocr-eng)")
    with tempfile.TemporaryDirectory() as tmp:
        model = Path(tmp) / "eng.traineddata"
        shutil.copy(found[0], model)
        subprocess.run(["combine_tessdata", "-u", str(model), f"{tmp}/eng."], check=True, capture_output=True)
        subprocess.run(["dawg2wordlist", f"{tmp}/eng.lstm-unicharset", f"{tmp}/eng.lstm-word-dawg",
                        f"{tmp}/words.txt"], check=True, capture_output=True)
        return {w.strip().lower() for w in Path(f"{tmp}/words.txt").read_text(encoding="utf-8").splitlines()}


def choose(a: str, b: str, vocab: Counter, words: set[str] | None, stats: Counter) -> str:
    solid, compound = (a + b).lower(), f"{a}-{b}".lower()
    if vocab[solid] and not vocab[compound]:
        rule = "document: solid"
    elif vocab[compound] and not vocab[solid]:
        rule = "document: hyphenated"
    elif words is None:
        rule = "default: solid"
    elif solid in words and compound not in words:
        rule = "word list: solid"
    elif compound in words:
        rule = "word list: hyphenated"
    elif min(len(a), len(b)) >= 4 and a.lower() in words and b.lower() in words and not SUFFIX.fullmatch(b):
        rule = "two words: hyphenated"
    else:
        rule = "default: solid"
    stats[rule] += 1
    return f"{a}-{b}" if rule.endswith("hyphenated") else a + b


def dehyphenate(md: str, words: set[str] | None, stats: Counter) -> str:
    vocab = Counter(w.lower() for w in WORD.findall(md))

    def join(m: re.Match) -> str:
        glued, rest = re.match(r"(\S*)\s*(.*)", m["tail"]).groups()   # "tion," keeps its comma
        return choose(m["a"], m["b"], vocab, words, stats) + glued + ("\n" + rest if rest else "")

    previous = None
    while previous != md:                  # a joined word can itself end in a hyphen
        previous, md = md, HYPHEN.sub(join, md)
    return md


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("candidates", nargs="+")
    args = ap.parse_args()
    words = tesseract_words()
    out = PROBE / "outputs"
    shutil.rmtree(out, ignore_errors=True)
    names, joins = [], {}
    for cand in args.candidates:
        for tag, wordlist in (("+dehyph-simple", None), ("+dehyph", words)):
            src, dst = HERE / "outputs" / cand, out / f"{cand}{tag}"
            stats: Counter = Counter()
            for f in sorted(src.rglob("*.md")):      # timings/ stay behind: nothing here is timed
                target = dst / f.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(dehyphenate(f.read_text(encoding="utf-8"), wordlist, stats), encoding="utf-8")
            joins[dst.name] = dict(stats.most_common())
            print(f"{dst.name}: {sum(stats.values())} joins {joins[dst.name]}", flush=True)
            names.append(dst.name)
    (PROBE / "joins.json").write_text(json.dumps(joins, indent=1) + "\n")

    import score                            # score.py's own loop, pointed at the probe's folder
    score.OUT, score.HERE = out, PROBE
    sys.argv = ["score.py", *names]
    score.main()


if __name__ == "__main__":
    main()
