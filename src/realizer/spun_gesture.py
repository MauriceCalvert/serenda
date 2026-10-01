"""The spun render: one spun span EMITTED from its line plan (docs/Tier3_Design/figure_memory.md S6).

A mined head gesture, drawn once per seed in the planner (A005) and carried on the FigurationSpec as a
``GestureCell``, is tiled per chord window in the runner and accompanied by the span's second voice -- the held
support, the moving peer, the suspension, the parallel shadow or the leaping bass. Every one of those notes is
PLANNED before the render: fill 1 writes the runner (`planner.spun_runner_plan`) and fill 2 the principal
(`planner.spun_lines`) into the line-plan door on the span's carrier (`GaitVariant.line_plan`). The render reads
that object and nothing else -- no realised note, no seam carry, no companion seed -- spells the span's parts
jointly (`spell_and_emit`), range-guards them, and states the plan's provenance in the trace
(`realizer.spun_plan_trace`). A span whose principal is TACET (a D.solo, S1.4 B1) sounds its runner alone: its T
seat holds no window.

The geometry the fills plan with stays in the realizer as pure executor-layer note geometry (spun_window, spun_cell,
spun_rosalia, spun_refit, spun_weave, the families' per-onset functions), called at plan time (A009's allowed
direction); the render calls none of it. Determinism (A005): the render is a pure function of the plan.
"""
from common.constants_texture import SEAT_ROLE_TACET
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.domain_line_plan import PlannedWindow, RawNote
from common.range_guard import assert_in_range
from emission.emit import spell_and_emit
from register.span_frame import texture_of
from realizer.spun_plan_trace import plan_lines
from realizer.spun_request import SpunEmit
from tracer import Tracer


def _part_word(scoring: Scoring, voice: int) -> str:
    """The formation's word for the part on *voice* (a part index IS its voice): what the L2s line names the
    figure's part by."""
    assert scoring.formation is not None, (
        "a spun span names its figure's part by the piece's formation, but this scoring carries none; score the "
        "piece from its formation binding (driver_scoring.scoring_from_formation)")
    return scoring.formation.label_of(voice)


def render_spun_span(
    *, spec: FigurationSpec, scoring: Scoring, metre: tuple[int, int], harmonic_grid: HarmonicGrid, label: str,
    tracer: Tracer,
) -> SpunEmit:
    """Emit one spun span from its LINE PLAN (module docstring): each sounding seat's planned windows for the span's
    bars, read from the door on the span's carrier, spelled jointly (`spell_and_emit`) and range-guarded.

    It refuses a span whose carrier holds no door, and a span bar at which a sounding seat holds no window (L031:
    there is no plan-less spun path; the fills assert the door complete, `planner.spun_line_door.assert_filled`). It
    traces the span's `L2s` line under *label*, then builds the S7.5 lines from the windows' provenance; *metre*
    places their addresses."""
    door = None if spec.gait_variant is None else spec.gait_variant.line_plan
    assert door is not None, (
        f"{label} span at bar {spec.start_bar} carries no line plan: fill 1 and fill 2 stamp the door on every "
        f"span's carrier (planner.spun_line_door.stamp_door) before the render, which emits it -- there is no "
        f"plan-less spun path (L031); fix the plan")
    assert spec.spun_cell is not None, f"{label} span at bar {spec.start_bar} carries no cell (A005): fix the planner"
    texture = texture_of(spec=spec)
    bars = range(spec.start_bar, spec.start_bar + spec.bars)
    windows: dict[int, dict[tuple[int, int], PlannedWindow]] = {
        s.part: {key: w for key, w in door.get(s.part, {}).items() if key[0] in bars}
        for s in texture.seats if s.role != SEAT_ROLE_TACET}
    bare = {f"v{part}": missing for part, held in windows.items()
            if (missing := sorted(set(bars) - {bar for bar, _w in held}))}
    assert not bare, (
        f"{label} span at bars {bars.start}-{bars.stop - 1}: a sounding seat has no planned window at bars {bare} -- "
        f"the fills plan every chord window of every sounding seat; fix the plan, never render a bar it left empty")
    raw: dict[int, list[RawNote]] = {part: [] for part in dict.fromkeys(
        (texture.runner, texture.principal, *(s.part for s in texture.seats)))}
    for part, held in windows.items():
        raw[part].extend(note for key in sorted(held) for note in held[key].notes)
    tracer.trace_decision(
        f"L2s {label} bars {bars.start}-{bars.stop - 1} in {spec.from_key}: cell {spec.spun_cell.intervals} "
        f"({_part_word(scoring, texture.runner)}-led figure v{texture.runner} "
        + (f"alone (v{texture.principal} tacet))" if texture.runner_alone else f"over v{texture.principal})"))
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(notes=notes, scoring=scoring, where=f"{label} bars {bars.start}-{bars.stop - 1}")
    return SpunEmit(notes=tuple(notes), lines=plan_lines(windows=windows, metre=metre))
