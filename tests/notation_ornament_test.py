"""Composed ornament signs, planner -> page (operator ruling 2026-07-03).

The cadence renderer realises the cadential-trill TELL as a sign exactly
when the drawn template does not write the trill out; the writers engrave
whatever the surface carries and never invent a sign.
"""

from fractions import Fraction

import pytest

from common.constants import (
    CADENCE_TELL_TRILL,
    CADENCE_TEMPLATE_FOR_TYPE,
    CADENCE_TEMPLATES_PATH,
    ORNAMENT_TRILL,
)
from common.testing.dto_builders import a_brief, a_cadence_spec, a_grid, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from cadence.cadence_renderer import load_cadence_template, render_cadence
from output.score_source import build_score_source
from output.score_types import NotatedNote
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _render(tells, template=None):
    loaded = load_cadence_template(
        templates_path=CADENCE_TEMPLATES_PATH,
        name=template if template is not None else CADENCE_TEMPLATE_FOR_TYPE["PAC"],
        metre=(4, 4),
    )
    spec = a_cadence_spec(
        bar=2, bars=loaded.bars, tells=tells, template=template,
        octaves={
            0: [4] * len(loaded.soprano.degrees),
            1: [2] * len(loaded.bass.degrees),
        },
    )
    return render_cadence(
        spec=spec, metre=(4, 4), templates_path=CADENCE_TEMPLATES_PATH,
    )


class CheckTrillTellRealisation:
    def check_plain_template_signs_the_penultimate_soprano_note(self) -> None:
        notes = _render(tells=(CADENCE_TELL_TRILL,))
        soprano = min(n.voice for n in notes)
        line = sorted((n for n in notes if n.voice == soprano), key=lambda n: n.onset)
        assert line[-2].ornament == ORNAMENT_TRILL, (
            "the tell must land as a sign on the note resolving over the dominant"
        )
        assert all(n.ornament is None for n in line if n is not line[-2])
        assert all(n.ornament is None for n in notes if n.voice != soprano)

    def check_trillata_writes_out_no_sign(self) -> None:
        notes = _render(tells=(CADENCE_TELL_TRILL,), template="cadenza_trillata")
        assert all(n.ornament is None for n in notes), (
            "signing a written-out trill would sound it twice"
        )

    def check_no_tell_no_sign(self) -> None:
        notes = _render(tells=())
        assert all(n.ornament is None for n in notes)


class CheckOrnamentThroughTheWriters:
    def _emit(self, tmp_path, *, sign=ORNAMENT_TRILL, written=None):
        notes = [
            a_note(pitch=71, onset=_f(0), duration=_f(1, 2), voice=0, degree=7),
            a_note(pitch=72, onset=_f(1, 2), duration=_f(1, 2), voice=0, degree=1),
        ]
        import dataclasses
        if written:
            notes[:1] = [
                a_note(pitch=pitch, onset=i * written, duration=written, voice=0, degree=degree)
                for i, (pitch, degree) in enumerate(((71, 7), (72, 1), (71, 7), (69, 6)))
            ]
        else:
            notes[0] = dataclasses.replace(notes[0], ornament=sign)
        scoring = formed(a_scoring(), formation="keyboard_2")
        stream, header = build_score_source(
            notes=notes, grid=a_grid(slots=(a_slot(start=_f(0), end=_f(64)),)),
            brief=a_brief(), scoring=scoring, total_bars=1, tempo_bpm=96,
        )
        config = config_for(scoring)
        layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
        return stream, header, config, layout, tmp_path

    def check_sign_rides_the_attack_piece_only(self, tmp_path) -> None:
        stream, *_ = self._emit(tmp_path)
        trilled = [n for n in stream if n.ornament is not None]
        assert len(trilled) == 1 and trilled[0].onset == _f(0)

    @pytest.mark.parametrize(("sign", "glyph"), [("trill", "trill-mark"), ("turn", "turn"), ("mordent", "mordent"),
                                                         ("upper_mordent", "inverted-mordent"),
                                                         ("inverted_turn", "inverted-turn")])
    def check_musicxml_emits_the_planned_glyph(self, tmp_path, sign, glyph) -> None:
        from output.musicxml_writer import write_musicxml
        from xml.etree.ElementTree import fromstring
        stream, header, config, layout, tmp = self._emit(tmp_path, sign=sign)
        path = tmp / "orn.musicxml"
        write_musicxml(notes=stream, tags=layout.tags, header=header, config=config, path=path, homes=layout.homes)
        text = path.read_text(encoding="utf-8")
        root = fromstring(text[text.index("<score-partwise"):])
        assert len(root.findall(f".//ornaments/{glyph}")) == 1

    def check_lilypond_emits_trill_post_event(self, tmp_path) -> None:
        from output.lilypond_writer import write_lilypond
        stream, header, config, layout, tmp = self._emit(tmp_path)
        path = tmp / "orn.ly"
        write_lilypond(notes=stream, tags=layout.tags, header=header, config=config, path=path, homes=layout.homes)
        text = path.read_text(encoding="utf-8")
        assert text.count("\\trill") == 1
        assert "b'2\\trill" in text

    @pytest.mark.parametrize(("duration", "glyph"), [(_f(1, 32), "32nd"), (_f(1, 64), "64th")])
    def check_written_out_ornament_remains_unsigned_score_notes(self, tmp_path, duration, glyph) -> None:
        from output.lilypond_writer import write_lilypond
        from output.musicxml_writer import write_musicxml

        stream, header, config, layout, tmp = self._emit(tmp_path, written=duration)
        opening = [n for n in stream if not n.is_rest and n.onset < 4 * duration]
        assert [n.duration for n in opening] == [duration] * 4
        assert all(n.ornament is None for n in opening)
        kwargs = dict(notes=stream, tags=layout.tags, header=header, config=config, homes=layout.homes)
        xml, ly = tmp / "orn.musicxml", tmp / "orn.ly"
        write_musicxml(**kwargs, path=xml)
        write_lilypond(**kwargs, path=ly)
        assert xml.read_text(encoding="utf-8").count(f"<type>{glyph}</type>") == 4
        assert f"b'{duration.denominator}" in ly.read_text(encoding="utf-8")

    def check_rest_never_carries_a_sign(self) -> None:
        with pytest.raises(AssertionError, match="sentinel"):
            NotatedNote(
                onset=_f(0), duration=_f(1, 4), bar=1, voice=0, is_rest=True,
                midi=-1, letter="", alter=0, octave=0,
                tie_start=False, tie_stop=False, ornament=ORNAMENT_TRILL,
            )

    def check_unknown_sign_rejected(self) -> None:
        with pytest.raises(AssertionError, match="unknown"):
            NotatedNote(
                onset=_f(0), duration=_f(1, 4), bar=1, voice=0, is_rest=False,
                midi=60, letter="C", alter=0, octave=4,
                tie_start=False, tie_stop=False, degree=1, ornament="wiggle",
            )

@pytest.mark.parametrize(("sign", "auxiliary"), [("mordent", 74), ("upper_mordent", 77)])
def check_mordent_releases_to_main_within_the_host(sign: str, auxiliary: int) -> None:
    from dataclasses import replace

    from output.ornament_realise import realise_ornaments

    host = replace(a_note(pitch=76, onset=_f(0), duration=_f(1, 8), voice=0, degree=3),
                   ornament=sign)
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1, 8)),))
    sounded = realise_ornaments(notes=[host], grid=grid)
    assert [n.pitch for n in sounded] == [76, auxiliary, 76]
    assert [n.onset for n in sounded] == [_f(0), _f(1, 32), _f(1, 16)]
    assert [n.duration for n in sounded] == [_f(1, 32), _f(1, 32), _f(1, 16)]
    short = a_grid(slots=(a_slot(start=_f(0), end=_f(1, 16)),))
    with pytest.raises(AssertionError, match="must fit one harmonic slot"):
        realise_ornaments(notes=[host], grid=short)


def check_inverted_turn_reverses_the_auxiliaries_in_the_same_host() -> None:
    from dataclasses import replace

    from output.ornament_realise import realise_ornaments

    host = a_note(pitch=76, onset=_f(0), duration=_f(1, 8), voice=0, degree=3)
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1, 8)),))
    for sign, pitches in (("turn", [77, 76, 74, 76]), ("inverted_turn", [74, 76, 77, 76])):
        sounded = realise_ornaments(notes=[replace(host, ornament=sign)], grid=grid)
        assert [n.pitch for n in sounded] == pitches
        assert [n.onset for n in sounded] == [i * _f(1, 32) for i in range(4)]
        assert [n.duration for n in sounded] == [_f(1, 32)] * 4
