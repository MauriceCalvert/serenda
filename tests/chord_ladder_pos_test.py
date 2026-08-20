"""Fixtures for the shared chord-derived ladder (T3, finding #0294).

Four per E004 -- POS technical, NEG technical, POS musical, NEG musical -- plus S4.2's
proof table asserted as a test rather than trusted as prose. The load-bearing one is the
REJECT fixture: a ladder that keeps the root fails the gap assertion, which is precisely
why D4 excludes it.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from register.chord_ladder_pos import (
    _gaps_ok, assert_gaps, chord_tone_pos, chord_tone_pos_and_pc, ladder_offsets, rungs_per_octave,
)

_ROOT = 0                     # C, as a pitch class
_DEGREES_PER_OCTAVE = 7
# A diatonic third is at least a minor third; PIECE_LEAP_MIN_SEMITONES is 3.
_MIN_LEAP_SEMITONES = 3
# Semitones per diatonic step at its NARROWEST (two steps = a minor third = 3 semitones),
# so a gap of >= 2 diatonic steps is >= 3 semitones however the scale falls.
_NARROWEST_THIRD = 3


def _slot(*pcs: int, numeral: str = "I") -> HarmonicSlot:
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(1), local_key="C", function="T",
        numeral=numeral, root_pc=_ROOT, chord_pcs=frozenset(pcs),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


# The four shapes of vm_migration.md S4.2, as (name, pcs above C, expected offsets).
_SHAPES = (
    ("triad",                 (0, 4, 7),      (2, 4)),
    ("seventh",               (0, 4, 7, 10),  (2, 4, 6)),
    ("seventh, fifth dropped",  (0, 4, 10),   (2, 6)),
    ("seventh, third dropped",  (0, 7, 10),   (4, 6)),
)


class CheckLadderShape:
    def check_proof_table_holds_for_all_four_shapes(self) -> None:
        """POS technical. S4.2's table is an invariant CLAIM; this is the claim executed."""
        for name, pcs, expected in _SHAPES:
            got = ladder_offsets(_slot(*pcs))
            assert got == expected, f"{name}: expected {expected}, got {got}"

    def check_every_adjacent_gap_is_a_third_or_wider(self) -> None:
        """POS technical, and the property the whole ladder exists to keep: including the
        octave wrap, no two adjacent rungs are closer than a diatonic third."""
        for name, pcs, _ in _SHAPES:
            offsets = ladder_offsets(_slot(*pcs))
            wrapped = offsets + (offsets[0] + _DEGREES_PER_OCTAVE,)
            for lo, hi in zip(wrapped, wrapped[1:]):
                assert hi - lo >= 2, f"{name}: {lo}->{hi} is not a third"
                assert (hi - lo) // 2 * _NARROWEST_THIRD >= _MIN_LEAP_SEMITONES, name

    def check_the_root_is_never_a_rung(self) -> None:
        """D4: the upper voice runs the tones ABOVE the root; the bass states the root."""
        for _, pcs, _ in _SHAPES:
            assert 0 not in ladder_offsets(_slot(*pcs))

    def check_rung_is_a_pure_function_of_rung(self) -> None:
        """POS technical: same slot, same rung, same position -- no hidden state (A005)."""
        slot = _slot(0, 4, 7, 10)
        for rung in range(-6, 7):
            a = chord_tone_pos(base_pos=10, rung=rung, slot=slot)
            b = chord_tone_pos(base_pos=10, rung=rung, slot=slot)
            assert a == b

    def check_the_ladder_climbs_monotonically_through_the_octave(self) -> None:
        slot = _slot(0, 4, 7, 10)
        positions = [chord_tone_pos(base_pos=0, rung=r, slot=slot) for r in range(6)]
        assert positions == sorted(positions) and len(set(positions)) == 6, positions
        assert positions[3] - positions[0] == _DEGREES_PER_OCTAVE, positions

    def check_descending_rungs_tile_below_the_base(self) -> None:
        """A descending run reaches below the base, so negative rungs must keep tiling."""
        slot = _slot(0, 4, 7)
        assert chord_tone_pos(base_pos=0, rung=-1, slot=slot) < 0
        assert (chord_tone_pos(base_pos=0, rung=0, slot=slot)
                - chord_tone_pos(base_pos=0, rung=-2, slot=slot)) == _DEGREES_PER_OCTAVE


class CheckRejects:
    def check_a_ladder_keeping_the_root_is_rejected(self) -> None:
        """THE reject fixture (E007). Root/3rd/7th tiles to a SECOND at the octave seam
        (6 -> 7), so a monotonic run over it is no longer a chord-tone leap run. This is
        the concrete reason D4 drops the root rather than skipping the seam rung."""
        with pytest.raises(AssertionError, match="no longer a chord-tone leap run"):
            assert_gaps((0, 2, 6))

    def check_a_non_tertian_chord_is_REFUSED_not_flattened(self) -> None:
        """NEG technical, and a consequence of D4 worth pinning: the ladder is TERTIAN-ONLY.

        A chord carrying a ninth (offsets 1, 2, 4) or a suspended fourth (3, 4) puts two
        rungs a SECOND apart, so a monotonic run over it is not a chord-tone leap run. The
        gap invariant and a non-tertian chord are incompatible by construction, and the
        ladder says so instead of emitting a run that would fail `F.arpeggio` downstream.

        This is not a limitation the ladder chose -- it is what "every adjacent rung a third
        or wider" MEANS. If a slot ever legitimately carries a ninth or a suspension, the
        answer is a different primitive, not a quieter ladder."""
        for pcs, what in (((0, 2, 4, 7), "an added ninth"), ((0, 5, 7), "a suspended fourth")):
            with pytest.raises(AssertionError, match="no longer a chord-tone leap run"):
                ladder_offsets(_slot(*pcs))

    def check_a_root_only_chord_refuses(self) -> None:
        """A ladder of the root alone cannot make a figure; it must say so, not return ()."""
        with pytest.raises(AssertionError, match="no chord tone above its root"):
            ladder_offsets(_slot(0))


class CheckMusical:
    def check_the_seventh_is_reachable_where_the_old_ladder_omitted_it(self) -> None:
        """NEG musical, the fixture that FAILS before this task and passes after.

        The retired `_TRIAD_POS_OFFSETS = (0, 2, 4)` was a fixed diatonic triad: on a dom7
        slot it emitted root/3rd/5th, every one of which IS in `chord_pcs`, so
        `realize_contract`'s assertion passed and the planned seventh was never a candidate
        (#0294). The chord-derived ladder reaches it within one octave."""
        dom7 = _slot(7, 11, 2, 5, numeral="V7")
        object.__setattr__(dom7, "root_pc", 7)
        offsets = ladder_offsets(dom7)
        assert 6 in offsets, f"the seventh must be a rung: {offsets}"
        old_triad = (0, 2, 4)
        assert 6 not in old_triad, "the retired ladder could not reach it (the point)"

    def check_a_dropped_fifth_still_leaps(self) -> None:
        """POS musical: Bach drops the fifth in 20.8% of seventh spans, so the ladder must
        stay a leap run on exactly that shape rather than only on the textbook one."""
        offsets = ladder_offsets(_slot(0, 4, 10))
        assert offsets == (2, 6)
        assert_gaps(offsets)


class CheckLadderREACH:
    """The property T3's fixtures did NOT assert, and T6 crashed on.

    The eleven original fixtures test the ladder's SHAPE -- gaps, monotonicity, offsets --
    all of which were correct. None tested how far a fixed rung COUNT travels, which is the
    property every caller expressing an extent in rungs depends on. D4 changed
    rungs-per-octave from 3 to 2 on a triad, so `_ARPEGGIO_SPAN_RUNGS = 6` silently climbed
    three octaves instead of two and overshot the instrument compass.
    """

    def check_rungs_per_octave_is_the_ladder_UNIT_and_varies_by_chord(self) -> None:
        assert rungs_per_octave(_slot(0, 4, 7)) == 2, "a triad has 2 rungs above the root"
        assert rungs_per_octave(_slot(0, 4, 7, 10)) == 3, "a seventh has 3"

    def check_a_fixed_OCTAVE_extent_travels_the_same_distance_on_every_chord(self) -> None:
        """The invariant that makes an extent-in-octaves correct where a count was not: two
        octaves is two octaves whatever the chord shape."""
        octaves = 2
        for pcs in ((0, 4, 7), (0, 4, 7, 10), (0, 4, 10), (0, 7, 10)):
            slot = _slot(*pcs)
            n = rungs_per_octave(slot)
            top = chord_tone_pos(base_pos=0, rung=octaves * n - 1, slot=slot)
            assert top < _DEGREES_PER_OCTAVE * octaves + max(ladder_offsets(slot)), (
                f"{pcs}: {octaves} octaves must not exceed {octaves} octaves plus the "
                f"ladder's own top rung; got {top}")
            # and the climb spans at least the octaves asked for
            base = chord_tone_pos(base_pos=0, rung=0, slot=slot)
            assert top - base >= _DEGREES_PER_OCTAVE * (octaves - 1), (pcs, base, top)

    def check_a_fixed_RUNG_count_does_NOT_travel_the_same_distance(self) -> None:
        """The defect, pinned with the numbers measured rather than assumed.

        Six rungs (the retired `_ARPEGGIO_SPAN_RUNGS`) lands at position 18 on a triad and 13
        on a seventh -- FIVE apart, because n is 2 and 3. Against the OLD root-anchored
        ladder, whose rung 5 was 11, the triad climbs a full OCTAVE higher, and that is the
        overshoot that broke the compass at T6.
        """
        triad_top = chord_tone_pos(base_pos=0, rung=5, slot=_slot(0, 4, 7))
        seventh_top = chord_tone_pos(base_pos=0, rung=5, slot=_slot(0, 4, 7, 10))
        assert (triad_top, seventh_top) == (18, 13), (triad_top, seventh_top)
        old_triad_top = 4 + _DEGREES_PER_OCTAVE          # (0,2,4)[5 % 3] + 7 * (5 // 3)
        assert triad_top - old_triad_top == _DEGREES_PER_OCTAVE, (
            f"the triad overshoots the old ladder by {triad_top - old_triad_top} positions "
            f"-- an octave, which is what left the compass")

    def check_the_derived_extent_restores_the_OLD_reach_on_a_triad(self) -> None:
        """The ruling's own prediction, executed: 2 octaves x 2 rungs = 4 rungs, top at rung
        3 = position 11 -- IDENTICAL to the old ladder's top. The overshoot disappears
        because the old extent never overshot."""
        triad = _slot(0, 4, 7)
        rungs = 2 * rungs_per_octave(triad)
        assert rungs == 4
        assert chord_tone_pos(base_pos=0, rung=rungs - 1, slot=triad) == 11

    def check_the_derived_extent_lifts_a_seventh_by_a_third(self) -> None:
        """D4's intended effect, and the whole reason the root was dropped: on a seventh the
        extent is unchanged at 6 rungs and the top sits a third above the old ladder."""
        seventh = _slot(0, 4, 7, 10)
        rungs = 2 * rungs_per_octave(seventh)
        assert rungs == 6
        assert chord_tone_pos(base_pos=0, rung=rungs - 1, slot=seventh) == 13


class CheckPedalRootInclusion:
    """`include_root` -- the PEDAL exception to D4. Over a HELD pedal the bass sustains the root
    once and the figure states it too (99% of corpus pedal regions, interval 0 the single most-played
    tone at 21%, `pedal_analysis`), so the pedal ladder PREPENDS the root -- but only where it stays a
    chord-tone leap run. Non-pedal callers omit the flag and are byte-unchanged (the D4 default)."""

    def check_a_triad_prepends_the_root(self) -> None:
        """POS: a triad wraps 0,2,4 -> 7 (a third), so the root is a legal rung; the pedal figure
        sweeps root/3rd/5th (3 rungs/octave), not the bare 3rd/5th that reads as a thin oscillation."""
        assert ladder_offsets(_slot(0, 4, 7), include_root=True) == (0, 2, 4)
        assert rungs_per_octave(_slot(0, 4, 7), include_root=True) == 3

    def check_a_seventh_keeps_the_root_excluded(self) -> None:
        """NEG (the reject): a seventh's root wraps 6 -> 7 (a second), so `include_root` must NOT
        prepend it -- it keeps its root-excluded 3rd/5th/7th (already a 3-rung, non-thin ladder)."""
        assert ladder_offsets(_slot(0, 4, 7, 10), include_root=True) == (2, 4, 6)
        assert rungs_per_octave(_slot(0, 4, 7, 10), include_root=True) == 3

    def check_include_root_false_is_the_D4_default_unchanged(self) -> None:
        """The walking-bass default (D4) is byte-unchanged: every non-pedal caller omits the flag."""
        for _, pcs, expected in _SHAPES:
            assert ladder_offsets(_slot(*pcs)) == expected
            assert ladder_offsets(_slot(*pcs), include_root=False) == expected

    def check_gaps_ok_is_the_prepend_predicate(self) -> None:
        """POS/NEG technical: `_gaps_ok` is what decides the prepend -- true for a triad-with-root,
        false for a seventh-with-root (the reason the seventh keeps the root out)."""
        assert _gaps_ok((0, 2, 4)) is True
        assert _gaps_ok((0, 2, 4, 6)) is False

    def check_the_root_rung_carries_the_root_pitch_class(self) -> None:
        """The prepended rung 0 is the chord's real root pc, so the pedal figure sounds the pedal's
        own root at its true pitch, not a diatonic approximation."""
        triad = _slot(0, 4, 7)                                     # C E G, root C = pc 0
        assert chord_tone_pos_and_pc(base_pos=0, rung=0, slot=triad, include_root=True) == (0, 0)


# --- #0294: the ladder carries the ACTUAL chord pitch class, not the diatonic degree -----------

def check_pos_and_pc_agrees_with_chord_tone_pos() -> None:
    """`chord_tone_pos_and_pc` returns the SAME position as `chord_tone_pos` -- it only adds the
    pitch class, so the run's SHAPE is unchanged and the spelling is the only thing it fixes."""
    slot = _slot(0, 4, 7, 10, numeral="V7")
    for rung in range(-4, 8):
        pos, _pc = chord_tone_pos_and_pc(base_pos=10, rung=rung, slot=slot)
        assert pos == chord_tone_pos(base_pos=10, rung=rung, slot=slot)


def check_a_diatonic_triads_tone_is_its_own_pitch_class() -> None:
    """THE BYTE-NEUTRAL CASE: on a plain triad the rung's pc is the chord tone itself, so a MIDI
    map that later snaps to it is a no-op and every existing render is unchanged."""
    triad = _slot(0, 4, 7)                 # C E G
    assert chord_tone_pos_and_pc(base_pos=0, rung=0, slot=triad)[1] == 4    # the third, E
    assert chord_tone_pos_and_pc(base_pos=0, rung=1, slot=triad)[1] == 7    # the fifth, G


def check_an_altered_chord_tone_reports_its_REAL_pitch_class() -> None:
    """THE #0294 FIXTURE: a chord whose fifth is chromatically raised (an augmented triad here,
    the same shape as a minor key's raised-leading-tone dominant relative to the frame) reports pc
    8 for the fifth -- NOT 7, the diatonic degree the position alone would have spelled. Before the
    fix the ladder gave the position and `pos_midi` spelled the diatonic 7, laying a non-chord tone
    the broken_chord contract rejected."""
    aug = _slot(0, 4, 8, numeral="V")      # root C, major third E, AUGMENTED fifth G#
    assert chord_tone_pos_and_pc(base_pos=0, rung=1, slot=aug)[1] == 8      # G#, not G(7)
    # and the position is still the fifth's diatonic slot, so the arpeggio shape is unchanged
    assert chord_tone_pos_and_pc(base_pos=0, rung=1, slot=aug)[0] == chord_tone_pos(
        base_pos=0, rung=1, slot=_slot(0, 4, 7))
