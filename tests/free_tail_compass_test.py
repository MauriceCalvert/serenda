# Degree convention: 1-based. Duration convention: whole-note units.
"""The free tail chooses only targets its voices can PLAY, and is never re-seated.

The chain these fixtures rebuild (invention C/1014 on an earlier subject library, refused at
bar 34 by `_assert_no_episode_crossing`, "the soprano sounds below the bass"):

1. the final cadence opens the soprano on F6 = 89, the keyboard's top key, and that is the
   ARRIVAL the dominant-prep free tail walks its leader to (#0435) -- in compass;
2. `_free_tail_snap_targets` snapped it to the NEAREST chord tone of the end slot's V
   (G B D): F -> G6 = 91, past the compass. The snap knew nothing of the compass;
3. `seat_voice` then seated the tail's two knots an octave DOWN, the only whole-octave shift
   that brings G6 back -- and the shift moved the START knot too, the repetition's last note
   E4, which had already sounded: E3, under the bass's G3 pedal. The crossing refusal.

The repair is at the two owners: the snap chooses among the pitch levels the voice can sound
in the frame the tail inherits (`_nearest_pl_for_degrees` over `_FreeTailOpenings.compass_*`),
and the tail is never re-seated -- it CONTINUES the repetition's line (#0472), so its knots are
asserted inside that frame's playable band instead (`_assert_continues_in_compass`). The
fixtures that MUST be refused are the old behaviour: the snapped G6 handed to the leader
setup, and a start knot outside the band.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid
from common.testing.dto_builders import a_episode_spec, a_grid, a_scoring, a_slot
from episode.episode_solver import EpisodeKnot
from episode.render_free_tail_prep import (
    _FreeTailOpenings,
    _free_tail_grids,
    _free_tail_openings,
    _free_tail_snap_targets,
)
from episode.render_free_tail_voices import (
    _assert_continues_in_compass,
    _free_tail_leader_setup,
)
from episode.render_grids import (
    PlCompass,
    _nearest_pl_for_degrees,
    _snap_pl_to_degree,
    seat_voice,
)
from episode.render_types import RepetitionResult
from episode.rhythm_transform_load import load_transforms
from theory.harmony import MAJOR_SCALE_ST
from theory.harmony_scale import diatonic_pos_to_midi

# The harpsichord of `a_scoring`: both hands share one body, so each voice's compass is the
# union F1-F6.
_COMPASS_TOP: int = 89     # F6
_COMPASS_FLOOR: int = 29   # F1
# The repetition the tail continues, in C: the soprano's frame is E4 (degree 3, octave 4) and it
# closed ON E4; the bass's frame is G3 and it closed on G3, the dominant pedal's pitch.
_UPPER_DEG, _UPPER_OCT = 3, 4
_LOWER_DEG, _LOWER_OCT = 5, 3
_E4, _G3 = 64, 55
# Every level a compass-blind snap could pick: far wider than any real compass.
_UNBOUNDED: PlCompass = (-60, 60, None)
# The tail's span inside a one-bar 4/4 episode tail: bar 4 of a 4-bar grid.
_TAIL_ONSET: Fraction = Fraction(3)
_EPISODE_END: Fraction = Fraction(4)
_BAR: Fraction = Fraction(1)


def _rep(*, key_frames: tuple[tuple[int, int], tuple[int, int]] | None = None) -> RepetitionResult:
    """The last repetition before the tail: each voice closes on pl 0, its own frame's anchor."""
    (u_deg, u_oct), (l_deg, l_oct) = key_frames or ((_UPPER_DEG, _UPPER_OCT), (_LOWER_DEG, _LOWER_OCT))
    return RepetitionResult(
        upper_degrees=(u_deg,), upper_pitch_levels=(0,),
        lower_degrees=(l_deg,), lower_pitch_levels=(0,),
        upper_grid=((Fraction(0), Fraction(1, 4)),),
        lower_grid=((Fraction(0), Fraction(1, 4)),),
        onset_offset=Fraction(0), total_cost=0.0,
        upper_opening_degree=u_deg, upper_opening_octave=u_oct,
        lower_opening_degree=l_deg, lower_opening_octave=l_oct,
    )


def _openings(*, departure: dict[int, int], key: str = "C", root_pc: int = 0,
              rep: RepetitionResult | None = None) -> _FreeTailOpenings:
    """The tail's frame, window, arrival endpoints and playable bands, from the real builder."""
    return _free_tail_openings(
        spec=a_episode_spec(target_pitch_level=(0, 0)), scoring=a_scoring(),
        results=[rep or _rep()], leader_voice=0, pair_other=1, key=key,
        departure=departure, root_pc=root_pc, scale=MAJOR_SCALE_ST,
    )


def _chord_grid(*, numeral: str, root_pc: int, chord_pcs: frozenset[int]) -> HarmonicGrid:
    """One slot over the whole episode, so the tail's end slot is this chord."""
    return a_grid(slots=(a_slot(
        start=Fraction(0), end=_EPISODE_END, function="D", numeral=numeral,
        root_pc=root_pc, chord_pcs=chord_pcs),))


_DOMINANT: HarmonicGrid = _chord_grid(numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))


def _snap(openings: _FreeTailOpenings, grid: HarmonicGrid = _DOMINANT,
          key: str = "C") -> tuple[int, int]:
    """The (upper, lower) targets the real snap chooses at the tail's end."""
    upper, lower, _slot, _degrees = _free_tail_snap_targets(
        harmonic_grid=grid, lf_last=_EPISODE_END - Fraction(1, 4), key=key,
        target_upper_pl=openings.target_upper_pl, target_lower_pl=openings.target_lower_pl,
        upper_open=openings.upper_open, lower_open=openings.lower_open,
        compass_u=openings.compass_u, compass_l=openings.compass_l,
    )
    return upper, lower


def _midi(*, pl: int, degree: int, octave: int, root_pc: int = 0) -> int:
    """What a pitch level sounds in the frame (degree, octave)."""
    return diatonic_pos_to_midi(
        pos=octave * 7 + (degree - 1) + pl, root_pc=root_pc, scale=MAJOR_SCALE_ST)


def _upper_midi(pl: int) -> int:
    return _midi(pl=pl, degree=_UPPER_DEG, octave=_UPPER_OCT)


def _knots(*, start_pl: int, target_pl: int) -> list[EpisodeKnot]:
    """The tail's two endpoint knots, as the leader setup builds them."""
    return [
        EpisodeKnot(onset=_TAIL_ONSET, degree=_UPPER_DEG, pitch_level=start_pl),
        EpisodeKnot(onset=_EPISODE_END - Fraction(1, 4),
                    degree=((_UPPER_DEG - 1 + target_pl) % 7) + 1, pitch_level=target_pl),
    ]


def _leader(openings: _FreeTailOpenings, target_upper_pl: int):
    """The REAL leader setup over real tail grids, handed a target pitch level."""
    grids = _free_tail_grids(
        spec=a_episode_spec(target_pitch_level=(0, 0)), transforms=load_transforms(),
        tail_onset=_TAIL_ONSET, episode_end=_EPISODE_END,
    )
    return _free_tail_leader_setup(
        spec=a_episode_spec(target_pitch_level=(0, 0)), compass=openings.compass_u,
        harmonic_grid=_DOMINANT, leader_free_grid=grids.leader_free_grid,
        tail_l_transform=grids.tail_l_transform, leader_voice=0, bottom_voice=1,
        key="C", mode="major", root_pc=0, scale=MAJOR_SCALE_ST,
        upper_open=openings.upper_open, upper_open_oct=openings.prev.upper_opening_octave,
        start_upper_pl=openings.start_upper_pl, target_upper_pl=target_upper_pl,
        lf_first=grids.lf_first, lf_last=grids.lf_last, cadence_onset=float(_EPISODE_END),
        tail_onset=_TAIL_ONSET, bar_length=_BAR, figure_history={},
    )


def check_the_arrival_at_the_compass_top_is_itself_playable() -> None:
    """Step 1 of the chain, the premise: F6 is the top key, IN compass, and the tail's endpoint
    realises it exactly -- the arrival is not the fault; what the snap does to it is."""
    openings = _openings(departure={0: _COMPASS_TOP})
    assert _upper_midi(openings.target_upper_pl) == _COMPASS_TOP, (
        "the arrival endpoint must realise the next stamp's F6")
    assert openings.compass_u[1] == openings.target_upper_pl, (
        f"F6 must be the soprano's highest playable level, got band {openings.compass_u}")


def check_an_arrival_at_the_compass_top_snaps_to_a_chord_tone_below_it() -> None:
    """THE FIX, owner (a). V's chord tones around F6 are G6 (a step up, past the top) and D6
    (two steps down). The voice cannot sound G6, so the snap takes D6 -- the nearest chord
    tone it CAN sound -- instead of the nearest one on paper."""
    openings = _openings(departure={0: _COMPASS_TOP})
    upper, _lower = _snap(openings)
    assert _upper_midi(upper) == 86, (
        f"F6 over V must snap to D6 (86), the nearest playable chord tone; got "
        f"{_upper_midi(upper)}")
    assert openings.compass_u[0] <= upper <= openings.compass_u[1], "and it must be playable"


def check_the_compass_blind_snap_went_past_the_top_and_the_seat_teleported_the_start() -> None:
    """Steps 2 and 3, rebuilt from the real primitives so the chain is on record: with every
    level admitted the snap picks G6 = 91, and `seat_voice` answers that knot pair with a
    whole-octave DROP that moves the sounded E4 start to E3 -- under the G3 pedal."""
    openings = _openings(departure={0: _COMPASS_TOP})
    blind: int = _nearest_pl_for_degrees(
        pl=openings.target_upper_pl, degrees=frozenset({5, 7, 2}),
        opening_degree=_UPPER_DEG, compass=_UNBOUNDED)
    assert _upper_midi(blind) == 91 > _COMPASS_TOP, (
        f"compass-blind, F6 snaps to G6 past the top; got {_upper_midi(blind)}")
    base_pos: int = _UPPER_OCT * 7 + (_UPPER_DEG - 1)
    seat, _lo, _hi, _allowed = seat_voice(
        base_pos=base_pos, knots=_knots(start_pl=0, target_pl=blind),
        capability=a_scoring().voice_capability(0), root_pc=0, scale=MAJOR_SCALE_ST)
    assert seat == -1, f"the seat that pulls G6 back is one octave down, got {seat}"
    teleported: int = _upper_midi(0 + 7 * seat)
    assert teleported == _E4 - 12 and teleported < _G3, (
        f"and it drops the already-sounded E4 to E3 ({teleported}), under the G3 pedal")


def check_the_leader_setup_bounds_the_tail_by_its_inherited_compass() -> None:
    """A playable target composes: the real leader setup takes the band `_free_tail_openings`
    read in the inherited frame as its solve bound, unchanged -- there is no seat to add."""
    openings = _openings(departure={0: _COMPASS_TOP})
    upper, _lower = _snap(openings)
    leader = _leader(openings, target_upper_pl=upper)
    assert (leader.ftl_comp_lo, leader.ftl_comp_hi, leader.ftl_allowed) == openings.compass_u, (
        "the leader's solve bound must be the inherited frame's playable band")
    assert [k.pitch_level for k in leader.ft_l_knots] == [0, upper], (
        "the tail must open on the repetition's own last pitch and end on the snapped target")


def check_a_target_past_the_compass_is_refused_before_any_seat() -> None:
    """MUST-REJECT, owner (b): the OLD snap's G6 handed to the real leader setup. Before, a
    seat quietly moved the whole tail an octave down; now the setup refuses the knot, naming
    the target movers as the fix -- a continuation is never re-seated."""
    openings = _openings(departure={0: _COMPASS_TOP})
    blind: int = openings.compass_u[1] + 1   # G6, one level past F6
    assert _upper_midi(blind) == 91
    with pytest.raises(AssertionError, match="never re-seat"):
        _leader(openings, target_upper_pl=blind)


def check_a_start_knot_outside_the_inherited_compass_is_refused() -> None:
    """MUST-REJECT: a START knot outside the band is a repetition that sounded out of compass.
    No seat may move it (it already sounded), so the tail refuses and names the repetition's
    seat -- and an in-band pair passes, so the check is not a blanket."""
    openings = _openings(departure={0: _COMPASS_TOP})
    base_pos: int = _UPPER_OCT * 7 + (_UPPER_DEG - 1)
    lo, hi, _allowed = openings.compass_u
    _assert_continues_in_compass(
        knots=_knots(start_pl=0, target_pl=hi), compass=openings.compass_u, base_pos=base_pos,
        voice=0, root_pc=0, scale=MAJOR_SCALE_ST, tail_bar=4)
    for start in (lo - 1, hi + 1):
        with pytest.raises(AssertionError, match="START knot"):
            _assert_continues_in_compass(
                knots=_knots(start_pl=start, target_pl=0), compass=openings.compass_u,
                base_pos=base_pos, voice=0, root_pc=0, scale=MAJOR_SCALE_ST, tail_bar=4)


def check_a_root_below_the_compass_floor_takes_the_playable_root() -> None:
    """The bass's twin at the FLOOR. The lower target snaps to the chord ROOT; with the bass
    arriving on F1 over an E-rooted chord, the nearest E is E1 = 28, one key under the
    keyboard. The playable E is E2 -- the root the voice can sound, never one past the floor."""
    rep: RepetitionResult = _rep(key_frames=((_UPPER_DEG, _UPPER_OCT), (5, 1)))   # bass on G1
    openings = _openings(departure={0: 76, 1: _COMPASS_FLOOR}, rep=rep)
    e_major: HarmonicGrid = _chord_grid(numeral="V/vi", root_pc=4, chord_pcs=frozenset({4, 8, 11}))
    _upper, lower = _snap(openings, grid=e_major)
    assert _midi(pl=lower, degree=5, octave=1) == 40, (
        f"the bass must take E2 (40), the nearest ROOT it can play; got "
        f"{_midi(pl=lower, degree=5, octave=1)}")
    blind: int = _snap_pl_to_degree(
        pl=openings.target_lower_pl, desired_degree=3, opening_degree=5)
    assert _midi(pl=blind, degree=5, octave=1) == 28 < _COMPASS_FLOOR, (
        "compass-blind, the same snap took E1, under the floor")


def check_the_window_never_reaches_past_the_compass() -> None:
    """The one arrival that can itself be unplayable: a CHROMATIC departure on the compass
    floor, which `nearest_diatonic_pos` rounds DOWN. In G, F1 natural sits between E1 (28,
    under the keyboard) and F#1; the tie goes to E1. The window the tail solves and the #0008
    seam relaxes in admits the arrival only as far as the voice can play."""
    rep: RepetitionResult = _rep(key_frames=((_UPPER_DEG, _UPPER_OCT), (1, 1)))   # bass on G1
    openings = _openings(departure={1: _COMPASS_FLOOR}, key="G", root_pc=7, rep=rep)
    assert _midi(pl=openings.target_lower_pl, degree=1, octave=1, root_pc=7) == 28, (
        "the premise: the chromatic floor departure rounds down under the keyboard")
    assert openings.pl_lo_l == openings.compass_l[0], (
        f"the window must stop at the playable floor {openings.compass_l[0]}, got "
        f"{openings.pl_lo_l}")


def check_every_playable_snap_is_the_compass_blind_one() -> None:
    """Byte-identity at the unit level: wherever the compass-blind nearest carrier is playable,
    the compass-aware snap returns exactly it -- over every level of a keyboard band, every
    opening degree, and a triad, a seventh chord and a single root. Reference: the old
    per-degree snap built from the real `_snap_pl_to_degree`."""
    band: PlCompass = (-12, 14, None)
    for degrees in (frozenset({5, 7, 2}), frozenset({5, 7, 2, 4}), frozenset({1})):
        for opening in range(1, 8):
            for pl in range(-12, 15):
                old: int = min(
                    (_snap_pl_to_degree(pl=pl, desired_degree=d, opening_degree=opening)
                     for d in sorted(degrees)),
                    key=lambda c: (abs(c - pl), c))
                if not band[0] <= old <= band[1]:
                    continue
                new: int = _nearest_pl_for_degrees(
                    pl=pl, degrees=degrees, opening_degree=opening, compass=band)
                assert new == old, (degrees, opening, pl, old, new)
