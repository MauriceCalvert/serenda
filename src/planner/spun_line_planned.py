"""The PLANNED successor of a solved span (stage M1w.2): the first notes, per part, of the non-spun span a dialogue span
runs into -- a PEDAL span, or the piece's closing CADENCE -- so the span's close reads them as it reads a known
successor (`planner.spun_line_problem._close`: D013 hard across the seam, the class priced at the seam's grid points,
a melodic tritone and a wide leap charged).

Both successors are pure functions of the plan before fill 2 and read no note of the span before them: a pedal span is
realized by `realizer.realize_span` (its drone from `pedal_midi`, its runner's seat from the grid; the seam carry only
LOGS its seam, `seam_faults`), so it is rendered alone here with an empty carry, as `realize_authored` renders a lone
pedal span; the close is `cadence.cadence_renderer.render_cadence` (retrieved or templated, seated toward the plan's
gather target). Before M1w.2 such a close was OPEN: Q1 found four metric-class members at a pedal span's first bar
(arches 1006, 1011, 1012, 1022) and B_006's 20-semitone bass leap into its cadence.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from cadence.cadence_renderer import render_cadence
from planner.part_home_draw import draw_part_homes
from common.constants_cadence import CADENCE_TEMPLATES_PATH
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, FormalPlan, Note, ResolvedBrief, Scoring
from composition_model.device_schedule_vm_route import resolved_plan
from realizer.realize_span import realize_span
from realizer.seam_carry import empty_carry

# Per part, the MIDI note sounding at the successor's start.
Firsts = Mapping[int, int]


def _firsts(*, notes: Sequence[Note], start: Fraction) -> dict[int, int]:
    """Each voice's note attacked at *start* (its lowest where several are struck together)."""
    out: dict[int, int] = {}
    for note in sorted(notes, key=lambda n: (n.onset, n.pitch)):
        if note.onset == start and note.voice not in out:
            out[note.voice] = note.pitch
    return out


def _successor_notes(*, end: int, nxt: FigurationSpec | None, plan: FormalPlan, scoring: Scoring,
                     brief: ResolvedBrief) -> list[Note] | None:
    """The notes of the non-spun span starting at bar *end*: the adjacent pedal span, or the closing cadence."""
    if nxt is not None and nxt.start_bar == end and nxt.figure_family == FIGURE_FAMILY_PEDAL:
        return list(realize_span(spec=nxt, resolved=resolved_plan(brief=brief, plan=plan), scoring=scoring,
                                 bar_length=plan.bar_length, metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                                 carry=empty_carry(voice_count=plan.voice_count)).notes)
    closing = [c for c in plan.cadences if c.bar - c.bars + 1 == end]
    if nxt is None and closing:
        return render_cadence(spec=closing[-1], metre=brief.metre, templates_path=CADENCE_TEMPLATES_PATH,
                              harmonic_grid=plan.harmonic_grid, scoring=scoring,
                              homes=draw_part_homes(scoring=scoring, seed=brief.seed))
    return None


def planned_successors(*, ordered: Sequence[FigurationSpec], plan: FormalPlan, scoring: Scoring,
                       brief: ResolvedBrief) -> dict[int, Firsts]:
    """By start bar, every dialogue span's planned successor's first notes (module docstring); a span whose
    successor is spun, or absent, has none."""
    out: dict[int, Firsts] = {}
    for k, spec in enumerate(ordered):
        if spec.figure_family != FIGURE_FAMILY_DIALOGUE:
            continue
        end: int = spec.start_bar + spec.bars
        nxt: FigurationSpec | None = ordered[k + 1] if k + 1 < len(ordered) else None
        notes = _successor_notes(end=end, nxt=nxt, plan=plan, scoring=scoring, brief=brief)
        if notes:
            out[spec.start_bar] = _firsts(notes=notes, start=(end - 1) * plan.bar_length)
    return out
