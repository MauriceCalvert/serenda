"""Catalogue key-cell -> canonical engraved key spelling (S3 of the spec).

The catalogue ``Key`` column is human-spelled and already enharmonic-correct
(``C# minor``, ``Eb major`` with the U+266F/U+266D glyphs), but it is noisy:
abbreviations (``Maj.``), modal keys (``G Dorian``), and ambiguous alternates
(``Bb major / G major``). This module canonicalises the clean cases and *flags*
everything else -- a key that does not parse to a plain major/minor tonic is never
silently guessed (CLAUDE.md: "if there is any doubt, throw"; here the doubt is
surfaced as ``None`` for the caller to flag for review, since a modal/ambiguous key
means the piece is almost certainly out of scope).

Glyphs are produced from code points (``chr(0x266F)`` sharp, ``chr(0x266D)`` flat),
never written literally in source (CLAUDE.md notation rule / L019).
"""
from __future__ import annotations

import re

SHARP: str = chr(0x266F)   # glyph from code point, never the literal (CLAUDE.md L026)
FLAT: str = chr(0x266D)
_TONICS: frozenset[str] = frozenset("ABCDEFG")
# tonic letter, optional accidental glyph, then a mode word (major/minor/Maj./min).
_KEY_RE: re.Pattern[str] = re.compile(
    rf"^([A-G])([{SHARP}{FLAT}]?)\s+(maj|min)", re.IGNORECASE)


def canonical_key(cell: str) -> str | None:
    """Canonicalise one catalogue key cell to ``<tonic><acc?> <Mode>`` (Mode in
    {``Major``, ``Minor``}), or ``None`` if it is modal / ambiguous / unparseable.

    ``None`` is the "flag for review" signal, not a fallback: a kept piece whose
    key does not canonicalise is a validator reject (S6), because every in-scope
    keyboard/consort work has a plain major/minor key.
    """
    assert isinstance(cell, str), f"key cell must be str, got {type(cell)!r}"
    text = cell.strip()
    if "/" in text:
        return None                      # ambiguous alternate -- flag, never pick one
    m = _KEY_RE.match(text)
    if m is None:
        return None                      # modal (Dorian) or junk -- flag
    tonic, acc, mode = m.group(1).upper(), m.group(2), m.group(3).lower()
    assert tonic in _TONICS, f"unreachable: regex admitted non-tonic {tonic!r}"
    word = "Major" if mode == "maj" else "Minor"
    return f"{tonic}{acc} {word}"
