"""figure_memory_report_plan -- the reporter's CONTEXT (docs/Tier3_Design/figure_memory.md S7.2 "New"): the
compose's plan rebuilt by the plan mirror (`nvoice_plan_read.plan_read`, its `lines` stage included), so the reporter
restates no driver order, and PROVED the compose's own before any column reads it -- one confirming compose per piece
(the mirror's own contract, `nvoice_plan_read`):
  * the plan built (stage DONE) in the composed `.brief`'s home key and metre;
  * every traced bar's family (the tree's bar leaves, the arch's phases) is the family of the plan span holding it;
  * the door's trace lines, by the render's own formatter (`realizer.spun_plan_trace.plan_lines`), equal the `plan`,
    `line` and `corun` lines the compose traced, in order (A3b's co-run principal traces `corun b.. w..`).
A miss is a stop naming the folder: the folder was composed by another tree.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from common.domain import FigurationSpec, FormalPlan
from common.domain_line_plan import LinePlanDoor
from figure_memory_report_read import Composed
from nvoice_plan_read import DONE, PlanRead, plan_read
from realizer.spun_plan_trace import plan_lines

CLOSE = "close"   # the family name of a bar past the body: the close the engine appends after the plan
# A door line in either trace mode: tree glyphs (U+2502, U+251C, U+2514, U+2500, as escapes: L026) or the flat `L2s `;
# a runner window's `plan b{bar} w{w} {member}{shift:+d}` (a tail's member word is `tail`), a principal's `line `, or
# a co-run principal's `corun b{bar} w{w} ` (A3b, `spun_plan_trace`).
_DOOR_LINE = re.compile(
    r"^[\s\u2502\u251c\u2514\u2500]*(?:L2s )?((?:plan b\d+ w\d+ [a-z]+[+-]\d+\b|line |corun b\d+ w\d+ ).*)$")


@dataclass(frozen=True)
class PlanContext:
    read: PlanRead
    door: LinePlanDoor                 # the plan's line-plan door
    spans: tuple[FigurationSpec, ...]  # the plan's spans in bar order
    family: dict[int, str]             # every bar of the piece -> its span's family, or CLOSE past the body

    @property
    def plan(self) -> FormalPlan:
        assert self.read.plan is not None, "a PlanContext holds a built plan"
        return self.read.plan

    def span_at(self, bar: int) -> FigurationSpec | None:
        return next((s for s in self.spans if s.start_bar <= bar < s.start_bar + s.bars), None)


def door_of(plan: FormalPlan) -> LinePlanDoor:
    """The one line-plan door every span carries (`nvoice_plan_mirror.door_counts`' read), or {} where none is."""
    return next((f.gait_variant.line_plan for f in plan.figurations
                 if f.gait_variant is not None and f.gait_variant.line_plan is not None), {})


def traced_door_lines(lines: tuple[str, ...]) -> list[str]:
    return [m.group(1) for m in map(_DOOR_LINE.match, lines) if m is not None]


def families(plan: FormalPlan, *, bars: int) -> dict[int, str]:
    """Bar -> its span's family over bars 1..*bars*, the spans tiling the body from bar 1 and CLOSE after it."""
    spans = sorted(plan.figurations, key=lambda f: f.start_bar)
    tiled = [bar for f in spans for bar in range(f.start_bar, f.start_bar + f.bars)]
    assert tiled == list(range(1, len(tiled) + 1)) and len(tiled) <= bars, (
        f"the plan's spans cover bars {tiled[:3]}...{tiled[-3:]} of a {bars}-bar piece: they do not tile its body "
        f"from bar 1 -- not a spun-path plan this reporter reads")
    out = {bar: f.figure_family for f in spans for bar in range(f.start_bar, f.start_bar + f.bars)}
    return out | {bar: CLOSE for bar in range(len(tiled) + 1, bars + 1)}


def plan_context(c: Composed) -> PlanContext:
    """The compose's plan, proved its own (module docstring)."""
    r = c.request
    read = plan_read(r.genre, r.seed, r.home_key, overlay=r.overlay or None)
    assert read.stage_reached == DONE and read.plan is not None and read.brief is not None, (
        f"{c.folder}: the plan mirror refused at {read.stage_reached}: {read.refusal}; the folder composed")
    assert (read.brief.home_key, tuple(read.brief.metre)) == (c.brief["home_key"], c.metre), (
        f"{c.folder}: the mirror planned {read.brief.home_key} {read.brief.metre}, the compose {c.brief['home_key']} "
        f"{c.metre} -- the request is not the compose's")
    family = families(read.plan, bars=c.probe.bars)
    off = {b: (t.family, family.get(b)) for b, t in c.probe.traced.items() if family.get(b) != t.family}
    assert not off, f"{c.folder}: traced families disagree with the plan's spans (bar: traced, plan): {off}"
    door = door_of(read.plan)
    want, got = list(plan_lines(windows=door, metre=c.metre)), traced_door_lines(c.trace)
    assert want == got, (
        f"{c.folder}: the mirror's door states {len(want)} trace lines, the compose traced "
        f"{len(got)}; first difference {next((p for p in zip(want, got) if p[0] != p[1]), (want[len(got):], got[len(want):]))}"
        f" -- the folder was composed by another tree")
    return PlanContext(read=read, door=door, spans=tuple(sorted(read.plan.figurations, key=lambda f: f.start_bar)),
                       family=family)
