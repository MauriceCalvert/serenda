# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Stretto: the subject overlapping itself, the itinerary's dramatic compression (design Step 1/2).

The leader states the subject; the follower enters a delta later in another register, over a dwell.
The overlap is where the follower's entry crosses the leader's continuation, so only certain delays
stay counterpoint-clean -- ``stretto_entries`` searches them (the stretto table). At the itinerary's
maximal transposition the follower's entry carries a line's placed apex (its own top note reached
late), the register-plan gradient sec 2 asks for.
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import degree_of, dwell_candidates
from weave.weave_gate import gate_faults
from weave.weave_line import breathe_tail
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat_octave_for

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
_DELTAS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))


def stretto_notes(
    *, cx: WeaveComplex, delta: Fraction, lead_voice: int, follow_voice: int,
    dwell_voice: int, level: int, onset: Fraction, prov: str,
) -> list[Placed]:
    """The subject in ``lead_voice`` at ``onset`` and again in ``follow_voice`` a ``delta`` later
    (both transposed ``level``), over a held dwell in ``dwell_voice``."""
    subject = cx.lines[0]
    lead_seat: int = seat_octave_for(line=subject, key=cx.key, level=level,
                                     band=cx.bands[lead_voice], centre=cx.centres[lead_voice])
    fol_seat: int = seat_octave_for(line=subject, key=cx.key, level=level,
                                    band=cx.bands[follow_voice], centre=cx.centres[follow_voice])
    lead = realize_line(line=subject, key=cx.key, seat_octave=lead_seat, level=level,
                        voice=lead_voice, onset=onset, role="S", prov=f"{prov}.lead")
    fol = realize_line(line=subject, key=cx.key, seat_octave=fol_seat, level=level,
                       voice=follow_voice, onset=onset + delta, role="S", prov=f"{prov}.fol",
                       drop_tail=breathe_tail(subject, delta))
    out: list[Placed] = lead + fol
    harmony: list[int] = [lead[0].pitch, fol[0].pitch]
    for pitch in dwell_candidates(key=cx.key, band=cx.bands[dwell_voice], harmony=harmony, prev=None):
        trial = out + [Placed(pitch=pitch, onset=onset, duration=subject.total, voice=dwell_voice,
                              degree=degree_of(cx.key, pitch), role="dwell", prov=f"{prov}.dwell")]
        if not gate_faults(notes=to_notes(surface_sorted(trial), cx.key),
                           metre=cx.metre, compass=_UNBOUNDED):
            return surface_sorted(trial)
    return surface_sorted(out)


def stretto_entries(cx: WeaveComplex, level: int = 0) -> tuple[Fraction, ...]:
    """The follower delays at which the subject strettos against itself cleanly (bass leads, treble
    answers, inner dwells) -- the stretto table at ``level``."""
    out: list[Fraction] = []
    for delta in _DELTAS:
        notes = stretto_notes(cx=cx, delta=delta, lead_voice=2, follow_voice=0, dwell_voice=1,
                              level=level, onset=Fraction(0), prov="probe")
        if not gate_faults(notes=to_notes(notes, cx.key), metre=cx.metre, compass=_UNBOUNDED):
            out.append(delta)
    return tuple(out)
