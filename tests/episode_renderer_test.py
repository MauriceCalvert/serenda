"""Tests for episode_renderer helpers (#0017 knot decoupling,
#0019 dotted-snap protection)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from checker.piece_checker import find_pair_parallels
from episode.episode_renderer import (
    _decouple_locked_knots,
    _extend_grid,
    _slot_root_third_degrees,
    _voice_natural_notes,
)
from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)
from subject_generator.harmony import MAJOR_SCALE_ST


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


def _dotted_transform() -> TransformSpec:
    return TransformSpec(
        name="diminish_dotted", type="diminish",
        subdivisions=(1, 2), subdivision_pattern="dotted",
        min_input_duration=Fraction(1, 4), weight=0.5, scope="any",
    )


class CheckDottedSnapProtection:
    def check_dotted_transform_marks_its_short(self) -> None:
        grid: TransformedGrid = apply_transform(
            base_durations=(Fraction(1, 4), Fraction(1, 4)),
            transform=_dotted_transform(),
        )
        # 1/4 + (3/16, 1/16): the 1/16 snap is marked, nothing else.
        assert [d for _o, d in grid.positions] == [
            Fraction(1, 4), Fraction(3, 16), Fraction(1, 16),
        ]
        assert grid.dotted_short_mask == (False, False, True)

    def check_equal_halving_of_dotted_base_keeps_the_snap(self) -> None:
        # The #0019 root cause (seed 13 bar 8): an "equal" n=2 split
        # of a dotted base (3/8) produced 3/16+3/16 — long-long, the
        # tresillo. A dotted value halves as long-short.
        spec: TransformSpec = TransformSpec(
            name="diminish_two", type="diminish",
            subdivisions=(2, 1), subdivision_pattern="equal",
            min_input_duration=Fraction(1, 8), weight=0.6, scope="any",
        )
        grid: TransformedGrid = apply_transform(
            base_durations=(Fraction(3, 8), Fraction(1, 8)),
            transform=spec,
        )
        assert [d for _o, d in grid.positions] == [
            Fraction(1, 4), Fraction(1, 8), Fraction(1, 8),
        ], f"got {[d for _o, d in grid.positions]}"
        assert grid.dotted_short_mask == (False, True, False)

    def check_extend_grid_never_stretches_the_snap(self) -> None:
        # The #0019 repro shape: a repetition whose LAST position is
        # the 1/16 snap of a dotted pair, ending an eighth before the
        # beat. The old extender stretched it to 3/16 (long-long, a
        # tresillo); it must keep the snap and append a free filler.
        grid: TransformedGrid = TransformedGrid(
            positions=(
                (Fraction(0), Fraction(3, 16)),
                (Fraction(3, 16), Fraction(1, 16)),
            ),
            knot_mask=(True, False),
            transform_name="diminish_dotted",
            dotted_short_mask=(False, True),
        )
        out: TransformedGrid = _extend_grid(
            grid=grid, target_end=Fraction(1, 2), metre=METRE,
        )
        durs: list[Fraction] = [d for _o, d in out.positions]
        assert durs[1] == Fraction(1, 16), (
            f"the snap was stretched to {durs[1]}"
        )
        assert sum(durs, Fraction(0)) == Fraction(1, 2)
        assert out.positions[2][0] == Fraction(1, 4), (
            "filler must start where the snap ends"
        )
        assert not out.knot_mask[2], "the filler must be free"

    def check_extend_grid_still_stretches_unmarked_tails(self) -> None:
        grid: TransformedGrid = TransformedGrid(
            positions=((Fraction(0), Fraction(3, 16)),),
            knot_mask=(True,),
            transform_name="original",
        )
        out: TransformedGrid = _extend_grid(
            grid=grid, target_end=Fraction(1, 2), metre=METRE,
        )
        # The plain tail stretches to the beat exactly as before.
        assert out.positions[0] == (Fraction(0), Fraction(1, 4))


class CheckRealisedParallelGate:
    """The #0023 figuration repair reads the realised two-voice surface
    via _voice_natural_notes + find_pair_parallels (the shared checker
    authority) and falls back to the plain skeleton when a figure pairing
    parallels at a common offset the attack-sampled, %7 per-voice solve
    never sampled. These are the fixtures that path must (and must not)
    reject."""

    def _grid(self, durs: list[Fraction]) -> tuple[tuple[Fraction, Fraction], ...]:
        positions: list[tuple[Fraction, Fraction]] = []
        onset: Fraction = Fraction(0)
        for d in durs:
            positions.append((onset, d))
            onset += d
        return tuple(positions)

    def check_realised_parallel_fifths_are_caught(self) -> None:
        # v0: C5 D5 (deg1 oct5, pl 0,1); v1: F4 G4 (deg4 oct4, pl 0,1) —
        # two ascending perfect fifths.
        q: list[Fraction] = [Fraction(1, 4), Fraction(1, 4)]
        v0 = _voice_natural_notes(
            pitch_levels=(0, 1), grid_positions=self._grid(q),
            open_deg=1, open_oct=5, voice=0,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        v1 = _voice_natural_notes(
            pitch_levels=(0, 1), grid_positions=self._grid(q),
            open_deg=4, open_oct=4, voice=1,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        assert v0[0].pitch - v1[0].pitch == 7 and v0[1].pitch - v1[1].pitch == 7, (
            f"fixture is not two perfect fifths: {[n.pitch for n in v0]} "
            f"over {[n.pitch for n in v1]}"
        )
        assert find_pair_parallels(a_notes=v0, b_notes=v1), (
            "realised parallel fifths slipped the figuration gate"
        )

    def check_contrary_motion_passes(self) -> None:
        q: list[Fraction] = [Fraction(1, 4), Fraction(1, 4)]
        v0 = _voice_natural_notes(
            pitch_levels=(0, 1), grid_positions=self._grid(q),
            open_deg=1, open_oct=5, voice=0,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        v1 = _voice_natural_notes(
            pitch_levels=(0, -1), grid_positions=self._grid(q),
            open_deg=4, open_oct=4, voice=1,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        assert find_pair_parallels(a_notes=v0, b_notes=v1) == [], (
            "contrary motion into the fifth wrongly flagged"
        )

    def check_sustain_masked_parallel_is_caught(self) -> None:
        # The exact #0023 gap: the sparse voice (v0) sustains while the
        # figured voice (v1) attacks at a sub-beat offset the resampled
        # per-voice solve never sees. v0: B4 C5 D5 (quavers, deg7 oct4);
        # v1: F4 (minim) then G4 — F4 sustains under C5 (a fifth) and
        # both move into D5/G4 (a fifth): parallel fifths at the sustain.
        v0 = _voice_natural_notes(
            pitch_levels=(0, 1, 2),
            grid_positions=self._grid(
                [Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)],
            ),
            open_deg=7, open_oct=4, voice=0,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        v1 = _voice_natural_notes(
            pitch_levels=(0, 1),
            grid_positions=self._grid([Fraction(1, 2), Fraction(1, 4)]),
            open_deg=4, open_oct=4, voice=1,
            root_pc=0, scale=MAJOR_SCALE_ST, episode_end=Fraction(10),
        )
        faults = find_pair_parallels(a_notes=v0, b_notes=v1)
        assert any(f.onset == Fraction(1, 2) for f in faults), (
            f"sustain-masked parallel fifth missed (the #0023 case): {faults}"
        )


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

    def check_rederived_knots_never_pin_the_tritone(self) -> None:
        # v1_5 N5: with the leader on degree 4 (F in C major) the
        # nearest chord-tone candidate below could be degree 7 (B) —
        # the mode's tritone pair, harmonically warranted yet audibly
        # exposed when pinned. The filter must skip it.
        leader: tuple[int, ...] = (3, 3, 3, 3, 3)  # degree 4 (F) at pl 3
        knots: list[EpisodeKnot] = _knots_at(
            pls=list(leader), opening=1,
        )
        # G dominant seventh-ish slot: chord pcs G-B-D-F, root G —
        # root/third targets land on degrees 5 and 7.
        grid: HarmonicGrid = HarmonicGrid(slots=(
            _slot(
                start=Fraction(0), end=Fraction(2),
                chord_pcs=frozenset({7, 11, 2, 5}), root_pc=7,
            ),
        ))
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12,
            follower_is_above=False,
            harmonic_grid=grid,
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        for k in result:
            assert {k.degree, 4} != {4, 7}, (
                f"knot degree {k.degree} pins the tritone against the "
                f"leader's F"
            )

    def check_rederived_strong_beat_avoids_second_against_leader(self) -> None:
        # #0054: with the leader on degree 2, the nearest chord-tone
        # target below (degree 3, the I-chord third) forms a SECOND with
        # the leader. On a strong beat that is an unprepared strong-beat
        # dissonance the pinned knot would foreclose (one legal pitch
        # level, no soft cost can move it), so the re-derivation must
        # reject the 2nd/7th classes there and pick a consonant tone.
        # Falsifiable: drop the strong-beat guard and the strong-beat
        # knots pin degree 3 (ic 1). The unison test above is the
        # must-not-over-fire companion (consonant re-derivation intact).
        leader: tuple[int, ...] = (1, 1, 1, 1, 1)  # degree 2 (pl 1, opening 1)
        knots: list[EpisodeKnot] = _knots_at(pls=list(leader), opening=1)
        result: list[EpisodeKnot] = _decouple_locked_knots(
            f_knots=knots, f_grid=_quarter_grid(n=5), leader_pls=leader,
            leader_degrees=_degs(pls=leader),
            lower_opening=1, pl_low=-12, pl_high=12,
            follower_is_above=False,
            harmonic_grid=_c_major_grid(end=Fraction(2)),
            frame_key="C", metre=METRE,
            rep_onset=Fraction(0), bar_length=BAR,
        )
        # The re-derivation may THIN the knot mask, so index by onset, not
        # position. Strong beats in 4/4 fall on onsets 0 and 1/2 (mod 1).
        strong_onsets: list[Fraction] = [
            k.onset for k in result if k.onset % BAR in (Fraction(0), BAR / 2)
        ]
        assert strong_onsets, "no strong-beat knots survived to assert on"
        for k in result:
            if k.onset % BAR not in (Fraction(0), BAR / 2):
                continue
            ic: int = (k.degree - 2) % 7  # interval vs leader degree 2
            assert ic not in (1, 6), (
                f"strong-beat knot at {k.onset} (degree {k.degree}) is a "
                f"2nd/7th against the leader -- forbidden unprepared "
                f"strong-beat dissonance (#0054)"
            )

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
