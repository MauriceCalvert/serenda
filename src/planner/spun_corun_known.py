"""The co-run's FIRST NOTE, known before its turn is solved (stage A3b, `output/nvoice_parts/a3b/design.md` S3.3;
A3b.2 revision 4.1): every co-run span opens on a barline, its first onset pinned to the bar's root at the register's
seat (the root pin `BAR_START`), so that note is a pure function of the plan.

- `corun_first_midi`: that note (MIDI);
- `corun_known`: a SOLVED dialogue peer closing into a co-run turn reads it as a known successor
  (`planner.spun_line_problem.Known`; M1w's close, extended; BR overnight ruling, scope of the seam veto, 2026-10-02).
The turn's own inner closes read it too (`planner.spun_corun_fill`).
"""
from __future__ import annotations

from common.constants_figuration import FIGURE_FAMILY_CORUN, FIGURE_FAMILY_DIALOGUE
from common.domain import FigurationSpec, FormalPlan, Scoring
from planner.spun_line_ahead import SEAM_PINNED, SEAM_SWAP
from planner.spun_line_problem import Known
from realizer.spun_window import span_frame, window_support_seat
from register.chord_window import bar_windows
from register.span_frame import texture_of


def corun_first_midi(*, spec: FigurationSpec, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int]) -> int:
    """A co-run span's first note (MIDI): its first window's root at the register's seat (module docstring)."""
    frame = span_frame(spec=spec, scoring=scoring, metre=metre, opens_on_root=False)
    chord = bar_windows(bar=spec.start_bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)[0]
    return frame.pos_midi(window_support_seat(frame=frame, bar=spec.start_bar, slot=chord.slot, w=0))


def corun_known(*, spec: FigurationSpec, nxt: FigurationSpec | None, plan: FormalPlan, scoring: Scoring,
                metre: tuple[int, int]) -> Known | None:
    """A solved peer's known successor where its next span opens a co-run turn (module docstring), else None."""
    if (spec.figure_family != FIGURE_FAMILY_DIALOGUE or nxt is None or nxt.figure_family != FIGURE_FAMILY_CORUN
            or nxt.start_bar != spec.start_bar + spec.bars):
        return None
    swap: bool = texture_of(spec=nxt).runner == texture_of(spec=spec).principal
    return Known(kind=SEAM_SWAP if swap else SEAM_PINNED,
                 first=corun_first_midi(spec=nxt, plan=plan, scoring=scoring, metre=metre))
