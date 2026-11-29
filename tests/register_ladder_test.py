"""The co-selection ladder (register_authority_specs.md S4.4b): it re-solves from a mutated DP
input (never edits in place), the walk-only script never hands it an apex overshoot (the DP
refuses the seat where it is chosen, prelude_voices.md S1.0 C29), and a committed-subject
(imitative) path that exhausts the rungs refuses with a named L030, while a figuration path
returns a best-effort placement. Rung 2 breathes at every span boundary but a voiceless TACET node's
(prelude_voices.md S10 S1.4 B3), which seats nobody to breathe.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_register import RegisterEvent, RegisterScript
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan, a_seat_targets, a_textured, a_per_voice_reach
from common.testing.scoring_builders import a_keyboard_scoring
from planner import register_driver_step, register_script_solve
from planner.figure_register_trajectory import stamp_figure_register
from planner.register_driver_step import run_register_plan
from planner.register_frame_draw import draw_frame
from planner.register_events import classify_events
from planner.register_ladder import _rung_breath, apply_ladder
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import reach_bounds_by_voice
from planner.register_frame_load import load_register_frame
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import tacet_nodes
from planner.register_script_solve import solve_register_script
from tests.runner_door_fixture import with_runner_door
from planner.plan_invariants_register import validate_register_plan
from tracer import NULL_TRACER

# A seam bound that is TIGHT on a continuation (every walk seam violates it) but LOOSE on an entry:
# so rung 1 (trim) cannot clear the residual and rung 2 (breath -> the seams become entries) can.
_TIGHT_CONTINUATION = {"continuation": 1, "entry": 99, "sequence_walk": 1, "exchange": 1,
                       "gather": 99}


class _CapturingTracer:
    """Records the ladder's per-rung line so a test can assert WHICH rung resolved (the ladder's
    only observability of a rung firing). The ladder emits them through `trace_register` (the
    persistent buffer that survives tree mode, #0342), not `trace_decision`."""

    def __init__(self) -> None:
        self.decisions: list[str] = []

    def trace_register(self, lines: list[str]) -> None:
        self.decisions.extend(lines)

_METRE = (2, 4)
_BL = Fraction(1, 2)                                                  # the bar of _METRE
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(_Q,) * 5)     # a taller cell -> apex risk
_DEG_PC_C = {1: 0, 4: 5, 5: 7}                                        # C-major degree -> root pc


def _grid(total_bars):
    """A minimal per-bar grid in C over the fig progression (1,4,5,1) tiled -- the per-bar DP
    (register_script_costs S13.7) reads each bar's own chord root, so it needs real slots."""
    prog = (1, 4, 5, 1)
    slots = tuple(
        HarmonicSlot(start=(b - 1) * _BL, end=b * _BL, local_key="C", function="T", numeral="I",
                     root_pc=_DEG_PC_C[prog[(b - 1) % 4]], chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(1, total_bars + 1))
    return HarmonicGrid(slots=slots)


def _fig(start_bar, develop=None):
    return FigurationSpec(start_bar=start_bar, bars=4, from_key="C",
                          progression=(1, 4, 5, 1), spun_cell=_CELL, spun_develop=develop, lead_part=0)


def _figs(*, grid, scoring, total_bars):
    """A plain span and a DEVELOP span, each carrying the figure's register trajectory as the model's
    build_spans stamps it before the register plan (`stamp_figure_register`), and fill 1's door planning the
    runner at it (`tests.runner_door_fixture`): the plan seats the walk against the door's planned root
    (`register_principal_clearance.runner_roots`; figure_memory.md S3.4), and a develop span without a trajectory
    is refused at the seat (its lift is planned, `DEVELOP_HOME_LIFT`). Both carry the planned texture too
    (`a_textured`): the events read it where the two spans meet (S1.4 B2)."""
    spans, _seats = stamp_figure_register(figurations=[a_textured(spec=f, scoring=scoring)
                                                       for f in (_fig(1), _fig(5, develop="descend"))],
                                          harmonic_grid=grid, scoring=scoring, metre=_METRE, total_bars=total_bars,
                                          seat_targets=a_seat_targets())
    return with_runner_door(figurations=spans, grid=grid, bar_length=_BL, scoring=scoring)


def _setup(seed, total_bars):
    scoring = a_keyboard_scoring()
    grid = _grid(total_bars)
    figs = _figs(grid=grid, scoring=scoring, total_bars=total_bars)
    frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=total_bars, seed=seed)
    events = classify_events(figurations=figs, entries=[], episodes=[], grid=grid,
                             total_bars=total_bars, bar_length=_BL)
    m4 = reach_bounds_by_voice(artefact=load_register_frame(slice_name="preludes"), scoring=scoring)
    return scoring, figs, frame, events, m4, grid


def check_ladder_returns_a_fresh_resolve_not_an_in_place_patch() -> None:
    scoring, figs, frame, events, m4, grid = _setup(seed=3, total_bars=8)
    original = solve_register_script(frame=frame, events=events, figurations=figs, entries=[],
                                     episodes=[], grid=grid, scoring=scoring,
                                     total_bars=8, bar_length=_BL)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=grid, scoring=scoring, total_bars=8,
                            bar_length=_BL, m4_bounds=m4, violations=("forced",))
    # a valid script from the mutated (rung-trimmed) input -- every window is a legal seat,
    # and it is a fresh RegisterScript object (not the original patched)
    assert laddered is not original
    assert all(w is None or w.lo <= w.target <= w.hi
               for windows in laddered.bars.values() for w in windows)


def check_walk_only_script_never_tops_the_apex() -> None:
    # S13.7: the DP scripts ONLY the walk voice, and the figure keeps its trajectory; the walk's own
    # seat is refused where its window passes the frame apex (S1.0 C29, `register_apex_seat_test`),
    # so no rung is left an apex_supremacy residual to clear.
    scoring, figs, frame, events, m4, grid = _setup(seed=3, total_bars=8)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=grid, scoring=scoring, total_bars=8,
                            bar_length=_BL, m4_bounds=m4, violations=("forced",))
    from planner.register_ledger_build import build_seam_ledger
    ledger = build_seam_ledger(figurations=[], grid=None, script=laddered, events=events, frame=frame, scoring=scoring,
                               m4_bounds=m4, bar_length=_BL)
    residual = validate_register_plan(ledger=ledger, script=laddered, frame=frame, scoring=scoring,
                                      bar_length=_BL, report_only=True)
    assert not any("apex_supremacy" in v for v in residual)


def check_rung_2_breath_resolves_what_rung_1_cannot() -> None:
    """Per-rung transition fixture (S4.4b, #0338 item 1): under a bound that is tight on a
    continuation but loose on an entry, rung 1 (trim the extreme candidate) leaves residual
    violations and rung 2 (each seam becomes an `entry` event, carriage `breath`, taking the looser
    bound; no rest is written -- not the phrase breath) clears them. The returned script carries the
    inserted entry events."""
    scoring, figs, frame, events, _m4, grid = _setup(seed=3, total_bars=8)
    tracer = _CapturingTracer()
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=grid, scoring=scoring, total_bars=8, bar_length=_BL,
                            m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), violations=("forced",), tracer=tracer)
    rung1 = next(d for d in tracer.decisions if "rung 1:" in d)
    rung2 = next(d for d in tracer.decisions if "rung 2:" in d)
    assert not rung1.endswith("0 residual violations"), rung1     # rung 1 could not clear it
    assert rung2.endswith("0 residual violations"), rung2         # rung 2 did
    assert len(laddered.events) > len(events)                     # entry events inserted into the chain


def check_rung_2_takes_no_breath_at_a_tacet_node() -> None:
    """S1.4 B3: a walk bar, a voiceless tacet node, a walk bar -- rung 2 relaxes the walk's boundary after the node
    into an entry and none at the node itself (reading `voices[0]` there was an IndexError), and leaves the spans as
    they are."""
    walk = DPSpan(bars=(1,), voices=(1,), candidates={1: (48,)}, home_seat={1: 48}, window={1: {48: (45, 51)}})
    (tacet,) = tacet_nodes(fg=a_figuration_spec(start_bar=2, bars=1))
    after = replace(walk, bars=(3,))
    spans, events = _rung_breath(spans=(walk, tacet, after), events=(), bar_length=_BL)
    assert spans == (walk, tacet, after)
    assert [(e.kind, e.onset, dict(e.carriage)) for e in events] == [("entry", 2 * _BL, {1: ("breath", "breath")})]


def check_rung_3_exchange_drop_resolves_what_rungs_1_and_2_cannot() -> None:
    """Per-rung transition fixture (S4.4b, #0338 item 1): rung 3 (re-schedule/drop the exchange).
    An interior `exchange` seam under a bound that is tight on a continuation AND on an exchange but
    loose on an entry: rung 1 (trim) cannot clear the continuation jumps; rung 2 (breath) converts
    every per-bar seam to a loose entry EXCEPT the exchange bar -- the exchange event sorts before
    the co-onset breath (`events + breaths`, stable sort) so `_seam_type` keeps it typed `exchange`
    (bound 1); only rung 3 (drop the exchange event) leaves an entry seam there and clears it."""
    scoring, figs, frame, _events, _m4, grid = _setup(seed=3, total_bars=8)
    exchange = RegisterEvent(kind="exchange", onset=Fraction(1),          # bar 3 (interior, walk moves 41->43)
                             carriage={0: ("a", "b"), 1: ("b", "a")})
    tracer = _CapturingTracer()
    laddered = apply_ladder(frame=frame, events=(exchange,), figurations=figs, entries=[],
                            episodes=[], grid=grid, scoring=scoring, total_bars=8, bar_length=_BL,
                            m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), violations=("forced",), tracer=tracer)
    rung1 = next(d for d in tracer.decisions if "rung 1:" in d)
    rung2 = next(d for d in tracer.decisions if "rung 2:" in d)
    rung3 = next(d for d in tracer.decisions if "rung 3:" in d)
    assert not rung1.endswith("0 residual violations"), rung1          # trim cannot clear it
    assert not rung2.endswith("0 residual violations"), rung2          # breath cannot clear the exchange seam
    assert rung3.endswith("0 residual violations"), rung3              # dropping the exchange did
    assert all(e.kind != "exchange" for e in laddered.events)         # the exchange was re-scheduled out


def check_gate_uses_the_ladders_returned_event_chain_not_the_pre_ladder_events() -> None:
    """#0337: rung 2 mutates the event chain (inserts breath entries), so the returned script
    carries a DIFFERENT chain than the pre-ladder events. Gating the returned script against the
    pre-ladder events re-judges the very seams the breath excused (violations reappear); gating
    against the script's OWN events (script.events, the fix) is clean -- one chain end to end."""
    scoring, figs, frame, events, _m4, grid = _setup(seed=3, total_bars=8)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=grid, scoring=scoring, total_bars=8, bar_length=_BL,
                            m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), violations=("forced",))
    assert laddered.events != events                              # the chain was mutated

    stale = build_seam_ledger(figurations=[], grid=None, script=laddered, events=events, frame=frame, scoring=scoring,
                              m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), bar_length=_BL)
    fresh = build_seam_ledger(figurations=[], grid=None, script=laddered, events=laddered.events, frame=frame, scoring=scoring,
                              m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), bar_length=_BL)
    stale_v = validate_register_plan(ledger=stale, script=laddered, frame=frame, scoring=scoring,
                                     bar_length=_BL, report_only=True)
    fresh_v = validate_register_plan(ledger=fresh, script=laddered, frame=frame, scoring=scoring,
                                     bar_length=_BL, report_only=True)
    assert stale_v, "the pre-ladder chain should re-judge the breath-excused seams as violations"
    assert not fresh_v, "the returned chain (script.events) proves clean -- the gate must use it"


def check_run_register_plan_gates_the_post_ladder_chain_not_the_pre_ladder_events(monkeypatch) -> None:
    """#0337 fix-guard at the driver: with a bound tight enough to fire the ladder to rung 2,
    run_register_plan must gate the returned (breath-mutated) script against ITS OWN events.
    The OLD code rebuilt the gating ledger from the pre-ladder events and re-judged the excused
    seams; on the figuration path the gate raises (report_only=False), so the OLD code threw here.
    reach_bounds is monkeypatched to the tight bound to make the (latent) ladder fire."""
    monkeypatch.setattr(register_driver_step, "reach_bounds_by_voice",
                        lambda **_kwargs: a_per_voice_reach(_TIGHT_CONTINUATION))
    # 4b1d4d6a4 (2026-11-23) binds the measured reach onto the DP's edges, so a tight bound is now refused upstream
    # and the ladder is latent on the live path. Unbind the edge hook here to keep the ladder reachable: this guard
    # is about WHICH chain the driver gates once a rung has mutated it, not about who enforces reach.
    monkeypatch.setattr(register_script_solve, "bind_reach_edges", lambda *, spans, **_kwargs: spans)
    grid = _grid(8)
    figs = _figs(grid=grid, scoring=a_keyboard_scoring(), total_bars=8)
    brief = replace(a_brief(seed=3, home_key="C"), register_slice="preludes")
    plan = replace(a_plan(genre="prelude", total_bars=8, bar_length=_BL, figurations=figs, entries=[],
                          episodes=[], cadences=[], harmonic_grid=grid),
                   register_frame=draw_frame(scoring=a_keyboard_scoring(), slice_name="preludes", total_bars=8, seed=3))
    result = run_register_plan(plan=plan, scoring=a_keyboard_scoring(), brief=brief, tracer=NULL_TRACER)
    assert result is not None                                     # gated clean, no throw
    assert len(result.script.events) > 1                          # the ladder did fire (breaths in)


def check_run_register_plan_gates_red_when_the_figuration_plan_cannot_be_proved(monkeypatch) -> None:
    """Q1 must-reject (operator ruling 2026-08-27, register_driver_step.py:73): the figuration path
    is the SCRIPT regime and GATES -- a walk seam it cannot prove even AFTER the ladder REFUSES at
    plan time (`validate_register_plan` report_only=not bool(plan.figurations) -> False -> raises).
    The paired clean-pass test proves the gate lets a laddered-clean plan through; this proves the
    RED. Forced with an impossible bound (every reach bound 0, so any per-bar walk move violates and
    no rung -- trim, breath, exchange-drop, walk-narrow -- can clear it)."""
    monkeypatch.setattr(register_driver_step, "reach_bounds_by_voice",
                        lambda **_kwargs: a_per_voice_reach({"continuation": 0, "entry": 0, "sequence_walk": 0,
                                          "exchange": 0, "gather": 0}))
    grid = _grid(8)
    figs = _figs(grid=grid, scoring=a_keyboard_scoring(), total_bars=8)
    brief = replace(a_brief(seed=3, home_key="C"), register_slice="preludes")
    plan = replace(a_plan(genre="prelude", total_bars=8, bar_length=_BL, figurations=figs, entries=[],
                          episodes=[], cadences=[], harmonic_grid=grid),
                   register_frame=draw_frame(scoring=a_keyboard_scoring(), slice_name="preludes", total_bars=8, seed=3))
    # Since 4b1d4d6a4 (2026-11-23) the DP itself enforces the measured reach on every edge, so an impossible bound
    # is refused at plan time by the DP ("no admissible transition"), upstream of the validate gate that said
    # "not provable". The L030 contract this pins -- the figuration path REFUSES, never seats outside the bound --
    # is unchanged; only the refusing layer moved.
    with pytest.raises(AssertionError, match="no admissible transition"):
        run_register_plan(plan=plan, scoring=a_keyboard_scoring(), brief=brief, tracer=NULL_TRACER)


def check_a_fired_ladder_trace_survives_a_tree_mode_serialise(monkeypatch) -> None:
    """#0342: the live ladder path (the device_schedule prelude) traces as a TREE, and tree mode
    discards `_lines` at serialise. A rung firing logged to `_lines` (trace_decision) would vanish
    from the only trace that carries it, defeating the S4.4b rate-review. Routed through
    `trace_register` (the persistent buffer emitted in BOTH modes) it survives. Falsifiable both
    ways: a `_lines` line does NOT survive the same serialise (proving the discard is real), while
    the ladder's R4 line does."""
    import tracer_pipeline
    from tracer_pipeline import PipelineTracer
    from tracer_tree import TraceNode

    monkeypatch.setattr(tracer_pipeline, "TRACE_ENABLED", True)    # auto-restored (no L001 try)
    scoring, figs, frame, events, _m4, grid = _setup(seed=3, total_bars=8)
    tracer = PipelineTracer()
    tracer.trace_tree(TraceNode(label="D root"), legend="")       # open tree mode -> _lines discarded
    tracer.trace_decision("L9 ephemeral _lines marker")          # a plain decision -> _lines
    apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                 grid=grid, scoring=scoring, total_bars=8, bar_length=_BL,
                 m4_bounds=a_per_voice_reach(_TIGHT_CONTINUATION), violations=("forced",), tracer=tracer)
    output = tracer.get_output()

    assert "R4 Ladder rung" in output, (
        "the fired ladder's rung line was discarded by the tree-mode serialise (#0342)")
    assert "L9 ephemeral _lines marker" not in output, (
        "a _lines line must NOT survive tree mode -- else the fixture does not prove the discard")


def check_committed_path_refuses_with_l030_when_rungs_exhaust() -> None:
    # an imitative (entries) chain with an impossible frame: an apex below the compass floor makes
    # every placement top it, so the rungs exhaust and a committed subject refuses (L030).
    from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
    from common.testing.dto_builders import a_pair
    from tests.register_events_test import _entry
    scoring = a_keyboard_scoring()
    frame = RegisterFrame(home={v: HomeBand(70.0 if v == 0 else 54.0, 3) for v in (0, 1)},
                          shape={v: "early_corridor" for v in (0, 1)}, opening={v: 0 for v in (0, 1)},
                          apex=ApexSpan(1, 8, {v: 30 for v in (0, 1)}),   # apex below every seat
                          gather=GatherSpec(3, {v: 60 for v in (0, 1)}), home_shift=None)
    with pytest.raises(AssertionError, match="L030"):
        apply_ladder(frame=frame, events=(), figurations=[], entries=[_entry()], episodes=[],
                     grid=HarmonicGrid(slots=()), scoring=scoring, total_bars=8, bar_length=_BL,
                     m4_bounds=a_per_voice_reach({"continuation": 13, "entry": 24, "sequence_walk": 10,
                                "exchange": 13, "gather": 14}), violations=("forced",),
                     pair=a_pair())


def check_figuration_path_returns_best_effort_when_rungs_exhaust() -> None:
    """The rung-5 terminal SPLIT (S4.4b, #0338 item 1): where a committed (imitative) chain REFUSES
    with L030 once the rungs exhaust (test above), the FIGURATION path -- no entries -- returns a
    BEST-EFFORT placement instead (the cell reject is a draw concern, not a plan-time refusal). An
    impossible bound (every reach bound 0) exhausts all four rungs; `apply_ladder` returns a
    RegisterScript, never raises."""
    scoring, figs, frame, events, _m4, grid = _setup(seed=3, total_bars=8)
    zero = {"continuation": 0, "entry": 0, "sequence_walk": 0, "exchange": 0, "gather": 0}
    script = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                          grid=grid, scoring=scoring, total_bars=8, bar_length=_BL,
                          m4_bounds=a_per_voice_reach(zero), violations=("forced",))
    assert isinstance(script, RegisterScript)
    assert script.bars                                   # a real placement chain, not empty
