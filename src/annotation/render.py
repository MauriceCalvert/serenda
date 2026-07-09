"""ASCII text renderers for the header block and the operator timeline
(annotation.md S4, S8).

`header_lines` returns the header as text lines with the keys still ASCII
(`Eb`), so a sink can upgrade the accidental to its glyph; `timeline_text` is
the terminal operator artifact, so it upgrades the glyphs itself. The
structural separators (middle dot, em dash) are produced from their code points
(L019), never written as literal glyphs in source.
"""

from annotation import vocab
from annotation.model import Annotation, LAYER_RHETORICAL, LAYER_TONAL, Mark, PlanHeader

_DOT:  str = "\u00b7"   # MIDDLE DOT, the field separator
_DASH: str = "\u2014"   # EM DASH


def _row(pairs: tuple[tuple[str, str], ...]) -> str:
    return f" {_DOT} ".join(f"{label} {value}" for label, value in pairs)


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


def header_lines(header: PlanHeader) -> list[str]:
    """The plan header as text lines (S4). Keys stay ASCII for the sink to
    glyph-upgrade; the field grouping mirrors the design's three-line block."""
    fields = header.fields
    lines: list[str] = [
        _row(fields[0:5]),                          # Occasion..Key
        _row(fields[5:11]),                         # Metre..Scope
        _row(fields[11:14]),                        # Force..Opening register
        "Key areas:  " + "  ".join(f"{key}@{bar}" for bar, key in header.key_areas),
        f"Tension arc ({header.region_count} regions):  "
        + "  ".join(f"{value:.2f}" for value in header.tension_arc),
        "Provenance:  " + f" {_DOT} ".join(
            f"{label} {value}".strip() for label, value in header.provenance
        ),
        f"Scores (diagnostic dashboard {_DASH} not a gate)",
    ]
    lines.extend(
        f"  {line.name:<18} {line.value:<8} {line.gloss}" for line in header.scores
    )
    return lines


def timeline_text(annotation: Annotation) -> str:
    """The operator timeline (S8) as glyph-upgraded reading-order text."""
    rows: list[str] = [
        f"bar {row.bar:>3}   " + f" {_DOT} ".join(row.cells)
        for row in annotation.timeline
    ]
    return vocab.to_glyphs("\n".join(rows) + "\n")
