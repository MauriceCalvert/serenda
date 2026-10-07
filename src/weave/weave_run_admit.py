# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A run's (and the landing's) ADMISSION laws (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2, S8.13.9 R7), and
its COMPLEMENT with the bass (critique M7), the rank's measure of lockstep.

- **Harmony on every beat** (R7): each run part's note sounding on a beat is a planned chord tone of its slot, or a
  non-chord tone that RESOLVES BY STEP to a chord tone on its next note (passing, neighbour, prepared suspension and
  appoggiatura alike).
- **Room for the walk** (critique B1): every run note at least ``ROOM`` semitones above the foundation's compass
  floor, so a root or third lies a fourth or more below it.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from weave.weave_walk_frame import Frame

ROOM: int = 14
_STEP_MAX: int = 2


def _beat_ok(fr: Frame, line: list[Note], t: Fraction) -> bool:
    at: list[int] = [i for i, n in enumerate(line) if n.onset <= t < n.onset + n.duration]
    if not at:
        return True
    n: Note = line[at[0]]
    if n.pitch % 12 in fr.slot(t).chord_pcs:  # lawcheck: L028 pitch class
        return True
    nxt: Note | None = line[at[0] + 1] if at[0] + 1 < len(line) else None
    return nxt is not None and 0 < abs(nxt.pitch - n.pitch) <= _STEP_MAX and \
        nxt.pitch % 12 in fr.slot(nxt.onset).chord_pcs  # lawcheck: L028 pitch class


def harmony_ok(fr: Frame, notes: Sequence[Note], lo: Fraction, hi: Fraction) -> bool:
    """Harmony on every beat of [lo, hi) in each run part (module docstring)."""
    beats: list[Fraction] = [lo + i * fr.beat for i in range(int((hi - lo) / fr.beat))]
    for v in fr.run_parts:
        line: list[Note] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
        if not all(_beat_ok(fr, line, t) for t in beats):
            return False
    return True


def room_ok(fr: Frame, notes: Sequence[Note]) -> bool:
    """Room for the walk (module docstring)."""
    floor: int = fr.cx.compass[fr.foundation][0] + ROOM
    return all(n.pitch >= floor for n in notes if n.voice in fr.run_parts)


def complement(fr: Frame, notes: Sequence[Note], lo: Fraction, hi: Fraction) -> tuple[float, float]:
    """(the share of the bass's quaver points where a run part SUSTAINS, the run pair's oblique share)."""
    a, b = ({n.onset for n in notes if n.voice == v} for v in fr.run_parts)
    points: list[Fraction] = [lo + i * fr.quaver for i in range(int((hi - lo) / fr.quaver))]
    sustain: float = sum(1 for t in points if t not in a or t not in b) / len(points)
    union: set[Fraction] = a | b
    return sustain, sum(1 for t in union if (t in a) != (t in b)) / max(1, len(union))
