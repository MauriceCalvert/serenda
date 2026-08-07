"""The rates a population of `RungReading`s yields, and the block that prints them.

Split from `harmony_rungs` because that module answers "what did this chord tone do" and
this one answers "what do they do in general" -- one is a reading, the other a measurement
over readings, and M008 wants them apart anyway.

TWO DENOMINATORS, and confusing them is how this measurement would lie:

  * `present` / `at_onset` / `vertical` / `share` divide by EVERY span of the population,
    because the question is "in what share of `dom7` spans is the seventh stated", and a
    span where the tone never sounds is an answer to it, not a missing observation;
  * the SHAPE rates divide by the DECIDED readings only -- a line that ends on the tone, or
    whose melodic successor the corpus flagged as not a melodic one, has no shape to report,
    and folding those into the denominator would deflate every shape at once.

`decided` is printed beside the shapes so the abstention rate is visible rather than
inferred.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.harmony.harmony_rungs import SHAPES, UNDECIDED_SHAPES, RungReading

# The columns, in printed order. `n` and `decided` are counts and are formatted apart.
_RATE_KEYS: tuple[str, ...] = ("present", "at_onset", "vertical", "share")
_SHAPE_KEYS: tuple[str, ...] = tuple(s for s in SHAPES if s not in UNDECIDED_SHAPES)
_HEADER: str = (f"  {'rung':<8}{'n':>7}{'present':>9}{'onset':>9}{'vertical':>9}"
                f"{'share':>9} |" + "".join(f"{s:>11}" for s in _SHAPE_KEYS)
                + f"{'decided':>9}")


@dataclass(frozen=True)
class RungRow:
    """One chord tone of one span, with the span facts a population is cut on."""
    movement: int
    actuators: int
    seventh_chord: bool
    inversion: int
    reading: RungReading


def rung_rates(*, rows: list[RungRow], rung: str) -> dict[str, float]:
    """Every rate for one rung over `rows`; see the module docstring on the denominators."""
    mine = [row.reading for row in rows if row.reading.rung == rung]
    assert mine, f"no {rung!r} reading among {len(rows)} rows -- the caller cut too hard"
    decided = [r for r in mine if r.shape not in UNDECIDED_SHAPES]
    out: dict[str, float] = {
        "n": float(len(mine)), "decided": float(len(decided)),
        "present": sum(1 for r in mine if r.mass > 0.0) / len(mine),
        "at_onset": sum(1 for r in mine if r.at_onset) / len(mine),
        "vertical": sum(1 for r in mine if r.vertical) / len(mine),
        "share": sum(r.share for r in mine) / len(mine)}
    for shape in _SHAPE_KEYS:
        out[shape] = (sum(1 for r in decided if r.shape == shape) / len(decided)
                      if decided else 0.0)
    return out


def per_movement(*, rows: list[RungRow], rung: str, field: str,
                 floor: int) -> tuple[float, ...]:
    """(p10, median, p90) of one rung's per-MOVEMENT rate for a boolean field.

    The pooled rate hides whether a practice is universal or a habit of a few pieces, which
    is the same overdispersion S8.9 found in quality itself. Movements below `floor` spans
    are dropped: a rate over a handful is noise, not a piece's habit. Quantiles are
    nearest-rank on the sorted per-movement rates -- no interpolation, so every number
    printed is a rate some real movement actually has."""
    per: dict[int, list[bool]] = {}
    for row in rows:
        if row.reading.rung == rung:
            per.setdefault(row.movement, []).append(bool(getattr(row.reading, field)))
    rates = sorted(sum(hits) / len(hits) for hits in per.values() if len(hits) >= floor)
    assert rates, f"no movement carries {floor}+ {rung!r} readings; lower the floor"
    return tuple(rates[min(len(rates) - 1, int(q * len(rates)))] for q in (0.1, 0.5, 0.9))


def _line(*, rung: str, rates: dict[str, float]) -> str:
    """One rung's row: counts as integers, everything else as a percentage."""
    cells = "".join(f"{rates[key]:>9.1%}" for key in _RATE_KEYS)
    shapes = "".join(f"{rates[key]:>11.1%}" for key in _SHAPE_KEYS)
    return (f"  {rung:<8}{int(rates['n']):>7}{cells} |{shapes}"
            f"{int(rates['decided']):>9}")


def render(*, rows: list[RungRow], label: str, rungs: tuple[str, ...],
           floor: int) -> list[str]:
    """One population's block: the rate table, the bass fact, the per-movement spread."""
    # Counted off the ROOT reading rather than `len(rows) / len(rungs)`: every chord has
    # exactly one root, while a divisor assumes the caller cut a population of one size.
    spans = sum(1 for row in rows if row.reading.rung == "root")
    assert spans, f"{label}: no root reading, so this population holds no chord at all"
    out: list[str] = [f"{label} -- {spans} spans, "
                      f"{len({row.movement for row in rows})} movements", _HEADER]
    out.extend(_line(rung=rung, rates=rung_rates(rows=rows, rung=rung)) for rung in rungs)
    if "seventh" in rungs:
        # Printed as a COUNT, not a rate: `present` rounds to 100.0% and the whole reading of
        # this mine turns on whether that is exactly zero exceptions or merely nearly none.
        silent = sum(1 for row in rows
                     if row.reading.rung == "seventh" and row.reading.mass == 0.0)
        out.append(f"  seventh never sounding anywhere in its span: {silent} of {spans}")
        in_bass = sum(1 for row in rows
                      if row.inversion == 3 and row.reading.rung == "seventh")
        out.append(f"  seventh in the BASS (tHarmony.inversion == 3): "
                   f"{in_bass} of {spans} ({in_bass / spans:.1%})")
        for field in ("at_onset", "vertical"):
            p10, median, p90 = per_movement(rows=rows, rung="seventh", field=field,
                                            floor=floor)
            out.append(f"  per-movement seventh {field}: median {median:.1%} "
                       f"(p10 {p10:.1%}, p90 {p90:.1%})")
    return out
