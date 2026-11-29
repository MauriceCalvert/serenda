"""The arioso sigh's RATES (docs/Tier3_Design/toccata.md S6t.2): the one sigh at three speeds, so the arioso's surface
rate renews every stretch while its figure stays -- 910/1's arioso sighs at the quarter (b19-21), at the eighth (b22) and
divided in 16ths (b20, b29, b35), its carrier playing 1 to 12 attacks a half bar in about equal thirds slow, middle and
fast (`tools/research/toccata_arioso_study.py`). S4f's devices kept every attack of the sigh, so they re-timed its four eighths and
never changed its rate (S6t.1 cause A: *"one cell turns over thirty times"*).

- QUARTER: the sigh's FALL alone, at the quarter: Bach's two-note sigh. In the top the appoggiatura a scale step above
  the head (a chord tone, the search's choice) on the beat, falling onto the head; in the bass the root, then the fall.
- EIGHTH: the sigh as mined (its stretch's rhythmic device re-times it, `planner.arioso_plan`).
- SIXTEENTH: the sigh DIVIDED -- every note of an eighth but the last is two 16ths, the second a scale step from the
  first: toward the next note where that is a skip (passing), away from it where it is a step or a repeat (a turn,
  never the next note struck early: S6l.6's stammer). The fall's arrival keeps its value. `rhythm_devices`' SPLIT, one
  level slower.

A rate takes the sigh's CARRIER line (its top, or its bass where the answer carries it there) and keeps its other lines.
`at_rate` returns None where a rate does not apply (SIXTEENTH on a line with no eighth before its fall); the arioso
then never draws it. A pure function (A005).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.cell_rows import HALF, CellRow, Line

QUARTER: str = "quarter"
EIGHTH: str = "eighth"
SIXTEENTH: str = "sixteenth"
RATES: tuple[str, ...] = (QUARTER, EIGHTH, SIXTEENTH)

_QUARTER: Fraction = Fraction(1, 4)
_EIGHTH: Fraction = Fraction(1, 8)
_SIXTEENTH: Fraction = Fraction(1, 16)
DIVIDING_STEP: int = 2                      # a dividing note lies a scale step (two semitones, read diatonically) away


def dividing_step(nxt: int) -> int:
    """The step, in semitones read diatonically, from a divided note to the note dividing it, where the line then moves
    *nxt* semitones: toward a skip it passes; toward a step or a repeat it turns away (the neighbour on the other side),
    never landing on the next note's pitch to strike it early (S6l.6: Bob's stammer, 13 in Dm/1002). SIXTEENTH's rule,
    and `rhythm_devices`' SPLIT one level faster."""
    return (DIVIDING_STEP if nxt > 0 else -DIVIDING_STEP) * (1 if abs(nxt) > DIVIDING_STEP else -1)


def _fall(line: Line, *, part: str) -> Line:
    """QUARTER: the sigh's fall at the quarter (module docstring). In the top, the APPOGGIATURA -- the note a scale step
    above the head struck on the beat, falling onto the head a quarter later: the dissonance on the beat and its
    resolution after, as Bach sighs (S6t.4: the head first and the fall after it left a dissonance a quarter long, and
    each next head bound to resolve it walked the top down until no head was left). In the bass, the root struck (the
    bass sounds its strike's root) and the fall a quarter later, a passing step into the next root (`chordal_bass`)."""
    fall: int = line.steps[-1]
    return Line((Fraction(0), _QUARTER), (-fall, fall) if part == "top" else (0, fall))


def _divided(line: Line) -> Line | None:
    """SIXTEENTH: every eighth but the last split into two 16ths (module docstring); None where none is."""
    ons, steps, lengths = line.onsets, list(line.steps), line.lengths
    out_o: list[Fraction] = []
    out_s: list[int] = []
    for i, (o, length) in enumerate(zip(ons, lengths)):
        out_o.append(o)
        out_s.append(steps[i])
        if length != _EIGHTH or i + 1 == len(ons):
            continue
        nxt: int = steps[i + 1]
        d: int = dividing_step(nxt)
        out_o.append(o + _SIXTEENTH)
        out_s.append(d)
        steps[i + 1] = nxt - d
    return Line(tuple(out_o), tuple(out_s)) if len(out_o) > len(ons) else None


def at_rate(cell: CellRow, rate: str, *, part: str) -> CellRow | None:
    """*cell* with its *part* line ("top" or "bass": the sigh's carrier) at *rate*, or None where the rate does not apply
    (module docstring)."""
    assert rate in RATES, f"unknown sigh rate {rate!r}; the rates are {RATES}"
    assert part in ("top", "bass", "inner"), (
        f"a rate takes the sigh's carrier, the top, the bass or an inner line (S6bb), not {part!r}")
    line: Line = getattr(cell, part)
    assert len(line.onsets) >= 2 and line.steps[-1] < 0, (
        f"a sigh's {part} line falls at its end: {line} (planner.arioso_plan.sighs)")
    if rate == EIGHTH:
        return cell
    done: Line | None = _fall(line, part=part) if rate == QUARTER else _divided(line)
    if done is None:
        return None
    assert all(0 <= o < HALF for o in done.onsets), f"a rated sigh stays inside its half bar: {done}"
    return replace(cell, **{part: done})
