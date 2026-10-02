"""The co-run's SUCCESSOR, read before its close is chosen (stage A3b's cure of C_17 b16, `output/nvoice_parts/a3b/
design.md` rev 3.5): where the span after a co-run turn is a parallel SHADOW of the same part whose first window holds a
phrase breath's landing, the co-run's last note sets the octave the shadow opens in (its seam shift reads it), and so
whether the shadow's landing at its own seat re-strikes the pitch it just struck -- which BR refuses (L025, L030).

`strikes_again` builds the shadow's first window exactly as fill 2 will (`second_window` over fill 1's runner notes,
at the register's seat, the breath of fill 1's runner window; its part's seed the candidate's last note) and asks the
shadow's own step (`realizer.spun_parallel_probe.landing_strikes_again`). The co-run plan VETOES such a candidate
(`landing`, `planner.spun_corun_plan`), and refuses (L030, naming the fix) only where every candidate is vetoed.
Every other successor -- another family, another part, no breath in its first window -- reads False.

`exit_parallel` asks the same shadow the other question (A3b.2, revision 4.1 N3): whether the co-run closing on a
note makes a D013 across the exit barline -- its last note and the shadow's first against the runner's last before
the barline and first from it (the checker's `is_parallel_perfect_pair`) -- a hard filter on the turn's last onset
(`planner.spun_line_corun.band_candidates`). A shadow whose first onset is a breath role is judged on every member
its role admits: the close is refused only where all of them parallel.
"""
from __future__ import annotations

from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec, FormalPlan, Note, Scoring
from common.domain_line_plan import RawNote
from planner.spun_line_span import Sounded
from realizer.spun_parallel_probe import first_strikes, landing_strikes_again
from realizer.spun_request import SpunWindow
from realizer.spun_window import second_window, span_frame, window_support_seat
from register.chord_window import bar_windows
from register.span_frame import texture_of


def strikes_again(*, after: FigurationSpec | None, part: int, last: RawNote, plan: FormalPlan, scoring: Scoring,
                  metre: tuple[int, int], sounded: Sounded) -> bool:
    """Whether the co-run closing on *last* (part *part*) makes the following shadow's landing re-strike."""
    if not _shadow_after(after=after, part=part):
        return False
    assert after is not None
    if after.gait_variant.line_plan[texture_of(spec=after).runner][(after.start_bar, 0)].breath is None:
        return False
    return landing_strikes_again(_shadow_window(after=after, part=part, last=last, plan=plan, scoring=scoring,
                                                metre=metre, sounded=sounded))


def exit_parallel(*, after: FigurationSpec | None, part: int, last: RawNote, plan: FormalPlan, scoring: Scoring,
                  metre: tuple[int, int], sounded: Sounded) -> bool:
    """Whether the co-run closing on *last* makes a D013 into the following shadow (module docstring)."""
    if not _shadow_after(after=after, part=part):
        return False
    assert after is not None
    runner: int = texture_of(spec=after).runner
    before = [n for (bar, _w), notes in sounded[runner].items() if bar == after.start_bar - 1 for n in notes]
    after_first = min(sounded[runner][(after.start_bar, 0)])
    runner_last = max(before)
    firsts = first_strikes(_shadow_window(after=after, part=part, last=last, plan=plan, scoring=scoring, metre=metre,
                                          sounded=sounded))
    return bool(firsts) and all(is_parallel_perfect_pair(last[2], runner_last[2], first, after_first[2])
                                for first in firsts)


def _shadow_after(*, after: FigurationSpec | None, part: int) -> bool:
    return (after is not None and after.figure_family == FIGURE_FAMILY_PARALLEL
            and texture_of(spec=after).principal == part)


def _shadow_window(*, after: FigurationSpec, part: int, last: RawNote, plan: FormalPlan, scoring: Scoring,
                   metre: tuple[int, int], sounded: Sounded) -> SpunWindow:
    """The shadow's first window exactly as fill 2 builds it, its part's seed *last* (module docstring)."""
    texture, bar = texture_of(spec=after), after.start_bar
    frame = span_frame(spec=after, scoring=scoring, metre=metre, opens_on_root=True)
    chord = bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)[0]
    seed = (Note(pitch=last[2], onset=last[0], duration=last[1], voice=part, degree=last[3]),)
    return second_window(frame=frame, bar=bar, bar_length=plan.bar_length, w=0, window=chord,
                         runner_notes=list(sounded[texture.runner][(bar, 0)]),
                         base_pos=window_support_seat(frame=frame, bar=bar, slot=chord.slot, w=0), tails=((), seed),
                         breath=after.gait_variant.line_plan[texture.runner][(bar, 0)].breath)
