"""theory.grid_harmony_warrant -- the HARMONIC warrant of a pitch in its slot (amended L007/L010).

One statement of "a slot licenses this pitch", read by the piece checker (which reports a chromatic the
slot does not license) and by the harmonic planner (which chooses an entry window's chord so that every
chromatic the lines sound is licensed, #0462). Pure functions of a HarmonicSlot.
"""

from common.domain import HarmonicSlot
from theory.grid_harmony import natural_scale_pcs

_PCS: int = 12
_SUBMEDIANT_INDEX: int = 5
_LEADING_TONE_INDEX: int = 6


def natural_form(pc: int, slot: HarmonicSlot) -> int | None:
    """The natural pitch class *pc* is the RAISE OF, according to the slot's own
    declaration -- or None when the slot declares no raise that reaches it.

    **There is one direction to ask about** (operator ruling 2026-09-14, #0360). Internal
    spelling is sharp-only, so a non-diatonic pitch class is a raised natural; the flat
    reading of the same pitch class is an engraving decision and never a warrant. This used
    to consult a second, LOWERED channel, and that is precisely how the bug it now rejects
    got through: a G-minor slot declared pc 6 a "lowered G", `pitch_name` named the note
    F-sharp, and this function licensed the F-sharp by way of the G-flat -- an unwarranted
    chromatic passing as warranted modal mixture, with the piece reporting error-clean."""
    raised_from: int = (pc - 1) % _PCS  # lawcheck: L028 pitch-class wrap
    if raised_from in slot.raised_natural_pcs:
        return raised_from
    return None


def pitch_is_licit(pitch: int, slot: HarmonicSlot) -> bool:
    """A pitch licensed by its slot's HARMONIC warrant (amended L007/L010):
    diatonic to the slot's natural scale, a RAISED diatonic the slot requires
    (raised_natural_pcs), or the melodic-minor 6th in a slot that raises the 7th.

    **Modal mixture is still a warrant; it is just not a separate channel** (#0360).
    A lowered-7 in C is pitch class 10, which the sharp-only internal reading states
    as a raised A -- the same pitch class, declared the one way the engine declares
    anything. A chromatic the slot did NOT declare is still unlicensed -- the warrant
    licenses what the planner asked for, never chromaticism at large."""
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    pc: int = pitch % _PCS
    if pc in scale:
        return True
    if natural_form(pc=pc, slot=slot) is not None:
        return True
    # The melodic-minor 6th: licensed by the slot RAISING the 7th, not by any
    # declaration reaching the 6th itself, so it sits outside `natural_form`.
    lower_neighbour: int = (pc - 1) % _PCS  # lawcheck: L028 pitch-class wrap
    return lower_neighbour == scale[_SUBMEDIANT_INDEX] and scale[_LEADING_TONE_INDEX] in slot.raised_natural_pcs
