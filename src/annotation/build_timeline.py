"""The operator-facing companion (annotation.md S8): the same annotation data
as a bar-by-bar reading-order timeline, all layers merged chronologically.

Because the operator cannot read a staff, this -- not the under-staff labels --
is what he reads, and it is generated from the SAME marks and spans (S3), so the
two views cannot disagree. Modulations render as words here (`Mod G major`)
where the engraved mark is compact (`Mod G`); both are the same datum.
"""

import itertools

from annotation import vocab
from annotation.model import LAYER_TONAL, Mark, Span, TimelineRow
from common.domain import ResolvedBrief

# Within-bar cell order: baseline fields first (negative), then modulations,
# cadences, rhetorical marks, then the voice spans.
_RANK_MOD:        int = 0
_RANK_CADENCE:    int = 1
_RANK_RHETORICAL: int = 2
_RANK_SPAN:       int = 3


def _mark_cell(mark: Mark) -> str:
    """The reading-order cell for a mark: a modulation as words, a section
    letter spelled out, everything else verbatim."""
    if mark.text.startswith("Mod "):
        return "Mod " + vocab.key_words(mark.text[len("Mod "):])
    if mark.layer == LAYER_TONAL:
        return mark.text                       # a cadence type
    if len(mark.text) == 1 and mark.text.isalpha():
        return f"Section {mark.text}"          # a section letter
    return mark.text                           # an Idiom change


def _mark_rank(mark: Mark) -> int:
    if mark.text.startswith("Mod "):
        return _RANK_MOD
    if mark.layer == LAYER_TONAL:
        return _RANK_CADENCE
    return _RANK_RHETORICAL


def build_timeline(
    *,
    brief: ResolvedBrief,
    marks: tuple[Mark, ...],
    spans: tuple[Span, ...],
) -> tuple[TimelineRow, ...]:
    """Merge the marks and spans into one row per bar of change (S8). Bar 1
    carries the baseline: Occasion / Form / Idiom / Key, then the bar-1 spans."""
    occasion: str = brief.occasion if brief.occasion else brief.genre
    idiom: str = brief.idiom if brief.idiom is not None else "-"
    baseline: tuple[str, ...] = (
        f"Occasion {occasion}",
        f"Form {brief.composition_model}",
        f"Idiom {idiom}",
        f"Key {vocab.key_words(brief.home_key)}",
    )
    cells: list[tuple[int, int, str]] = [
        (1, -len(baseline) + i, cell) for i, cell in enumerate(baseline)
    ]
    cells.extend((m.bar, _mark_rank(m), _mark_cell(m)) for m in marks)
    cells.extend(
        (s.start_bar, _RANK_SPAN, f"{s.text} ({vocab.voice_short(s.voice)})")
        for s in spans
    )
    cells.sort(key=lambda c: (c[0], c[1], c[2]))
    rows: list[TimelineRow] = [
        TimelineRow(bar=bar, cells=tuple(cell for _bar, _rank, cell in group))
        for bar, group in itertools.groupby(cells, key=lambda c: c[0])
    ]
    return tuple(rows)
