"""The movement ordinal a descriptive final segment claims -- and its four traps.

Measured 2026-07-28 over the 1,892 sources: 699 files match a leading 'N.', but only
635 of those are movement ordinals. The other four classes must each be refused, and
each refusal costs real files if it is missing:

  collection position (57) '3 Minuets_BWV841-843 - 1.Minuet in G, BWV841' -- the
                           segment carries its OWN catalogue number, so the 1 is the
                           collection's position, not a movement of BWV841.
  combined movements   (14) '1.Sinfonia; 8.Chorus Alleluia' -- two movements in one
                           file; claiming the first would silently lose the second.
  sub-lettered         (48) '3f.Et resurrexit', 'Contrapunctus 12a' -- a mirror fugue's
                           two halves share a number; merging them merges two pieces.
  word-ordinal         (68) 'Variation 25' -- no leading digit at all; handled by the
                           declared pattern table, whose shifts are measured against
                           the same work's bwv-style series.

Pure string work over the rules' data (A003), returning a plain claim tuple so the
assembly in source_names stays the only place a SourceName is built.
"""
from __future__ import annotations

import re

_ORDINAL_HEAD = re.compile(r"^(\d+)\.")
_OWN_BWV = re.compile(r"BWV\s?\d|Anh\.?\s?\d", re.IGNORECASE)
_MULTI_HEAD = re.compile(r"^\d+\..*;\s*\d+\.")   # '1.Sinfonia; 8.Chorus'
_MULTI_WORD = re.compile(r";\s*\w+\s+\d")        # 'Contrapunctus 1; Contrapunctus 2'

Claim = tuple[int | None, str, float]


def names_several_movements(tail: str) -> bool:
    """Does this final segment name MORE THAN ONE movement ('1.Sinfonia; 8.Chorus')?

    Public because two callers need the same answer and a second copy of these two
    patterns would be a second source of truth (#0254). `descriptive_ordinal` uses it to
    withhold an ordinal; `source_names` uses it to say WHY none was claimed, so the
    loader can refuse the file instead of defaulting it to ordinal 1 -- which is how
    ordinal 1 became a dumping ground colliding with the real movement 1.
    """
    return _MULTI_HEAD.match(tail) is not None or _MULTI_WORD.search(tail) is not None


def descriptive_ordinal(*, tail: str, word_ordinals: tuple[tuple[re.Pattern[str], int],
                                                           ...],
                        confidence: dict[str, float]) -> Claim:
    """(ordinal, authority, confidence) -- (None, '', 0.0) when the segment claims none.

    The combined-movement guard applies to BOTH branches: a segment naming two
    movements is not one movement whichever pattern matched it, and a
    numeric-branch-only guard would let the word-ordinal loop claim the first number as
    if it stood alone.
    """
    if names_several_movements(tail):
        return None, "", 0.0
    head = _ORDINAL_HEAD.match(tail)
    if head is not None and _OWN_BWV.search(tail) is None:
        return int(head.group(1)), "filename", confidence["filename_suffix"]
    for pattern, shift in word_ordinals:
        found = pattern.match(tail)
        if found is not None:
            return _word_ordinal(found=found, shift=shift, confidence=confidence)
    return None, "", 0.0


def _word_ordinal(*, found: re.Match[str], shift: int,
                  confidence: dict[str, float]) -> Claim:
    """A word-ordinal match, refusing a sub-lettered one.

    'Contrapunctus 12a' and 'Contrapunctus 12b' are the two halves of a mirror fugue --
    two movements. Taking the digits alone would give both ordinal 12 and merge them,
    so a trailing letter means the pattern does not identify the movement and the file
    is reported unsegmented instead.
    """
    if found.re.groups < 2 or not found.group(2):
        return int(found.group(1)) + shift, "filename", confidence["word_ordinal"]
    return None, "", 0.0
