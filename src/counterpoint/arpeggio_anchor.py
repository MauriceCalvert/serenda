"""counterpoint.arpeggio_anchor -- where a carrier figure's FIRST note sits at a rep joint (#0414).

**Operator ruling 2026-09-22 (`algorithmic_fingerprints.md` S5.1 item 12): the anchor seam may be
built in `counterpoint.arpeggiate` -- at a rep joint, register CONTINUITY wins over full chord
statement when the figure is truncated.** Every carrier shape opened on the slot's ROOT, and
`_carrier_pls` can place a member only at the one pitch level its degree takes inside the band's
reach -- a single candidate for 5 of the 7 frame positions -- so when the per-rep frame drifts a
step or two the root lands an octave from where the voice just was, and the correction is quantised
to twelve semitones (Bob on `duetto G/1005` bars 4, 17 and 43). A figure may open on any member of
its chord: re-voicing the anchor to the root, third or fifth nearest the voice's previous close
turns that twelve into a step or a third.

**One thing outranks the anchor: a PLANNED root (operator ruling 2026-09-28).** Where the plan pins
a slot's root on this voice -- the episode bass under a home chord on a strong beat -- the slot
opens on its ROOT, at whichever octave the member voicing finds nearest the voice's line; the
continuity the anchor buys is then bought by the octave choice, not by the inversion. The operator
chose it with that cost named: the arpeggiating bass had opened every tonic chord of an E-minor
area on its 3rd or 5th, and the ear heard the relative major.

**A joint INSIDE a slot never re-strikes (2026-10-02, with the pin's scope ruling).** A rep that
enters its first slot after the slot's start (a one-beat rep on beat 2) is still on the chord its
previous rep was sounding, so the member nearest the voice's previous close is always the close
itself, and the figure opened by re-striking it -- the stammer Bob named at every such joint
(D/37 bar 5, Am/1003 bars 5 and 8, C/1000 bars 19-20). There the anchor takes the nearest member
whose pitch is NOT the close: the chord continues, the line moves.

The re-voicing ROTATES the figure through its chord's members (root -> third -> fifth -> root), so
the shape is kept and only its inversion changes -- 1-3-1-5-1 anchored on the third is 3-5-3-1-3 --
and it applies to the rep's FIRST slot only, the joint. A slot window too short for the whole figure
then sounds a prefix without the root, and that cost is the ruling's: continuity wins.
"""
from __future__ import annotations

from collections.abc import Callable

# The chord's members as diatonic offsets above its root, in rotation order.
_MEMBERS: tuple[int, ...] = (0, 2, 4)


def rotated(offset: int, shift: int) -> int:
    """*offset* moved *shift* members round the chord; an offset that names no triad member is
    returned unchanged."""
    if offset not in _MEMBERS:
        return offset
    return _MEMBERS[(_MEMBERS.index(offset) + shift) % len(_MEMBERS)]  # lawcheck: L028 a rotation index, not a musical quantity


def figure_member(pattern: tuple[int, ...], index: int, shift: int) -> int:
    """The *index*-th offset a carrier figure sounds in one slot, its triad members rotated by *shift*. The figure plays through once; a slot
    longer than the figure goes round again, and a figure that closes on its own first member (1-3-1-5-1)
    enters the second round after that member, so the wrap never sounds one pitch twice running --
    measured: repeated notes 5-6% of the carrier against Bach's 1%."""
    again: tuple[int, ...] = pattern[1:] if len(pattern) > 1 and pattern[-1] == pattern[0] else pattern
    offset: int = pattern[index] if index < len(pattern) else again[(index - len(pattern)) % len(again)]  # lawcheck: L028 a cycle index, not a musical quantity
    # A figure with a passing tone (a scale run through the chord) is not rotated: turning its triad
    # members would break the run.
    return offset if any(o not in _MEMBERS for o in pattern) else rotated(offset, shift)


def slot_shift(
    *, first_offset: int, root_deg: int, near: int | None,
    reachable_pls: Callable[[int], list[int]], root_owed: bool, inside: bool = False,
) -> int:
    """How far to rotate a carrier figure for one slot: onto its ROOT where the plan pins it
    (*root_owed*), else the #0414 anchor where the slot is the rep joint (*near* given; *inside* when
    the joint falls after the slot's start, module docstring), else the figure opened on its third (`third_first`)."""
    if root_owed:
        return _root_first(first_offset)
    if near is None:
        return third_first(first_offset)
    return anchor_shift(
        first_offset=first_offset, root_deg=root_deg, near=near, reachable_pls=reachable_pls,
        inside=inside)


def third_first(first_offset: int) -> int:
    """The rotation that turns a figure opening on *first_offset* into one opening on the THIRD. A slot nothing
    pins and no joint anchors opens on its third (operator 2026-11-29: the duetto sounds modern): the other voice
    sits on the slot's root, so an opening root is a bare octave or unison on the beat and an opening fifth a bare
    fifth, where Bach's two voices meet in thirds and sixths (63% of his beats; ours 40%)."""
    assert first_offset in _MEMBERS, (
        f"a carrier figure opens on chord member {first_offset}, which is not a triad member "
        f"{_MEMBERS}; every carrier shape opens on the root, third or fifth -- fix the shape table")
    return next(shift for shift in range(len(_MEMBERS)) if rotated(first_offset, shift) == 2)


def _root_first(first_offset: int) -> int:
    """The rotation that turns a figure opening on *first_offset* into one opening on the root."""
    assert first_offset in _MEMBERS, (
        f"a carrier figure opens on chord member {first_offset}, which is not a triad member "
        f"{_MEMBERS}; every carrier shape opens on the root, third or fifth -- fix the shape table")
    return next(shift for shift in range(len(_MEMBERS)) if rotated(first_offset, shift) == 0)


def anchor_shift(
    *, first_offset: int, root_deg: int, near: int,
    reachable_pls: Callable[[int], list[int]], inside: bool = False,
) -> int:
    """How far to rotate a carrier figure so its FIRST note is the chord member whose nearest
    reachable pitch level lies closest to *near*, the voice's previous close. *reachable_pls* maps a
    scale degree to the pitch levels the carrier may seat it at. Ties keep the figure as drawn
    (shift 0), so a joint that is already smooth is untouched. A joint *inside* its slot skips the
    member that would re-strike the close (module docstring)."""
    def gap(shift: int) -> int:
        member: int = rotated(first_offset, shift)
        degree: int = (root_deg - 1 + member) % 7 + 1  # lawcheck: L028 diatonic-degree wrap, an identity
        return min(abs(pl - near) for pl in reachable_pls(degree))
    shifts: list[int] = [s for s in range(len(_MEMBERS)) if not (inside and gap(s) == 0)]
    assert shifts, (
        f"every member of the chord on degree {root_deg} re-strikes the close at pitch level {near}: the "
        f"members are three distinct degrees, so reachable_pls is broken -- fix it, never re-strike")
    return min(shifts, key=lambda shift: (gap(shift), shift))
