"""Words broken across a line end, rejoined (ADR-060).

A typesetter breaks a word to fit a line: `con-` ends one line and `versations`
starts the next. The break belongs to that page's line width, not to the text,
so the normalizer puts the word back together: `conversations`. A real compound
that happens to fall at a line end keeps its hyphen: `long-` / `term` becomes
`long-term`. Printed hyphens inside a line are never touched (ADR-039).

For `a-` at a line end and `b` starting the next line, the first rule that
decides wins:

1. **A soft hyphen** (U+00AD) is never printed: always `ab`.
2. **The document itself.** If only one of `ab` and `a-b` appears elsewhere in
   it, that one.
3. **The word list** inside Tesseract's English model (the `lstm-word-dawg`
   that wiseau's OCR already installs; about 197,000 words, hyphenated
   compounds among them). If only `ab` is listed, `ab`; if `a-b` is listed,
   `a-b`.
4. **Two words.** Neither form listed, but both halves are listed words of four
   or more letters and `b` is not a suffix: `a-b` (`feldspar-bearing`).
5. Otherwise `ab`: an unlisted word broken in two (`sukzes-siven`).

Without the word list (no Tesseract on the machine, or `WISEAU_WORDLIST=""`)
rules 3 and 4 are skipped. A kept compound keeps the hyphen character the page
printed (`-` or `‐`).

Only a break of the plainest shape is joined: letters, a hyphen ending the
line, and a next line that starts (after indentation) with a lower-case letter.
A capital (`Anglo-` / `Saxon`), a digit, a list marker, a quote mark, a table
row or a blank line between leaves the text as it was, as does anything inside
a fenced code block. The joined word moves up to the first line with any
punctuation stuck to it (`resolu-` / `tion, and` gives `resolution,` then
`and`); the rest of the second line stays on its own line with its indentation,
so no other text moves.

Deterministic: the same text and word list give the same output, and a second
pass changes nothing.
"""

from __future__ import annotations

import functools
import logging
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

SOFT_HYPHEN = "­"
# A line that ends in letters and a hyphen. The letters start the word: what
# comes before them is not a letter or digit ("1990s-" is not a broken word).
_ENDS_BROKEN = re.compile(r"(?<![^\W_])([^\W\d_]+)([-‐­])$")
# The next line: indentation, the word's second half, anything stuck to it
# (punctuation), then the rest of the line.
_STARTS_WORD = re.compile(r"^([ \t]*)([^\W\d_]+)(\S*)[ \t]*(.*)$")
_FENCE = re.compile(r"^[ \t]*(?:```|~~~)")
_WORD = re.compile(r"[^\W\d_]+(?:[-‐][^\W\d_]+)*")
# A second half that is a suffix ends one word; it is not a second word.
_SUFFIX = re.compile(r"(?:ness|ments?|tions?|sions?|ated|ating|ings?|able|ible|ally|ity|ities|ance|ence|less|ship"
                     r"|ful|wards?|ized|ising|izing)", re.IGNORECASE)
_MIN_HALF = 4


def _key(word: str) -> str:
    return word.lower().replace("‐", "-")


def _tessdata_model() -> Optional[Path]:
    prefix = os.environ.get("TESSDATA_PREFIX")
    candidates = [Path(prefix) / "eng.traineddata"] if prefix else []
    candidates += sorted(Path("/usr/share").glob("tesseract-ocr/*/tessdata/eng.traineddata"))
    candidates += [Path("/usr/share/tessdata/eng.traineddata"), Path("/usr/local/share/tessdata/eng.traineddata")]
    return next((p for p in candidates if p.is_file()), None)


def _from_tesseract() -> Optional[frozenset[str]]:
    """The word list inside Tesseract's English model, extracted with Tesseract's own tools."""
    model = _tessdata_model()
    tools = shutil.which("combine_tessdata"), shutil.which("dawg2wordlist")
    if model is None or None in tools:
        log.info("hyphenation: no Tesseract English model or tools; line-end hyphens use the document only")
        return None
    with tempfile.TemporaryDirectory() as tmp:
        try:
            shutil.copyfile(model, Path(tmp) / "eng.traineddata")
            subprocess.run([tools[0], "-u", f"{tmp}/eng.traineddata", f"{tmp}/eng."],
                           check=True, capture_output=True, timeout=60)
            subprocess.run([tools[1], f"{tmp}/eng.lstm-unicharset", f"{tmp}/eng.lstm-word-dawg", f"{tmp}/words.txt"],
                           check=True, capture_output=True, timeout=60)
            return _read(Path(tmp) / "words.txt")
        except (OSError, subprocess.SubprocessError) as exc:
            log.warning("hyphenation: could not read Tesseract's word list (%s); using the document only", exc)
            return None


def _read(path: Path) -> frozenset[str]:
    return frozenset(_key(w.strip()) for w in path.read_text(encoding="utf-8").splitlines() if w.strip())


@functools.lru_cache(maxsize=1)
def word_list() -> Optional[frozenset[str]]:
    """The word list, loaded once per process.

    `WISEAU_WORDLIST` names a file of one word a line (the Docker image writes
    one at build time); set to an empty string it turns the list off. Unset,
    the list is extracted from the machine's Tesseract English model.
    """
    path = os.environ.get("WISEAU_WORDLIST")
    if path is None:
        return _from_tesseract()
    if not path:
        return None
    try:
        return _read(Path(path))
    except OSError as exc:
        log.warning("hyphenation: WISEAU_WORDLIST=%s unreadable (%s); using the document only", path, exc)
        return None


def _choose(a: str, hyphen: str, b: str, seen: Counter, words: Optional[frozenset[str]]) -> str:
    if hyphen == SOFT_HYPHEN:
        return a + b
    solid, compound = _key(a + b), _key(f"{a}-{b}")
    if seen[solid] and not seen[compound]:
        return a + b
    if seen[compound] and not seen[solid]:
        return a + hyphen + b
    if words is not None:
        if solid in words and compound not in words:
            return a + b
        if compound in words:
            return a + hyphen + b
        if (min(len(a), len(b)) >= _MIN_HALF and _key(a) in words and _key(b) in words
                and not _SUFFIX.fullmatch(b)):
            return a + hyphen + b
    return a + b


def _rejoin_lines(lines: list[str], seen: Counter, words: Optional[frozenset[str]]) -> list[str]:
    i = 0
    while i < len(lines) - 1:
        line, following = lines[i], lines[i + 1]
        end = _ENDS_BROKEN.search(line)
        start = _STARTS_WORD.match(following) if end else None
        if (end is None or start is None or not start.group(2)[0].islower()
                or line.lstrip().startswith("|") or _FENCE.match(following)):
            i += 1
            continue
        indent, second, stuck, rest = start.groups()
        word = _choose(end.group(1), end.group(2), second, seen, words)
        lines[i] = line[: end.start()] + word + stuck
        if rest:
            lines[i + 1] = indent + rest
        else:
            del lines[i + 1]
        # Line i is checked again: the joined word may itself end in a hyphen ("co-" "op-" "erate").
    return lines


def rejoin_line_end_hyphens(text: str, words: Optional[frozenset[str]] = None, *, use_word_list: bool = True) -> str:
    """Rejoin words broken by a hyphen at a line end; see the module docstring.

    `words` overrides the word list (tests); by default `word_list()` is used,
    or none when `use_word_list` is false.
    """
    if "-\n" not in text and "‐\n" not in text and f"{SOFT_HYPHEN}\n" not in text:
        return text
    if words is None and use_word_list:
        words = word_list()
    seen = Counter(_key(w) for w in _WORD.findall(text))
    out: list[str] = []
    prose: list[str] = []
    in_code = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            if not in_code:
                out += _rejoin_lines(prose, seen, words)
                prose = []
            in_code = not in_code
            out.append(line)
        elif in_code:
            out.append(line)
        else:
            prose.append(line)
    out += _rejoin_lines(prose, seen, words)
    return "\n".join(out)
