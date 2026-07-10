"""LilyPond annotation sink (annotation.md S2, S4, S5).

The engraved PDF gets THREE annotation channels, optional and OFF by default
(S2.1): the plan header as a left-aligned top-level ``\\markup`` block below the
title, the Tonal/Rhetorical boundary marks as ``\\mark`` rehearsal marks spliced
into the ``\\global`` spine at the barline, and the per-voice Thematic/Textural
SPANS as time-aligned analysis lyric lines under each voice's staff. Accidentals
are upgraded to glyphs here (LilyPond is UTF-8). The ``.mxl`` stays the clean
urtext the operator auditions -- the running detail lives in the ``.ly``/PDF and
the timeline (the 2026-07-09 policy; the span lyric sink re-homed to LilyPond
2026-07-10, operator ruling, replacing the retired MusicXML ``<lyric>`` sink)."""

from fractions import Fraction

from annotation import vocab
from annotation.model import Annotation, PlanHeader, Span
from annotation.render import header_lines, marks_by_bar
from output.bar_geometry import BarGeometry


def _quote(text: str) -> str:
    """A LilyPond markup string literal: backslash and quote are escaped."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def header_block(header: PlanHeader) -> list[str]:
    """The plan header as a top-level left-aligned markup column (S4)."""
    lines: list[str] = ["\\markup \\left-column {", "  \\override #'(baseline-skip . 2.2)"]
    for line in header_lines(header):
        lines.append(f"  \\line {{ \\fontsize #-3 {_quote(vocab.to_glyphs(line))} }}")
    lines.append("}")
    lines.append("")
    return lines


def mark_tokens(annotation: Annotation) -> dict[int, str]:
    """Bar -> the ``\\mark`` token for that bar's joined boundary marks (S5)."""
    return {
        bar: f"\\mark \\markup \\small {_quote(text)}"
        for bar, text in marks_by_bar(annotation).items()
    }


def _whole_notes(start_bar: int, end_bar: int, geometry: BarGeometry) -> str:
    """The LilyPond duration multiplier for bars ``[start_bar, end_bar]`` -- the
    total in whole notes, so a lyric syllable occupies exactly that span."""
    total: Fraction = sum(
        (geometry.bar_length_of(b) for b in range(start_bar, end_bar + 1)), Fraction(0),
    )
    return str(total.numerator) if total.denominator == 1 else f"{total.numerator}/{total.denominator}"


def span_lyric_lines(
    annotation: Annotation, homes: dict[int, int], geometry: BarGeometry,
) -> dict[int, list[str]]:
    """Per staff (1 upper / 2 lower), the analysis ``\\new Lyrics`` contexts: one
    line per (voice, layer), each span a time-aligned syllable so a Thematic
    passage function (`Vordersatz`/`Fortspinnung`/`Epilog`) or Textural treatment
    prints under the notes it labels (S5). Empty spans -> no lines (clean urtext)."""
    grouped: dict[tuple[int, str], list[Span]] = {}
    for s in annotation.spans:
        grouped.setdefault((s.voice, s.layer), []).append(s)
    out: dict[int, list[str]] = {1: [], 2: []}
    for (voice, _layer), spans in sorted(grouped.items()):
        staff: int = homes.get(voice, 1)
        toks: list[str] = []
        cursor: int = geometry.first_bar
        for s in sorted(spans, key=lambda s: s.start_bar):
            if s.start_bar > cursor:
                toks.append(f"\\skip 1*{_whole_notes(cursor, s.start_bar - 1, geometry)}")
            label: str = _quote(vocab.to_glyphs(s.text))
            toks.append(
                f"\\markup {{ \\italic \\fontsize #-2 {label} }} "
                f"1*{_whole_notes(s.start_bar, s.end_bar, geometry)}"
            )
            cursor = s.end_bar + 1
        # Sit the analysis line OUTSIDE the staves: above the treble, below the
        # bass (the PianoStaff context names in lilypond_writer._grand_body).
        align: str = 'alignAboveContext = "up"' if staff == 1 else 'alignBelowContext = "down"'
        out[staff].append(
            f"\\new Lyrics \\with {{ {align} }} \\lyricmode {{ " + " ".join(toks) + " }")
    return out
