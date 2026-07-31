"""The exhaustive generated head space (prelude_planner_design.md section 10).

Two vocabularies, chosen by the RIDER the head will be judged and rendered
under (head_gate + full_prelude pick one per form):

* the STEPWISE space (``_STEP_MOVES``, the default) -- for the CLASSIC rider,
  which collapses interval magnitude (every real move is +/-2 ladder rungs, a
  sub-step +/-1, a unison 0), so a head IS its up/down/stay move pattern and
  the whole scoreable space is 5^(N-1) patterns. Under that collapse a leap
  renders identically to a step, so leaps would be dead weight here.

* the LEAPING (Kopfmotiv) space (``_LEAP_MOVES``) -- for the magnitude-
  respecting SLOT rider (slot_figure.ride_slots), which un-collapses the moves,
  so a characteristic LEAP finally reads as itself. This is what makes a
  generated head a Kopfmotiv rather than a bland scale fragment (finding #0125).

Mined heads are a subset of the stepwise space (proven byte-identical), so
generation + the gate (head_gate.py) supersedes mining.
"""

from fractions import Fraction
from itertools import product

from figuration.fortspinnung.grain import SIXTEENTH
from figuration.fortspinnung.heads import HeadGesture

# The stepwise moves, in the mined raw encoding (tenths of a diatonic degree)
# the classic rider compares against leap_threshold (7): +/-10 rides leap_reach
# (2 rungs), +/-5 rides step_reach (1 rung), 0 stays. Order fixes the digits.
_STEP_MOVES: tuple[int, ...] = (-10, -5, 0, 5, 10)
# The leaping (Kopfmotiv) moves: the steps PLUS third/fifth/seventh leaps. At
# the shipped slot gain (2) the magnitude rider renders +-5 a 2nd, +-10 a 3rd,
# +-20 a 5th, +-30 a 7th (each raw value / 10 scale steps, doubled) -- a step
# and three leap sizes, so a generated head can carry a distinctive interval
# (the operator's step/3rd/5th/7th choice, 2026-07-04). Only meaningful under
# the slot rider; the classic rider collapses every |iv| >= 7 to one 2-rung
# skip, so the classic path keeps _STEP_MOVES.
_LEAP_MOVES: tuple[int, ...] = (-30, -20, -10, -5, 0, 5, 10, 20, 30)


def enumerate_heads(*, notes: int, leaps: bool = False) -> tuple[HeadGesture, ...]:
    """Every possible running-16th head of ``notes`` notes: all M^(notes-1) move
    patterns over the active vocabulary (M = 5 stepwise moves by default, 9 when
    ``leaps`` -- the Kopfmotiv space), in deterministic base-M counting order
    (A005). Names are ``gen{notes}_{digits}`` with one digit per move, the digit
    an index into the active vocabulary (stepwise: 0=-10 .. 4=+10)."""
    assert notes >= 2, f"a head needs at least 2 notes to have a move, got {notes}"
    moves = _LEAP_MOVES if leaps else _STEP_MOVES
    rhythm: tuple[Fraction, ...] = (SIXTEENTH,) * notes
    heads: list[HeadGesture] = []
    for pattern in product(range(len(moves)), repeat=notes - 1):
        heads.append(HeadGesture(
            name=f"gen{notes}_" + "".join(str(d) for d in pattern),
            notes=notes,
            intervals_raw=tuple(moves[d] for d in pattern),
            rhythm=rhythm,
        ))
    return tuple(heads)
