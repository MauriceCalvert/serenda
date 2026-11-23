"""The spun figure's ROTATION LADDER is chord-derived, not triad-derived
(planner_authority.md S11.10, unit 3 of S11.7c).

Unit 1 made the strong-beat SNAP read the bar chord's own degrees. The rotation ANCHORS still
read the fixed triad `_ROTATION_OFFSETS = _SUPPORT_OFFSETS`, so a statement could never OPEN on
a seventh -- and on the drawn cell that is the only way a seventh can arrive. Unit 1's snap is
inert here for a structural reason rather than a threshold one: both strong beats fall on
statement openings, an opening is an anchor, and an anchor is already a chord tone, so the snap
has nothing to pull. Ten of the nineteen `chord_not_stated` faults at unit 2 were seventh-drops
in soprano-led bars, one cause (S11.9a).

What the derivation adds is the seventh a diatonic second BELOW the seated root. The seventh
ABOVE is at distance 6 and `_MAX_ROTATION_ANCHORS` keeps distances 0/1/2, so it can never be
kept; the one below is at distance 1 and displaces the fifth-below.

The rejecting fixtures -- each fails if `_ROTATION_OFFSETS` is restored to `_SUPPORT_OFFSETS`:

  * `check_a_seventh_chord_puts_a_NON_TRIAD_rung_on_the_ladder` -- the ladder itself.
  * `check_every_rung_beyond_the_triad_actually_SOUNDS_in_the_bar` -- the property the code
    exists for, through the real note-maker, stated over whatever rungs the chord has rather
    than over a pitch this unit's analysis predicted.

`check_a_triad_chord_yields_the_TRIAD_ladder_unchanged` is the byte-identity gate for the six
genres that draw no quality and for every triad bar of the prelude; it passes on both, and is
what forbids "derive something, anything" from counting as the fix.
"""
from fractions import Fraction

from common.domain import GestureCell
from common.testing.dto_builders import a_slot
from realizer.spun_cell import (
    _MAX_ROTATION_ANCHORS,
    _SUPPORT_OFFSETS,
    _UPPER_FIGURE_OPENING,
    figure_opening_offset,
    rotation_anchors,
    spin_bar_figure,
)
from register.chord_snap import chord_snap_offsets
from register.skeleton import key_pos_midi

# The C-major frame every check reads in. Position 35 is degree 1 of its octave, so the seat has
# an octave of headroom either side and the compass never decides an outcome here.
_KEY: str = "C"
_BASE: int = 35
_PM = key_pos_midi(_KEY)

# The four-note tonic of the measured defect: C E G Bb, the lowered seventh arriving through the
# modal-mixture channel, so the slot declares B natural lowered.
_C7_PCS: frozenset[int] = frozenset({0, 4, 7, 10})
_A_NATURAL_PC: int = 9
_TRIAD_PCS: frozenset[int] = frozenset({0, 4, 7})

# Diatonic degrees in an octave -- the modulus an offset wraps on, spelled here rather than
# imported private (L002: the test states its own arithmetic in the units it reads).
_DEGREES: int = 7


def _c7_slot():
    # C7's seventh is pitch class 10. The engine states that SHARP-SIDE, as a raised A
    # (pc 9 + 1), not as a lowered B -- there is no flat channel (#0360).
    return a_slot(chord_pcs=_C7_PCS, raised_natural_pcs=frozenset({_A_NATURAL_PC}))


def _triad_slot():
    return a_slot(chord_pcs=_TRIAD_PCS)


def _anchors(slot, *, runner_is_foundation: bool = False) -> list[int]:
    return rotation_anchors(
        base_pos=_BASE, up_reach=2, down_reach=2, inst_low=0, inst_high=127,
        pos_midi=_PM, opening_offset=figure_opening_offset(runner_is_foundation=runner_is_foundation), slot=slot)


def _rungs(slot) -> frozenset[int]:
    return chord_snap_offsets(slot=slot, base_pos=_BASE, pos_midi=_PM)


def check_a_triad_chord_yields_the_TRIAD_ladder_unchanged() -> None:
    """The byte-identity gate. Two diatonic degrees can never share a pitch class in a natural
    scale, so on a triad the derivation can only return the chord's own three degrees -- the
    same set the constant held, and therefore the same anchors."""
    got = _anchors(_triad_slot())
    assert len(got) == _MAX_ROTATION_ANCHORS, f"expected {_MAX_ROTATION_ANCHORS}, got {got}"
    assert {(p - _BASE) % _DEGREES for p in got} == frozenset(_SUPPORT_OFFSETS), (
        f"a triad must put exactly the triad offsets {sorted(_SUPPORT_OFFSETS)} on the ladder, "
        f"got anchors {sorted(got)} at offsets "
        f"{sorted((p - _BASE) % _DEGREES for p in got)}")


def check_a_seventh_chord_puts_a_NON_TRIAD_rung_on_the_ladder() -> None:
    """THE REJECT FIXTURE for the ladder. The seat has an octave of headroom either side, so the
    chord tone nearest it after the root is the seventh BELOW, at distance 1 -- nearer than the
    fifth-below at 3, so a chord-derived ladder must keep it. A triad-derived one cannot offer it
    at all, and this check fails on that ladder."""
    offsets = {(p - _BASE) % _DEGREES for p in _anchors(_c7_slot())}
    assert offsets - frozenset(_SUPPORT_OFFSETS), (
        f"a seventh chord's ladder must reach a rung the triad does not hold; got only "
        f"{sorted(offsets)}")


def check_every_anchor_is_a_CHORD_TONE_of_the_bar_chord() -> None:
    """The ladder may gain rungs; it may never gain a NON-chord tone. An anchor is a statement's
    opening pitch and lands unsnapped, so a non-chord anchor would sound an unprepared dissonance
    on a strong beat (R015) in every bar it was drawn."""
    for slot in (_triad_slot(), _c7_slot()):
        rungs = _rungs(slot)
        for p in _anchors(slot):
            assert (p - _BASE) % _DEGREES in rungs, (
                f"anchor {p} is at offset {(p - _BASE) % _DEGREES}, which is not a chord tone "
                f"of this slot (rungs {sorted(rungs)})")


def check_the_upper_opening_is_UNMOVED_by_the_added_rung() -> None:
    """The rotation targets a VALUE, `base_pos + _UPPER_FIGURE_OPENING`, not an index, so adding
    a candidate cannot displace the opening. The 1.7% -> 83.3% bass-root fix rides on index 0
    being the third for an upper figure; this pins that unit 3 did not push it off."""
    for slot in (_triad_slot(), _c7_slot()):
        got = _anchors(slot)
        assert got[0] == _BASE + _UPPER_FIGURE_OPENING, (
            f"an upper figure must still open on the third {_BASE + _UPPER_FIGURE_OPENING}, "
            f"got {got[0]} (anchors {got})")


def check_every_rung_beyond_the_triad_actually_SOUNDS_in_the_bar() -> None:
    """THE REJECT FIXTURE for the property the unit exists for, through the real note-maker.

    Stated over whatever rungs the chord HAS -- read from `chord_snap_offsets`, unit 1's own
    subject -- rather than over the pitch this unit's analysis predicted, so it cannot merely
    confirm that analysis (S11.8 generator 4). The drawn cell states twice a bar, so the second
    statement's opening anchor is the only place a non-triad rung can arrive; on the triad ladder
    that anchor is the fifth-below and this check fails."""
    slot = _c7_slot()
    cell = GestureCell(intervals=(-1, 2),
                       durations=(Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)))
    notes = spin_bar_figure(
        cell=cell, anchors=_anchors(slot), base_pos=_BASE, bar_start=Fraction(0),
        bar_end=Fraction(1), metre=(4, 4), pos_midi=_PM, snap_offsets=_rungs(slot))
    sounded: set[int] = {degree for _o, _d, _m, degree in notes}
    beyond: frozenset[int] = _rungs(slot) - frozenset(_SUPPORT_OFFSETS)
    assert beyond, "the fixture chord must have a rung beyond the triad or it tests nothing"
    wanted: set[int] = {((_BASE + o) % _DEGREES) + 1 for o in beyond}
    assert wanted <= sounded, (
        f"the chord's non-triad rung(s) at offsets {sorted(beyond)} -- degrees "
        f"{sorted(wanted)} -- must sound in the bar; the bar sounded degrees {sorted(sounded)}")
