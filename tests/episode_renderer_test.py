"""Tests for episode_renderer helpers (#0017 knot decoupling,
#0019 dotted-snap protection)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_renderer import (
    _decouple_locked_knots,
    _extend_grid,
    _slot_root_third_degrees,
    _tiled_tail_grid,
    _uncrossed_span_knots,
)
from episode.episode_solver import EpisodeKnot
from episode.render_knots_build import PlannedSeed, _octave_shift_if_needed
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)
from theory.harmony import MAJOR_SCALE_ST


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
        # of a dotted base (3/8) produced 3/16+3/16 -- long-long, the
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
        # The re-derived knots are chord tones of the I slot (degrees 1, 3,
        # 5 = C, E, G) on the follower's own side (a third or more below the
        # leader). #0095 widened the target from root/third alone to any
        # chord tone where the nearest root/third would PLANE with the
        # leader, so the fifth (degree 5) is now a legal re-derivation target.
        for k, lead_pl in zip(result, leader):
            assert k.degree in {1, 3, 5}, (
                f"knot degree {k.degree} not a I-chord tone"
            )
            assert k.pitch_level <= lead_pl - 2, (
                f"knot pl {k.pitch_level} closer than a third below "
                f"leader pl {lead_pl}"
            )
        # #0095: a single held (oblique) knot is now permitted where it
        # breaks the planing -- oblique motion is legitimate counterpoint and
        # strictly better than copying the leader's direction. The line must
        # still not be WHOLLY static, so no value may dominate.
        offsets: list[int] = [
            k.pitch_level - lead for k, lead in zip(result, leader)
        ]
        worst: int = max(offsets.count(o) for o in set(offsets))
        assert worst * 2 <= len(result), f"still locked: offsets {offsets}"
        pls_set: set[int] = {k.pitch_level for k in result}
        assert len(pls_set) >= 2, f"line collapsed to one pitch {pls_set}"
        # #0095 falsifiable: the leader rises 0->1->2->3 then drops to 0. A
        # pure nearest-chord-tone re-derivation tracks that rise (all knots a
        # fixed third below = planing). The planing-avoidance must break the
        # direction lock, so at least one follower knot move runs CONTRARY or
        # OBLIQUE to the leader's. Drop the planes_dir key and every follower
        # knot rises with the leader and this assertion fails.
        f_pls: list[int] = [k.pitch_level for k in result]
        lead_moves: list[int] = [
            (b > a) - (b < a) for a, b in zip(leader, leader[1:])
        ]
        foll_moves: list[int] = [
            (b > a) - (b < a) for a, b in zip(f_pls, f_pls[1:])
        ]
        assert any(
            fm == 0 or fm != lm
            for lm, fm in zip(lead_moves, foll_moves)
            if lm != 0
        ), (
            "every follower knot move planes with the leader -- the #0095 "
            f"direction guard did not fire (follower pls {f_pls})"
        )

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
        # nearest chord-tone candidate below could be degree 7 (B) --
        # the mode's tritone pair, harmonically warranted yet audibly
        # exposed when pinned. The filter must skip it.
        leader: tuple[int, ...] = (3, 3, 3, 3, 3)  # degree 4 (F) at pl 3
        knots: list[EpisodeKnot] = _knots_at(
            pls=list(leader), opening=1,
        )
        # G dominant seventh-ish slot: chord pcs G-B-D-F, root G --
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
        # Chord tones of the I slot (degrees 1, 3, 5) on the follower's own
        # side -- a third or more ABOVE the leader (L004). #0095 admits the
        # fifth as a target where the nearest root/third would plane.
        for k, lead_pl in zip(result, leader):
            assert k.degree in {1, 3, 5}, (
                f"knot degree {k.degree} not a I-chord tone"
            )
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


class CheckUncrossedOpeningKnots:
    """#0060: prevent a crossed rep SEED at source by shifting the follower's
    knots a whole octave onto the correct side of the leader's opening."""

    @staticmethod
    def _knots(open_pl: int) -> list[EpisodeKnot]:
        # Two knots so the shift is observed to move the WHOLE voice, not just
        # the seed (a seed-only shift would leave a register tear).
        return [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=open_pl),
            EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=open_pl + 2),
        ]

    # A tessitura band wide enough not to interfere with the basic uncross
    # logic (F1-F6 harpsichord sounding range); the ceiling-aware fixtures
    # below tighten it deliberately.
    _WIDE_CEILING: int = 89
    _WIDE_FLOOR: int = 29

    def check_lower_role_follower_above_is_shifted_down(self) -> None:
        """The repro shape: leader is the upper role and opens at diatonic
        pos 32; the lower-role follower (base_pos 32, opening pl 2) opens at
        34 -- a third ABOVE. The follower must drop a whole octave so its
        opening (27) sits at or below the leader's (32). FALSIFIES the fix:
        without the shift the follower stays crossed at 34."""
        knots, shift = _uncrossed_span_knots(
            f_knots=self._knots(open_pl=2),
            leader_positions=[32, 32],
            follower_base_pos=32,
            follower_is_above=False,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=self._WIDE_CEILING, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == -7, shift
        # Every knot moved by the same octave (shape preserved).
        assert [k.pitch_level for k in knots] == [-5, -3]
        assert 32 + knots[0].pitch_level <= 32, "still crossed"

    def check_upper_role_follower_below_is_shifted_up(self) -> None:
        """Mirror: the follower is the upper role but opens below the leader;
        it must rise onto the correct side."""
        knots, shift = _uncrossed_span_knots(
            f_knots=self._knots(open_pl=0),
            leader_positions=[30, 30],
            follower_base_pos=20,
            follower_is_above=True,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=self._WIDE_CEILING, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == 14, shift  # 20 + 0 + 14 = 34 >= 30; +7 -> 27 < 30
        assert 20 + knots[0].pitch_level >= 30

    def check_clean_opening_is_untouched(self) -> None:
        """An already-uncrossed opening returns shift 0 and the SAME knots --
        the prevention never perturbs a clean seed (byte-identical companion)."""
        original = self._knots(open_pl=1)
        knots, shift = _uncrossed_span_knots(
            f_knots=original,
            leader_positions=[20, 20],
            follower_base_pos=28,  # follower opens at 29, above leader 20
            follower_is_above=True,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=self._WIDE_CEILING, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == 0
        assert knots is original

    def check_uncross_shift_breaching_ceiling_is_refused(self) -> None:
        """#0066: when the only uncrossing up-shift lands a knot above the
        tessitura ceiling, the shift is REFUSED (shift 0, knots unchanged)
        rather than emitting an off-instrument note. The unshifted knots are
        then handed to the pair solve, whose hard temporal non-crossing veto
        (L004/#0318) refuses a crossed realisation -- the residual is no longer
        absorbed as a soft cost (that accept-soft branch is gone, L030).
        FALSIFIES the fix: the pre-#0066 code took the +14 shift here regardless
        of the ceiling.

        Same geometry as the shifted-up case (only +14 uncrosses), but the
        ceiling is set below the +14 knots' realised pitch (pos 34 -> MIDI
        71, pos 36 -> 74), so no in-band uncrossing shift exists."""
        original = self._knots(open_pl=0)
        knots, shift = _uncrossed_span_knots(
            f_knots=original,
            leader_positions=[30, 30],
            follower_base_pos=20,
            follower_is_above=True,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=70, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == 0, shift
        assert knots is original, "breaching shift must leave the knots untouched"

    def check_in_ceiling_uncross_shift_is_still_taken(self) -> None:
        """#0066 must not regress #0060: a +7 shift that uncrosses AND stays
        under the tessitura ceiling is still taken. +7 knots realise to MIDI
        59 (pos 27) and 62 (pos 29), both under an 84 (C6) ceiling."""
        knots, shift = _uncrossed_span_knots(
            f_knots=self._knots(open_pl=0),
            leader_positions=[24, 24],  # +7 -> pos 27 >= 24 uncrosses
            follower_base_pos=20,
            follower_is_above=True,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=84, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == 7, shift
        assert [k.pitch_level for k in knots] == [7, 9]

    def check_equal_opening_is_not_crossed(self) -> None:
        """Equal realised openings are NOT a crossing (the boundary case);
        no shift is applied."""
        _knots, shift = _uncrossed_span_knots(
            f_knots=self._knots(open_pl=0),
            leader_positions=[20, 22],  # follower knots [20, 22] equal it: no crossing
            follower_base_pos=20,
            follower_is_above=False,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=self._WIDE_CEILING, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == 0

    def check_midspan_crossing_shifts_even_with_clean_opening(self) -> None:
        """#0144: the FALSIFYING case for the span extension. A lower-role
        follower opens BELOW the leader (a clean seed) but a LATER knot climbs
        ABOVE it -- the descending upper figure meeting the climbing lower one
        mid-bar. Knots realise to [20, 28] (base 20, pls [0, 8]); the leader
        sounds [30, 22] at those onsets, so the downbeat is clean (20 < 30) but
        knot 2 crosses (28 > 22). The opening-only test returned shift 0 and
        left the crossing; the span test must drop the whole voice an octave to
        [13, 21], both at or below the leader."""
        knots, shift = _uncrossed_span_knots(
            f_knots=[
                EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                EpisodeKnot(onset=Fraction(1, 2), degree=5, pitch_level=8),
            ],
            leader_positions=[30, 22],
            follower_base_pos=20,
            follower_is_above=False,
            root_pc=0, scale=MAJOR_SCALE_ST,
            ceiling_midi=self._WIDE_CEILING, floor_midi=self._WIDE_FLOOR,
        )
        assert shift == -7, shift
        assert [k.pitch_level for k in knots] == [-7, 1]
        assert 20 + knots[1].pitch_level <= 22, "the mid-span knot must uncross"


class CheckLeaderShiftKeepsThePlannedSeed:
    """The leader's whole-octave placement (`_octave_shift_if_needed`) with the pair's planned seed:
    a shift that fits the line to its band may not carry its opening across its partner's planned
    opening -- the one vertical both lines pin hard.

    The geometry is duetto Dm/1030 bar 8's, where the refusal was found: D minor, a bass leader
    anchored on A3 (base_pos 25), band pl [-5, 1] (C3-Bb3), carrying the inverted head-motif
    (0, -7, -8, -9) -- a tenth; the soprano's opening is planned on F4 (base_pos 30), above it."""

    _PLS: tuple[int, ...] = (0, -7, -8, -9)

    @staticmethod
    def _knots(pls: tuple[int, ...]) -> list[EpisodeKnot]:
        return [EpisodeKnot(onset=Fraction(i, 16), degree=1, pitch_level=pl) for i, pl in enumerate(pls)]

    @staticmethod
    def _soprano_on_f4() -> PlannedSeed:
        return PlannedSeed(base_pos=25, partner_pos=30, partner_above=True)

    def check_blind_count_crosses_the_planned_seed(self) -> None:
        """The refused placement, kept as the reference the fix is measured against: blind to the
        seed, the fewest-out-of-band count lifts the line an octave (one knot out, A4) rather than
        leave three below the band -- and A4 opens over the soprano's F4."""
        pls, knots = _octave_shift_if_needed(
            pitch_levels=self._PLS, knots=self._knots(self._PLS), pl_low=-5, pl_high=1, seed=None)
        assert pls == (7, 0, -1, -2), pls
        assert self._soprano_on_f4().crossed_at(pl=knots[0].pitch_level)

    def check_shift_across_the_planned_seed_is_withheld(self) -> None:
        """FALSIFIES the fix: with the planned seed given, the +7 shift that opens the bass over the
        soprano's F4 is withheld, so the line stays where the plan put it (A3 A2 G2 F2) and spills
        below its band, toward nothing but the compass. Drop the seed term and this returns the +7
        placement above."""
        seed = self._soprano_on_f4()
        pls, knots = _octave_shift_if_needed(
            pitch_levels=self._PLS, knots=self._knots(self._PLS), pl_low=-5, pl_high=1, seed=seed)
        assert pls == self._PLS, pls
        assert not seed.crossed_at(pl=knots[0].pitch_level)

    def check_upper_line_is_not_sunk_below_a_partner_opening(self) -> None:
        """The mirror: an upper line whose band is too narrow for it, with its partner BELOW. D
        minor, the line anchored on D5 (base_pos 35), band pl [-1, 4] (C5-A5), climbing a tenth
        (0, 7, 8, 9); the partner's opening planned on F4 (base_pos 30). The blind count sinks it an
        octave, opening on D4 under the F4; with the seed given it stays and spills upward."""
        pls_up: tuple[int, ...] = (0, 7, 8, 9)
        below = PlannedSeed(base_pos=35, partner_pos=30, partner_above=False)
        blind, _ = _octave_shift_if_needed(
            pitch_levels=pls_up, knots=self._knots(pls_up), pl_low=-1, pl_high=4, seed=None)
        assert blind == (-7, 0, 1, 2), blind
        assert below.crossed_at(pl=-7)
        placed, _ = _octave_shift_if_needed(
            pitch_levels=pls_up, knots=self._knots(pls_up), pl_low=-1, pl_high=4, seed=below)
        assert placed == pls_up, placed

    def check_a_shift_that_keeps_its_side_is_still_taken(self) -> None:
        """MUST ACCEPT: the seed withholds only a shift that crosses it. A bass line (0, -2, -4)
        anchored on A3 with its band pl [-1, 5] fits better an octave up (one knot out, not two),
        and with the soprano's opening planned high enough (D5, base_pos 35) the lifted opening A4
        stays below it -- so the count's +7 stands, exactly as without the seed."""
        line: tuple[int, ...] = (0, -2, -4)
        high = PlannedSeed(base_pos=25, partner_pos=35, partner_above=True)
        pls, _ = _octave_shift_if_needed(
            pitch_levels=line, knots=self._knots(line), pl_low=-1, pl_high=5, seed=high)
        assert pls == (7, 5, 3), pls

    def check_a_line_that_fits_is_unchanged(self) -> None:
        """A line that fits its band is not shifted, seed or no seed: the same knots come back."""
        fits: tuple[int, ...] = (0, -2, -4, -1)
        knots = self._knots(fits)
        pls, out = _octave_shift_if_needed(
            pitch_levels=fits, knots=knots, pl_low=-5, pl_high=1, seed=self._soprano_on_f4())
        assert pls == fits
        assert out is knots

    def check_a_unison_opening_is_not_a_crossing(self) -> None:
        """The seed's boundary is `is_crossed`'s: opening ON the partner's planned pitch is not a
        crossing, one step past it is."""
        seed = self._soprano_on_f4()
        assert not seed.crossed_at(pl=5)
        assert seed.crossed_at(pl=6)


class CheckTiledTailGrid:
    """#0042: the directed free tail tiles the transform's sub-beat
    pattern across the whole span instead of padding with crotchets."""

    def check_tail_is_sub_beat_across_whole_span(self) -> None:
        # A 2-into-1 diminish transform turns crotchets into quavers;
        # over a 3-bar tail every position must stay a quaver -- no
        # crotchet padding in the remainder (the dead-tail regression).
        transform: TransformSpec = TransformSpec(
            name="diminish_two", type="diminish",
            subdivisions=(2, 2, 2, 2), subdivision_pattern="equal",
            min_input_duration=Fraction(1, 8), weight=1.0, scope="any",
        )
        grid: TransformedGrid = _tiled_tail_grid(
            base_durations=(Fraction(1, 4),) * 4,
            transform=transform,
            tail_onset=Fraction(10), episode_end=Fraction(13),
        )
        onsets = [o for o, _d in grid.positions]
        durs = [d for _o, d in grid.positions]
        # Covers the whole span exactly, contiguously, all free.
        assert onsets[0] == Fraction(10)
        assert grid.positions[-1][0] + grid.positions[-1][1] == Fraction(13)
        for (o0, d0), (o1, _d1) in zip(grid.positions, grid.positions[1:]):
            assert o0 + d0 == o1, "tail positions must be contiguous"
        assert not any(grid.knot_mask), "tail positions are all free"
        # The whole tail is sub-beat: NO crotchet survives the tiling.
        assert all(d <= Fraction(1, 8) for d in durs), durs

    def check_original_transform_tail_stays_at_skeleton_grid(self) -> None:
        # An "original" transform has nothing to subdivide: the tail is
        # the skeleton rhythm tiled, not denser (the tiler must not
        # invent density the transform did not ask for).
        transform: TransformSpec = TransformSpec(
            name="original", type="original",
            subdivisions=(1, 1), subdivision_pattern="equal",
            min_input_duration=Fraction(1, 4), weight=1.0, scope="any",
        )
        grid: TransformedGrid = _tiled_tail_grid(
            base_durations=(Fraction(1, 2),) * 2,
            transform=transform,
            tail_onset=Fraction(10), episode_end=Fraction(13),
        )
        assert grid.positions[-1][0] + grid.positions[-1][1] == Fraction(13)
        assert all(d == Fraction(1, 2) for _o, d in grid.positions)
