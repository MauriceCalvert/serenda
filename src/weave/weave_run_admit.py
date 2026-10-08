# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A run's (and the landing's) R7 and COMPLEMENT (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2,
S8.13.9 R7, S8.14.3).

- **Harmony on every beat** (R7, a COST since S8.13.18): each run part's note sounding on a beat is a planned chord
  tone of its slot, or a non-chord tone that RESOLVES BY STEP to a chord tone on its next note (passing, neighbour,
  prepared suspension and appoggiatura alike) -- read inside a node (``harmony_inside``), the last beat's resolution
  by the next node (``resolves``, ``weave_ep_join``).
- **The complement with the bass** (critique M7): the rank's measure of lockstep.
ROOM (a run note's floor above the foundation's compass) is deleted: SPACING against the real walk replaced it
(S8.14.8 X9).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from common.ticks import Ticks, of_ticks, time_ticks
from weave.weave_walk_frame import Frame

_STEP_MAX: int = 2


def _beat_ok(fr: Frame, line: list[Note], t: Ticks) -> bool:
    tt: int = t.ticks
    at: list[int] = [i for i, n in enumerate(line) if n.onset.ticks <= tt < n.onset.ticks + n.duration.ticks]
    if not at:
        return True
    n: Note = line[at[0]]
    if n.pitch % 12 in fr.slot(t).chord_pcs:  # lawcheck: L028 pitch class
        return True
    nxt: Note | None = line[at[0] + 1] if at[0] + 1 < len(line) else None
    return nxt is not None and 0 < abs(nxt.pitch - n.pitch) <= _STEP_MAX and \
        nxt.pitch % 12 in fr.slot(nxt.onset).chord_pcs  # lawcheck: L028 pitch class


def harmony_inside(fr: Frame, notes: Sequence[Note], lo: Ticks | Fraction, hi: Ticks | Fraction
                   ) -> tuple[int, list[tuple[int, Ticks, Note]]]:
    """R7 on the beats of [lo, hi) read INSIDE *notes* (S8.14.3, pass 0): the breaches whose note has its next note
    there, and every (part, beat, note) whose sounding note is its line's LAST -- the next node resolves it or not."""
    lo_t, hi_t, beat_t = time_ticks(lo), time_ticks(hi), fr.beat.ticks
    beats: list[Ticks] = [of_ticks(lo_t + i * beat_t) for i in range((hi_t - lo_t) // beat_t)]
    out: int = 0
    open_: list[tuple[int, Ticks, Note]] = []
    for v in fr.run_parts:
        line: list[Note] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset.ticks)
        for t in beats:
            tt: int = t.ticks
            at: list[int] = [i for i, n in enumerate(line) if n.onset.ticks <= tt < n.onset.ticks + n.duration.ticks]
            if at and at[0] == len(line) - 1 and line[at[0]].pitch % 12 not in fr.slot(t).chord_pcs:  # lawcheck: L028 pitch class
                open_.append((v, t, line[at[0]]))
                continue
            out += int(not _beat_ok(fr, line, t))
    return out, open_


def resolves(fr: Frame, note: Note, nxt: Note) -> bool:
    """R7's resolution of a non-chord *note* by *nxt*: a step to a chord tone of its own slot (``_beat_ok``)."""
    return 0 < abs(nxt.pitch - note.pitch) <= _STEP_MAX and nxt.pitch % 12 in fr.slot(nxt.onset).chord_pcs  # lawcheck: L028 pitch class


def complement(fr: Frame, notes: Sequence[Note], lo: Ticks, hi: Ticks) -> tuple[float, float]:
    """(the share of the bass's quaver points where a run part SUSTAINS, the run pair's oblique share)."""
    a, b = ({n.onset for n in notes if n.voice == v} for v in fr.run_parts)
    points: list[Ticks] = [lo + i * fr.quaver for i in range(int((hi - lo) / fr.quaver))]
    sustain: float = sum(1 for t in points if t not in a or t not in b) / len(points)
    union: set[Ticks] = a | b
    return sustain, sum(1 for t in sorted(union) if (t in a) != (t in b)) / max(1, len(union))
