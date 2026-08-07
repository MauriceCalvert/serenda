"""The LilyPond output sink for the annotation (annotation.md S2, S5, S5a).

The LilyPond sink emits the boundary ``\\mark`` tokens, the per-voice analysis
spans, and the piece-anchored key/chord bands; the plan-header dashboard is no
longer engraved (it duplicates the .trace,
operator 2026-07-18). There is no
MusicXML annotation sink: annotations engrave to the ``.ly`` only, so the
``.mxl`` stays the clean urtext MuseScore imports (operator 2026-07-09).
"""

from fractions import Fraction

from annotation.model import Annotation, Band, LAYER_THEMATIC, LAYER_TONAL, Mark, Span
from output import annotation_ly
from output.bar_geometry import BarGeometry
from tests.annotation_build_test import _annotation


class CheckBandLines:
    """The S5a band sink: the journey above the treble, the chords below the bass."""

    def check_bands_land_on_their_own_staves(self) -> None:
        lines = annotation_ly.band_lyric_lines(_annotation())
        assert len(lines[1]) == 1 and len(lines[2]) == 1
        assert 'alignAboveContext = "up"' in lines[1][0], "the journey rides above the treble"
        assert 'alignBelowContext = "down"' in lines[2][0], "the grid sits below the bass"

    def check_a_band_holds_its_own_duration(self) -> None:
        """A band's syllable lasts exactly `end - start` whole notes, so the label
        sits over the bars it describes -- no `\\skip` prologue, the line tiles."""
        annotation = Annotation(
            header=_annotation().header, marks=(), spans=(),
            chords=(
                Band(start=Fraction(0), end=Fraction(3), text="C"),
                Band(start=Fraction(3), end=Fraction(7, 2), text="G7"),
            ),
        )
        line: str = annotation_ly.band_lyric_lines(annotation)[2][0]
        assert '"C" } 1*3' in line
        assert '"G7" } 1*1/2' in line, "a half-bar slot must not round to a bar"
        assert "\\skip" not in line

    def check_band_labels_are_glyph_upgraded(self) -> None:
        sharp: str = chr(0x266F)   # ASCII source, glyph from code point (L019)
        annotation = Annotation(
            header=_annotation().header, marks=(), spans=(),
            keys=(Band(start=Fraction(0), end=Fraction(1), text="F#m major"),),
            chords=(Band(start=Fraction(0), end=Fraction(1), text="F#m7b5"),),
        )
        lines = annotation_ly.band_lyric_lines(annotation)
        assert f"F{sharp}m7b5" in lines[2][0]
        assert f"F{sharp}m" in lines[1][0]

    def check_no_bands_emits_no_lines(self) -> None:
        """Clean urtext: an annotation with no bands adds no Lyrics context."""
        annotation = Annotation(header=_annotation().header, marks=(), spans=())
        assert annotation_ly.band_lyric_lines(annotation) == {1: [], 2: []}


class CheckLilyPondSink:
    def check_mark_tokens_are_bar_keyed(self) -> None:
        tokens = annotation_ly.mark_tokens(_annotation())
        assert tokens[3].startswith("\\mark \\markup \\small"), "bar 3 modulates to G"
        assert '"Mod G"' in tokens[3]
        # Bar 7 both cadences (PAC) and returns home (Mod C); S7 precedence puts
        # the cadence first in the joined mark.
        assert "PAC (final)" in tokens[7] and "Mod C" in tokens[7]
        assert tokens[7].index("PAC") < tokens[7].index("Mod C")

    def check_glyph_upgrade_reaches_the_ly(self) -> None:
        # A modulation to a sharp key must engrave the glyph, not ASCII '#'.
        annotation = Annotation(
            header=_annotation().header,
            marks=(Mark(bar=2, layer=LAYER_TONAL, text="Mod F#m"),),
            spans=(),
        )
        sharp: str = chr(0x266F)   # ASCII source, glyph from code point (L019)
        assert f"F{sharp}m" in annotation_ly.mark_tokens(annotation)[2]

    def check_span_lyric_lines_place_the_labels(self) -> None:
        """The span sink emits one time-aligned analysis Lyrics line per voice: the
        labels sit under the notes they cover (Vordersatz 2 whole notes, then
        Fortspinnung). Falsifiable: no spans -> no lyric lines (clean urtext)."""
        spans = (
            Span(voice=0, start_bar=1, end_bar=2, layer=LAYER_THEMATIC, text="Vordersatz"),
            Span(voice=0, start_bar=3, end_bar=8, layer=LAYER_THEMATIC, text="Fortspinnung"),
        )
        annotation = Annotation(header=_annotation().header, marks=(), spans=spans)
        geo = BarGeometry(metre=(4, 4), total_bars=8, anacrusis=Fraction(0))
        lines = annotation_ly.span_lyric_lines(annotation, homes={0: 1}, geometry=geo)
        body = "\n".join(lines[1])
        assert "\\new Lyrics" in body and "Vordersatz" in body and "Fortspinnung" in body
        assert "1*2" in body, "the Vordersatz label spans two whole-note bars"
        empty = annotation_ly.span_lyric_lines(
            Annotation(header=_annotation().header, marks=(), spans=()),
            homes={0: 1}, geometry=geo)
        assert empty[1] == [] and empty[2] == [], "no spans -> no analysis lines"
