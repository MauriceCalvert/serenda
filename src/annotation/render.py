"""ASCII text renderer for the running rehearsal marks (annotation.md S5).

`marks_by_bar` joins the coincident tonal/rhetorical marks per bar, keys still
ASCII (`Eb`) for a sink to glyph-upgrade. The field separator (middle dot) is
produced from its code point (L019), never a literal glyph in source.
"""

from annotation import vocab
from annotation.model import Annotation, LAYER_RHETORICAL, LAYER_TONAL, Mark

_DOT:  str = "\u00b7"   # MIDDLE DOT, the field separator


def _mark_precedence(mark: Mark) -> tuple[int, str]:
    """Order coincident marks in one bar (S7): Cadence, then Section, then
    everything else (modulations, idiom changes)."""
    if mark.layer == LAYER_TONAL and not mark.text.startswith("Mod "):
        rank: int = 0                                        # a cadence
    elif mark.layer == LAYER_RHETORICAL and len(mark.text) == 1:
        rank = 1                                             # a section letter
    else:
        rank = 2
    return (rank, mark.text)


def marks_by_bar(annotation: Annotation) -> dict[int, str]:
    """The rehearsal-mark text per bar: coincident marks joined in precedence
    order and glyph-upgraded, ready for a text sink (S5, S7)."""
    grouped: dict[int, list[Mark]] = {}
    for mark in annotation.marks:
        grouped.setdefault(mark.bar, []).append(mark)
    return {
        bar: f" {_DOT} ".join(
            vocab.to_glyphs(mark.text) for mark in sorted(marks, key=_mark_precedence)
        )
        for bar, marks in grouped.items()
    }
