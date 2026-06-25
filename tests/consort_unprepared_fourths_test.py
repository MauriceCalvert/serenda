"""#0100: the three-voice consort interior must not land an unprepared
strong-beat fourth under the frozen soprano on a cadence downbeat.

Origin: the consort cadence / development-entry interior is a free line solved
against the frozen structural outer pair (`layer_interior_voice`). Its endpoint
knots were hard-pinned to the local tonic (pl 0, `MIDDLE_VOICE_ANCHOR_DEGREE`)
and its interior strong beats were only PRICED against the outers, never
vetoed. At a pre-dominant cadence (the iv/IV soprano on degree 4 over a
degree-4 bass) the tonic-pinned interior sounded a bare perfect fourth UNDER
the soprano on the strong downbeat -- a hard R015 `unprepared_dissonance` in
the cadence bar (D012). The sinfonia (seed 42) carried three (bars 19/25/31),
exposed only when the consort was auditioned after the #0092 CS-suspension
work landed.

FALSIFIABILITY (CLAUDE.md: a validator that never fails proves nothing):

* ``CheckSourceDecision`` reconstructs the exact pre-fix vertical -- a
  pre-dominant cadence opening, soprano (above) and bass (below) both on
  degree 4, the interior anchored to the tonic -- and asserts (a) the OLD
  tonic pin (pl 0) WAS an unprepared fourth under the soprano (the defect
  exhibited), and (b) the source decision `_consonant_interior_knot_pl` now
  returns a level consonant against BOTH outers. If a regression restored the
  blind tonic pin, (b) fails.

* ``CheckSinfoniaConsortClean`` composes the real sinfonia (seeds 42, 7, 13)
  and asserts ZERO R015 `unprepared_dissonance` errors, and that the seed-42
  faults the finding documents (bars 19.1 / 25.1 / 31.1, the upper pair) are
  gone. The pre-fix render carried them -- the docstring records the offsets
  the guard would otherwise flag, so the test has teeth.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from checker.piece_checker import PieceFault
from episode.render_middle import (
    _consonant_interior_knot_pl,
    _outer_at_onset,
)
from episode.render_types import InteriorOuter
from episode.solver_constraints import _vertical_dissonant


# The bar-19 (Am, iv pre-dominant) repro vertical, in diatonic-position space.
# Am: A=degree 1 (tonic), D=degree 4. Realised positions are octave*7+(deg-1).
#   soprano  D6  = pos 4*7+3 = 31  (ABOVE the interior)  degree 4
#   interior anchor A5 = pos 4*7+0 = 28 (pl 0 = tonic)   degree 1
#   bass     D5  = pos 3*7+3 = 24  (BELOW the interior)  degree 4
_SOP_POS: int = 31
_MID_BASE_POS: int = 28        # interior anchored on the tonic, pl 0
_BASS_POS: int = 24
_OPEN_DEG: int = 1             # MIDDLE_VOICE_ANCHOR_DEGREE (the tonic)
_MODE: str = "minor"
_ONSET: Fraction = Fraction(0)


def _outer(voice: int, degree: int, base_pos: int) -> InteriorOuter:
    """A one-note frozen outer at `base_pos` (pl 0) sounding `degree`."""
    return InteriorOuter(
        voice=voice,
        degrees=(degree,),
        pitch_levels=(0,),
        grid_positions=((_ONSET, Fraction(1, 4)),),
        opening_degree=degree,
        base_pos=base_pos,
    )


class CheckSourceDecision:
    """`_consonant_interior_knot_pl` avoids the unprepared fourth at source."""

    def check_old_tonic_pin_was_an_unprepared_fourth(self) -> None:
        # The pre-fix pin: interior pl 0 = the tonic (degree 1). Against the
        # soprano ABOVE (degree 4) that is a perfect fourth -- read top-down
        # (upper=soprano 4, lower=interior 1) it is class 3, dissonant. This is
        # the exact clang the finding reports; the fixture must exhibit it or it
        # guards nothing.
        old_pin_degree: int = _OPEN_DEG  # pl 0 sounds the anchor degree
        assert _vertical_dissonant(
            upper_degree=4, lower_degree=old_pin_degree, mode=_MODE,
        ), (
            "falsifiability lost: the reconstructed pre-fix tonic pin is NOT a "
            "dissonant fourth under the soprano -- choose a tighter vertical"
        )
        # And it was consonant against the bass BELOW (a fifth), which is why
        # the bass-facing CS/solve machinery never flagged it.
        assert not _vertical_dissonant(
            upper_degree=old_pin_degree, lower_degree=4, mode=_MODE,
        ), "the tonic pin should be a clean fifth over the degree-4 bass"

    def check_source_picks_a_vertical_consonant_with_both_outers(self) -> None:
        sop: InteriorOuter = _outer(voice=0, degree=4, base_pos=_SOP_POS)
        bass: InteriorOuter = _outer(voice=2, degree=4, base_pos=_BASS_POS)
        # A generous band around the anchor so a consonant level exists.
        pl: int = _consonant_interior_knot_pl(
            outers=[sop, bass], onset=_ONSET, mid_base_pos=_MID_BASE_POS,
            open_deg=_OPEN_DEG, pl_low=-4, pl_high=4, mode=_MODE,
            chord_tones=frozenset({1, 4, 6}),  # Am iv chord (D F A)
        )
        interior_pos: int = _MID_BASE_POS + pl
        interior_deg: int = ((_OPEN_DEG - 1 + pl) % 7) + 1
        # The chosen vertical is consonant against the soprano (above) ...
        assert not _vertical_dissonant(
            upper_degree=4, lower_degree=interior_deg, mode=_MODE,
        ) or interior_pos == _SOP_POS, (
            f"interior degree {interior_deg} (pl {pl}) still clashes the "
            f"soprano -- the source fix did not avoid the fourth"
        )
        # ... and against the bass (below).
        assert not _vertical_dissonant(
            upper_degree=interior_deg, lower_degree=4, mode=_MODE,
        ) or interior_pos == _BASS_POS, (
            f"interior degree {interior_deg} (pl {pl}) clashes the bass"
        )
        # The fix MUST move off the blind tonic pin here (pl 0 clashes).
        assert pl != 0, (
            "source decision returned the blind tonic pin (pl 0) -- the "
            "unprepared fourth under the soprano is back (#0100 regression)"
        )

    def check_outer_at_onset_reads_the_sounding_attack(self) -> None:
        # Sustain-aware: the last attack at or before the onset.
        o: InteriorOuter = InteriorOuter(
            voice=0, degrees=(4, 2), pitch_levels=(0, -1),
            grid_positions=((Fraction(0), Fraction(1, 2)),
                            (Fraction(1, 2), Fraction(1, 2))),
            opening_degree=4, base_pos=_SOP_POS,
        )
        assert _outer_at_onset(o=o, onset=Fraction(1, 4)) == (4, _SOP_POS)
        assert _outer_at_onset(o=o, onset=Fraction(3, 4)) == (2, _SOP_POS - 1)


# ---------------------------------------------------------------------------
# Integration: the real sinfonia consort, end to end.
# ---------------------------------------------------------------------------

# The seed-42 faults the finding documents (offsets, 0-based), all (0,1) upper
# pair perfect fourths on a cadence downbeat -- present pre-fix, gone after.
_SEED42_PREFIX_FAULT_OFFSETS: tuple[Fraction, ...] = (
    Fraction(18), Fraction(24), Fraction(30),
)
_SINFONIA_BRIEF: dict = {
    "genre": "sinfonia", "affect": "Freude", "home_key": "C",
    "tension_curve": "arch", "seed": 42,
}


def _compose_sinfonia_faults(seed: int, out_dir) -> list[PieceFault]:
    """The pipeline's own fault list (D012-tiered with the real cadence
    sections), so an `unprepared_dissonance` flagged `error` is exactly a
    cadence-bar R015 violation -- the criterion-2 gate's reckoning."""
    from driver import compose
    brief: dict = dict(_SINFONIA_BRIEF)
    brief["seed"] = seed
    result = compose(
        brief_dict=brief, output_dir=out_dir, total_bars=None,
        trace=False, humanise_profile=None,
    )
    assert result.note_path is not None
    return result.faults


def _r015_errors(faults: list[PieceFault]) -> list[PieceFault]:
    return [
        f for f in faults
        if f.kind == "unprepared_dissonance" and f.severity == "error"
    ]


class CheckSinfoniaConsortClean:
    """The composed sinfonia consort carries no R015 cadence-bar fourths."""

    @pytest.mark.parametrize("seed", [42, 7, 13])
    def check_no_unprepared_dissonance_errors(self, seed: int, tmp_path) -> None:
        faults: list[PieceFault] = _compose_sinfonia_faults(
            seed=seed, out_dir=tmp_path,
        )
        errs: list[PieceFault] = _r015_errors(faults=faults)
        assert errs == [], (
            f"sinfonia seed {seed} still carries R015 unprepared_dissonance "
            f"errors: {[(str(f.onset), f.voices, f.detail) for f in errs]}"
        )

    def check_seed42_documented_fourths_are_gone(self, tmp_path) -> None:
        # Falsifiability: these three (0,1) verticals were the finding's repro.
        # The pre-fix render flagged each as an unprepared_dissonance error;
        # after the fix none survive. If a regression reintroduces the blind
        # tonic pin, this asserts the exact offsets reappear and fails.
        faults: list[PieceFault] = _compose_sinfonia_faults(
            seed=42, out_dir=tmp_path,
        )
        errs: list[PieceFault] = _r015_errors(faults=faults)
        offending: set[Fraction] = {f.onset for f in errs}
        for off in _SEED42_PREFIX_FAULT_OFFSETS:
            assert off not in offending, (
                f"the #0100 fourth at offset {off} is back -- the consort "
                f"interior re-pinned the tonic against a degree-4 outer pair"
            )
