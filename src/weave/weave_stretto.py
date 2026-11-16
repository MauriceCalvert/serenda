# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Stretto: the subject overlapping itself, the itinerary's dramatic compression (design Step 1/2).

The leader states the subject; the follower enters a delta later in another register, over a dwell.
The overlap is where the follower's entry crosses the leader's continuation, so only certain delays
stay counterpoint-clean -- ``stretto_entries`` searches them (the stretto table). At the itinerary's
maximal transposition the follower's entry carries a line's placed apex (its own top note reached
late), the register-plan gradient sec 2 asks for. The dwell is part of the stretto: a delay whose
middle voice holds no lawful dwell (weave_dwell) is not a stretto, and is not in the table.

In a FOUR-part weave (lane d's fugue4: three lines over four parts) TWO parts lie between the lead and the
follower, and both hold: ``weave_dwell.dwell_pair`` draws the upper and then the lower support against the
subjects and the upper dwell, so the pair fills the chord under the overlapping entries. The three-part stretto
is unchanged.

The MIRROR stretto (``mirror_line``) is the same device with the follower answering in the subject's MELODIC
INVERSION about its first note -- the transform the subject library's sweep certified its `inversion_stretto_offsets`
against (``theory.harmony_degrees.melodic_inversion``); the station deploys it at the plan's certified delay.
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane, dwell_note, dwell_pair
from weave.weave_gate import cheapest_first, clean_tier
from weave.weave_line import WeaveLine, breathe_tail, inverted
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_parts import WeaveParts
from weave.weave_place import realize_line, seat_octave_for

_DELTAS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))


def stretto_parts(parts: WeaveParts) -> tuple[int, int, int]:
    """The stretto's ``(lead, follower, dwell)`` parts by FUNCTION: the foundation leads, the first
    part answers, and the part between them in the vertical order (``parts.order``) dwells --
    the device the stretto table certifies (bass leads, treble answers, inner dwells), read from the
    formation rather than from an index. In a four-part weave TWO parts lie between them and both
    hold (``stretto_notes``); ``dwell`` names the upper. Which parts a PLANNED stretto takes is T1's
    per-station role plan (docs/Tier3_Design/nvoice_parts.md S10.6 item 140)."""
    between: tuple[int, ...] = parts.between(parts.foundation, parts.first)
    assert len(between) in (1, 2), (
        f"the stretto holds its dwells between its lead, the foundation (part {parts.foundation}), "
        f"and its follower, the first part (part {parts.first}); the vertical order {parts.order} "
        f"puts {between} between them -- a stretto needs one part there (two in a four-part weave)")
    return parts.foundation, parts.first, between[0]


def mirror_line(line: WeaveLine) -> WeaveLine:
    """``line``'s melodic inversion about its FIRST note: every pitch level negated and the degrees mirrored about the
    opening degree, so it opens on the same degree (``theory.harmony_degrees.melodic_inversion``, which the subject
    library certifies its mirror strettos against). ``weave_line.inverted`` about the axis that fixes the first
    degree."""
    return inverted(line, (2 * (line.degrees[0] - 1)) % 7)  # lawcheck: L028 diatonic degree wrap, an identity


def stretto_notes(
    *, cx: WeaveComplex, delta: Fraction, lead_voice: int, follow_voice: int,
    dwell_voice: int, level: int, onset: Fraction, prov: str, prev: int | None = None,
    last: dict[int, int] | None = None, follower_line: WeaveLine | None = None,
) -> list[Placed] | None:
    """The subject in ``lead_voice`` at ``onset`` and again in ``follow_voice`` a ``delta`` later
    (both transposed ``level``), over a held dwell in ``dwell_voice`` -- the part between them in
    the vertical order, its dwell in the lane between the two subjects' first notes, under its planned
    apex (weave_dwell) and, given ``prev`` (the dwell voice's last sounding pitch on the surface
    before this stretto), nearest that note and within an octave of it, so the hold stays in the
    line's own register (#0430). None when no lawful dwell holds: the delay is not a stretto here
    -- which, with a ``prev``, includes a delay the table certified under the unbounded reach.

    Where TWO parts lie between them (a four-part weave), ``dwell_voice`` is the upper and both hold
    (``stretto_pair``); ``last`` gives the lower its own previous pitch. ``follower_line`` is what the follower
    answers with -- the subject itself (None), or its inversion for a MIRROR stretto (``mirror_line``)."""
    assert dwell_voice in cx.parts.between(lead_voice, follow_voice), (
        f"stretto dwell part {dwell_voice} must sit between lead {lead_voice} and follower "
        f"{follow_voice} in the vertical order {cx.parts.order}: the dwell is the middle voice")
    subject = cx.lines[0]
    answer: WeaveLine = subject if follower_line is None else follower_line
    lead_seat: int = seat_octave_for(line=subject, key=cx.key, level=level,
                                     band=cx.bands[lead_voice], centre=cx.centres[lead_voice])
    fol_seat: int = seat_octave_for(line=answer, key=cx.key, level=level,
                                    band=cx.bands[follow_voice], centre=cx.centres[follow_voice])
    lead = realize_line(line=subject, key=cx.key, seat_octave=lead_seat, level=level,
                        voice=lead_voice, pace=cx.pace_for(lead_voice, "S"), onset=onset, role="S", prov=f"{prov}.lead")
    fol = realize_line(line=answer, key=cx.key, seat_octave=fol_seat, level=level,
                       voice=follow_voice, pace=cx.pace_for(follow_voice, "S"), onset=onset + delta, role="S", prov=f"{prov}.fol",
                       drop_tail=breathe_tail(answer, delta))
    upper, lower = ((lead[0].pitch, fol[0].pitch) if cx.parts.above(lead_voice, follow_voice)
                    else (fol[0].pitch, lead[0].pitch))
    supports: tuple[int, ...] = cx.parts.between(lead_voice, follow_voice)
    if len(supports) == 2:
        held = stretto_pair(cx=cx, subjects=lead + fol, span=(upper, lower), supports=supports, onset=onset,
                            prevs=(prev, (last or {}).get(supports[1])), prov=prov)
        return None if held is None else surface_sorted(lead + fol + held)
    dwell: Placed | None = dwell_note(
        key=cx.key, metre=cx.metre, surface=lead + fol, harmony=[lead[0].pitch, fol[0].pitch],
        lane=dwell_lane(band=cx.bands[dwell_voice],
                        apex=None if cx.apex is None else cx.apex[dwell_voice],
                        upper=upper, lower=lower),
        prev=prev, onset=onset, duration=subject.total, voice=dwell_voice, prov=f"{prov}.dwell",
        home=cx.home_windows.get(dwell_voice))
    return None if dwell is None else surface_sorted(lead + fol + [dwell])


def stretto_pair(*, cx: WeaveComplex, subjects: list[Placed], span: tuple[int, int], supports: tuple[int, ...],
                 onset: Fraction, prevs: tuple[int | None, int | None], prov: str) -> list[Placed] | None:
    """The two supports of a four-part stretto (``supports``, upper first), each in its lane between the two
    subjects' first notes (``span``: upper, lower) under its planned apex, held together (``dwell_pair``), a fourth
    admitted between upper parts (``fourths="over_bass"``)."""
    lanes = tuple(dwell_lane(band=cx.bands[v], apex=None if cx.apex is None else cx.apex[v], upper=span[0],
                             lower=span[1]) for v in supports)
    return dwell_pair(key=cx.key, metre=cx.metre, surface=subjects, lanes=lanes, harmony=list(span), prevs=prevs, onset=onset, duration=cx.lines[0].total,
                      voices=(supports[0], supports[1]), prov=f"{prov}.dwell", fourths="over_bass",
                      homes=(cx.home_windows.get(supports[0]), cx.home_windows.get(supports[1])))


def stretto_entries(cx: WeaveComplex, level: int = 0) -> tuple[Fraction, ...]:
    """The follower delays at which the subject strettos against itself cleanly (``stretto_parts``:
    the foundation leads, the first part answers, the part between them dwells a lawful dwell) --
    the stretto table at ``level``."""
    lead, follow, dwell = stretto_parts(cx.parts)
    tiered: list[tuple[Fraction, int | None]] = []
    for delta in _DELTAS:
        notes = stretto_notes(cx=cx, delta=delta, lead_voice=lead, follow_voice=follow,
                              dwell_voice=dwell, level=level, onset=Fraction(0), prov="probe")
        if notes is None:
            continue
        tiered.append((delta, clean_tier(notes=to_notes(notes, cx.key), metre=cx.metre,
                                         compass=dict.fromkeys(cx.parts.order, FULL_MIDI_RANGE))))
    return tuple(cheapest_first(tiered))
