# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's half-bar geometry (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.1, S8.13.3, S8.14.3):
a half bar's ARRIVAL (the next half bar's seat as its last onset), the LEAD-IN before the first seat (quavers from the
foundation's own end stepping into the seat, from above or below), and the REGISTER LINE the walk's rank reads (a
straight line from the foundation's last pitch to its aim).
"""
from fractions import Fraction

from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote, pitch_of


def register_target(fr: Frame, k: int, first: int) -> float:
    """The straight register line from the walk's first pitch to the aim, at half bar *k* (R6 "toward the aim")."""
    aim: int | None = fr.aim.get(fr.foundation)
    if aim is None:
        return float(first)
    return first + (aim - first) * k / max(1, len(fr.halves) - 1)  # lawcheck: L028 a pitch line interpolated over half bars, R6's register rank


def arrival(fr: Frame, k: int, nxt: int | None) -> list[BassNote]:
    """Half bar *k*'s ARRIVAL: the next half bar's seat *nxt* as its first quaver, or nothing in the last half bar."""
    if nxt is None:
        return []
    t: Fraction = fr.halves[k] + fr.half
    return [BassNote(nxt, pitch_of(fr, nxt, t), t, fr.quaver)]


def lead_in(fr: Frame, k_first: int, seat: int) -> list[list[BassNote]]:
    """The partial half bar before the first seat: quavers from the foundation's own end stepping into the seat from
    above, then from below (F1's scale); nothing where it ends on the seat's line."""
    t_seat: Fraction = fr.halves[k_first]
    t0: Fraction = -(-fr.free_at[fr.foundation] // fr.quaver) * fr.quaver
    count: int = int((t_seat - t0) / fr.quaver)
    if count <= 0:
        return [[]]
    out: list[list[BassNote]] = []
    for direction in (1, -1):
        pos: list[int] = [seat + direction * (count - i) for i in range(count)]
        out.append([BassNote(p, pitch_of(fr, p, t0 + i * fr.quaver), t0 + i * fr.quaver, fr.quaver)
                    for i, p in enumerate(pos)])
    return out
