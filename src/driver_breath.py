"""The driver's two breath-report stages, split out of ``driver_pipeline`` (M008 size): the PLANNED runner per bar
and the breath report's one trace line (BR design S7.3, docs/Tier4_Specs/breath_report.md).

``runner_by_bar`` is the texture-seated runner each bar's span plans (S1.0 C18, RQ5) -- the voice the repetition
warning and the breath report read, never the piece's highest voice. ``trace_breath_report`` measures how long the
motion runs unbroken, in seconds at the BRIEF's tempo -- the one clock, never the playback ``tempo`` -- and whether
every planned phrase breath interrupts it. Beside the gate, never gating (report mode): one .trace line (D003).
"""
from checker.breath_report import breath_report_line, measure_breath, surface_of
from common.domain import FormalPlan, Note, ResolvedBrief


def runner_by_bar(*, plan: FormalPlan, brief: ResolvedBrief) -> dict[int, int] | None:
    """Bar -> the runner each span's planned texture seats (S1.0 C18); None for a genre with no texture
    preset. A spun-path Form stamps every span (planner.texture_plan), so a span without one is refused.
    Keyed on the brief's texture preset, never on "has figurations" -- the canon Forms carry figurations and no
    texture."""
    if not brief.texture:
        return None
    assert all(fg.texture is not None for fg in plan.figurations), (
        f"{brief.genre} names texture {brief.texture!r}, but the spans at bars "
        f"{[fg.start_bar for fg in plan.figurations if fg.texture is None]} carry no planned texture: "
        f"planner.texture_plan stamps every span of a spun-path Form")
    return {bar: fg.texture.runner for fg in plan.figurations for bar in range(fg.start_bar, fg.start_bar + fg.bars)}


def trace_breath_report(*, tracer: object, notes: list[Note], brief: ResolvedBrief, plan: FormalPlan,
                        runners: dict[int, int] | None) -> None:
    """Measure the piece's unbroken motion and trace the report's one line (report mode, never gating)."""
    planned = () if plan.breath_plan is None else tuple(
        (b.bar, b.landing, b.barline) for b in plan.breath_plan.breaths)
    tracer.trace_report(breath_report_line(measure_breath(
        surface=surface_of(notes), metre=brief.metre, tempo_bpm=brief.tempo_bpm, runner_by_bar=runners,
        planned=planned)))
