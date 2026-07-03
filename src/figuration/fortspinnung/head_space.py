"""The exhaustive generated head space (prelude_planner_design.md section 10).

The figure rider collapses interval magnitude (every real move is +/-2 ladder
rungs, a sub-step +/-1, a unison 0), so a head IS its up/down/stay move
pattern and the whole scoreable space is 5^(N-1) patterns -- small enough to
enumerate in a blink. Mined heads are a subset (proven byte-identical), so
generation + the gate (head_gate.py) supersedes mining while the rider stays
coarse; the magnitude-respecting rider is the flagged next build.
"""

from fractions import Fraction
from itertools import product

from figuration.fortspinnung.heads import HeadGesture

_SIXTEENTH: Fraction = Fraction(1, 16)
# The five moves, in the mined raw encoding (tenths of a diatonic degree) the
# rider compares against leap_threshold (7): +/-10 rides leap_reach (2 rungs),
# +/-5 rides step_reach (1 rung), 0 stays. Order fixes the pattern digits.
_MOVES: tuple[int, ...] = (-10, -5, 0, 5, 10)


def enumerate_heads(*, notes: int) -> tuple[HeadGesture, ...]:
    """Every possible running-16th head of ``notes`` notes: all 5^(notes-1)
    move patterns, in deterministic base-5 counting order (A005). Names are
    ``gen{notes}_{digits}`` with one digit per move (0=-10 .. 4=+10)."""
    assert notes >= 2, f"a head needs at least 2 notes to have a move, got {notes}"
    rhythm = (_SIXTEENTH,) * notes
    heads: list[HeadGesture] = []
    for pattern in product(range(len(_MOVES)), repeat=notes - 1):
        heads.append(HeadGesture(
            name=f"gen{notes}_" + "".join(str(d) for d in pattern),
            notes=notes,
            intervals_raw=tuple(_MOVES[d] for d in pattern),
            rhythm=rhythm,
        ))
    return tuple(heads)
