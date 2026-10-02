"""tools/nvoice_s1_4_{plan,reporter}: S1.4's dark reporter -- its landed precondition (checked before any chain is
built, and in `main` before any census artefact is read), the T bars read off the textures against the owner
schedule's solo turns, the S14 chain (HEAD's with each T walk bar a production tacet node) and the GAPLESS
diagnostic, HEAD's presence faults as the rule's falsifier, a solve that never swallows an exception, the walk run
(along the chain, across a cadence) and the move classes, the ladder entry, the gather, the close's floors and its
final's floor-walk flag, its census (iii) and census (i) cross-checks and its totals, and one real solo plan, refused
now that S1.4 has landed.

Hand-built inputs throughout, except the smoke test. The fixture piece is eight bars: a span on bars 1-2 walking v0, a
span on bars 3-4 walking v1, a D.solo span on bars 5-6 resting v1 -- its T seat built directly as `(T, principal,
rest, solo)`, the form S1.4 B1 gives it, so these fixtures outlive B1 unedited -- and the close on bars 7-8. The
plan layer's checks that run its solves stand in the pre-B3 register step (`assert_presence` unbound), as the S1.3
reporter's tests stand in the pre-S1.3 builder. The smoke test plans ONE solo seed of the census registration's
referent genre (both read from the staged census, never named: M010); before B3 it asserted the plan's SHAPE (HEAD's
re-solve the plan's, every T bar TACET in S14, S14 keeping presence), and since B3 landed it asserts the landed
refusal (the S1.3 precedent) -- on a real solo plan that production planned whole, `assert_presence` included, which
is the landed check that matters. It never reads a measured number, and never the staged census (iii) (E008): that
comparison is the reporter's output, and its MISMATCH paths are fixtured here. The CLI shell (the arguments, the
population, the approved plans, the staging) is the shared one's, held by `nvoice_reporter_shell_test`. Falsifiers
(E007): the register step asserting presence ("S1.4 has landed", before any chain is built and before `main` reads a
census artefact), T bars that are not the solo turns, a chain whose span on a T bar is not its one-bar T walk, a plan
with no T seat whose variants are not HEAD's own chain, HEAD presence other than the T walk, an exception inside a
solve, a block whose first bar starts no span, a stamped floor that is not HEAD's, a census (iii) or census (i) that
disagrees -- a re-entry read off census (iii)'s after-side cause, never its before-first `reentry_null` -- a
malformed or duplicated census row, and a census (i) disagreeing with its own pool are each REFUSED or reported as a
mismatch.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_4_plan as plan_layer  # noqa: E402
import nvoice_s1_4_reporter as reporter  # noqa: E402
import plan_census_ladder as ladder  # noqa: E402
import plan_census_seats as seats  # noqa: E402
import plan_census_solo as solo  # noqa: E402
from nvoice_plan_read import DONE, PlanRead, Refusal, plan_read  # noqa: E402
from cadence.cadence_line_sources import row_source  # noqa: E402
from common.constants_cadence import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_LANDING_FRAME  # noqa: E402
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE  # noqa: E402
from common.constants_texture import PRINCIPAL_BY_FAMILY, SEAT_MATERIAL_REST  # noqa: E402
from common.domain import FigurationSpec, FormalPlan, GestureCell  # noqa: E402
from common.domain_cadence import RetrievedFinal  # noqa: E402
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterEvent,  # noqa: E402
                                    RegisterFrame, RegisterScript)
from common.domain_span_texture import SeatRole, SpanTexture  # noqa: E402
from common.domain_owner_schedule import of_bars  # noqa: E402
from common.testing.dto_builders import (a_brief, a_cadence_spec, a_figuration_spec, a_plan, a_scoring,  # noqa: E402
                                         a_seat_targets)
from register.span_frame import seat_target  # noqa: E402
from tests.formed_scoring import formed  # noqa: E402
from planner.register_presence import PresenceFault, presence_faults  # noqa: E402
from planner.register_script_costs import DPSpan  # noqa: E402
from planner.register_script_costs_spans import tacet_nodes  # noqa: E402

GENRE = "fixture_genre"
SLICE = "fixture_slice"
CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
HEAD, S14, GAPLESS = plan_layer.HEAD, plan_layer.S14, plan_layer.GAPLESS


def _w(target: int) -> BarWindow:
    return BarWindow(target=target, lo=target - 3, hi=target + 4)


def _span(*, start: int, runner: int, principal: int, tacet: bool = False, spun: bool = False) -> FigurationSpec:
    """A two-bar span: *runner* on the figure, *principal* the peer -- or, *tacet*, resting as a D.solo's does. The
    runner sits above its principal when it is the lower part index: the side `Formation.partner_side` gives a
    two-part keyboard, whose body order is its part order."""
    cause, targets, above = "solo" if tacet else "spin", a_seat_targets(), runner < principal
    seats_ = (SeatRole(part=runner, role="R", klass="runner", material="figure", cause=cause,
                       target=seat_target(seats=targets, part=runner, above_runner=False)),
              SeatRole(part=principal, role="T" if tacet else "C", klass="principal",
                       material=SEAT_MATERIAL_REST if tacet else "peer", cause=cause,
                       target=seat_target(seats=targets, part=principal, above_runner=not above)))
    texture = SpanTexture(seats=tuple(sorted(seats_, key=lambda seat: seat.part)),
                          principal_family=FIGURE_FAMILY_DIALOGUE,
                          strike_rule=PRINCIPAL_BY_FAMILY[FIGURE_FAMILY_DIALOGUE][2], runner_above=above)
    return dataclasses.replace(a_figuration_spec(start_bar=start, bars=2), figure_family=FIGURE_FAMILY_DIALOGUE,
                               texture=texture, spun_cell=CELL if spun else None)


A = _span(start=1, runner=1, principal=0)                       # walks v0
B = _span(start=3, runner=0, principal=1)                       # walks v1
SOLO = _span(start=5, runner=0, principal=1, tacet=True, spun=True)
TACET = {5: 1, 6: 1}
CAUSES = ["spin"] * 4 + ["solo"] * 2
# HEAD scripts every walk, the solo's too; S14 voids it and re-seats v1's walk run (bars 3-4) and moves v0 at bar 1.
HEAD_SCRIPT = RegisterScript(bars={0: (_w(60), _w(60)) + (None,) * 6,
                                   1: (None, None, _w(48), _w(48), _w(50), _w(55), None, None)},
                             events=(), later={(1, 5, 1): _w(52)})
S14_SCRIPT = RegisterScript(bars={0: (_w(62), _w(60)) + (None,) * 6,
                                  1: (None, None, _w(50), _w(53), None, None, None, None)}, events=())


def _frame() -> RegisterFrame:
    return RegisterFrame(home={0: HomeBand(64.0, 3), 1: HomeBand(52.0, 3)}, shape={0: "flat", 1: "flat"},
                         opening={0: 0, 1: 0}, apex=ApexSpan(1, 1, {0: 127, 1: 127}),
                         gather=GatherSpec(1, {0: 60, 1: 48}), home_shift=None)


def _plan(*, causes: list[str] = CAUSES, body_floor: int | None = None,
          retrieved: RetrievedFinal | None = None) -> FormalPlan:
    plan = a_plan(genre=GENRE, total_bars=8, body_bars=6, entries=[], figurations=[A, B, SOLO],
                  cadences=[dataclasses.replace(a_cadence_spec(bar=8), body_floor=body_floor, retrieved=retrieved)])
    return dataclasses.replace(plan, register_frame=_frame(), register_script=HEAD_SCRIPT,
                               owner_schedule=of_bars(first_bar=1, owners=[0] * 6, causes=causes))  # part 0 (K2)


def _read(*, plan: FormalPlan | None = None, stage: str = DONE, register_slice: str = "") -> PlanRead:
    refusal = None if stage == DONE else Refusal(stage=stage, type="AssertionError", message_first_line="refused",
                                                 raised_at="src/planner/x.py:1")
    return PlanRead(genre=GENRE, seed=1, home_key=None, stage_reached=stage, refusal=refusal,
                    brief=dataclasses.replace(a_brief(), register_slice=register_slice),
                    scoring=formed(a_scoring(), formation="keyboard_2"),  # the close floor reads its foundation (K6)
                    model=None, pair=None, plan=_plan() if plan is None else plan, trace=())


def _walk(bar: int, voice: int | tuple[int, ...]) -> DPSpan:
    voices = (voice,) if isinstance(voice, int) else voice
    return DPSpan(bars=(bar,), voices=voices, candidates={v: (48, 60) for v in voices},
                  home_seat={v: 50 for v in voices}, window={v: {48: (45, 52), 60: (57, 64)} for v in voices})


HEAD_CHAIN = tuple(_walk(bar, 0 if bar <= 2 else 1) for bar in range(1, 7))


def _solves(*, body_floor: int | None = None, events: tuple[RegisterEvent, ...] = (),
            s14_violations: tuple[str, ...] = (), register_slice: str = "") -> plan_layer.Solves:
    solved = {HEAD: plan_layer.Solved(spans=HEAD_CHAIN, script=HEAD_SCRIPT, violations=(), faults=()),
              **{name: plan_layer.Solved(spans=(), script=S14_SCRIPT, violations=s14_violations, faults=())
                 for name in (S14, GAPLESS)}}
    return plan_layer.Solves(read=_read(plan=_plan(body_floor=body_floor), register_slice=register_slice),
                             tacet=TACET, blocks=plan_layer.blocks_of(tacet=TACET), events=events, by_name=solved)


def _summary(got: plan_layer.Solves) -> dict[str, object]:
    return plan_layer.plan_summary(got=got, rows=plan_layer.window_rows(got=got))


# -- the landed precondition -----------------------------------------------------------------------------------------

def check_the_precondition_passes_before_s1_4_lands(monkeypatch: pytest.MonkeyPatch) -> None:
    """The register step as it stood before B3: it bound no `assert_presence`, so the reporter ran."""
    monkeypatch.delattr(plan_layer.step, "assert_presence")
    plan_layer.assert_not_landed()


def check_a_register_step_asserting_presence_is_refused_before_any_chain_is_built(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: since B3 the step binds `assert_presence` (production's own binding, not a stand-in), HEAD's walk
    is already tacet. The refusal comes FIRST -- a chain builder that raises is never reached on a read that would
    otherwise build."""
    def never(**_kwargs: object) -> None:
        raise RuntimeError("a chain was built before the landed precondition ran")
    monkeypatch.setattr(plan_layer, "classify_events", never)
    monkeypatch.setattr(plan_layer, "build_dp_spans", never)
    with pytest.raises(AssertionError, match="S1.4 has landed.*asserts presence"):
        plan_layer.solves(read=_read())


def check_main_refuses_a_landed_s1_4_before_it_reads_a_census_artefact(monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: D re-stages census (iii) and (i) in the landed shape, so `main` asks FIRST -- its census readers,
    and the draw-path check before them, are never reached."""
    def never(**_kwargs: object) -> None:
        raise RuntimeError("a census artefact was read before the landed precondition ran")
    for name in ("plan_draw_state", "census_blocks", "census_solo_windows", "population"):
        monkeypatch.setattr(reporter, name, never)
    with pytest.raises(AssertionError, match="S1.4 has landed"):
        reporter.main(argv=[])


# -- the T bars and the chains ---------------------------------------------------------------------------------------

def check_the_t_bars_are_read_off_the_textures() -> None:
    assert plan_layer.tacet_bars(plan=_plan()) == TACET
    assert plan_layer.blocks_of(tacet=TACET) == (plan_layer.Block(start=5, end=6, voice=1),)


@pytest.mark.parametrize("causes", [["spin"] * 6, ["spin"] * 4 + ["solo", "spin"], ["spin"] * 3 + ["solo"] * 3])
def check_t_bars_that_are_not_the_solo_turns_are_refused(causes: list[str]) -> None:
    """Must-reject: the texture planner marks a span T off the solo turn it starts in -- the two are one statement."""
    with pytest.raises(AssertionError, match="the owner schedule's solo turns own bars"):
        plan_layer.tacet_bars(plan=_plan(causes=causes))


def check_s14_is_head_with_exactly_the_t_bars_voided() -> None:
    """Bars 1-4 are HEAD's own span objects; bars 5-6 are production's tacet nodes; GAPLESS deletes them."""
    got = plan_layer.s14_chain(head=HEAD_CHAIN, figurations=[A, B, SOLO], tacet=TACET)
    assert plan_layer.same_chain(chain=got[:4], head=HEAD_CHAIN[:4]) and got[4:] == tuple(tacet_nodes(fg=SOLO))
    assert plan_layer.same_chain(chain=plan_layer.gapless_chain(head=HEAD_CHAIN, tacet=TACET), head=HEAD_CHAIN[:4])


@pytest.mark.parametrize("chain", [
    HEAD_CHAIN[:4] + (_walk(5, 0), HEAD_CHAIN[5]),                                    # the T bar walks the runner
    HEAD_CHAIN[:4] + (dataclasses.replace(HEAD_CHAIN[4], bars=(5, 6)),),               # one span over both T bars
    HEAD_CHAIN[:5],                                                                   # bar 6 has no walk span
])
def check_a_chain_whose_t_bar_is_not_its_one_bar_t_walk_is_refused(chain: tuple[DPSpan, ...]) -> None:
    with pytest.raises(AssertionError, match="the chain shape moved"):
        plan_layer.s14_chain(head=chain, figurations=[A, B, SOLO], tacet=TACET)


def check_a_plan_with_no_t_seat_keeps_heads_own_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    """With no T bar both variants are HEAD's spans; a variant that re-built them -- even equal ones -- is refused."""
    got = plan_layer.chains(head=HEAD_CHAIN[:4], figurations=[A, B], tacet={})
    assert all(plan_layer.same_chain(chain=chain, head=HEAD_CHAIN[:4]) for chain in got.values())
    monkeypatch.setattr(plan_layer, "s14_chain",
                        lambda **kwargs: tuple(dataclasses.replace(span) for span in kwargs["head"]))
    with pytest.raises(AssertionError, match="a plan with no T seat re-built its chain"):
        plan_layer.chains(head=HEAD_CHAIN[:4], figurations=[A, B], tacet={})


# -- presence and the solve ------------------------------------------------------------------------------------------

def check_heads_presence_faults_are_exactly_the_t_walk() -> None:
    """Production's rule over the HEAD-shaped script names bars 5 and 6 of v1, and nothing else."""
    plan_layer.assert_head_presence(faults=presence_faults(script=HEAD_SCRIPT, figurations=[A, B, SOLO]), tacet=TACET)
    plan_layer.assert_head_presence(faults=(), tacet={})


@pytest.mark.parametrize("seats_", [
    (),                                                                               # S14-shaped: nothing voided
    ((1, 5),),                                                                        # one T bar short
    ((1, 5), (1, 6), (0, 1)),                                                         # one fault more
    ((0, 5), (0, 6)),                                                                 # the T bars, the wrong voice
])
def check_head_presence_other_than_the_t_walk_is_refused(seats_: tuple[tuple[int, int], ...]) -> None:
    faults = tuple(PresenceFault(voice=voice, bar=bar, why="x") for voice, bar in seats_)
    with pytest.raises(AssertionError, match="are not one per T walk"):
        plan_layer.assert_head_presence(faults=faults, tacet=TACET)


def check_an_exception_inside_a_solve_propagates_through_the_plan_layer(monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject: voiding a node cannot empty another, so a solver refusal is a defect -- driven through
    `measure_plan` and `solves`, it propagates; it is never counted as a refused solve."""
    def refuse(**_kwargs: object) -> tuple[dict[int, int], ...]:
        raise AssertionError("register DP (L030): bars (3,) have NO admissible seat")
    monkeypatch.delattr(plan_layer.step, "assert_presence")            # the pre-B3 step, whose solves this measured
    monkeypatch.setattr(plan_layer, "classify_events", lambda **_kwargs: ())
    monkeypatch.setattr(plan_layer, "build_dp_spans", lambda **_kwargs: HEAD_CHAIN)
    monkeypatch.setattr(plan_layer, "load_register_frame", lambda **_kwargs: None)
    monkeypatch.setattr(plan_layer, "reach_bounds_by_voice", lambda **_kwargs: {})
    monkeypatch.setattr(plan_layer, "solve_placements", refuse)
    with pytest.raises(AssertionError, match="NO admissible seat"):
        plan_layer.measure_plan(read=_read(), approved=False)


# -- the walk run and the rows ---------------------------------------------------------------------------------------

def check_the_walk_run_follows_the_chain_while_a_voice_is_shared() -> None:
    """v1 walks bars 3-4 and v0 bar 2: the run is v1's bars 3-4. Never into an earlier block."""
    block = plan_layer.Block(start=5, end=6, voice=1)
    assert plan_layer.walk_run(head=HEAD_CHAIN, block=block, tacet=TACET) == {(1, 3), (1, 4)}
    assert plan_layer.walk_run(head=HEAD_CHAIN, block=block, tacet={3: 1, **TACET}) == {(1, 4)}


def check_the_walk_run_is_empty_after_a_walk_voice_change() -> None:
    """The span before the block walks v0: no voice shared, no edge, nothing before the block can move."""
    assert plan_layer.walk_run(head=HEAD_CHAIN[:3], block=plan_layer.Block(start=3, end=3, voice=1),
                               tacet={3: 1}) == frozenset()


def check_the_walk_run_crosses_a_cadence_that_has_no_span() -> None:
    """Bar 3 is a cadence (no span): the chain runs 2 -> 4, both walking v1, so the seam edge couples them and the run
    reaches back past the cadence -- a bar-by-bar walk would stop at bar 3."""
    chain = (_walk(1, 1), _walk(2, 1), _walk(4, 1), _walk(5, 1))
    assert plan_layer.walk_run(head=chain, block=plan_layer.Block(start=5, end=5, voice=1),
                               tacet={5: 1}) == {(1, 1), (1, 2), (1, 4)}


def check_the_walk_run_is_any_shared_voice_not_only_the_t_voice() -> None:
    """A two-voice span couples v0 before it through v0 and v1 after it through v1: every seat on the chain the edge
    reaches is in the run."""
    chain = (_walk(1, 0), _walk(2, (0, 1)), _walk(3, 1), _walk(4, 1))
    assert plan_layer.walk_run(head=chain, block=plan_layer.Block(start=4, end=4, voice=1),
                               tacet={4: 1}) == {(0, 1), (0, 2), (1, 2), (1, 3)}


def check_a_block_whose_first_bar_starts_no_span_is_refused() -> None:
    with pytest.raises(AssertionError, match="not its one T walk"):
        plan_layer.walk_run(head=HEAD_CHAIN[:4], block=plan_layer.Block(start=5, end=6, voice=1), tacet=TACET)


@pytest.mark.parametrize(("args", "expected"), [
    (dict(moved=False, in_block=True, in_walk_run=False), None),
    (dict(moved=True, in_block=True, in_walk_run=False), plan_layer.IN_BLOCK),
    (dict(moved=True, in_block=False, in_walk_run=True), plan_layer.WALK_RUN),
    (dict(moved=True, in_block=False, in_walk_run=False), plan_layer.OUTSIDE_WALK_RUN),
])
def check_the_move_class_reads_block_then_walk_run(args: dict[str, bool], expected: str | None) -> None:
    assert plan_layer.move_class(**args) == expected


def check_the_rows_class_every_scripted_window() -> None:
    """The solo's three HEAD windows (w1 of bar 5 too) void; v1's walk run moves at 3 and 4, re-seated; v0's bar 1 lies
    before the walk-voice change, so its move is OUTSIDE every walk run -- the hard stop's class."""
    rows = plan_layer.window_rows(got=_solves())
    got = {(r["voice"], r["bar"], r["window"]): (r["class"], r["reseated"], r["bars_before_block"]) for r in rows}
    assert got == {(0, 1, 0): (plan_layer.OUTSIDE_WALK_RUN, True, 4), (0, 2, 0): (None, False, 3),
                   (1, 3, 0): (plan_layer.WALK_RUN, True, 2), (1, 4, 0): (plan_layer.WALK_RUN, True, 1),
                   (1, 5, 0): (plan_layer.IN_BLOCK, False, None), (1, 5, 1): (plan_layer.IN_BLOCK, False, None),
                   (1, 6, 0): (plan_layer.IN_BLOCK, False, None)}
    assert [r["spun"] for r in rows] == [False] * 4 + [True] * 3
    assert [(r["s14_target"], r["s14_lo"]) for r in rows if r["in_block"]] == [(None, None)] * 3


# -- the plan --------------------------------------------------------------------------------------------------------

def check_the_plan_summary_names_its_block_moves_and_floors() -> None:
    """HEAD's floor is v1's lowest body low (45, bar 3); S14 moved bar 3 up to 50, so the floor rises to 47."""
    summary = _summary(_solves())
    assert summary["blocks"] == [{"start": 5, "end": 6, "voice": 1, "walk_run_start": 3, "walk_run_bars": [3, 4],
                                  "head_seats_inside": [50, 55], "head_before": [{"bar": 4, "voice": 1, "midi": 48}],
                                  "reenters": False}]
    assert summary["moved"] == {plan_layer.IN_BLOCK: 3, plan_layer.WALK_RUN: 2, plan_layer.OUTSIDE_WALK_RUN: 1}
    assert (summary["t_windows"], summary["t_windows_w0"], summary["t_spun_windows"], summary["reseated"]) == (
        3, 2, 3, 3)
    assert summary["body_floor"] == {HEAD: 45, S14: 47, GAPLESS: 47, "stamped": None}
    assert (summary["floor_changed"], summary["floor_delta"], summary["final_floor_walk"]) == (True, 2, None)
    assert (summary["gapless_equal"], summary["tacet_to_sounding"], summary["gather_bar"]) == (True, [], None)


def check_the_ladder_entry_is_the_script_regimes_on_any_violation() -> None:
    """The census's own regime: a figuration plan with a register slice is the SCRIPT regime, which enters the ladder
    on any violation; without a slice there is no register plan, and no entry whatever the report."""
    summary = _summary(_solves(s14_violations=("seam v1 bar 4",), register_slice=SLICE))
    assert summary["regime"] == ladder.REGIME_SCRIPT
    assert summary["ladder_entry"] == {HEAD: False, S14: True, GAPLESS: True}
    unsliced = _summary(_solves(s14_violations=("seam v1 bar 4",)))
    assert unsliced["regime"] == ladder.REGIME_NONE and not any(unsliced["ladder_entry"].values())


@pytest.mark.parametrize(("onset", "bar", "inside"), [(Fraction(4), 5, True), (Fraction(3), 4, False)])
def check_the_gather_is_placed_in_or_out_of_a_block(onset: Fraction, bar: int, inside: bool) -> None:
    summary = _summary(_solves(events=(RegisterEvent(kind=plan_layer.GATHER, onset=onset, carriage={}),)))
    assert (summary["gather_bar"], summary["gather_in_block"]) == (bar, inside)


def check_two_gathers_are_refused() -> None:
    gather = RegisterEvent(kind=plan_layer.GATHER, onset=Fraction(4), carriage={})
    with pytest.raises(AssertionError, match="classifies 2 gather events"):
        _summary(_solves(events=(gather, gather)))


def check_a_stamped_floor_that_is_not_heads_is_refused() -> None:
    """HEAD's own stamp is accepted (so is None, above); any other is not this plan's register step."""
    assert plan_layer.floors(got=_solves(body_floor=45))["stamped"] == 45
    with pytest.raises(AssertionError, match="stamped body floor 44 on its final, HEAD's script gives 45"):
        plan_layer.floors(got=_solves(body_floor=44))


@pytest.mark.parametrize(("row", "lines"), [(CLOSE_ROW_LANDING_FRAME, 2), (CLOSE_ROW_ACTUATOR_VOICES, 3)])
def check_the_final_floor_walk_is_the_finals_own_row(row: str, lines: int) -> None:
    """A retrieved final's flag is its line-source row's (the two rows disagree, so both values are read); a template
    final has none."""
    line = ((Fraction(0), Fraction(1, 4), 60),)
    final = RetrievedFinal(bwv="t", source_tonic_pc=0, bars=1, lines=(line,) * lines, line_source=row)
    assert plan_layer.final_floor_walk(plan=_plan(retrieved=final)) is row_source(row=row).floor_walk
    assert plan_layer.final_floor_walk(plan=_plan()) is None


def check_a_voice_resting_into_a_sounding_span_is_a_reentry_boundary() -> None:
    """The solo followed directly by a span where v1 sounds: the one boundary B2's entry event is owed at."""
    after = _span(start=7, runner=0, principal=1)
    assert plan_layer.tacet_to_sounding(figurations=[A, B, SOLO, after]) == [{"bar": 7, "voices": [1]}]
    assert plan_layer.tacet_to_sounding(figurations=[A, B, SOLO, dataclasses.replace(after, start_bar=8)]) == []


def check_a_head_refused_plan_has_its_refusal_and_no_rows() -> None:
    summary, rows = plan_layer.measure_plan(read=_read(stage="register"), approved=False)
    assert rows == [] and summary["head_refusal"]["message_first_line"] == "refused" and "blocks" not in summary


# -- the census cross-checks -----------------------------------------------------------------------------------------

def _our_block(*, start: int = 5, inside: list[int] | None = None, before: int = 48,
               reenters: bool = False) -> dict[str, object]:
    return {"start": start, "end": start + 1, "voice": 1, "head_seats_inside": inside or [50, 55],
            "head_before": [{"bar": start - 1, "voice": 1, "midi": before}], "reenters": reenters}


def _census_block(*, start: int = 5, before: int | None = 48, before_reason: str | None = None,
                  after_reason: str | None = solo.CADENCE) -> dict[str, object]:
    """A census (iii) block as `plan_census_solo.block_row` states one, `reentry_null` its first cause, BEFORE side
    first."""
    why = next((f"{side}_{cause}" for side, cause in ((solo.BEFORE, before_reason), (solo.AFTER, after_reason))
                if cause), None)
    return {"start": start, "end": start + 1, "bars": 2, "dropped_voice": 1, "seats_inside": [50, 55],
            "seat_before": None if before is None else {"bar": start - 1, "voice": 1, "midi": before},
            "before_reason": before_reason, "seat_after": None, "after_reason": after_reason, "reentry_reach": None,
            "reentry_null": why}


def _ours(*blocks: dict[str, object]) -> list[dict[str, object]]:
    return [{"genre": GENRE, "seed": 1, "stage_reached": DONE, "blocks": list(blocks)}]


def _theirs(*blocks: dict[str, object]) -> dict[tuple[str, int, int], object]:
    return reporter.census_blocks(rows=[{"genre": GENRE, "seed": 1, "blocks": list(blocks)}])


@pytest.mark.parametrize(("reenters", "census"), [
    (False, _census_block()),                                                          # the close after it
    (False, _census_block(before=None, before_reason=solo.PEDAL)),                     # reentry_null names BEFORE
    (False, _census_block(after_reason=solo.OUTSIDE_PIECE)),                           # the piece's end
    (True, _census_block(after_reason=None)),                                          # the T voice walks on
    (True, _census_block(after_reason=solo.OTHER_WALK_VOICE)),                         # it sounds as the runner
])
def check_the_block_cross_check_matches_census_iii(reenters: bool, census: dict[str, object]) -> None:
    got = reporter.cross_check_blocks(per_plan=_ours(_our_block(reenters=reenters)), census_rows=_theirs(census))
    assert got["verdict"] == reporter.MATCH and got["blocks"] == [[GENRE, 1, 5]]


@pytest.mark.parametrize(("ours", "theirs", "field"), [
    (_ours(), _theirs(_census_block()), "missing"),
    (_ours(_our_block()), _theirs(), "extra"),
    (_ours(_our_block(inside=[50, 57])), _theirs(_census_block()), "seats_inside_mismatch"),
    (_ours(_our_block(before=53)), _theirs(_census_block()), "seat_before_mismatch"),
    (_ours(_our_block(reenters=True)), _theirs(_census_block()), "reentry_mismatch"),
    (_ours(_our_block()), _theirs(_census_block(after_reason=None)), "reentry_mismatch"),
    (_ours(_our_block()), _theirs(_census_block(after_reason=solo.OTHER_WALK_VOICE)), "reentry_mismatch"),
])
def check_a_block_cross_check_that_disagrees_with_census_iii_is_a_mismatch(ours: list[dict[str, object]],
                                                                           theirs: dict[tuple[str, int, int], object],
                                                                           field: str) -> None:
    got = reporter.cross_check_blocks(per_plan=ours, census_rows=theirs)
    assert got["verdict"] == reporter.MISMATCH and got[field]


@pytest.mark.parametrize(("rows", "match"), [
    ([{"genre": GENRE, "seed": 1}], "row .* lacks one of"),                                     # no blocks column
    ([{"genre": GENRE, "seed": 1, "blocks": [{k: v for k, v in _census_block().items() if k != "seats_inside"}]}],
     "block .* lacks one of"),
    ([{"genre": GENRE, "seed": 1, "blocks": [{k: v for k, v in _census_block().items() if k != "after_reason"}]}],
     "block .* lacks one of"),
    ([{"genre": GENRE, "seed": 1, "blocks": [dict(_census_block(), seat_before={"bar": 4, "voice": 1})]}],
     "block .* lacks one of"),
    ([{"genre": GENRE, "seed": 1, "blocks": []}, {"genre": GENRE, "seed": 1, "blocks": []}], "states plan .* twice"),
    ([{"genre": GENRE, "seed": 1, "blocks": [_census_block(), _census_block()]}], "states the block .* twice"),
])
def check_a_malformed_or_duplicate_census_iii_row_is_refused(rows: list[dict[str, object]], match: str) -> None:
    with pytest.raises(AssertionError, match=f"census \\(iii\\) {match}"):
        reporter.census_blocks(rows=rows)


def _census_i(*flags: bool, pool: int | None = None, legacy_solo: int = 0) -> dict[str, object]:
    """One census (i) DP row per bar of plan 1, flagged `solo` as given, and *legacy_solo* legacy rows flagged solo
    (outside the DP pool); the pool counts the DP flags unless told."""
    rows = [{"genre": GENRE, "seed": 1, "bar": bar, "window": 0, "class": seats.CLASSES[0], "solo": flag,
             "seat_source": seats.WALK_DP} for bar, flag in enumerate(flags, start=1)]
    rows += [{"genre": GENRE, "seed": 1, "bar": 100 + i, "window": 0, "class": seats.CLASSES[0], "solo": True,
              "seat_source": seats.LEGACY} for i in range(legacy_solo)]
    return {"summary": {"pooled_dp": {"solo": {"windows": sum(flags) if pool is None else pool}}}, "rows": rows}


def _t_plan(t_spun_windows: int) -> list[dict[str, object]]:
    return [{"genre": GENRE, "seed": 1, "stage_reached": DONE, "t_spun_windows": t_spun_windows}]


def check_the_window_cross_check_matches_census_i() -> None:
    """The census's own DP pool per plan: a legacy row flagged solo is outside it."""
    census = reporter.census_solo_windows(artefact=_census_i(False, True, True, legacy_solo=1))
    assert census == {(GENRE, 1): 2}
    assert reporter.cross_check_windows(per_plan=_t_plan(2), census_counts=census)["verdict"] == reporter.MATCH


@pytest.mark.parametrize("ours", [1, 3, 0])
def check_a_window_count_that_disagrees_with_census_i_is_a_mismatch(ours: int) -> None:
    got = reporter.cross_check_windows(per_plan=_t_plan(ours),
                                       census_counts=reporter.census_solo_windows(artefact=_census_i(False, True, True)))
    assert got["verdict"] == reporter.MISMATCH and got["mismatch"] == [[GENRE, 1, ours, 2]]


@pytest.mark.parametrize(("artefact", "match"), [
    (_census_i(True, True, pool=3), "the census disagrees with itself"),
    ({**_census_i(True), "rows": [{k: v for k, v in _census_i(True)["rows"][0].items() if k != "class"}]},
     "lacks one of"),
    ({**_census_i(True), "rows": _census_i(True)["rows"] * 2}, "states window .* twice"),
])
def check_a_malformed_census_i_is_refused(artefact: dict[str, object], match: str) -> None:
    with pytest.raises(AssertionError, match=f"census \\(i\\).*{match}"):
        reporter.census_solo_windows(artefact=artefact)


# -- the totals and the report ---------------------------------------------------------------------------------------

def check_the_totals_name_the_moves_presence_floors_and_touched_approved_plans() -> None:
    got = _solves()
    rows = [{"genre": GENRE, "seed": 1, "p4_approved": True, **row} for row in plan_layer.window_rows(got=got)]
    solved = {"genre": GENRE, "seed": 1, "stage_reached": DONE, "p4_approved": True,
              **plan_layer.plan_summary(got=got, rows=rows)}
    refused = {"genre": GENRE, "seed": 2, "stage_reached": "register", "p4_approved": False}
    total = reporter.totals(per_plan=[solved, refused], rows=rows)
    assert (total["plans"], total["solved"], total["head_refused"], total["t_plans"]) == (2, 1, [[GENRE, 2]],
                                                                                            [[GENRE, 1]])
    assert {cls: len(windows) for cls, windows in total["moved"].items()} == {
        plan_layer.IN_BLOCK: 3, plan_layer.WALK_RUN: 2, plan_layer.OUTSIDE_WALK_RUN: 1}
    assert total["moved"][plan_layer.OUTSIDE_WALK_RUN] == [[GENRE, 1, 0, 1, 0]]
    assert (total["t_windows"], total["t_spun_windows"], total["gapless_equal"], len(total["reseated"])) == (3, 3, 1, 3)
    assert total["p4_approved_touched"] == [[GENRE, 1]] and total["floor_changed"] == [[GENRE, 1]]
    assert total["floors"] == [{"genre": GENRE, "seed": 1, HEAD: 45, S14: 47, GAPLESS: 47, "stamped": None,
                                "floor_delta": 2, "final_floor_walk": None}]


def check_the_report_prints_a_mismatch_loudly(capsys: pytest.CaptureFixture[str]) -> None:
    """A census (iii) that disagrees is FALSIFIED on the console (the tool exits 0: the build stops on it, not the
    tool); an agreeing census (i) reads as a match."""
    got = _solves()
    rows = [{"genre": GENRE, "seed": 1, "p4_approved": False, **row} for row in plan_layer.window_rows(got=got)]
    per_plan = [{"genre": GENRE, "seed": 1, "key": "C", "stage_reached": DONE, "p4_approved": False,
                 **plan_layer.plan_summary(got=got, rows=rows)}]
    check = {"census_iii": reporter.cross_check_blocks(per_plan=per_plan, census_rows=_theirs()),
             "census_i": reporter.cross_check_windows(per_plan=per_plan, census_counts={(GENRE, 1): 3})}
    reporter.report(per_plan=per_plan, total=reporter.totals(per_plan=per_plan, rows=rows), check=check)
    out = capsys.readouterr().out
    assert "CROSS-CHECK AGAINST CENSUS (III): MISMATCH" in out and "extra: [['fixture_genre', 1, 5]]" in out
    assert "CROSS-CHECK against census (i): match" in out


# -- one real plan ---------------------------------------------------------------------------------------------------

def check_one_real_solo_plan_is_refused_now_s1_4_has_landed() -> None:
    """The census referent genre's first solo seed (census (iii)'s `solo_seeds`): production plans it whole -- its
    register step now asserting presence over the tacet walk (S1.4 B3) -- and the plan layer refuses it by its
    structural precondition, before any chain is built. A pre-S1.4 instrument, reproduced at its provenance commit
    (the S1.3 precedent). Its measurement of this plan (every T bar TACET in S14, S14 keeping presence, HEAD's re-solve
    the plan's) was run and staged at `e43b5cbee`, the commit its provenance names."""
    reg = reporter.census.registration(topic=reporter.CENSUS_TOPIC)
    staged = yaml.safe_load((reporter.CENSUS_TOPIC / solo.ARTEFACT).read_text(encoding="utf-8"))
    seeds_ = staged["summary"]["per_genre"][reg.referent_genre]["solo_seeds"]
    assert seeds_, f"the census draws no D.solo in the referent genre {reg.referent_genre!r}: no solo plan to smoke"
    read = plan_read(genre=reg.referent_genre, seed=seeds_[0], home_key=None)
    assert read.stage_reached == DONE, (read.stage_reached, read.refusal)
    with pytest.raises(AssertionError, match="S1.4 has landed"):
        plan_layer.solves(read=read)
