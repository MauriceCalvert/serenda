"""Surface-form vocabulary and provenance (annotation.md S6).

The ASCII->glyph upgrade is scoped to note tokens, so ordinary words survive;
`brief_hash` is a stable digest, not the salted built-in `hash`, so one brief
always stamps the same six hex.
"""

from annotation import vocab
from annotation.provenance import brief_hash
from common.testing.dto_builders import a_brief


class CheckGlyphUpgrade:
    def check_accidentals_upgrade_to_glyphs(self) -> None:
        assert vocab.to_glyphs("D#m") == "D\u266fm"
        assert vocab.to_glyphs("Eb major") == "E\u266d major"

    def check_ordinary_words_are_untouched(self) -> None:
        # 'bass', 'subject', 'Freude' each contain a bare '#'/'b'-adjacent letter
        # but no NOTE letter + accidental, so nothing is upgraded.
        assert vocab.to_glyphs("bass subject Freude") == "bass subject Freude"

    def check_source_holds_no_literal_glyph(self) -> None:
        # L019: the source file is ASCII; the glyphs come from code points.
        import annotation.vocab as module
        raw = open(module.__file__, "rb").read()
        assert all(b < 128 for b in raw), "vocab.py must be pure-ASCII source (L019)"


class CheckKeyAndPitch:
    def check_key_words(self) -> None:
        assert vocab.key_words("G") == "G major"
        assert vocab.key_words("Am") == "A minor"
        assert vocab.key_words("Eb") == "Eb major"

    def check_pitch_name_is_sharp_default_scientific(self) -> None:
        assert vocab.pitch_name(60) == "C4", "middle C (L025)"
        assert vocab.pitch_name(61) == "C#4"
        assert vocab.pitch_name(84) == "C6"


class CheckProvenance:
    def check_brief_hash_is_stable(self) -> None:
        brief = a_brief(home_key="C", seed=13)
        assert brief_hash(brief) == brief_hash(brief), "same brief -> same stamp"
        assert len(brief_hash(brief)) == 6

    def check_brief_hash_distinguishes_briefs(self) -> None:
        assert brief_hash(a_brief(home_key="C")) != brief_hash(a_brief(home_key="G"))
