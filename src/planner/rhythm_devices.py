"""The RHYTHMIC DEVICES of an Adagio body's idea (docs/Tier3_Design/toccata.md S6k.5; the operator, 2026-10-07:
*"cross-rhythm, metric displacement, written-out broadening, phrase extension and elision, dotted rhythms and notes
inegales, Lombard rhythm"*, and *"bach often uses 1/16,1/32,1/32,1/16"*).

A device re-times a cell's OUTER lines (top and bass, each where it attacks `_MIN_ATTACKS` times or more) and keeps
their pitches -- their steps, one an attack. The inner line is the walker's and stays as mined.

- PLAIN: as Bach wrote it.
- DOTTED (inegales): each pair of eighths starting on a beat -> 3/16 + 1/16.
- LOMBARD: each such pair -> 1/16 + 3/16.
- SPLIT (his figure): in a line of 16ths, every other 16th split into two 32nds, the second a step: toward the note
  after where that is a skip away (passing), away from it where it is a step (a turn, never the next note re-struck).
  In ONE outer line only, the busier (S4q): the other keeps its plain rhythm.
- DISPLACED: every attack after the first a value (the line's commonest gap) later: the line straddles the beat.
- CROSSED (3 against 2): an eighth line re-timed 3/16, 3/16, 1/8 -- groups of three across the beat.
- BROADENED: every gap doubled from the first attack: a written-out ritardando (the idea's last half bar).

A device APPLIES only where it changes a line and every result is legal: inside the half bar, on the 32nd grid, at
least `_MIN_ATTACKS` attacks, and no dotted 16th (3/32: his *"hold off on 3/32 for now"*). It is never snapped into
legality: `apply` returns None, and the idea draws another device (PLAIN always applies).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction

from planner.cell_rows import HALF, CellRow, Line
from planner.sigh_rates import DIVIDING_STEP, dividing_step

PLAIN: str = "plain"
DOTTED: str = "dotted"
LOMBARD: str = "lombard"
SPLIT: str = "split"
DISPLACED: str = "displaced"
CROSSED: str = "crossed"
BROADENED: str = "broadened"
DEVICES: tuple[str, ...] = (PLAIN, DOTTED, LOMBARD, SPLIT, DISPLACED, CROSSED, BROADENED)

_GRID: Fraction = Fraction(1, 32)
_HELD_VALUE: Fraction = Fraction(3, 32)         # the dotted 16th: no device writes one (his hold, 2026-10-07)
_QUARTER: Fraction = Fraction(1, 4)
_EIGHTH: Fraction = Fraction(1, 8)
_SIXTEENTH: Fraction = Fraction(1, 16)
_THIRTY_SECOND: Fraction = Fraction(1, 32)
_CROSS: Fraction = Fraction(3, 16)              # CROSSED's group: three 16ths
_MIN_ATTACKS: int = 2                           # a line a device re-times attacks at least this often


def _legal(line: Line) -> bool:
    ons = line.onsets
    return (len(ons) >= _MIN_ATTACKS and all(0 <= o < HALF and (o / _GRID).denominator == 1 for o in ons)
            and all(a < b for a, b in zip(ons, ons[1:])) and _HELD_VALUE not in line.lengths)


def _gap(line: Line) -> Fraction:
    """The line's commonest gap, the faster on a tie."""
    gaps = list(line.lengths)
    return min(gaps, key=lambda g: (-gaps.count(g), g))


def _pairs(line: Line, *, shift: Fraction) -> Line | None:
    """DOTTED (*shift* > 0) or LOMBARD (< 0): the second of each pair of eighths starting on a beat moved by *shift*."""
    ons, lengths = list(line.onsets), line.lengths
    i, changed = 0, False
    while i + 1 < len(ons):
        if lengths[i] == lengths[i + 1] == _EIGHTH and (ons[i] / _QUARTER).denominator == 1:
            ons[i + 1] += shift
            changed, i = True, i + 2
            continue
        i += 1
    return Line(tuple(ons), line.steps) if changed else None


def _split(line: Line) -> Line | None:
    """SPLIT: every other 16th followed by a 32nd a step toward the next note (module docstring)."""
    ons, steps, lengths = line.onsets, list(line.steps), line.lengths
    out_o: list[Fraction] = []
    out_s: list[int] = []
    take, changed = False, False
    for i, (o, length) in enumerate(zip(ons, lengths)):
        out_o.append(o)
        out_s.append(steps[i])
        take = not take if length == _SIXTEENTH else False
        if length != _SIXTEENTH or take:
            continue
        nxt: int = steps[i + 1] if i + 1 < len(steps) else -DIVIDING_STEP
        d: int = dividing_step(nxt)
        out_o.append(o + _THIRTY_SECOND)
        out_s.append(d)
        if i + 1 < len(steps):
            steps[i + 1] = nxt - d
        changed = True
    return Line(tuple(out_o), tuple(out_s)) if changed else None


def _retimed(line: Line, onsets: list[Fraction]) -> Line | None:
    """*line*'s first attacks at *onsets*, those inside the half bar kept."""
    kept = [o for o in onsets if o < HALF]
    return Line(tuple(kept), line.steps[:len(kept)]) if tuple(kept) != line.onsets else None


def _displaced(line: Line) -> Line | None:
    return _retimed(line, [line.onsets[0]] + [o + _gap(line) for o in line.onsets[1:]])


def _crossed(line: Line) -> Line | None:
    if _gap(line) != _EIGHTH:
        return None
    return _retimed(line, [line.onsets[0] + k * _CROSS for k in range(len(line.onsets))])


def _broadened(line: Line) -> Line | None:
    first = line.onsets[0]
    return _retimed(line, [first + 2 * (o - first) for o in line.onsets])


_TRANSFORMS: dict[str, Callable[[Line], Line | None]] = {
    DOTTED: lambda line: _pairs(line, shift=_SIXTEENTH), LOMBARD: lambda line: _pairs(line, shift=-_SIXTEENTH),
    SPLIT: _split, DISPLACED: _displaced, CROSSED: _crossed, BROADENED: _broadened}


def apply(device: str, cell: CellRow) -> CellRow | None:
    """*cell* with *device* on its outer lines, or None where it does not apply (module docstring)."""
    assert device in DEVICES, f"unknown rhythmic device {device!r}; the devices are {DEVICES}"
    if device == PLAIN:
        return cell
    lines: dict[str, Line] = {}
    # Both outer lines, except SPLIT, which ornaments ONE -- the busier, the top on a tie (toccata_implement.md S4q):
    # split in both at once, every note became note, neighbour, note in the top and the bass alike, and where the lines
    # step together under it the two ran one decorated figure a twelfth apart (capriccio Dm/1000 b22, Bob's BLOCKER:
    # "one line with a hollow shadow"); Bach decorates one part against a plainer one.
    for name in ((("bass",) if len(cell.bass.onsets) > len(cell.top.onsets) else ("top",)) if device == SPLIT
                 else ("top", "bass")):
        line: Line = getattr(cell, name)
        if len(line.onsets) < _MIN_ATTACKS:
            continue
        done = _TRANSFORMS[device](line)
        if done is not None:
            if not _legal(done):
                return None
            lines[name] = done
    return replace(cell, **lines) if lines else None
