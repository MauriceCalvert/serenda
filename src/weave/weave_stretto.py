# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Stretto: the subject overlapping itself, the itinerary's dramatic compression (design Step 1/2).

The leader states the subject; the follower enters a delta later in another register, over a dwell.
The overlap is where the follower's entry crosses the leader's continuation, so only certain delays
stay counterpoint-clean -- ``stretto_entries`` searches them (the stretto table). At the itinerary's
maximal transposition the follower's entry carries a line's placed apex (its own top note reached
late), the register-plan gradient sec 2 asks for. The dwell is part of the stretto: a delay whose
middle voice holds no lawful dwell (weave_dwell) is not a stretto, and is not in the table.
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane, dwell_note
from weave.weave_gate import gate_faults
from weave.weave_line import breathe_tail
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_parts import WeaveParts
from weave.weave_place import realize_line, seat_octave_for

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
_DELTAS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))


def stretto_parts(parts: WeaveParts) -> tuple[int, int, int]:
    """The stretto's ``(lead, follower, dwell)`` parts by FUNCTION: the foundation leads, the first
    part answers, and the ONE part between them in the vertical order (``parts.order``) dwells --
    the device the stretto table certifies (bass leads, treble answers, inner dwells), read from the
    formation rather than from an index. Which parts a PLANNED stretto takes is T1's per-station
    role plan (docs/Tier3_Design/nvoice_parts.md S10.6 item 140)."""
    between: tuple[int, ...] = parts.between(parts.foundation, parts.first)
    assert len(between) == 1, (
        f"the stretto holds ONE dwell between its lead, the foundation (part {parts.foundation}), "
        f"and its follower, the first part (part {parts.first}); the vertical order {parts.order} "
        f"puts {between} between them -- a stretto needs exactly one part there")
    return parts.foundation, parts.first, between[0]


def stretto_notes(
    *, cx: WeaveComplex, delta: Fraction, lead_voice: int, follow_voice: int,
    dwell_voice: int, level: int, onset: Fraction, prov: str, prev: int | None = None,
) -> list[Placed] | None:
    """The subject in ``lead_voice`` at ``onset`` and again in ``follow_voice`` a ``delta`` later
    (both transposed ``level``), over a held dwell in ``dwell_voice`` -- the part between them in
    the vertical order, its dwell in the lane between the two subjects' first notes, under its planned
    apex (weave_dwell) and, given ``prev`` (the dwell voice's last sounding pitch on the surface
    before this stretto), nearest that note and within an octave of it, so the hold stays in the
    line's own register (#0430). None when no lawful dwell holds: the delay is not a stretto here
    -- which, with a ``prev``, includes a delay the table certified under the unbounded reach."""
    assert dwell_voice in cx.parts.between(lead_voice, follow_voice), (
        f"stretto dwell part {dwell_voice} must sit between lead {lead_voice} and follower "
        f"{follow_voice} in the vertical order {cx.parts.order}: the dwell is the middle voice")
    subject = cx.lines[0]
    lead_seat: int = seat_octave_for(line=subject, key=cx.key, level=level,
                                     band=cx.bands[lead_voice], centre=cx.centres[lead_voice])
    fol_seat: int = seat_octave_for(line=subject, key=cx.key, level=level,
                                    band=cx.bands[follow_voice], centre=cx.centres[follow_voice])
    lead = realize_line(line=subject, key=cx.key, seat_octave=lead_seat, level=level,
                        voice=lead_voice, pace=cx.pace_for(lead_voice, "S"), onset=onset, role="S", prov=f"{prov}.lead")
    fol = realize_line(line=subject, key=cx.key, seat_octave=fol_seat, level=level,
                       voice=follow_voice, pace=cx.pace_for(follow_voice, "S"), onset=onset + delta, role="S", prov=f"{prov}.fol",
                       drop_tail=breathe_tail(subject, delta))
    upper, lower = ((lead[0].pitch, fol[0].pitch) if cx.parts.above(lead_voice, follow_voice)
                    else (fol[0].pitch, lead[0].pitch))
    dwell: Placed | None = dwell_note(
        key=cx.key, metre=cx.metre, surface=lead + fol, harmony=[lead[0].pitch, fol[0].pitch],
        lane=dwell_lane(band=cx.bands[dwell_voice],
                        apex=None if cx.apex is None else cx.apex[dwell_voice],
                        upper=upper, lower=lower),
        prev=prev, onset=onset, duration=subject.total, voice=dwell_voice, prov=f"{prov}.dwell")
    return None if dwell is None else surface_sorted(lead + fol + [dwell])


def stretto_entries(cx: WeaveComplex, level: int = 0) -> tuple[Fraction, ...]:
    """The follower delays at which the subject strettos against itself cleanly (``stretto_parts``:
    the foundation leads, the first part answers, the part between them dwells a lawful dwell) --
    the stretto table at ``level``."""
    lead, follow, dwell = stretto_parts(cx.parts)
    out: list[Fraction] = []
    for delta in _DELTAS:
        notes = stretto_notes(cx=cx, delta=delta, lead_voice=lead, follow_voice=follow,
                              dwell_voice=dwell, level=level, onset=Fraction(0), prov="probe")
        if notes is None:
            continue
        if not gate_faults(notes=to_notes(notes, cx.key), metre=cx.metre, compass=_UNBOUNDED):
            out.append(delta)
    return tuple(out)
