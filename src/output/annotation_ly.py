"""LilyPond annotation sink (annotation.md S2, S5, S5a).

The engraved PDF gets THREE running annotation channels (the plan-header block is
removed -- S4): the Tonal/Rhetorical boundary marks as ``\\mark`` rehearsal marks
spliced into the ``\\global`` spine at the barline, the per-voice Thematic/Textural
SPANS as time-aligned analysis lyric lines under each voice's staff, and the
piece-anchored BANDS -- the tonal journey above the treble staff and the harmonic
grid's per-slot chord below the bass staff (S5a). Accidentals
are upgraded to glyphs here (LilyPond is UTF-8). The ``.mxl`` stays the clean
urtext the operator auditions -- the running detail lives in the ``.ly``/PDF and
the timeline (the 2026-07-09 policy; the span lyric sink re-homed to LilyPond
2026-07-10, operator ruling, replacing the retired MusicXML ``<lyric>`` sink)."""

from fractions import Fraction

from annotation import vocab
from annotation.model import Annotation, Artefact, Band, Span
from annotation.annotation_render import marks_by_bar
from output.bar_geometry import BarGeometry

# Which staff each band line rides on (S5a). The tonal JOURNEY sits above the
# treble staff, where a reader looks for "where are we now"; the harmonic GRID
# sits below the bass staff, the seat a figured bass has occupied since Bach.
_KEY_STAFF:   int = 1
_CHORD_STAFF: int = 2


def _quote(text: str) -> str:
    """A LilyPond markup string literal: backslash and quote are escaped."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def mark_tokens(annotation: Annotation) -> dict[int, str]:
    """Bar -> the ``\\mark`` token for that bar's joined boundary marks (S5)."""
    return {
        bar: f"\\mark \\markup \\small {_quote(text)}"
        for bar, text in marks_by_bar(annotation).items()
    }


def _multiplier(total: Fraction) -> str:
    """The LilyPond duration multiplier for a length given in whole notes, so a
    lyric syllable occupies exactly that much time."""
    return str(total.numerator) if total.denominator == 1 else f"{total.numerator}/{total.denominator}"


def _whole_notes(start_bar: int, end_bar: int, geometry: BarGeometry) -> str:
    """The multiplier for bars ``[start_bar, end_bar]`` -- their total length."""
    total: Fraction = sum(
        (geometry.bar_length_of(b) for b in range(start_bar, end_bar + 1)), Fraction(0),
    )
    return _multiplier(total)


def _band_line(bands: tuple[Band, ...], *, staff: int, style: str) -> str:
    """One band line as a ``\\new Lyrics`` context (S5a).

    Unlike a span line this carries no ``\\skip`` prologue: the bands tile the
    piece from its start, which the annotation validator proves, so every syllable
    is placed by its own duration alone."""
    align: str = (
        'alignAboveContext = "up"' if staff == _KEY_STAFF
        else 'alignBelowContext = "down"'
    )
    toks: list[str] = [
        f"\\markup {{ {style} {_quote(vocab.to_glyphs(b.text))} }} "
        f"1*{_multiplier(b.end - b.start)}"
        for b in bands
    ]
    return f"\\new Lyrics \\with {{ {align} }} \\lyricmode {{ " + " ".join(toks) + " }"


def band_lyric_lines(annotation: Annotation) -> dict[int, list[str]]:
    """Per staff (1 upper / 2 lower), the piece-anchored band lines (S5a): the
    tonal JOURNEY above the treble and the harmonic grid's per-slot CHORD below
    the bass. Empty bands -> no lines (clean urtext)."""
    out: dict[int, list[str]] = {1: [], 2: []}
    if annotation.keys:
        out[_KEY_STAFF].append(
            _band_line(annotation.keys, staff=_KEY_STAFF, style="\\bold \\fontsize #-1"))
    if annotation.chords:
        out[_CHORD_STAFF].append(
            _band_line(annotation.chords, staff=_CHORD_STAFF, style="\\sans \\fontsize #-2"))
    return out


def artefact_lyric_lines(
    annotation: Annotation, homes: dict[int, int],
) -> dict[int, list[str]]:
    """Per staff (1 upper / 2 lower), one ``\\new Lyrics`` context per voice naming the
    dissonance ARTEFACTS that voice carries (S5b).

    Onset-precise rather than bar-granular, because that is the entire point of the line: a bar
    may carry three artefacts and each label has to sit under the note it names. Placed nearest
    the staff by the writer, so the reading order down a system is journey -> role -> notes ->
    artefacts -> chords. Empty artefacts -> no lines (clean urtext)."""
    grouped: dict[int, list[Artefact]] = {}
    for a in annotation.artefacts:
        grouped.setdefault(a.voice, []).append(a)
    out: dict[int, list[str]] = {1: [], 2: []}
    for voice, items in sorted(grouped.items()):
        staff: int = homes.get(voice, 1)
        toks: list[str] = []
        cursor: Fraction = Fraction(0)
        for a in sorted(items, key=lambda x: x.start):
            # A voice is a monophonic strand, so its artefacts cannot overlap; two syllables
            # cannot occupy one instant, and a silent clamp here would print a label under the
            # wrong note rather than say so.
            assert a.start >= cursor, (
                f"voice {voice} artefact {a.text!r} starts at {a.start}, inside the previous "
                f"label which runs to {cursor} -- artefacts within a voice must not overlap"
            )
            if a.start > cursor:
                toks.append(f"\\skip 1*{_multiplier(a.start - cursor)}")
            label: str = _quote(vocab.to_glyphs(a.text))
            toks.append(
                f"\\markup {{ \\sans \\fontsize #-3 {label} }} "
                f"1*{_multiplier(a.end - a.start)}"
            )
            cursor = a.end
        align: str = 'alignAboveContext = "up"' if staff == 1 else 'alignBelowContext = "down"'
        out[staff].append(
            f"\\new Lyrics \\with {{ {align} }} \\lyricmode {{ " + " ".join(toks) + " }")
    return out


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
