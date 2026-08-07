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
from register.chord_ladder_pos import assert_gaps, chord_tone_pos, ladder_offsets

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
