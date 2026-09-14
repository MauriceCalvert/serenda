"""MusicXML annotation sink -- the `.mxl` analysis overlay for auditioning (annotation.md S5/S5a).

Restores the capability commit 250dd269 removed (the old `annotation_mx.py`, ".ly only", when the
`<lyric>` sink broke the MuseScore import), now covering the keys/chords BANDS added since. A
MuseScore import shows the tonal journey (keys band, above the treble), the harmonic grid's per-bar
roman numerals (chords band, below the bass -- the seam pivots included) and the boundary marks.
Everything is a `<direction>` carrying left-aligned `words` -- a boundary mark bold, the running
text plain -- never a boxed `<rehearsal>` (MuseScore frames and centres those, refused 2026-08-24)
and never a `<lyric>`, so the import stays clean. Consumes the annotation read-only.
"""
from __future__ import annotations

from fractions import Fraction
from xml.etree.ElementTree import Element, SubElement

from annotation import vocab
from annotation.annotation_render import marks_by_bar
from annotation.model import Annotation
from output.bar_geometry import BarGeometry
from output.mx_support import sub

# Which staff a channel rides on a grand staff (S5a): the tonal journey and the boundary marks
# sit ABOVE the treble; the harmonic grid's chords sit BELOW the bass, the figured-bass seat.
_KEY_STAFF: int = 1
_CHORD_STAFF: int = 2
_WORDS_SIZE: str = "8"
# A boundary mark is a small bold heading, NOT a boxed rehearsal mark: MuseScore frames
# a <rehearsal> and centres it, which the operator refused (boxes gone, smaller font,
# left-aligned 2026-08-24). It reads as plain bold words a touch larger than the running text.
_MARK_SIZE: str = "9"
# Every running direction reads from its anchor rightward -- the label starts ABOVE the item
# it names, never centred over the span (the MusicXML analogue of the .ly self-alignment-X=LEFT,
# operator 2026-07-08/2026-08-24). justify sets multi-line justification, halign the anchor edge.
_LEFT_ALIGN: dict[str, str] = {"justify": "left", "halign": "left"}


def _bar_of(*, offset: Fraction, geometry: BarGeometry) -> int:
    """The 1-based bar containing a whole-note `offset` (a `Band` start), accumulating bar
    lengths from the first bar so a metre change (unequal bars) still lands right."""
    acc: Fraction = Fraction(0)
    for bar in range(geometry.first_bar, geometry.total_bars + 1):
        acc += geometry.bar_length_of(bar)
        if offset < acc:
            return bar
    return geometry.total_bars


def _band_by_bar(bands: tuple, *, geometry: BarGeometry) -> dict[int, str]:
    """Join a band's segment texts by their START bar (two slots in one bar -> "I V"), so the
    chord line is one readable direction per bar rather than an overlapping stack."""
    grouped: dict[int, list[str]] = {}
    for band in bands:
        grouped.setdefault(_bar_of(offset=band.start, geometry=geometry), []).append(
            vocab.to_glyphs(band.text))
    return {bar: " ".join(texts) for bar, texts in grouped.items()}


def measure_directions(
    *, annotation: Annotation, geometry: BarGeometry, homes: dict[int, int],
) -> dict[int, list[tuple[str, int, str, bool]]]:
    """`bar -> [(placement, staff, text, is_mark)]`: the boundary marks (bold words, above), the
    keys band (above staff 1), the chords band (below staff 2) and each span at its start bar on
    its voice's home staff. Text is glyph-upgraded here (the IR stays ASCII, S6)."""
    out: dict[int, list[tuple[str, int, str, bool]]] = {}
    for bar, text in marks_by_bar(annotation).items():
        out.setdefault(bar, []).append(("above", _KEY_STAFF, vocab.to_glyphs(text), True))
    for bar, text in _band_by_bar(annotation.keys, geometry=geometry).items():
        out.setdefault(bar, []).append(("above", _KEY_STAFF, text, False))
    for bar, text in _band_by_bar(annotation.chords, geometry=geometry).items():
        out.setdefault(bar, []).append(("below", _CHORD_STAFF, text, False))
    for span in annotation.spans:
        staff: int = homes.get(span.voice, _KEY_STAFF)
        placement: str = "above" if staff == _KEY_STAFF else "below"
        out.setdefault(span.start_bar, []).append(
            (placement, staff, vocab.to_glyphs(span.text), False))
    for bar, staff, text in _artefacts_by_bar(annotation, geometry=geometry, homes=homes):
        placement = "above" if staff == _KEY_STAFF else "below"
        out.setdefault(bar, []).append((placement, staff, text, False))
    return out


def _artefacts_by_bar(
    annotation: Annotation, *, geometry: BarGeometry, homes: dict[int, int],
) -> list[tuple[int, int, str]]:
    """`(bar, staff, joined text)` per bar and staff for the artefact channel.

    A `<direction>` anchors to a MEASURE, not to a note, so several artefacts in one bar join
    into one readable label ("passing neighbour") rather than stacking directions the importer
    would overprint. The `.ly` keeps the onset-precise line (each label under its own note);
    this is the coarser MuseScore-auditioning view of the same data, and the difference is
    deliberate -- MusicXML's `<lyric>` sink is the one that broke the import (retired
    2026-07-10), so the overlay stays in `<direction>` words."""
    grouped: dict[tuple[int, int], list[str]] = {}
    for a in annotation.artefacts:
        staff: int = homes.get(a.voice, _KEY_STAFF)
        bar: int = _bar_of(offset=a.start, geometry=geometry)
        grouped.setdefault((bar, staff), []).append(vocab.to_glyphs(a.text))
    return [(bar, staff, " ".join(texts)) for (bar, staff), texts in sorted(grouped.items())]


def bar_directions(*, annotation: "Annotation | None", geometry: BarGeometry,
                   notes: tuple, tags: tuple) -> "dict[int, list[tuple[str, int, str, bool]]] | None":
    """The per-bar `<direction>` data for the writer, or None when unannotated. Derives each
    voice's home staff from the stream (a span sits on its voice's staff; bands/marks are
    voice-agnostic), then delegates to `measure_directions`."""
    if annotation is None:
        return None
    homes: dict[int, int] = {}
    for i, note in enumerate(notes):
        homes.setdefault(note.voice, tags[i].staff_index)
    return measure_directions(annotation=annotation, geometry=geometry, homes=homes)


def append_directions(
    *, measure: Element, entries: list[tuple[str, int, str, bool]], grand_staff: bool,
) -> None:
    """Append one bar's `<direction>` elements to a measure. Every channel is a left-aligned
    `<words>` so the label starts above the item it names: a boundary mark is bold at `_MARK_SIZE`
    (no boxed/centred `<rehearsal>` -- operator 2026-08-24), the running text plain at `_WORDS_SIZE`.
    On a grand staff the `<staff>` selects treble (above) / bass (below); a single-staff or
    per-voice part carries no `<staff>`."""
    for placement, staff, text, is_mark in entries:
        direction: Element = SubElement(measure, "direction", {"placement": placement})
        dtype: Element = SubElement(direction, "direction-type")
        if is_mark:
            sub(dtype, "words", text, **{"font-size": _MARK_SIZE, "font-weight": "bold", **_LEFT_ALIGN})
        else:
            sub(dtype, "words", text, **{"font-size": _WORDS_SIZE, **_LEFT_ALIGN})
        if grand_staff:
            sub(direction, "staff", str(staff))
