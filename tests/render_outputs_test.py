"""The two-render output contract (operator ruling 2026-07-03).

`X.mid` is the SCORE render: mechanical timing, the engraved surface with
its composed ornament signs SOUNDED (deterministic trill realisation), no
performance shaping. `X.human.mid` is the PERFORMANCE render: humanised,
target dialect, consort mix. The `.note` keeps the signed, unexpanded
surface (byte-identity untouched).
"""

from fractions import Fraction

import pytest

from common.constants import ORNAMENT_TRILL
from common.domain import Note
from common.testing.dto_builders import a_grid, a_slot
from common.testing.fakes import BufferMidiWriter
from output.ornament_realise import realise_ornaments

_f = Fraction


def _grid(key: str = "C", raised: frozenset[int] = frozenset()):
    return a_grid(slots=(
        a_slot(start=_f(0), end=_f(64), local_key=key, raised_natural_pcs=raised),
    ))


class CheckTrillRealisation:
    def check_quarter_trill_is_eight_alternating_32nds(self) -> None:
        note = Note(pitch=62, onset=_f(0), duration=_f(1, 4), voice=0,
                    degree=2, ornament=ORNAMENT_TRILL)
        out = realise_ornaments(notes=[note], grid=_grid())
        assert len(out) == 8
        assert [n.pitch for n in out] == [64, 62] * 4, (
            "upper-auxiliary start, strict alternation, main-note end"
        )
        assert all(n.duration == _f(1, 32) for n in out)
        assert out[0].onset == _f(0) and out[-1].onset == _f(7, 32)
        assert all(n.ornament is None for n in out), "the sign is consumed"

    def check_leading_tone_trill_uses_the_tonic_above(self) -> None:
        note = Note(pitch=71, onset=_f(0), duration=_f(1, 8), voice=0,
                    degree=7, ornament=ORNAMENT_TRILL)
        out = realise_ornaments(notes=[note], grid=_grid())
        assert [n.pitch for n in out] == [72, 71, 72, 71], (
            "the auxiliary above the leading tone is the tonic (a semitone)"
        )

    def check_slot_raise_lifts_the_auxiliary(self) -> None:
        # The melodic-minor pair: a trill on raised 6 (F#) in Am under a
        # dominant that raises G sounds its auxiliary as G-sharp, not G.
        note = Note(pitch=66, onset=_f(0), duration=_f(1, 8), voice=0,
                    degree=6, ornament=ORNAMENT_TRILL)
        out = realise_ornaments(
            notes=[note], grid=_grid(key="Am", raised=frozenset({5, 7})),
        )
        assert out[0].pitch == 68, "the slot's raise applies to the auxiliary"

    def check_augmented_second_trill_asserts_frame_fault(self) -> None:
        # A trill whose diatonic auxiliary sits an augmented second above is
        # un-idiomatic; the realiser refuses rather than guessing (D010).
        note = Note(pitch=65, onset=_f(0), duration=_f(1, 8), voice=0,
                    degree=6, ornament=ORNAMENT_TRILL)
        with pytest.raises(AssertionError, match="upper auxiliary"):
            realise_ornaments(
                notes=[note], grid=_grid(key="Am", raised=frozenset({7})),
            )

    def check_unsigned_notes_pass_through_untouched(self) -> None:
        plain = Note(pitch=60, onset=_f(0), duration=_f(1, 4), voice=0, degree=1)
        assert realise_ornaments(notes=[plain], grid=_grid()) == [plain]


class CheckOtherOrnaments:
    @pytest.mark.parametrize(("sign", "pitches", "lengths"), [
        ("turn", [74, 72, 71, 72], [_f(1, 64)] * 4),
        ("mordent", [72, 71, 72], [_f(1, 64), _f(1, 64), _f(1, 32)]),
    ])
    def check_signed_ornaments_fill_the_host_once(self, sign, pitches, lengths) -> None:
        host = Note(pitch=72, onset=_f(1, 8), duration=_f(1, 16), voice=0, degree=1, ornament=sign)
        played = realise_ornaments(notes=[host], grid=_grid())
        assert [n.pitch for n in played] == pitches
        assert [n.duration for n in played] == lengths
        assert played[0].onset == host.onset and played[-1].onset + played[-1].duration == host.onset + host.duration
        assert realise_ornaments(notes=played, grid=_grid()) == played


class CheckTwoRenderContract:
    def _compose(self, tmp_path, humanise_profile, seed=42):
        from driver import compose
        buf = BufferMidiWriter()
        result = compose(
            brief_dict={"genre": "minuet", "affect": "Freude", "home_key": "C",
                        "tension_curve": "arch", "seed": seed},
            output_dir=tmp_path, trace=False,
            humanise_profile=humanise_profile, mid_writer=buf,
        )
        return result, buf

    def check_score_and_performance_renders_both_written(self, tmp_path) -> None:
        result, buf = self._compose(tmp_path, "harpsichord/baroque")
        assert buf.written_paths == [
            tmp_path / "minuet_C_42.mid",
            tmp_path / "minuet_C_42.human.mid",
        ], "score render first, performance render second"
        assert result.mid_path == tmp_path / "minuet_C_42.mid"
        assert result.human_mid_path == tmp_path / "minuet_C_42.human.mid"

    def check_no_profile_means_no_performance_render(self, tmp_path) -> None:
        result, buf = self._compose(tmp_path, None)
        assert len(buf.files) == 1
        assert result.human_mid_path is None

    def check_score_render_sounds_the_trill(self, tmp_path) -> None:
        # The fixture needs a piece whose final cadence CARRIES a signed ornament, and the
        # final cadence is drawn per seed (#0346's `cadence_final_draw`): seed 42 draws an
        # IAC on `final_ninth`, whose tells are suspension-4-3 + hemiola and which signs
        # nothing. This test pinned 42 and went stale the day that draw changed, asserting a
        # property of one seed rather than the contract. Seed 2 draws the PAC on
        # `cadenza_piana` with the `cadential-trill` tell -- a template that does NOT write
        # the trill out, so the sign is what the render must sound. The precondition is
        # asserted, so a future draw change fails LOUDLY here instead of silently.
        result, buf = self._compose(tmp_path, "harpsichord/baroque", seed=2)
        signed = [n for n in result.notes if n.ornament is not None]
        assert signed, (
            "this seed's final cadence signs no ornament, so there is nothing for the render "
            "contract to sound -- re-point the fixture at a seed whose final cadence draws "
            "the cadential-trill tell on a template outside TRILL_WRITTEN_OUT_TEMPLATES")
        score_note_ons = sum(
            1 for track in buf.files[0].tracks for m in track
            if m.type == "note_on" and m.velocity > 0
        )
        # Reprise-doubled composed notes, with each signed note expanded
        # into >= 4 trill notes: strictly more attacks than notes.
        assert score_note_ons > len(result.notes), (
            "the .mid must SOUND the composed signs, not drop them"
        )
        human_note_ons = sum(
            1 for track in buf.files[1].tracks for m in track
            if m.type == "note_on" and m.velocity > 0
        )
        assert human_note_ons == score_note_ons, (
            "the performance render plays the same expanded surface"
        )
