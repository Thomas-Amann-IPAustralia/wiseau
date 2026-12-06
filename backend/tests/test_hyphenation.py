"""Words broken by a hyphen at a line end are rejoined (ADR-060).

Most tests pass a small word list so they do not depend on the machine's
Tesseract; one checks the real list when Tesseract's tools are installed.
"""

from __future__ import annotations

import shutil

import pytest

from parsers import hyphenation
from parsers.cleaner import clean_markdown
from parsers.hyphenation import rejoin_line_end_hyphens

WORDS = frozenset({"conversations", "resolution", "long", "term", "long-term", "self-aware", "feldspar", "bearing",
                   "productive", "ness", "productiveness", "below", "somewhere", "timber", "tug", "tower", "like"})


def join(text: str, words=WORDS) -> str:
    return rejoin_line_end_hyphens(text, words, use_word_list=words is not None)


# --- what is joined, and how --------------------------------------------------


def test_a_word_broken_by_the_line_is_rejoined():
    assert join("we study con-\nversations") == "we study conversations"


def test_punctuation_stuck_to_the_second_half_moves_with_it():
    assert join("its resolu-\ntion, and more") == "its resolution,\nand more"


def test_the_rest_of_the_second_line_keeps_its_line_and_indentation():
    assert join("- a list item resolu-\n  tion continues here") == "- a list item resolution\n  continues here"


def test_a_listed_compound_keeps_its_hyphen():
    assert join("the long-\nterm effects") == "the long-term\neffects"
    assert join("self-\naware bots") == "self-aware\nbots"


def test_the_document_decides_before_the_word_list():
    # The word list has "long-term"; this document writes "longterm" elsewhere.
    assert join("a longterm plan, the long-\nterm view") == "a longterm plan, the longterm\nview"
    # Neither form is listed, but the document writes "fission-track" on one line.
    assert join("fission-track dating; fission-\ntrack ages") == "fission-track dating; fission-track\nages"


def test_two_listed_words_make_a_compound_but_a_suffix_does_not():
    assert join("feldspar-\nbearing rock") == "feldspar-bearing\nrock"
    assert join("its productive-\nness") == "its productiveness"
    # "tug" is under four letters: too short to call it a second word.
    assert join("a timber-\ntug") == "a timbertug"


def test_an_unlisted_word_is_joined_solid():
    assert join("die sukzes-\nsiven Schritte") == "die sukzessiven\nSchritte"


def test_a_kept_compound_keeps_the_hyphen_character_printed():
    assert join("the long‐\nterm view") == "the long‐term\nview"


def test_a_soft_hyphen_is_always_joined():
    assert join("long­\nterm") == "longterm"


def test_a_chain_of_breaks_is_rejoined():
    assert join("con-\nver-\nsations") == "conversations"


def test_without_a_word_list_only_the_document_decides():
    assert join("the long-\nterm view", words=None) == "the longterm\nview"
    assert join("long-term goals; the long-\nterm view", words=None) == "long-term goals; the long-term\nview"


# --- what is left alone -------------------------------------------------------


@pytest.mark.parametrize("text", [
    "Anglo-\nSaxon",                    # a capital starts the next line
    "the 1990s-\nstyle",                # digits before the letters
    "pre-\n2020 data",                  # a digit starts the next line
    "a list-\n- next item",             # a list marker
    "quoted-\n> text",                  # a block quote
    "a heading-\n# Next",               # a heading
    "a paragraph-\n\nnext paragraph",   # a blank line between
    "| cell con- | b |\nversations",    # a table row
    "an en dash –\nnext",          # not a hyphen
    "a-b\nc",                           # a hyphen inside the line
])
def test_other_line_ends_are_left_as_printed(text):
    assert join(text) == text


def test_fenced_code_is_left_alone():
    text = "```\nsome-\ncode\n```\ncon-\nversations"
    assert join(text) == "```\nsome-\ncode\n```\nconversations"


def test_a_second_pass_changes_nothing():
    once = join("we study human-\nhuman con-\nversations, resolu-\ntion; the long-\nterm")
    assert join(once) == once


# --- through the normalizer ---------------------------------------------------


def test_clean_markdown_rejoins_a_break_with_trailing_space(monkeypatch):
    monkeypatch.setattr(hyphenation, "word_list", lambda: WORDS)
    assert clean_markdown("con- \nversations") == "conversations\n"
    assert clean_markdown(clean_markdown("the long-\nterm")) == "the long-term\n"


def test_word_list_can_be_turned_off(monkeypatch):
    monkeypatch.setenv("WISEAU_WORDLIST", "")
    hyphenation.word_list.cache_clear()
    try:
        assert hyphenation.word_list() is None
    finally:
        hyphenation.word_list.cache_clear()


def test_word_list_from_a_file(monkeypatch, tmp_path):
    listed = tmp_path / "words.txt"
    listed.write_text("Long-term\nresolution\n", encoding="utf-8")
    monkeypatch.setenv("WISEAU_WORDLIST", str(listed))
    hyphenation.word_list.cache_clear()
    try:
        assert hyphenation.word_list() == frozenset({"long-term", "resolution"})
    finally:
        hyphenation.word_list.cache_clear()


@pytest.mark.skipif(not (shutil.which("combine_tessdata") and shutil.which("dawg2wordlist")
                         and hyphenation._tessdata_model()), reason="Tesseract's English model and tools not installed")
def test_tesseract_word_list_is_read(monkeypatch):
    monkeypatch.delenv("WISEAU_WORDLIST", raising=False)
    hyphenation.word_list.cache_clear()
    try:
        words = hyphenation.word_list()
        assert words is not None and len(words) > 100_000
        assert {"conversations", "long-term", "self-aware"} <= words
    finally:
        hyphenation.word_list.cache_clear()
