"""The SCENE a span's grip search reads (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.5-S6.6): the two lines
as they will be spelled, the planned grip onsets on them, and each hand's reach.

The lines are spelled by `emission.emit.spelled_lines` on exactly the input `spell_and_emit` will receive (a copy of
the lead and the accompaniment), so every preview is the pitch the emission will sound (S6.6 item 5). A planned onset
is a line note with exactly the planned onset and cell value: a disagreement between the plan and the line is a
planner/deployment fault, named here, never repaired.
"""
from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, Note, Scoring
from common.domain_figure_plan import FigurePlan
from emission.emit import spelled_lines
from emission.grip_emit import line_attacks
from playability.playability_part_reach import part_reaches
from playability.playability_reach_model import ActuatorReach
from common.ticks import time_ticks

from surface.surface_types import RawNote, RawVoices, SurfaceFrame


@dataclass(frozen=True)
class Planned:
    """One planned grip onset: its part (voice), whether it is the upper hand, its line note's index in that part's
    line, the span-relative bar, the right hand's passage class ("" for the left hand) and the left hand's planned
    target and keep uniforms (`GripPlan.lower_u`, `lower_keep`; None for the right hand)."""
    voice: int
    upper: bool
    idx: int
    bar: int
    cls: str
    u: float | None = None
    keep: float | None = None


@dataclass(frozen=True)
class GripScene:
    """A span's lines (spelled Notes and their naturals, per voice), the line attacks the window mode reads, the planned
    onsets in time order, each part's hand, the next RH pitch after the span (or None) and the frame's grid."""
    lines: dict[int, list[Note]]
    naturals: dict[int, list[int]]
    attacks: list[tuple[Fraction, int, int]]
    planned: tuple[Planned, ...]
    hands: dict[int, ActuatorReach]
    upper_voice: int
    lower_voice: int
    departure: int | None
    frame: SurfaceFrame
    grid: HarmonicGrid

    def span(self, voice: int, idx: int) -> tuple[int, int]:
        """The line note's [onset, end) in raw ticks."""
        n: Note = self.lines[voice][idx]
        return n.onset.ticks, n.onset.ticks + n.duration.ticks

    def sounding_during(self, voice: int, lo: int, hi: int) -> list[int]:
        """Indices of *voice*'s line notes sounding at some instant of [lo, hi) (raw ticks)."""
        starts: list[int] = [n.onset.ticks for n in self.lines[voice]]
        first: int = max(bisect_left(starts, lo) - 1, 0)
        return [i for i in range(first, len(starts)) if starts[i] < hi and self.span(voice, i)[1] > lo]


def _planned_hand(*, voice: int, upper: bool, plan: FigurePlan, span, frame: SurfaceFrame, line: list[Note],
                  ) -> list[Planned]:
    grips = plan.grips
    cells, gripped = (plan.cells, grips.upper) if upper else (plan.lower_cells, grips.lower)
    at: dict[int, int] = {n.onset.ticks: i for i, n in enumerate(line)}
    out: list[Planned] = []
    for i in range(span.bars):
        b: int = span.start_bar - 1 + i
        bar_start: Fraction = (frame.melody_frame.start_bar - 1 + i) * frame.melody_frame.bar_length
        for j, k in enumerate(gripped[b]):
            onset: Fraction = bar_start + sum(cells[b][:k], Fraction(0))
            idx: int | None = at.get(time_ticks(onset))
            assert idx is not None and line[idx].duration == cells[b][k], (
                f"grip planned on voice {voice} at {onset} (bar {b + 1}, cell {cells[b]} index {k}) but the line note "
                f"there is {line[idx] if idx is not None else None}: the plan and the line disagree -- fix the "
                f"deployment or the plan, never move the grip")
            out.append(Planned(voice=voice, upper=upper, idx=idx, bar=i, cls=grips.upper_class[b] if upper else "",
                               u=None if upper else grips.lower_u[b][j],
                               keep=None if upper else grips.lower_keep[b][j]))
    return out


def grip_scene(*, lead: list[RawNote], lower: RawVoices, span, frame: SurfaceFrame, grid: HarmonicGrid,
               scoring: Scoring, departure: int | None) -> GripScene:
    """The span's scene (module docstring); the plan's grips must exist (a lockstep surface draws them)."""
    plan: FigurePlan | None = span.figure_plan
    assert plan is not None and plan.grips is not None, (
        f"the lockstep grip family needs the planner's grip plan on the span at bar {span.start_bar} "
        f"(FigurePlan.grips, planner.grip_plan) -- the planner drew none; fix the planner, never default a plan")
    assert len(frame.acc_voices) == 1, f"lockstep grips ride two hands, one part each; got {frame.acc_voices}"
    raw: RawVoices = {frame.lead_voice: list(lead), **{v: list(ns) for v, ns in lower.items()}}
    spelled = spelled_lines(raw=raw, harmonic_grid=grid)
    lines: dict[int, list[Note]] = {v: [Note(pitch=p, onset=o, duration=d, voice=v, degree=g)
                                        for (o, d, _n, g), p in zip(items, pitches)] for v, items, pitches in spelled}
    hands: dict[int, ActuatorReach] = {p.voice: p.hand for p in part_reaches(scoring)}
    upper, low = frame.lead_voice, frame.acc_voices[0]
    assert upper in hands and low in hands, (
        f"lockstep grips hold each part to its own keyboard hand; the scoring's per-part reach covers {sorted(hands)}, "
        f"not both of {upper} and {low} -- grip only a keyboard_2 surface")
    planned: list[Planned] = (
        _planned_hand(voice=upper, upper=True, plan=plan, span=span, frame=frame, line=lines[upper])
        + _planned_hand(voice=low, upper=False, plan=plan, span=span, frame=frame, line=lines[low]))
    return GripScene(
        lines=lines, naturals={v: [n for _o, _d, n, _g in items] for v, items, _p in spelled},
        attacks=line_attacks(spelled), hands=hands, upper_voice=upper, lower_voice=low, departure=departure,
        planned=tuple(sorted(planned, key=lambda p: (lines[p.voice][p.idx].onset.ticks, p.voice))),
        frame=frame, grid=grid)
