"""The output sinks for the annotation (annotation.md S2, S4, S5).

The MusicXML sink upgrades accidentals to glyphs and anchors each span to the
first fresh attack of its voice; the LilyPond sink emits the header markup block
and the boundary ``\\mark`` tokens. Both are OFF by default -- verified in
notation_*_test that the urtext bytes are unchanged -- so these fixtures check
the ON path.
"""

from xml.etree.ElementTree import Element

from annotation.model import Annotation, Mark, LAYER_TONAL
from output import annotation_ly, annotation_mx
from output.pitch_letters import midi_of
from output.score_types import NotatedNote
from tests.annotation_build_test import _annotation

from fractions import Fraction

_f = Fraction


def _nn(*, letter: str, octave: int, voice: int, bar: int, onset: Fraction) -> NotatedNote:
    return NotatedNote(
        onset=onset, duration=_f(1, 4), bar=bar, voice=voice, is_rest=False,
        midi=midi_of(letter, 0, octave), letter=letter, alter=0, octave=octave,
        tie_start=False, tie_stop=False, degree=1,
    )


def _stream() -> tuple[NotatedNote, ...]:
    # voice 0 at bars 1 and 5, voice 1 at bar 3 -- matching the fixture's spans.
    return (
        _nn(letter="C", octave=5, voice=0, bar=1, onset=_f(0)),
        _nn(letter="C", octave=3, voice=1, bar=3, onset=_f(2)),
        _nn(letter="E", octave=5, voice=0, bar=5, onset=_f(4)),
    )


class CheckMusicXmlSink:
    def check_header_credits_are_added(self) -> None:
        root = Element("score-partwise")
        annotation_mx.header_credits(root, _annotation())
        credits = root.findall("credit/credit-words")
        assert credits, "the header must emit credit lines"
        assert any("Occasion invention" in c.text for c in credits)
        assert any("Krumhansl" in c.text for c in credits), "the scores dashboard too"

    def check_header_credits_none_is_a_no_op(self) -> None:
        root = Element("score-partwise")
        annotation_mx.header_credits(root, None)
        assert root.findall("credit") == [], "no annotation -> the clean urtext"

    def check_rehearsal_direction_carries_the_text(self) -> None:
        measure = Element("measure")
        annotation_mx.rehearsal_direction(measure, "Mod G \u00b7 IAC", grand_staff=True)
        assert measure.find("direction/direction-type/rehearsal").text == "Mod G \u00b7 IAC"
        assert measure.find("direction").get("placement") == "above"

    def check_spans_anchor_to_the_first_attack_of_their_voice(self) -> None:
        anchors = annotation_mx.lyric_anchors(_annotation(), _stream())
        # voice-0 subject [1-2] -> note index 0; voice-1 development [3-4] -> index 1;
        # voice-0 episode [5-6] -> index 2.
        assert anchors[0] == [("2", "subject")]
        assert ("2", "development") in anchors[1] and ("3", "inversion") in anchors[1]
        assert ("2", "episode") in anchors[2] and ("3", "fragmentation") in anchors[2]

    def check_prepare_returns_none_when_off(self) -> None:
        lyrics, marks = annotation_mx.prepare(None, _stream())
        assert lyrics is None and marks is None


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
        assert "F\u266fm" in annotation_ly.mark_tokens(annotation)[2]
