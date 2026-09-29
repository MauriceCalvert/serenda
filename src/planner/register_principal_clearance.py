"""A1, plan-hard seat clearance between the figuration walk (the principal) and its runner -- wired at S1.3's B1
into `register_script_costs._figuration_bars` on every spun walk bar (prelude_voices.md S10 S1.3 and S4.5
`admissible`; #0264).

The render seats every spun chord window's support among `register.support_seat.support_seats` and re-octaves it
wherever the plan's walk seat does not clear the figure's root by FIGURATION_SUPPORT_CLEARANCE (census (i)'s
`reoctave`). S1.3 moves that decision into the plan: a walk seat that does not clear its runner is INADMISSIBLE where
it is chosen (the C11 `DPSpan.admissible` hook), on EVERY chord window of the bar. The walk's CANDIDATES stay HEAD's
reach-window set (`register_script_costs.voice_candidates`, the span exactly as `_figuration_bars` builds it): the
render's own compass set was measured as the alternative and REJECTED -- it moved walks with no clearance reason on
approved seeds, where the migration is to change mechanism only (S5 (C)); `tools/nvoice_s1_3_reporter.py` keeps it
as a diagnostic. Stated here once, each over the engine's own seat functions (A007), never a restatement of them:

  runner_roots           the runner's (the figure's) root MIDI per spun (bar, window): `figure_seat` over the bar's
                         chord windows, the root `pair_seats` seats -- so the plan and the render judge one figure;
  principal_runner_hook  the A1 hook of one walk bar. At w=0 the node's seat must clear the runner's root; at each
                         later window the seat the render derives from it -- `support_octave` over that window's
                         `support_seats`, aimed at the node's seat, as `register_later_windows` derives it -- must clear
                         that window's runner root. A crossing (a negative gap) fails like a short one. That pick is
                         taken among the CLEARING seats and refuses where there are none, so a w>=1 row fails exactly
                         where the window's `support_seats` hold no clearing seat -- for every node or for none, never
                         derived per node: a split bar whose later window cannot clear refuses at the solve (L030);
  compose_admissible     one hook from several, each node's rows in hook order (C29's apex rows first, then A1's).

A failed row is named `principal_runner v{walk}/v{runner} bar {b} w{w}` (the ledger's pair class,
`PAIR_CLASS_PRINCIPAL_RUNNER`): no per-node numbers, so the solver's empty-span message stays one line per row.
The module imports nothing from `register_script_costs` -- whose `_figuration_bars` is its B1 caller -- so the call
cannot close an import cycle; the hook needs only the node's seat, never the span's candidates.
"""
from collections.abc import Callable, Mapping
from fractions import Fraction

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register_ledger import PAIR_CLASS_PRINCIPAL_RUNNER
from register.chord_window import bar_windows
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import clearance_gap, figure_seat, support_seats

Hook = Callable[[Mapping[int, int]], tuple[str, ...]]   # a DPSpan `admissible` hook: seats -> the rows it fails


def runner_roots(*, spec: FigurationSpec, scoring: Scoring, grid: HarmonicGrid,
                 bar_length: Fraction) -> dict[tuple[int, int], int]:
    """The runner's root MIDI per (bar, window) of spun span *spec*: `figure_seat` over each bar's chord windows,
    the root `pair_seats` seats -- EXACT where the trajectory is stamped (L025: the planner owns the figure's
    octave). The runner is the span's planned texture's (`span_frame.texture_of`)."""
    assert spec.spun_cell is not None, (
        f"runner_roots: the span at bar {spec.start_bar} has no spun cell, so no runner is seated against its walk -- "
        f"A1 binds a spun span's walk alone (S1.3); pass the spun spans only")
    up, down = cell_reach(spec.spun_cell.intervals)
    midi, fig_inst = key_pos_midi(spec.from_key), scoring.assignments[texture_of(spec=spec).runner]
    return {(bar, w): midi(figure_seat(slot=window.slot, spec=spec, bar=bar, frame_key=spec.from_key,
                                       fig_inst=fig_inst, up=up, down=down))
            for bar in range(spec.start_bar, spec.start_bar + spec.bars)
            for w, window in enumerate(bar_windows(bar=bar, bar_length=bar_length, grid=grid))}


def principal_runner_hook(*, spec: FigurationSpec, scoring: Scoring, bar: int, grid: HarmonicGrid,
                          bar_length: Fraction, runners: Mapping[tuple[int, int], int]) -> Hook:
    """The A1 `admissible` hook of spun walk bar *bar* (prelude_voices.md S4.5; #0264, bound 8, R7(b) leaves it
    alone): the `principal_runner` rows one node's seat fails, w=0 first, then each later window's derived seat.
    *runners* is `runner_roots` of the bar's span; a bar it does not cover is refused here, not at the solve. The
    principal, its runner and the side between them are the span's planned texture's (`span_frame.texture_of`)."""
    windows = bar_windows(bar=bar, bar_length=bar_length, grid=grid)
    assert all((bar, w) in runners for w in range(len(windows))), (
        f"principal_runner_hook: bar {bar} has {len(windows)} chord windows and the runner roots cover "
        f"{sorted(k for k in runners if k[0] == bar)} -- pass `runner_roots` of this bar's own spun span")
    texture = texture_of(spec=spec)
    sup_inst = scoring.assignments[texture.principal]
    row = f"{PAIR_CLASS_PRINCIPAL_RUNNER} v{texture.principal}/v{texture.runner} bar {bar} w"

    def clears(seat: int, w: int) -> bool:
        return clearance_gap(seat_midi=seat, fig_root_midi=runners[(bar, w)],
                             fig_is_upper=texture.runner_above) >= FIGURATION_SUPPORT_CLEARANCE

    unclearable = tuple(f"{row}{w}" for w, window in enumerate(windows) if w and not any(
        clears(midi, w) for _octave, midi in support_seats(slot=window.slot, frame_key=spec.from_key,
                                                             sup_inst=sup_inst, bar=bar)))

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        return ((f"{row}0",) if not clears(seats[texture.principal], 0) else ()) + unclearable
    return failed


def compose_admissible(*hooks: Hook) -> Hook:
    """One `admissible` hook from several: a node's failed rows are each hook's, in hook order -- B1 composes C29's
    apex hook first, then A1's, on every spun walk bar. Each hook must return its tuple of rows, as the solver
    requires of one hook (a bool would admit every node it means to refuse)."""
    assert hooks, "compose_admissible: name the hooks to compose -- an empty composition would admit every node"

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        verdicts = [hook(seats) for hook in hooks]
        assert all(isinstance(rows, tuple) for rows in verdicts), (
            f"compose_admissible: the hooks returned {verdicts!r}; each must return the tuple of the rows its node "
            f"fails, () when it passes")
        return tuple(row for rows in verdicts for row in rows)
    return failed
