"""The LilyPond output sink for the annotation (annotation.md S2, S5).

The LilyPond sink emits the header markup block and the boundary ``\\mark``
tokens; it is OFF by default -- verified in notation_*_test that the urtext
bytes are unchanged -- so these fixtures check the ON path. There is no
MusicXML annotation sink: annotations engrave to the ``.ly`` only, so the
``.mxl`` stays the clean urtext MuseScore imports (operator 2026-07-09).
"""

from annotation.model import Annotation, Mark, LAYER_TONAL
from output import annotation_ly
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
            spans=(), timeline=(),
        )
        sharp: str = chr(0x266F)   # ASCII source, glyph from code point (L019)
        assert f"F{sharp}m" in annotation_ly.mark_tokens(annotation)[2]
