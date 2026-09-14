"""`_slot_stated` -- the certified-exchange seat's chord-statement gate (thin-two-part / #0314).

A certified development is refused if it leaves a covered half-bar slot's essential chord tones
silent. These fixtures pin the gate's contract, including the cases it MUST reject: a dropped root,
a dropped third, a dropped diminished fifth or seventh, and a natural tone standing in for a
warranted chromatic one WITHOUT the warrant. The perfect fifth is the one omissible tone.
"""
from fractions import Fraction

from common.domain import HarmonicSlot
from episode.render_certified_exchange import _slot_stated


def _slot(root_pc, chord_pcs, raised=frozenset()):
    # Raises only: the slot has no flat side (#0360).
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="C", function="T",
        numeral="I", root_pc=root_pc, chord_pcs=frozenset(chord_pcs),
        raised_natural_pcs=frozenset(raised), is_dominant_prep=False,
    )


class CheckSlotStatedTriad:
    """C major triad C E G = {0, 4, 7}, root 0, perfect fifth 7 (omissible)."""

    _S = _slot(0, {0, 4, 7})

    def check_full_triad_states(self) -> None:
        assert _slot_stated(heard=frozenset({0, 4, 7}), slot=self._S)

    def check_root_and_third_state_without_the_fifth(self) -> None:
        assert _slot_stated(heard=frozenset({0, 4}), slot=self._S)

    def check_missing_third_is_rejected(self) -> None:
        # root + bare fifth, no third -- the C_1000 V-of-G shape.
        assert not _slot_stated(heard=frozenset({0, 7}), slot=self._S)

    def check_missing_root_is_rejected(self) -> None:
        # third + fifth, no root -- the Am VII shape.
        assert not _slot_stated(heard=frozenset({4, 7}), slot=self._S)

    def check_bare_root_is_rejected(self) -> None:
        assert not _slot_stated(heard=frozenset({0}), slot=self._S)


class CheckSlotStatedWarrantedRaise:
    """V of E minor = B major B D# F# = {11, 3, 6}, root 11, third D#=3, perfect fifth F#=6.
    The rep realises natural (D=2), spelled up to D# only where the slot warrants it."""

    _CHORD = {11, 3, 6}

    def check_natural_third_states_when_the_raise_is_warranted(self) -> None:
        slot = _slot(11, self._CHORD, raised={2})   # D (2) is raised to D# (3)
        assert _slot_stated(heard=frozenset({11, 2, 6}), slot=slot)

    def check_natural_third_is_rejected_without_the_warrant(self) -> None:
        slot = _slot(11, self._CHORD)               # no raise declared -- natural D is not D#
        assert not _slot_stated(heard=frozenset({11, 2, 6}), slot=slot)

    def check_raised_third_stated_literally(self) -> None:
        slot = _slot(11, self._CHORD)
        assert _slot_stated(heard=frozenset({11, 3, 6}), slot=slot)


class CheckSlotStatedAlteredThird:
    """A modal-mixture tone, stated SHARP-SIDE (#0360). The chord needs pitch class 3; the
    engine has no flat channel, so that is a RAISED D (2), not a lowered E (4). The rep sounds
    the natural D and `_finalise_notes` spells it up, exactly as it does for a leading tone.
    Chord {0, 3, 7}; the altered third is 3, its natural is 2."""

    _CHORD = {0, 3, 7}

    def check_natural_states_when_the_raise_is_warranted(self) -> None:
        slot = _slot(0, self._CHORD, raised={2})   # D (2) is raised to pc 3
        assert _slot_stated(heard=frozenset({0, 2, 7}), slot=slot)

    def check_natural_is_rejected_without_the_warrant(self) -> None:
        slot = _slot(0, self._CHORD)
        assert not _slot_stated(heard=frozenset({0, 2, 7}), slot=slot)


class CheckSlotStatedEssentialColourTones:
    """A diminished fifth and a seventh are essential -- only the PERFECT fifth is omissible."""

    def check_diminished_fifth_is_not_omissible(self) -> None:
        dim = _slot(11, {11, 2, 5})                 # B dim: B D F, dim fifth F = 5
        assert not _slot_stated(heard=frozenset({11, 2}), slot=dim)
        assert _slot_stated(heard=frozenset({11, 2, 5}), slot=dim)

    def check_seventh_is_not_omissible_but_the_perfect_fifth_is(self) -> None:
        dom7 = _slot(7, {7, 11, 2, 5})              # G7: G B D F, fifth D=2, seventh F=5
        # perfect fifth D absent, root+third+seventh present -> stated
        assert _slot_stated(heard=frozenset({7, 11, 5}), slot=dom7)
        # seventh F absent -> rejected
        assert not _slot_stated(heard=frozenset({7, 11, 2}), slot=dom7)
