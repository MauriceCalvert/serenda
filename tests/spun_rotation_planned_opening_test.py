"""The rotation opens where the PLAN says (#0415): `rotation_anchors(opening=...)`.

A bar whose span carries planned openings (`FigurationSpec.anchor_offsets`, from
`planner.figure_anchor_line`) opens on that chord tone, and rotates through it plus the two chord
tones nearest the seated root on OTHER rungs. That is the legacy kept set whenever the planned
opening is the legacy one, so a plan that re-voices nothing moves nothing. The rejecting fixtures:

  * `check_a_planned_legacy_opening_reproduces_the_legacy_rotation` fails if the planned path's
    kept set differs from the legacy one (a plan that changes nothing would move notes);
  * `check_an_opening_the_rotation_cannot_sound_THROWS` fails if the rotation silently re-chooses
    an opening the plan named wrongly -- the plan's decision must never be overruled quietly.

C major, seated root at position 35 (C5) with an octave of headroom either side.
"""
from fractions import Fraction

import pytest

from common.constants import FIGURE_OPENING_BASS, FIGURE_OPENING_UPPER
from common.domain import GestureCell
from common.testing.dto_builders import a_slot
from realizer.spun_cell import rotation_anchors, spin_bar_figure
from register.skeleton import key_pos_midi

_KEY: str = "C"
_BASE: int = 35
_PM = key_pos_midi(_KEY)
_TRIAD = frozenset({0, 4, 7})
_C7 = frozenset({0, 4, 7, 10})
_A_NATURAL_PC: int = 9
_FIFTH_BELOW: int = -3
_FIFTH_ABOVE: int = 4


def _slots():
    return (a_slot(chord_pcs=_TRIAD),
            a_slot(chord_pcs=_C7, raised_natural_pcs=frozenset({_A_NATURAL_PC})))


def _anchors(slot, *, opening=None, figure_is_bass: bool = False, compass=(0, 127)) -> list[int]:
    return rotation_anchors(
        base_pos=_BASE, up_reach=2, down_reach=2, inst_low=compass[0], inst_high=compass[1],
        pos_midi=_PM, figure_is_bass=figure_is_bass, slot=slot, opening=opening)


def check_a_planned_legacy_opening_reproduces_the_legacy_rotation() -> None:
    """THE BYTE-IDENTITY GATE. Planning the opening the rotation would have chosen -- the third
    for an upper figure, the root for a bass one -- returns exactly the legacy anchors, on a triad
    and on a seventh chord."""
    for slot in _slots():
        for is_bass, offset in ((False, FIGURE_OPENING_UPPER), (True, FIGURE_OPENING_BASS)):
            legacy = _anchors(slot, figure_is_bass=is_bass)
            planned = _anchors(slot, opening=_BASE + offset, figure_is_bass=is_bass)
            assert planned == legacy, (
                f"planning the legacy opening changed the rotation: {planned} vs {legacy}")


def check_a_planned_fifth_below_opens_the_legacy_set_on_it() -> None:
    """The fifth below the seat is already in the triad's kept set; the plan only rotates to it."""
    got = _anchors(_slots()[0], opening=_BASE + _FIFTH_BELOW)
    assert got == [_BASE - 3, _BASE, _BASE + 2], f"got {got}"


def check_a_planned_fifth_above_voices_the_fifth_up() -> None:
    """The fifth ABOVE is the same chord tone as the kept fifth below, voiced where the plan puts
    it: the bar rotates fifth, root, third -- three different chord tones, as ever."""
    got = _anchors(_slots()[0], opening=_BASE + _FIFTH_ABOVE)
    assert got == [_BASE + 4, _BASE, _BASE + 2], f"got {got}"


def check_an_opening_the_rotation_cannot_sound_THROWS() -> None:
    """THE REJECT FIXTURE. A non-chord opening (the second, position 36), and a chord tone whose
    cell leaves the compass, are plan errors: the rotation must refuse them, never re-choose."""
    for bad, compass in ((_BASE + 1, (0, 127)), (_BASE + _FIFTH_ABOVE, (0, _PM(_BASE + 4)))):
        with pytest.raises(AssertionError, match="not a chord tone the rotation can sound"):
            _anchors(_slots()[0], opening=bad, compass=compass)


def check_the_bar_sounds_its_planned_opening_first() -> None:
    """Through the real note-maker: the bar's first note is the planned opening's pitch."""
    cell = GestureCell(intervals=(1, 1, 1), durations=(Fraction(1, 8),) * 4)
    anchors = _anchors(_slots()[0], opening=_BASE + _FIFTH_ABOVE)
    notes = spin_bar_figure(
        cell=cell, anchors=anchors, base_pos=_BASE, bar_start=Fraction(0), bar_end=Fraction(1),
        metre=(4, 4), pos_midi=_PM)
    assert notes[0][2] == _PM(_BASE + _FIFTH_ABOVE), f"the bar opened on {notes[0][2]}"
