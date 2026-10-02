"""The pitch-independent FACTS a span's second-voice solve reads, once per onset (stage M1w, the design C's S2.3 and
C3's S3, S4, S6.3; docs/Tier3_Design/figure_memory.md S4.2).

Every fact is read off the span's onsets (`planner.spun_line_ahead`) and the runner's PLANNED notes (fill 1, fixed
input), never off a candidate pitch, so the solve's forward pass is exact over (onset, state):

- the onset's ROW (`pinned` / `change` / `strong` / `weak`: the peer ranker's own branch) and LEVEL (0 a skeleton
  onset, 1 a weak beat, 2 a subdivision), and whether a level-2 onset stands ALONE between its anchors;
- the figure's direction into the onset;
- the D013 pair: the runner's notes sounding last before the attack and first from it (the checker's
  `is_parallel_perfect_pair` reads them with the two second-voice notes);
- the runner sounding AT the attack (`hidden`);
- the metric class's GRID PAIRS (one beat and one subdivision back) whose first point the previous note holds, and --
  the memo (C3 S4) -- those whose first point an EARLIER note holds, with that note's index; both read the runner as
  it SOUNDS (spelled jointly, A.0 R33), D013 the natural pitch the walk's veto reads;
- for the leaping bass, each onset's DRAWN move (its Bach model's contour: semitones from the previous bass onset),
  None at a window-start onset added for the root pin and at a drawn unit's first onset (that move came from the
  model's own previous bar, never ours).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from planner.spun_line_runner import RunnerLine
from realizer.spun_request import SpunOnset
from theory.metre import beat_length
from theory.metre_beats import subdivision_length

ROW_PINNED: str = "pinned"
ROW_CHANGE: str = "change"
ROW_STRONG: str = "strong"
ROW_WEAK: str = "weak"
LEVEL_SKELETON: int = 0
LEVEL_BEAT: int = 1
LEVEL_SUBDIVISION: int = 2


def row_of(onset: SpunOnset) -> str:
    """The peer ranker's own row for *onset* (`spun_peer_rank._peer_key`'s branch): the skeleton is every row but
    `weak`."""
    if onset.states_root:
        return ROW_PINNED
    return ROW_CHANGE if onset.change_pcs else ROW_STRONG if onset.strong else ROW_WEAK


@dataclass(frozen=True)
class SpanFacts:
    """Per onset of a span (module docstring); `grid[i]` holds (r1, r2, on the beat grid) per adjacent grid pair, `far[i]`
    (j, r1, r2, on the beat grid) for a grid pair whose first point the
    earlier note j < i - 1 holds, `refs[j]` the last onset reading note j and the runner pitches it is read against."""
    onsets: tuple[SpunOnset, ...]
    rows: tuple[str, ...]
    level: tuple[int, ...]
    lone: tuple[bool, ...]
    figdir: tuple[int, ...]
    d013: tuple[tuple[int, int] | None, ...]
    attack: tuple[int | None, ...]
    grid: tuple[tuple[tuple[int, int, bool], ...], ...]
    far: tuple[tuple[tuple[int, int, int, bool], ...], ...]
    refs: Mapping[int, tuple[int, tuple[int, ...]]]
    drawn: tuple[int | None, ...]


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _levels(*, onsets: Sequence[SpunOnset], rows: Sequence[str], beat: Fraction) -> tuple[list[int], list[bool]]:
    level: list[int] = [LEVEL_SKELETON if row != ROW_WEAK else
                        LEVEL_BEAT if (n.onset - n.window.bar_span[0]) % beat == 0 else LEVEL_SUBDIVISION
                        for n, row in zip(onsets, rows)]
    count: int = len(level)
    lone: list[bool] = [level[i] == LEVEL_SUBDIVISION and (i == 0 or level[i - 1] < LEVEL_SUBDIVISION)
                        and (i + 1 >= count or level[i + 1] < LEVEL_SUBDIVISION) for i in range(count)]
    return level, lone


def _grid_points(*, onset: SpunOnset, steps: Sequence[Fraction]) -> list[tuple[Fraction, Fraction]]:
    """The grid points *onset* holds that a class pair arrives on: (g, step) for the first grid point of each step
    at or after its attack, inside its sounding."""
    out: list[tuple[Fraction, Fraction]] = []
    for step in steps:
        g: Fraction = -(-onset.onset // step) * step
        if g < onset.end:
            out.append((g, step))
    return out


def _adjacent(*, a: SpunOnset, b: SpunOnset, hear: RunnerLine,
              steps: Sequence[Fraction]) -> tuple[tuple[int, int, bool], ...]:
    pairs: list[tuple[int, int, bool]] = []
    for g, step in _grid_points(onset=b, steps=steps):
        r1, r2 = hear.at(g - step), hear.at(g)
        if a.onset <= g - step < b.onset and r1 is not None and r2 is not None:
            pairs.append((r1, r2, step == steps[0]))
    return tuple(pairs)


def _far(*, onsets: Sequence[SpunOnset], i: int, hear: RunnerLine,
         steps: Sequence[Fraction]) -> tuple[tuple[int, int, int, bool], ...]:
    """C3 S4.1: the grid pairs of onset *i* whose first point an EARLIER note (not the previous one) holds."""
    pairs: list[tuple[int, int, int, bool]] = []
    for g, step in _grid_points(onset=onsets[i], steps=steps):
        gp: Fraction = g - step
        j: int | None = next((k for k in range(i - 2, -1, -1) if onsets[k].onset <= gp < onsets[k].end), None)
        r1, r2 = hear.at(gp), hear.at(g)
        if j is not None and r1 is not None and r2 is not None:
            pairs.append((j, r1, r2, step == steps[0]))
    return tuple(pairs)


def _refs(far: Sequence[Sequence[tuple[int, int, int, bool]]]) -> dict[int, tuple[int, tuple[int, ...]]]:
    """Each referenced note j: the last onset reading it, and the runner pitches it is read against."""
    last: dict[int, int] = {}
    against: dict[int, list[int]] = {}
    for i, pairs in enumerate(far):
        for j, r1, _r2, _beat in pairs:
            last[j] = max(last.get(j, -1), i)
            against.setdefault(j, []).append(r1)
    return {j: (last[j], tuple(against[j])) for j in last}


def span_facts(*, onsets: Sequence[SpunOnset], run: RunnerLine, hear: RunnerLine, metre: tuple[int, int],
               drawn: Sequence[int | None]) -> SpanFacts:
    """Every onset's facts (module docstring) for a span's *onsets* against its runner (*run* natural, *hear*
    sounding); *drawn* the bass's drawn moves (all None for the peer)."""
    rows: tuple[str, ...] = tuple(row_of(n) for n in onsets)
    steps: tuple[Fraction, Fraction] = (beat_length(metre=metre), subdivision_length(metre=metre))
    level, lone = _levels(onsets=onsets, rows=rows, beat=steps[0])
    count: int = len(onsets)
    figdir: list[int] = [0] * count
    d013: list[tuple[int, int] | None] = [None] * count
    attack: list[int | None] = [None] * count
    grid: list[tuple[tuple[int, int], ...]] = [()] * count
    for i in range(1, count):
        a, b = onsets[i - 1], onsets[i]
        x, y = run.last_attack(a.onset), run.last_attack(b.onset)
        figdir[i] = 0 if x is None or y is None else _sign(y - x)
        d013[i] = run.pair_across(prev=a.onset, at=b.onset, end=b.end)
        attack[i] = run.at(b.onset)
        grid[i] = _adjacent(a=a, b=b, hear=hear, steps=steps)
    far = tuple(_far(onsets=onsets, i=i, hear=hear, steps=steps) if i >= 2 else () for i in range(count))
    return SpanFacts(onsets=tuple(onsets), rows=rows, level=tuple(level), lone=tuple(lone), figdir=tuple(figdir),
                     d013=tuple(d013), attack=tuple(attack), grid=tuple(grid), far=far, refs=_refs(far),
                     drawn=tuple(drawn))
