"""The register plan's two REGIMES (operator ruling Q1, 2026-08-27; register_authority.md S9).

The figuration/prelude path is the SCRIPT regime: a renderer reads its windows, so a plan it
cannot prove refuses at plan time (L030). The imitative path is the legacy DARK regime -- no
renderer reads it -- and stays report-only until its own stage. The ladder belongs to the first:
its rungs change the DP's input and its terminal rung throws away the seed, which is a
proportionate answer for a plan that governs notes and an indefensible one for a diagnostic.

MUST REJECT the shape this replaces: an imitative plan carrying one unprovable seam went through
the ladder, whose first rung drops the top candidate from EVERY span, and came back worse -- six
of twelve swept invention seeds refused on a plan nothing reads, every one of them composing
cleanly (#0466).
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest
import yaml

from driver_scoring import GENRES_DIR
from common.domain import HarmonicGrid
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.testing.dto_builders import a_entry_spec, a_pair, a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from planner.register_driver_step import run_register_plan
from planner.register_frame_draw import draw_frame

_BL = Fraction(1)


def _a_register_slice() -> str:
    """A slice some genre declares -- read from the roster, never named in code (M010)."""
    for path in sorted(GENRES_DIR.glob("*.yaml")):
        slice_name = yaml.safe_load(path.read_text(encoding="ascii")).get("register_slice")
        if isinstance(slice_name, dict):    # per-formation map since KB3.5 (data/genres/_readme.md); take the first
            slice_name = next(iter(slice_name.values()), "")
        if slice_name:
            return slice_name
    pytest.skip("no genre in the roster declares a register_slice")


# A subject reaching more than an octave above its own root: on the upper hand its only seats
# put its top through the mined apex ceiling, so the plan CANNOT be proved. Without an
# unprovable plan these checks are vacuous -- the ladder never runs either way.
_HIGH_REACHING = a_pair(subject_degrees=[1, 2, 1], subject_pitch_levels=[0, 8, 0],
                        cs1_degrees=[1, 7, 1], cs1_pitch_levels=[0, -1, 0])


def _plan(*, figurations: list, frame: RegisterFrame) -> SimpleNamespace:
    """The plan, carrying the register frame `formal_planner.plan` draws before the spans (S1.0 C8)."""
    return SimpleNamespace(
        figurations=figurations,
        entries=[a_entry_spec(bar=1, entry_bars=2, octaves={0: [4, 4], 1: [3, 3]})],
        episodes=[], harmonic_grid=HarmonicGrid(slots=()), total_bars=8, bar_length=_BL,
        register_frame=frame)


def _run(tracer) -> object:
    brief = SimpleNamespace(canon=None, register_slice=_a_register_slice(), seed=1000, genre="fixture", metre=(4, 4),
                            draws_register_frame=True)
    scoring = a_keyboard_scoring()      # the ledger's order rows are the formation's (keyboard_2's one pair)
    frame = draw_frame(scoring=scoring, slice_name=brief.register_slice, total_bars=8, seed=brief.seed)
    return run_register_plan(plan=_plan(figurations=[], frame=frame), scoring=scoring, brief=brief,
                             tracer=tracer, pair=_HIGH_REACHING)


def check_a_dark_imitative_plan_reports_and_never_refuses() -> None:
    """An imitative chain whose plan cannot be proved still returns a plan, with its violations
    reported. The REFUSAL lives only in `apply_ladder`'s terminal rung, so the check below --
    that no rung runs on this regime -- is what makes a refusal unreachable here; this one pins
    the other half, that the unprovable plan is still produced and still carries its windows."""
    lines: list[str] = []
    result = _run(SimpleNamespace(trace_register=lines.extend,
                                  trace_decision=lambda *_a, **_k: None))
    assert [ln for ln in lines if ln.startswith("R4 Ladder entry")], (
        f"the fixture must produce an UNPROVABLE plan or this check is vacuous: {lines}")
    assert result is not None, "a genre with a register artefact must return a plan"
    assert result.script.bars, "the dark plan must still carry its windows"


def check_the_ladder_is_not_run_for_the_dark_regime() -> None:
    """The regime that reports must not have its plan mutated by rungs meant for the regime that
    gates: the trace shows the entry condition and NO rung line."""
    lines: list[str] = []
    _run(SimpleNamespace(trace_register=lines.extend, trace_decision=lambda *_a, **_k: None))
    assert [ln for ln in lines if ln.startswith("R4 Ladder entry")], (
        f"the fixture must produce an UNPROVABLE plan or this check is vacuous: {lines}")
    assert not [ln for ln in lines if ln.startswith("R4 Ladder rung")], (
        f"a rung fired on the dark regime: {lines}")
    assert [ln for ln in lines if ln.startswith("R1 Register frame [legacy]")], (
        "the dark regime must trace its regime tag as `legacy`")


def check_a_violating_dark_plan_names_what_it_could_not_prove() -> None:
    """The report is the whole point of a dark regime, so it must be legible: the entry line
    NAMES each violation, not merely counts them."""
    from planner.plan_invariants_register import validate_register_plan
    frame = RegisterFrame(home={0: HomeBand(71.6, 2), 1: HomeBand(56.1, 2)},
                          shape={0: "early_corridor", 1: "early_corridor"},
                          opening={0: 0, 1: 0}, apex=ApexSpan(1, 8, {0: 30, 1: 30}),
                          gather=GatherSpec(3, {0: 70, 1: 47}), home_shift=None)
    from planner.register_script_costs_spans import build_dp_spans
    from planner.register_script_solve import assemble_script, solve_placements
    spans = build_dp_spans(frame=frame, figurations=[],
                           entries=[a_entry_spec(octaves={0: [4], 1: [3]})], episodes=[],
                           grid=None, scoring=a_scoring(), bar_length=_BL, pair=a_pair())
    script = assemble_script(spans=spans, chosen=solve_placements(spans), events=(),
                             scoring=a_scoring(), total_bars=8)
    out = validate_register_plan(ledger=(), script=script, frame=frame, scoring=a_scoring(),
                                 bar_length=_BL, report_only=True)
    assert out, "an apex below every seat must be unprovable"
    assert all("seat" in row and "sounds" in row for row in out if "apex" in row), (
        f"an apex row must name the seat and what it sounds: {out}")
