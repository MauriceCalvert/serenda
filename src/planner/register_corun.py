"""The register stage's part of a co-run turn (stage A3b, `output/nvoice_parts/a3b/design.md` S3.3, critique 1's M7
and critique 2's N4): the co-runner's OCTAVE is the register plan's (L025) -- fill 2 never chooses one.

- `corun_reach`: the reach the co-run's seat window claims, the widest of *cells*' -- the head's own (A3b.3: the
  co-run states its member's shape in the head's rhythm, solved inside this reach).
- `directed_homes`: the turn's homes, the entry home moved one diatonic step a bar the event's way.
- `path_price`: a seat path's turn prices, lexicographic: the NET direction's sign wrong (above every other term), a
  second reversal and on, a repeated same-root seat (H5), then the distance to the directed homes and the motion.
- `corun_seat_path`: the cheapest path over the turn's per-bar seat candidates. The SEAM VETO it once applied (each
  literal derivation's barline notes against the runner) is retired at A3b.3: the co-run is a SOLVED line, each bar's
  first note pinned to its seat root and its close chosen by the solve's own D013 veto against it, so no barline note
  is known here; fill 2's turn veto judges the solved surface (`planner.spun_corun_plan`).

Pure functions; no RNG. The turn is at most a climax panel (six bars), so the paths are enumerated.
"""
from __future__ import annotations

import itertools
from collections.abc import Sequence
from fractions import Fraction

from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell
from register.seat_window import cell_reach

_STEP: Fraction = Fraction(PIECE_OCTAVE_SEMITONES, DIATONIC_DEGREE_COUNT)   # one diatonic step, in seat semitones


def corun_reach(*, cells: Sequence[GestureCell]) -> tuple[int, int]:
    """(up, down) diatonic steps: the widest reach of any of *cells* (the head's, A3b.3)."""
    assert cells, "corun_reach: a co-run needs a cell to reach"
    reaches = [cell_reach(c.intervals) for c in cells]
    return max(up for up, _d in reaches), max(down for _u, down in reaches)


def directed_homes(*, entry: float, bars: int, direction: int) -> tuple[float, ...]:
    assert direction in (1, -1) and bars >= 1, f"directed_homes: direction {direction} over {bars} bars"
    return tuple(entry + float(direction * i * _STEP) for i in range(bars))


def path_price(*, path: Sequence[int], homes: Sequence[float], direction: int) -> tuple[float, ...]:
    moves = [b - a for a, b in zip(path, path[1:])]
    signs = [m > 0 for m in moves if m]
    reversals: int = sum(1 for a, b in zip(signs, signs[1:]) if a != b)
    return (float((path[-1] - path[0]) * direction <= 0), float(max(0, reversals - 1)),
            float(sum(1 for m in moves if m == 0)), sum(abs(s - h) for s, h in zip(path, homes)),
            float(sum(abs(m) for m in moves)))


def corun_seat_path(*, seats: Sequence[Sequence[int]], homes: Sequence[float], direction: int,
                    panel: tuple[int, int]) -> tuple[int, ...]:
    """The cheapest seat path over the turn's per-bar candidates *seats* (module docstring)."""
    assert len(seats) == len(homes) == panel[1] and all(seats), (
        f"co-run panel {panel}: {len(seats)} bars of seats (each non-empty), {len(homes)} homes")
    return min(itertools.product(*seats), key=lambda p: path_price(path=p, homes=homes, direction=direction))
