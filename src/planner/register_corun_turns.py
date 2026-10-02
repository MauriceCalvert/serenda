"""The register stage's CO-RUN TURNS (stage A3b, `output/nvoice_parts/a3b/design.md` S3.3): the co-runner's octave is
the register plan's (L025), chosen over the whole turn and pinned on the DP's per-bar nodes.

- `corun_reach_of`: a co-run span's reach, the HEAD's (`register_corun.corun_reach`; A3b.3: the co-run states its
  member's shape in the head's rhythm);
- `pin_corun_turns`: over each maximal run of co-run spans, the seat path `register_corun.corun_seat_path` chooses
  among each bar's ADMISSIBLE candidates (the apex and A1 rows already on the node) -- the directed home and the turn
  prices -- then each bar's node keeps that one seat, so the DP threads the turn's seats into the chain around it and
  the ladder (which trims only nodes of more than one candidate) never moves them.

No seam veto here since A3b.3 (`register_corun`'s docstring): fill 2's turn veto judges the solved surface, a failure
a traced L030 refusal (`planner.spun_corun_plan`). Pure; no RNG.
"""
from __future__ import annotations

from dataclasses import replace

from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.domain import FigurationSpec
from planner.register_corun import corun_reach, corun_seat_path, directed_homes
from planner.register_script_costs import DPSpan
from register.span_frame import texture_of


def corun_reach_of(*, spec: FigurationSpec) -> tuple[int, int] | None:
    """A co-run span's reach (diatonic steps up, down), None on every other span."""
    if spec.figure_family != FIGURE_FAMILY_CORUN:
        return None
    return corun_reach(cells=[spec.spun_cell])


def pin_corun_turns(*, spans: list[DPSpan], figurations: list[FigurationSpec]) -> list[DPSpan]:
    """*spans* with every co-run turn's nodes pinned to its seat path (module docstring)."""
    pinned: dict[int, DPSpan] = {}
    for turn in _turns(figurations):
        pinned.update(_pin(turn=turn, nodes={s.bars[0]: s for s in spans}))
    return [pinned.get(s.bars[0], s) for s in spans]


def _turns(figurations: list[FigurationSpec]) -> list[list[FigurationSpec]]:
    out: list[list[FigurationSpec]] = []
    for fg in sorted((f for f in figurations if f.figure_family == FIGURE_FAMILY_CORUN), key=lambda f: f.start_bar):
        if out and out[-1][-1].start_bar + out[-1][-1].bars == fg.start_bar:
            out[-1].append(fg)
            continue
        out.append([fg])
    return out


def _pin(*, turn: list[FigurationSpec], nodes: dict[int, DPSpan]) -> dict[int, DPSpan]:
    texture = texture_of(spec=turn[0])
    material, walk = texture.corun, texture.principal
    bars = sorted(b for s in turn for b in range(s.start_bar, s.start_bar + s.bars))
    verdicts = {b: [(c, () if nodes[b].admissible is None else nodes[b].admissible({walk: c}))
                    for c in nodes[b].candidates[walk]] for b in bars}
    seats = [[c for c, rows in verdicts[b] if not rows] for b in bars]
    empty = {b: sorted({r for _c, rows in verdicts[b] for r in rows}) for b, row in zip(bars, seats) if not row}
    assert not empty, (
        f"register co-run turn (L030): the turn over bars {bars[0]}-{bars[-1]} has bars with NO admissible seat for "
        f"its co-runner v{walk}, each with the rows its candidates fail: {empty} -- the turn cannot be seated; "
        f"refuse it upstream, never seat outside the rows")
    path = corun_seat_path(
        seats=seats, homes=directed_homes(entry=float(nodes[bars[0]].home_seat[walk]), bars=len(bars),
                                          direction=material.direction), direction=material.direction,
        panel=(bars[0], len(bars)))
    return {b: replace(nodes[b], candidates={walk: (seat,)}, window={walk: {seat: nodes[b].window[walk][seat]}})
            for b, seat in zip(bars, path)}
