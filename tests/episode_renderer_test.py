"""Tests for episode_renderer helpers (#0017 knot decoupling)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_renderer import (
    _decouple_locked_knots,
    _slot_root_third_degrees,
)
from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid


METRE: tuple[int, int] = (4, 4)
BAR: Fraction = Fraction(1)


def _slot(
    start: Fraction,
    end: Fraction,
    chord_pcs: frozenset[int],
    root_pc: int,
) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key="C", function="T",
        numeral="I", root_pc=root_pc, chord_pcs=chord_pcs,
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def _c_major_grid(end: Fraction) -> HarmonicGrid:
    return HarmonicGrid(slots=(
        _slot(
            start=Fraction(0), end=end,
            chord_pcs=frozenset({0, 4, 7}), root_pc=0,
        ),
    ))


def _quarter_grid(n: int) -> TransformedGrid:
    positions: tuple[tuple[Fraction, Fraction], ...] = tuple(
        (Fraction(i, 4), Fraction(1, 4)) for i in range(n)
    )
    return TransformedGrid(
        positions=positions,
        knot_mask=tuple([True] * n),
        transform_name="original",
    )


def _degs(pls: tuple[int, ...]) -> tuple[int, ...]:
    """Leader degrees for a leader anchored at opening degree 1."""
    return tuple((pl % 7) + 1 for pl in pls)


def _knots_at(pls: list[int], opening: int) -> list[EpisodeKnot]:
    return [
        EpisodeKnot(
            onset=Fraction(i, 4),
            degree=((opening - 1 + pl) % 7) + 1,
            pitch_level=pl,
        )
        for i, pl in enumerate(pls)
    ]


class CheckSlotRootThird:
    def check_c_major_triad_in_c_frame(self) -> None:
        slot: HarmonicSlot = _slot(
            start=Fraction(0), end=Fraction(1),
            chord_pcs=frozenset({0, 4, 7}), root_pc=0,
        )
        assert _slot_root_third_degrees(slot=slot, frame_key="C") == (
            frozenset({1, 3})
        )

    def check_e_major_chord_in_a_minor_frame(self) -> None:
        # E-G#-B: the G# (raised 7 of Am) maps to its natural degree.
        slot: HarmonicSlot = _slot(
            start=Fraction(0), end=Fraction(1),
            chord_pcs=frozenset({4, 8, 11}), root_pc=4,
        )
        assert _slot_root_third_degrees(slot=slot, frame_key="Am") == (
            frozenset({5, 7})
        )


class CheckDecoupleLockedKnots:
    def check_unlocked_knots_pass_through(self) -> None:
        leader: tuple[int, ...] = (0, 1, 2, 3, 4)
        knots: list[EpisodeKnot] = _knots_at(
            pls=[-2, -3, -1, -5, -7], opening=1,
        )
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-10, pl_high=10, follower_is_above=False,
            harmonic_grid=_c_major_grid(end=Fraction(2)),
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        assert result == knots

    def check_unison_lock_rederives_to_chord_tones(self) -> None:
        leader: tuple[int, ...] = (0, 1, 2, 3, 0)
        knots: list[EpisodeKnot] = _knots_at(
            pls=list(leader), opening=1,
        )
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12, follower_is_above=False,
            harmonic_grid=_c_major_grid(end=Fraction(2)),
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        assert result != knots
        for k, lead_pl in zip(result, leader):
            assert k.degree in {1, 3}, f"knot degree {k.degree} not root/third"
            assert k.pitch_level <= lead_pl - 2, (
                f"knot pl {k.pitch_level} closer than a third below "
                f"leader pl {lead_pl}"
            )
        for a, b in zip(result, result[1:]):
            assert a.pitch_level != b.pitch_level, "consecutive equal knots"
        offsets: list[int] = [
            k.pitch_level - lead for k, lead in zip(result, leader)
        ]
        worst: int = max(offsets.count(o) for o in set(offsets))
        assert worst * 2 <= len(result), f"still locked: offsets {offsets}"

    def check_constant_offset_lock_is_detected(self) -> None:
        # The retired frame-shift mitigation produced exactly this
        # shape (every knot a third below the leader) and passed it
        # through; #0017 demands it be decoupled.
        leader: tuple[int, ...] = (0, 1, 2, 3, 0)
        knots: list[EpisodeKnot] = _knots_at(
            pls=[pl - 2 for pl in leader], opening=1,
        )
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12, follower_is_above=False,
            harmonic_grid=_c_major_grid(end=Fraction(2)),
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        assert result != knots, "constant-offset planing passed through"
        offsets: list[int] = [
            k.pitch_level - lead for k, lead in zip(result, leader)
        ]
        worst: int = max(offsets.count(o) for o in set(offsets))
        assert worst * 2 <= len(result), f"still locked: offsets {offsets}"

    def check_upper_follower_rederives_above_leader(self) -> None:
        # After a voice exchange the follower is the UPPER voice; its
        # re-derived knots must sit on its own side of the leader
        # (L004), not be forced underneath.
        leader: tuple[int, ...] = (0, 1, 2, 3, 0)
        knots: list[EpisodeKnot] = _knots_at(
            pls=list(leader), opening=1,
        )
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12,
            follower_is_above=True,
            harmonic_grid=_c_major_grid(end=Fraction(2)),
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        assert result != knots
        for k, lead_pl in zip(result, leader):
            assert k.degree in {1, 3}, f"knot degree {k.degree} not root/third"
            assert k.pitch_level >= lead_pl + 2, (
                f"upper follower knot pl {k.pitch_level} not above "
                f"leader pl {lead_pl}"
            )

    def check_persistent_lock_thins_to_strong_beats(self) -> None:
        # A single-tone "chord" leaves one re-derivation target, so a
        # static leader keeps the lock; the mask must thin to the
        # structural endpoints plus strong beats.
        leader: tuple[int, ...] = (0, 0, 0, 0, 0)
        knots: list[EpisodeKnot] = _knots_at(
            pls=list(leader), opening=1,
        )
        grid: HarmonicGrid = HarmonicGrid(slots=(
            _slot(
                start=Fraction(0), end=Fraction(2),
                chord_pcs=frozenset({0}), root_pc=0,
            ),
        ))
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12, follower_is_above=False,
            harmonic_grid=grid,
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        onsets: list[Fraction] = [k.onset for k in result]
        assert onsets == [Fraction(0), Fraction(1, 2), Fraction(1)], (
            f"thinned mask kept {onsets}"
        )
