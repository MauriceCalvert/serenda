"""#0111 Stage 2.1/2.3 -- the capability-first register authority (PREVENTION).

The episode solver must enumerate legal pitch levels only WITHIN the carrying
voice's instrument capability, so an out-of-compass figure is NEVER produced
(D010 prevent), and the per-rep register seat must place the line in that
compass ONCE (the #0110 multi-frame collapse). These fixtures pin:

1. the pure filter (`cap_filter_pls`) and band builder (`capability_pl_bounds`),
2. the register authority (`seat_voice`) -- 0 for a wide keyboard body, a real
   whole-octave shift for an off-compass narrow-body line,
3. THE FALSIFIER: a single-voice episode solve whose figure target pulls a free
   note far below the voice's compass emits ZERO out-of-compass pitch levels
   WITH the capability bound, and DOES breach it WITHOUT the bound (the bound is
   the thing being tested -- a validator that never fails proves nothing).

The bound is checker-INDEPENDENT: these assertions read the solver's own output
(`SolverResult.pitch_levels`), so they prove the generator's guarantee, not the
checker's detection (the D010 acceptance: with the checker disabled the output
is still 100% in-capability)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import Instrument, Scoring, VoiceCapability
from episode.episode_solver import EpisodeKnot, solve_episode_voice
from episode.render_grids import (
    best_octave_shift_into_compass,
    capability_pl_bounds,
    seat_voice,
)
from episode.solver_types import cap_filter_pls
from subject_generator.harmony import MAJOR_SCALE_ST, diatonic_pos_to_midi

_RECORDER_BASS = (53, 76)   # F3..E5, a 23-semitone consort compass
_C_MAJOR_ROOT = 0


class CheckCapFilter:
    def check_band_filters_out_of_compass(self) -> None:
        # comp band [-2, 5]: pls outside are dropped, order preserved.
        assert cap_filter_pls(range(-7, 8), -2, 5, None) == list(range(-2, 6))

    def check_none_band_is_inert(self) -> None:
        # No capability threaded -> the enumeration is unchanged (byte-identical
        # for any caller that never sets a bound, e.g. a direct-solver fixture).
        assert cap_filter_pls(range(-7, 8), None, None, None) == list(range(-7, 8))

    def check_allowed_set_gates_a_gapped_series(self) -> None:
        # The Phase-2 trumpet seam: a gapped allowed-pl set rejects in-band pls
        # off the set, with the same call shape (no interface change).
        assert cap_filter_pls(range(0, 6), 0, 5, frozenset({0, 2, 4})) == [0, 2, 4]


class CheckCapabilityPlBounds:
    def _cap(self, compass: tuple[int, int]) -> VoiceCapability:
        return VoiceCapability(
            compass=compass, planning_band=compass,
            playable_pitches=None, max_leap=12, max_simultaneous=1,
        )

    def check_band_maps_compass_to_pl_frame(self) -> None:
        # Anchor at C4 (octave 4, degree 1): pos = 4*7 + 0 = 28. Every pl in the
        # returned band realises inside the recorder-bass compass; every pl just
        # outside it does not -- the bound is exactly the compass in pl space.
        base_pos = 28
        lo, hi, allowed = capability_pl_bounds(
            base_pos=base_pos, capability=self._cap(_RECORDER_BASS),
            root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST,
        )
        assert allowed is None  # chromatic body -> the band IS the allowed set
        for pl in range(lo, hi + 1):
            midi = diatonic_pos_to_midi(
                pos=base_pos + pl, root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST)
            assert _RECORDER_BASS[0] <= midi <= _RECORDER_BASS[1], (pl, midi)
        for pl in (lo - 1, hi + 1):
            midi = diatonic_pos_to_midi(
                pos=base_pos + pl, root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST)
            assert not (_RECORDER_BASS[0] <= midi <= _RECORDER_BASS[1]), (pl, midi)


class CheckSeatVoice:
    def _cap(self, compass: tuple[int, int]) -> VoiceCapability:
        return VoiceCapability(
            compass=compass, planning_band=compass,
            playable_pitches=None, max_leap=12, max_simultaneous=1,
        )

    def check_wide_keyboard_compass_seats_zero(self) -> None:
        # A wide single-body union contains the knots at the planner octave, so
        # the seat is a zero shift -- the keyboard byte-identity invariant.
        knots = [EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                 EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2)]
        seat, _lo, _hi, _a = seat_voice(
            base_pos=28, knots=knots, capability=self._cap((29, 89)),
            root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST)
        assert seat == 0

    def check_below_compass_line_is_seated_up(self) -> None:
        # Knots realised below a narrow compass are lifted by whole octaves into
        # it -- the register authority, decided once. base_pos 14 = C2-ish, well
        # below the recorder-bass floor; the seat must be positive.
        knots = [EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                 EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2)]
        seat, lo, hi, _a = seat_voice(
            base_pos=14, knots=knots, capability=self._cap(_RECORDER_BASS),
            root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST)
        assert seat > 0
        # The seated knots now realise inside the compass.
        for k in knots:
            midi = diatonic_pos_to_midi(
                pos=14 + 7 * seat + k.pitch_level,
                root_pc=_C_MAJOR_ROOT, scale=MAJOR_SCALE_ST)
            assert _RECORDER_BASS[0] <= midi <= _RECORDER_BASS[1], midi


class CheckEpisodeBoundPreventsBreach:
    """The falsifier: the same solve breaches the compass WITHOUT the bound and
    is clean WITH it -- proving the bound is load-bearing (D010 prevent)."""

    def _problem(self) -> tuple[list[tuple[Fraction, Fraction]], list[EpisodeKnot]]:
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
        ]
        # Endpoint knots at pl 0 (in compass); the interior is free.
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=0),
        ]
        return grid, knots

    def check_unbounded_free_note_reaches_below_compass(self) -> None:
        # WITHOUT the bound, a figure target dragging the interior down to pl -6
        # is reachable (pl_low=-7) -- the breach the recorder cannot play.
        grid, knots = self._problem()
        result = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1, metre=(4, 4), mode="major",
            figure_targets=[None, -6, -6, None],
        )
        assert result is not None
        assert min(result.pitch_levels) <= -3, result.pitch_levels

    def check_capability_bound_keeps_every_free_note_in_compass(self) -> None:
        # WITH the bound [comp -2, +7], the figure can no longer drag the free
        # notes below pl -2 -- an out-of-compass pl is never enumerated, so it is
        # never chosen. The hard knots (pl 0) stay in band by construction.
        grid, knots = self._problem()
        result = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1, metre=(4, 4), mode="major",
            figure_targets=[None, -6, -6, None],
            comp_pl_low=-2, comp_pl_high=7,
        )
        assert result is not None
        assert min(result.pitch_levels) >= -2, result.pitch_levels
        assert max(result.pitch_levels) <= 7, result.pitch_levels
