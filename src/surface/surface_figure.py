"""The head-derived right hand: the `figure_cells` rhythm and the `sequence_head` deployment
(surface_algebra.md S4.2-S4.3; scarlatti_genre.md S2.7, S4 G3).

Both read the piece's FIGURE PLAN (`FigurationSpec.figure_plan`, drawn by `planner.figure_plan` from the measured
table), indexed by the absolute bar. `figure_cells` gives each span bar its planned rhythm cell. `sequence_head` sings
the head -- the subject generator's Kopfmotiv, carried on the GaitVariant (D020) -- through the plan's roles with
`melody_fill.fill_line`, from GOALS that are the gait's own arch anchors (`gait_span._melodic_anchors`: the chord tone
nearest the bar's seated root plus the seed's arch, A007), and walks the span's last bar to the DEPARTURE the
dispatch hands it (the first lead pitch of the cadence that follows). Each asserts what it reads; none defaults a
missing draw (#0372: a default head is a fallback).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import AriosoPlan, FigurationSpec, GaitVariant, HarmonicGrid
from common.domain_figure_plan import FigurePlan
from gait.gait_span import _melodic_anchors
from register.melody_skeleton import GoalNote
from register.skeleton import key_pos_midi
from surface.melody_fill import fill_line
from theory.gestures import GestureSeed

from surface.surface_types import RawNote, SurfaceFrame


def _plan(*, span: FigurationSpec, family: str) -> FigurePlan:
    plan: FigurePlan | None = span.figure_plan
    assert plan is not None, (
        f"the {family} reads the piece's figure plan (spec.figure_plan) and the planner drew none for the span at bar "
        f"{span.start_bar}: the periodic Form draws it when the genre's surface names this primitive "
        f"(planner.figure_plan) -- fix the planner, never default the plan")
    assert span.start_bar - 1 + span.bars <= len(plan.roles), (
        f"the figure plan covers {len(plan.roles)} bars, the span at bar {span.start_bar} runs {span.bars}")
    return plan


def figure_cells(
    *, span: FigurationSpec, frame: SurfaceFrame, metre: tuple[int, int], bl: Fraction,
    plan: AriosoPlan | None = None,
) -> list[list[Fraction]]:
    """Each span bar's planned right-hand cell, asserted to fill the bar. `plan` (the AriosoPlan) is not read."""
    fp: FigurePlan = _plan(span=span, family="figure_cells rhythm")
    out: list[list[Fraction]] = []
    for i in range(span.bars):
        cell: tuple[Fraction, ...] = fp.cells[span.start_bar - 1 + i]
        assert sum(cell, Fraction(0)) == bl, (
            f"figure cell {cell} at bar {span.start_bar + i} does not fill the bar ({bl}): the plan was drawn for "
            f"another metre than {metre}")
        out.append(list(cell))
    return out


def _goals(*, frame: SurfaceFrame, variant: GaitVariant, n: int) -> list[GoalNote]:
    """The gait's arch anchors as goal notes, one per span bar."""
    mf = frame.melody_frame
    bar_pm = [key_pos_midi(key=k) for k in mf.local_keys]
    pos, midi = _melodic_anchors(n=n, mel_base=list(mf.mel_base), bar_pm=bar_pm, variant=variant)
    return [GoalNote(bar=i, pos=p, midi=m) for i, (p, m) in enumerate(zip(pos, midi))]


def sequence_head(
    *, cell: GestureSeed | None, frame: SurfaceFrame, rhythm: list[list[Fraction]], grid: HarmonicGrid,
    span: FigurationSpec, plan: AriosoPlan | None, metre: tuple[int, int], departure: int | None = None,
) -> list[RawNote]:
    """The head-derived line over the span (module docstring). REQUIRES the head and the figure plan."""
    assert cell is not None, (
        "sequence_head SINGS a head and the span's GaitVariant names none, so the planner drew no head. The periodic "
        "Form draws it from the subject generator when the genre's surface deployment sings one (D020); never a "
        "default head, which is a fallback (#0372)")
    fp: FigurePlan = _plan(span=span, family="sequence_head deployment")
    variant: GaitVariant | None = span.gait_variant
    assert variant is not None, "sequence_head reads the arch (peak_fraction, peak_steps) off the span's GaitVariant"
    lo: int = span.start_bar - 1
    raw = fill_line(
        head=cell, goals=_goals(frame=frame, variant=variant, n=span.bars), rhythm=rhythm, span=span,
        frame=frame.melody_frame, roles=fp.roles[lo:lo + span.bars], shifts=fp.shifts[lo:lo + span.bars],
        departure=departure, arpeggios=fp.arpeggios[lo:lo + span.bars], two_tunes=fp.two_tunes[lo:lo + span.bars])
    return [(r.onset, r.duration, r.midi, r.degree) for r in raw]
