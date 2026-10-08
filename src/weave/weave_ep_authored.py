# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The walk's AUTHORED plan per bar (docs/Tier3_Design/toccata/toccata_implement.md S4c items 2 and 5), read by the run
nodes (``weave_ep_nodes``) as one rank term, ``authored`` (``weave_ep_pack``), counted per node:

- a VARIED LAP (item 2, "little excursions"): where the plan varies a bar's second lap (``EpisodeSpec.laps``, drawn at
  Bach's link-2 odds), the bar's nodes are offered twice, the lap varied and plain, and the plain one departs. The
  varied lap moves *strikes* notes of the first run line -- the JOIN's (its last notes) or the middle's -- each to the
  nearest OTHER level the window sounds (never a neighbour's, so no repeat is made): the figure's own pitches,
  turned (Bach's varied link changes one or two
  strikes, a third of them at the join only).
- a RETURN (item 5): where the plan has a later episode restate an earlier one (``EpisodeSpec.returns``), the node
  whose run is not the one the earlier episode played in that bar departs (the window, lines and inversion; the level
  free, so the sequence returns transposed), and the memory's preference for NEW cells is not read there.
"""
from weave.weave_line import WeaveLine, relevelled
from weave.weave_run_rank import RunMemory
from weave.weave_run_window import RunSpec
from weave.weave_walk_frame import Frame

Lap = tuple[int, bool]          # (strikes changed, at the join)


def bar_laps(fr: Frame, u: int) -> tuple[Lap | None, ...]:
    """The second laps bar *u* is offered with: plain alone, or varied then plain where the plan varies it."""
    planned: Lap | None = fr.ep.laps[u] if u < len(fr.ep.laps) and fr.ep.laps[u][0] else None
    return (None,) if planned is None else (planned, None)


def lapped(line: WeaveLine, lap: Lap) -> WeaveLine:
    """*line* with *lap*'s strikes moved (module docstring); its first note never moves (the lap's own start)."""
    strikes, join = lap
    n: int = len(line.pitch_levels)
    first: int = max(1, n - strikes) if join else max(1, (n - strikes) // 2)
    levels: list[int] = list(line.pitch_levels)
    for i in range(first, min(n, first + strikes)):
        was: int = levels[i]
        beside: set[int] = {was, levels[i - 1]} | ({levels[i + 1]} if i + 1 < n else set())
        others: list[int] = sorted({lv for lv in line.pitch_levels if lv not in beside},
                                   key=lambda lv: (abs(lv - was), lv))
        levels[i] = others[0] if others else was
    return relevelled(line, tuple(levels))


def returning(fr: Frame) -> bool:
    """The episode RETURNS an earlier one (module docstring)."""
    return fr.ep.returns is not None


def authored(fr: Frame, u: int, spec: RunSpec, memory: RunMemory, lap: Lap | None) -> int:
    """How far bar *u*'s node departs from the authored plan: a plain lap where a varied one is planned, a run other
    than the returned episode's (module docstring)."""
    plain_where_varied: int = int(lap is None and len(bar_laps(fr, u)) > 1)
    if not returning(fr):
        return plain_where_varied
    earlier: tuple[RunSpec | None, ...] = memory.episodes.get(fr.ep.returns, ())
    want: RunSpec | None = earlier[u] if u < len(earlier) else None
    return plain_where_varied + int(want is not None and (want.window, want.lines, want.inv) != (
        spec.window, spec.lines, spec.inv))
