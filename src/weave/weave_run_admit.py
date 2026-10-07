# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A run's (and the landing's) ADMISSION terms (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2, S8.13.9
R7), and its COMPLEMENT with the bass (critique M7), the rank's measure of lockstep. Neither is HARD since his rulings
of 2026-10-07 (S8.13.17-S8.13.18): a beat off the harmony is a COST, a note under ROOM a PREFERENCE breach.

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


def harmony_breaches(fr: Frame, notes: Sequence[Note], lo: Fraction, hi: Fraction) -> int:
    """The beats of [lo, hi) a run part breaks harmony on (module docstring): each one a COST (S8.13.18)."""
    beats: list[Fraction] = [lo + i * fr.beat for i in range(int((hi - lo) / fr.beat))]
    out: int = 0
    for v in fr.run_parts:
        line: list[Note] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
        out += sum(1 for t in beats if not _beat_ok(fr, line, t))
    return out


def room_breaches(fr: Frame, notes: Sequence[Note]) -> int:
    """The run notes under ROOM (module docstring): each one a PREFERENCE breach (S8.13.18)."""
    floor: int = fr.cx.compass[fr.foundation][0] + ROOM
    return sum(1 for n in notes if n.voice in fr.run_parts and n.pitch < floor)


def complement(fr: Frame, notes: Sequence[Note], lo: Fraction, hi: Fraction) -> tuple[float, float]:
    """(the share of the bass's quaver points where a run part SUSTAINS, the run pair's oblique share)."""
    a, b = ({n.onset for n in notes if n.voice == v} for v in fr.run_parts)
    points: list[Fraction] = [lo + i * fr.quaver for i in range(int((hi - lo) / fr.quaver))]
    sustain: float = sum(1 for t in points if t not in a or t not in b) / len(points)
    union: set[Fraction] = a | b
    return sustain, sum(1 for t in union if (t in a) != (t in b)) / max(1, len(union))
