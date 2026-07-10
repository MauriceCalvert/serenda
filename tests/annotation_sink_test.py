"""The LilyPond output sink for the annotation (annotation.md S2, S5).

The LilyPond sink emits the header markup block and the boundary ``\\mark``
tokens; it is OFF by default -- verified in notation_*_test that the urtext
bytes are unchanged -- so these fixtures check the ON path. There is no
MusicXML annotation sink: annotations engrave to the ``.ly`` only, so the
``.mxl`` stays the clean urtext MuseScore imports (operator 2026-07-09).
"""

from fractions import Fraction

from annotation.model import Annotation, LAYER_THEMATIC, LAYER_TONAL, Mark, Span
from output import annotation_ly
from output.bar_geometry import BarGeometry
from tests.annotation_build_test import _annotation


class CheckLilyPondSink:
    def check_header_block_lists_the_fields(self) -> None:
        block = "\n".join(annotation_ly.header_block(_annotation().header))
        assert block.startswith("\\markup \\left-column")
        assert "Occasion invention" in block
        assert "Tension arc (4 regions)" in block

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
