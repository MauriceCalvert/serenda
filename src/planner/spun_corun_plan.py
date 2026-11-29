"""The co-run's MATERIAL, solved by fill 2 over the whole turn (stage A3b, `output/nvoice_parts/a3b/design.md`; A3b.3
revision 5 S1 item 2): the co-runner states its swell MEMBER'S shape -- a stepwise `line` or a chord `outline`
(`common.domain_corun.CORUN_DERIVATIONS`, mined per member by `tools/research/mine_swell_corun.py`) -- in the head's rhythm at
the turn's pace. Bach's four co-run seconds are never a mirror (revision 5 S0), so the head's inversion and runs are
no longer a co-run's.

- `plan_corun_turn`: the member's shape is SOLVED by the caller over the turn (*build*: the head's rhythm, no drawn
  contour, M1w's exact solve for the pitches at the register's seats, G's walk; `planner.spun_corun_fill`) and judged
  on the solved surface (`spun_corun_tiers.judge`): its ORDER broken (his ruling 3) or its close re-striking the
  successor's breath landing (`landing`) is refused (L030) naming the part and the turn -- there is one shape, the
  member's; its D013, unison and fusion are costs, traced on its windows (2026-10-07), never a refusal.
- `turn_marks`: each co-run window's provenance for the plan trace (D003): the bar's class and the turn's shape, its
  window's first note.

Deterministic: no draw.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from common.domain_corun import CoRunMaterial, CoRunTurn
from common.domain_line_plan import RawNote, RunnerPlan
from common.pair_relations_load import PairRelations
from planner.spun_corun_tiers import Judgement, TurnSurface, judge
from planner.spun_line_span import SpanLine


@dataclass(frozen=True)
class CoRunBuild:
    """The shape solved over the turn: each span's walked line by start bar, the co-run's notes per chord window,
    the summed solve cost, the surface the vetoes judge, and whether its close makes the successor's breath landing
    re-strike (vetoed `landing`)."""
    lines: Mapping[int, SpanLine]
    windows: tuple[tuple[tuple[int, int], tuple[RawNote, ...]], ...]
    cost: int
    surface: TurnSurface
    strikes_again: bool = False


@dataclass(frozen=True)
class CoRunPlanned:
    """The turn as fill 2 plans it: the shape (`CoRunTurn`), its lines by start bar, and the costs its judgement
    found (`spun_corun_tiers.Judgement.costs`)."""
    turn: CoRunTurn
    lines: Mapping[int, SpanLine]
    costs: tuple[str, ...] = ()


def plan_corun_turn(*, material: CoRunMaterial, build: Callable[[str], CoRunBuild], relations: PairRelations,
                    fusion_max_bars: int, turn: tuple[int, int], part: int) -> CoRunPlanned:
    """The turn's lines in the member's shape (module docstring); *turn* is (first bar, bars), *part* the co-runner."""
    tag: str = f"co-run v{part} b{turn[0]}-{turn[0] + turn[1] - 1} ({material.member}'s {material.shape})"
    assert len(material.pace) == turn[1], f"{tag}: the material's pace {material.pace} does not fit the turn"
    built: CoRunBuild = build(material.shape)
    judged: Judgement = judge(surface=built.surface, relations=relations, fusion_max_bars=fusion_max_bars)
    hard: str | None = "landing" if built.strikes_again else judged.hard
    assert hard is None, (f"{tag}: the solved co-run breaks a hard rule ({hard}) (L030, design S3.4). `order`: the "
                          f"co-runner sounds above its runner somewhere (his ruling 3) -- the fix is the register's "
                          f"reach or the seat, never a re-seat of the co-run. `landing`: the close makes the following "
                          f"shadow's breath landing re-strike -- the fix is that phrase end or the shadow's seat")
    return CoRunPlanned(turn=CoRunTurn(derivation=material.shape, windows=built.windows), lines=built.lines,
                        costs=judged.costs)


def turn_marks(*, planned: CoRunPlanned, pace: tuple[str, ...]) -> dict[tuple[int, int], tuple[RunnerPlan, str]]:
    """Each co-run window's provenance (module docstring): the bar's class and the turn's shape, the turn's costs where
    it has any, and the window's first note (the bar's first window: the pinned root at the seat). A solved line states
    no statement, so none is recorded (D003)."""
    turn = planned.turn
    bars: list[int] = sorted({bar for bar, _w in dict(turn.windows)})
    out: dict[tuple[int, int], tuple[RunnerPlan, str]] = {}
    for (bar, w), notes in turn.windows:
        mark = RunnerPlan(seat_midi=min(notes)[2], shift=0, opening=None, statements=())
        costs: str = f" costs {','.join(planned.costs)}" if planned.costs else ""
        out[(bar, w)] = (mark, f"{pace[bars.index(bar)]} {turn.derivation} solved{costs}")
    return out
