"""The key journey of a piece in two repeated halves, read from EXPERT local keys (scarlatti_genre.md S2.6).

A movement is given as its repeat map -- `(mc, at_tick, next)` measures, `next` naming the measure(s) played after --
and its chords in time order, `(at_tick, key_pc, key_minor, root_pc)`, the key being the experts' LOCAL key. The
double bar is the first measure whose `next` jumps back (the first half's repeat). From the two halves:

- the MEDIAL: the relation of A's last local key to the home key (`V`, `v`, `bIII`, ...), or -- where A ends in the
  home key -- `half` when its last chord stands on the dominant (a half close), `home` otherwise;
- the SETTLE fraction: where in A the final run of chords in the medial key begins (a modulating medial only);
- whether B REOPENS in the medial key, and where away it REGAINS home: the start of B's final run in the home key.

Pure: the reader (`tools/research/mine_binary_plan.py`) owns the database; `binary_table` folds the rows into the
`data/mined/scarlatti_binary/binary_plan.yaml` table `planner.binary_plan_load` reads.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.constants_form import BINARY_MEDIAL_HALF, BINARY_MEDIAL_HOME, DEGREE_NAMES_BY_SEMITONE

# A chord whose root is a fifth above its local key's tonic stands on the dominant: a half close when A ends on it.
_DOMINANT_INTERVAL: int = 7


@dataclass(frozen=True)
class BinaryRow:
    """One movement's measured journey; `settle` None for a non-modulating medial, `regain` None unless B reopens
    away from home."""
    mode: str
    medial: str
    first_half: float
    settle: float | None
    reopens: bool
    regain: float | None


def relation(*, home: tuple[int, int], key: tuple[int, int]) -> str:
    """The key's degree above the home tonic, its case its own mode: `V`, `v`, `bIII`, ..."""
    name: str = DEGREE_NAMES_BY_SEMITONE[(key[0] - home[0]) % 12]
    return name.lower() if key[1] else name


def _double_bar_tick(measures: list[tuple[int, int, str | None]]) -> int | None:
    """The tick where the second half starts: the measure after the first one whose `next` jumps back."""
    ticks: dict[int, int] = {mc: tick for mc, tick, _next in measures}
    for mc, _tick, nxt in measures:
        targets: list[int] = [int(x) for x in str(nxt or "").split(",") if x.strip()]
        if any(t <= mc for t in targets):
            later: list[int] = [m for m in ticks if m > mc]
            return ticks[min(later)] if later else None
    return None


def _final_run_start(chords: list[tuple[int, int, int, int]], key: tuple[int, int]) -> int:
    """The index where the final run of chords in *key* begins (the last index when the last chord is not in it)."""
    i: int = len(chords) - 1
    while i > 0 and (chords[i - 1][1], chords[i - 1][2]) == key:
        i -= 1
    return i


def binary_row(*, measures: list[tuple[int, int, str | None]],
               chords: list[tuple[int, int, int, int]]) -> BinaryRow | None:
    """The movement's journey, or None when it has no double bar or a half holds no chord."""
    split: int | None = _double_bar_tick(measures)
    if split is None or not chords:
        return None
    end: int = chords[-1][0] + 1
    home: tuple[int, int] = (chords[0][1], chords[0][2])
    a: list[tuple[int, int, int, int]] = [c for c in chords if c[0] < split]
    b: list[tuple[int, int, int, int]] = [c for c in chords if c[0] >= split]
    if not a or not b or end <= split:
        return None
    closing: tuple[int, int] = (a[-1][1], a[-1][2])
    medial: str = relation(home=home, key=closing)
    if closing == home:
        on_dominant: bool = (a[-1][3] - closing[0]) % 12 == _DOMINANT_INTERVAL
        medial = BINARY_MEDIAL_HALF if on_dominant else BINARY_MEDIAL_HOME
    settle: float | None = None if closing == home else a[_final_run_start(a, closing)][0] / split
    reopens: bool = closing != home and (b[0][1], b[0][2]) == closing
    regain: float | None = None
    if reopens:
        regain = (b[_final_run_start(b, home)][0] - split) / (end - split)
    return BinaryRow(mode="minor" if home[1] else "major", medial=medial, first_half=split / end,
                     settle=settle, reopens=reopens, regain=regain)


def binary_table(rows: list[BinaryRow]) -> dict[str, object]:
    """The mined table: every movement's first-half fraction, and per mode its settle and regain samples and each
    medial's count and how often B reopens in it. Samples are sorted and rounded to 3 places (a quantile draw reads
    them)."""
    assert rows, "no movement has a double bar: nothing to mine"
    modes: dict[str, object] = {}
    for mode in sorted({r.mode for r in rows}):
        sub: list[BinaryRow] = [r for r in rows if r.mode == mode]
        medials: dict[str, dict[str, int]] = {}
        for name in sorted({r.medial for r in sub}):
            of: list[BinaryRow] = [r for r in sub if r.medial == name]
            medials[name] = {"n": len(of), "reopens": sum(1 for r in of if r.reopens)}
        modes[mode] = {
            "settle": sorted(round(r.settle, 3) for r in sub if r.settle is not None),
            "regain": sorted(round(r.regain, 3) for r in sub if r.regain is not None),
            "medials": medials,
        }
    return {"population": len(rows), "first_half": sorted(round(r.first_half, 3) for r in rows), "modes": modes}
