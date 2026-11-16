"""The certified exchange's compass gate judges the pitch the grid will SPELL (L003; `clears_compass`).

The seat gate (`certify_slice.seat_faults`) judges the one-key spelling, so a line whose top degree sits on
the compass ceiling passed it natural and sounded one semitone over wherever the slot raises that degree:
duetto C/1018 bar 34, Dm/1009 bar 16 and Gm/1009 bar 36 each shipped an F#6 over the harpsichord's F6.
#0504 repaired the same hole for the arpeggio carrier, whose candidates carry the raise.

Every fixture is authored; nothing is compared with past output (E008).
"""
from dataclasses import replace
from fractions import Fraction

from common.testing.dto_builders import a_episode_spec, a_grid, a_slot
from common.testing.scoring_builders import a_keyboard_scoring
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER
from episode.episode_renderer import _build_episode_context
from episode.render_certified_context import clears_compass
from episode.render_repetition_frame import _RepFrame
from episode.render_types import RepetitionResult, _EpisodeContext

_METRE: tuple[int, int] = (4, 4)
_SIXTEENTH: Fraction = Fraction(1, 16)
_F_PC: int = 5            # F: the natural a D-major slot (V/V in C) raises to F#
_F6: int = 89             # the default binding's right-hand ceiling, F6
_CEILING_OCTAVE: int = 6  # C major, octave 6: degree 1 is C6 (84), degree 4 is F6 (89)


def _ctx(*, raised: frozenset[int]) -> _EpisodeContext:
    """A C-major episode over one slot raising *raised* (pitch classes), on the two-hand keyboard."""
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1), raised_natural_pcs=raised),))
    spec = a_episode_spec(from_key="C", to_key="C", lead_voice=0, follower_voice=1,
                          register={0: (62, 89), 1: (41, 60)}, opening_octave={0: 5, 1: 3})
    return _build_episode_context(spec=spec, scoring=a_keyboard_scoring(), bar_length=Fraction(1), metre=_METRE,
                                  harmonic_grid=grid, prev_seam=None, next_seam=None, arrival={}, departure={}, entry_seam={}, neighbours=(),
                                  solver=DEFAULT_COUNTERPOINT_SOLVER)


def _frame() -> _RepFrame:
    return _RepFrame(r=0, leader_voice=0, follower_voice=1, rep_onset=Fraction(0), is_last_rep=False,
                     rep_end=Fraction(1, 4), n_notes=4, is_prep_rep=False)


def _result(*, upper_pls: tuple[int, ...]) -> RepetitionResult:
    """The upper line from C6 by *upper_pls* over a lower line C3 D3 E3 F3, in sixteenths."""
    grid = tuple((i * _SIXTEENTH, _SIXTEENTH) for i in range(4))
    return RepetitionResult(
        upper_degrees=(1, 2, 3, 4), upper_pitch_levels=upper_pls,
        lower_degrees=(1, 2, 3, 4), lower_pitch_levels=(0, 1, 2, 3),
        upper_grid=grid, lower_grid=grid, onset_offset=Fraction(0), total_cost=0.0,
        upper_opening_degree=1, upper_opening_octave=_CEILING_OCTAVE,
        lower_opening_degree=1, lower_opening_octave=3,
    )


def check_the_fixture_sits_on_the_harpsichords_ceiling() -> None:
    """The premise: the right hand's top is F6, where the scale run C6 D6 E6 F6 ends."""
    assert a_keyboard_scoring().assignments[0].sounding_high == _F6


def check_a_ceiling_degree_the_slot_raises_is_refused() -> None:
    """MUST-REJECT: C6 D6 E6 F6 under a slot raising F sounds F#6, one over the compass."""
    assert not clears_compass(result=_result(upper_pls=(0, 1, 2, 3)), frame=_frame(),
                              ctx=_ctx(raised=frozenset({_F_PC})))


def check_the_same_line_unraised_is_seated() -> None:
    """Must-accept: the same run under a diatonic slot ends ON the ceiling, F6, and is in compass."""
    assert clears_compass(result=_result(upper_pls=(0, 1, 2, 3)), frame=_frame(),
                          ctx=_ctx(raised=frozenset()))


def check_a_raise_below_the_ceiling_is_seated() -> None:
    """Must-accept: the raise alone refuses nothing -- a run turning back at E6 sounds its F#s nowhere."""
    assert clears_compass(result=_result(upper_pls=(0, 1, 2, 1)), frame=_frame(),
                          ctx=_ctx(raised=frozenset({_F_PC})))


def check_a_line_under_the_floor_is_refused() -> None:
    """MUST-REJECT: the lower line seated at octave 0 (C0, MIDI 12) is below the left hand's F1, raise or not."""
    low = replace(_result(upper_pls=(0, 1, 2, 1)), lower_opening_octave=0)
    assert not clears_compass(result=low, frame=_frame(), ctx=_ctx(raised=frozenset()))
