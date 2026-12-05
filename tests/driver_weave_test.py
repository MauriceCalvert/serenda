"""Guards for the woven body: the subject the plan walk takes, its weave, and the weave material (finding #0376).

``plannable`` takes the first subject the planner plans and -- with a certificate -- whose certificate covers that plan
(plan_execute.md S4.2); ``weave_body`` weaves it ONCE (S7.3: the executor never refuses a certified subject, so
nothing is substituted after the weave). REJECT halves (E007): a pool no subject of which plans, or none certified, is
refused; a weave that cannot complete propagates and draws no other subject; a planner defect that is not a refusal
propagates. Two pairs that differ in a line have different weave material.

The deployed-stretto record (nvoice_parts.md S10.6 item 150): the body returns the strettos the weave
deployed and traces one ``L2w Stretto`` line each, and ``sounded_strettos`` writes each one's parts onto
its planned stretto entry for the mix. REJECT halves: a record at a bar the plan did not schedule as a
stretto, and a second record for one entry, are refused.
"""
import dataclasses
from fractions import Fraction
from types import SimpleNamespace

import pytest

import driver_weave
import driver_weave_attempt
from common.constants import FULL_MIDI_RANGE
from common.domain import (
    DramaturgicArc, EntrySpec, FormalPlan, GeneratedSubjectPair, HarmonicGrid, Note, SubjectZones,
)
from common.domain_part_homes import NO_HOMES, PartHome, PartHomes
from weave.weave_complex import from_pair, pair_material
from weave.weave_deployed import DeployedStretto
from common.domain_realisation_entry import WovenRecord

# The woven body's realisation record, empty: the body only carries it out.
_NO_RECORD: WovenRecord = WovenRecord(entries=(), stamps=(), episodes=(), edits=(), spellings=(), body=())
from weave.weave_parts import WeaveParts

_METRE: tuple[int, int] = (4, 4)


def _dur(ss: tuple[str, ...]) -> list[Fraction]:
    return [Fraction(s) for s in ss]


def _triple() -> GeneratedSubjectPair:
    """A minor S + CS1 + CS2 triple (the committed cs2 reference's lines)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        subject_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                                "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        subject_pitch_levels=[0, -4, -3, -5, -2, -1, 0, -1, -2, -3, -2, -1, 0],
        answer_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        answer_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                               "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        answer_type="real",
        cs1_degrees=[1, 2, 3, 5, 6, 5, 6, 7, 6, 5],
        cs1_durations=_dur(("1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8")),
        cs1_pitch_levels=[0, 1, 2, 4, 5, 4, 5, 6, 5, 4],
        cs2_degrees=[3, 2, 1, 7, 6, 7, 1, 2, 1, 7],
        cs2_durations=_dur(("1/16", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8", "1/8", "1/16", "1/8")),
        cs2_pitch_levels=[0, -1, -2, -3, -4, -3, -2, -1, -2, -3],
        zones=SubjectZones(kopfmotiv_end=5, fortspinnung_end=9, kadenz_end=13, codetta_end=None),
        home_key="Am", metre=_METRE,
    )


def _other_cs2(pair: GeneratedSubjectPair, last_level: int) -> GeneratedSubjectPair:
    return dataclasses.replace(pair, cs2_pitch_levels=pair.cs2_pitch_levels[:-1] + [last_level])


def check_pair_material_ignores_what_the_weave_does_not_read() -> None:
    pair = _triple()
    # The line ALTERATIONS are read since 87441673b (2026-11-21: the weave sounds a pair's spelled raises), so they
    # are no longer among the ignored fields -- the next check pins that they differ.
    other = dataclasses.replace(pair, answer_type="tonal", cs1_transform="retrograde",
                                stretto_offset=Fraction(1, 8))
    assert pair_material(pair) == pair_material(other)


def check_pair_material_differs_when_a_line_differs() -> None:
    pair = _triple()
    assert pair_material(pair) != pair_material(_other_cs2(pair, -2))
    assert pair_material(pair) != pair_material(dataclasses.replace(pair, home_key="Dm"))
    assert pair_material(pair) != pair_material(dataclasses.replace(pair, subject_alteration=[1] + [0] * 12))


def check_from_pair_builds_the_complex_from_the_material() -> None:
    pair = _triple()
    lines, key, metre = pair_material(pair)
    band = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
    cx = from_pair(pair=pair, compass=band, bands=band, centres={0: 72, 1: 60, 2: 48},
                   parts=WeaveParts(order=(0, 1, 2), first=0, foundation=2))
    assert [(ln.degrees, ln.durations, ln.pitch_levels, ln.alteration) for ln in cx.lines] == list(lines)
    assert (cx.key, cx.metre) == (key, metre)


@dataclasses.dataclass(frozen=True)
class _Brief:
    seed: int
    draw_offset: int = 0
    subject_stem: str | None = None
    subject_key_path: tuple[str, ...] = ("C", "G", "G", "Am", "C")


class _Lines:
    """A tracer that keeps its decision lines."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


@dataclasses.dataclass(frozen=True)
class _PlanOf:
    """A stand-in plan: the pair it was planned for, and the homes every plan carries (his R16: on the plan)."""
    pair: GeneratedSubjectPair
    part_homes: PartHomes = NO_HOMES


@dataclasses.dataclass(frozen=True)
class _Named:
    """A stand-in plan compose built for the drawn pair: a name, and the homes it carries."""
    name: str
    part_homes: PartHomes = NO_HOMES


def _replan(planned: list[GeneratedSubjectPair]):
    """A fake ``Replan``: records each pair it plans, states one line naming its call, returns ``_PlanOf(pair)``."""
    def replan(*, pair, tracer):
        planned.append(pair)
        tracer.trace_decision(f"L1 Plan for draw {len(planned)}")
        return _PlanOf(pair)
    return replan


def _refusing(refuses: GeneratedSubjectPair, error: Exception, planned: list[GeneratedSubjectPair]):
    """A ``Replan`` that raises *error* for *refuses* and plans every other pair."""
    inner = _replan(planned)

    def replan(*, pair, tracer):
        if pair is refuses:
            raise error
        return inner(pair=pair, tracer=tracer)
    return replan


def _weaving(monkeypatch: pytest.MonkeyPatch, woven: tuple) -> list[tuple]:
    """``realise_notes`` stubbed to return *woven*; the calls it saw (pair, plan, homes) are returned."""
    seen: list[tuple] = []

    def realise(*, pair, scoring, plan, homes, stamps, close):
        seen.append((pair, plan, homes))
        return woven
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes", realise)
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    return seen


# --- weave_body: the certified subject woven once, against its own plan --------------------------------------------

_STRETTO_5: DeployedStretto = DeployedStretto(bar=5, lead=2, follower=0, delay=Fraction(1, 2))
_NOTE: Note = Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)


def check_the_body_is_woven_once_and_traces_the_deployed_strettos(monkeypatch: pytest.MonkeyPatch) -> None:
    # The weave's record rides out with the notes, one L2w line per stretto; the subject is woven exactly once.
    pair = _triple()
    deployed = (_STRETTO_5, DeployedStretto(bar=9, lead=2, follower=0, delay=Fraction(1, 4)))
    seen = _weaving(monkeypatch, ([_NOTE], deployed, _NO_RECORD))
    tracer: _Lines = _Lines()
    all_notes: list[Note] = []
    strettos, record = driver_weave.weave_body(brief=_Brief(seed=7), plan=_Named("its plan"), pair=pair, scoring=None,
                                               all_notes=all_notes, tracer=tracer)
    assert (strettos, record, all_notes) == (deployed, _NO_RECORD, [_NOTE])
    assert seen == [(pair, _Named("its plan"), NO_HOMES)], seen
    assert tracer.lines == [
        "L2w Stretto bar 5: the subject sounded in v2 and, 1/2 later, in v0",
        "L2w Stretto bar 9: the subject sounded in v2 and, 1/4 later, in v0"], tracer.lines


def check_a_weave_that_cannot_complete_is_never_answered_by_a_substitute(monkeypatch: pytest.MonkeyPatch) -> None:
    # MUST-REJECT: the executor's refusal (an assert) propagates out of the body; no other subject is drawn or woven.
    drew: list[int] = []
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair",
                        lambda *, model, brief, tracer: drew.append(brief.draw_offset) or _triple())

    def dead(*, pair, scoring, plan, homes, stamps, close):
        raise AssertionError("weave Am: no candidate for the block at bar 9")
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes", dead)
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    with pytest.raises(AssertionError, match="no candidate for the block at bar 9"):
        driver_weave.weave_body(brief=_Brief(seed=7), plan=_Named("its plan"), pair=_triple(), scoring=None,
                                all_notes=[], tracer=_Lines())
    assert drew == [], drew


def check_the_homes_are_the_plans_traced_and_handed_to_the_weave(monkeypatch: pytest.MonkeyPatch) -> None:
    """T1d.1, his R16: the parts' homes are the PLAN's (drawn once on the seed where the plan is finalised), traced,
    and handed to the weave."""
    drawn = PartHomes(homes=(PartHome(part=0, centre=74, half_width=5),))
    seen = _weaving(monkeypatch, ([_NOTE], (), _NO_RECORD))
    tracer: _Lines = _Lines()
    driver_weave.weave_body(brief=_Brief(seed=7), plan=_Named("homed", part_homes=drawn), pair=_triple(), scoring=None,
                            all_notes=[], tracer=tracer)
    assert [homes for _p, _plan, homes in seen] == [drawn], seen
    assert tracer.lines == ["L2w Home part 0: centre 74, window (69, 79) (drawn)"], tracer.lines


# --- the deployed-stretto record (design item 150) ------------------------------------------------

def _entry(bar: int, treatment: str, lead_voice: int = 0) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead_voice, treatment=treatment, register={},
                     delay=None, entry_bars=1, octaves={})


def _plan(entries: list[EntrySpec]) -> FormalPlan:
    return FormalPlan(
        genre="test", voice_count=3, total_bars=12, body_bars=10, bar_length=Fraction(1),
        entries=entries, episodes=[], cadences=[],
        arc=DramaturgicArc(climax_bar=1, tension_curve=[0.5] * 12, register_apex={}),
        harmonic_grid=HarmonicGrid(slots=()), coverage_validated=True)


def check_a_plan_that_walks_no_episode_renders_no_final_close() -> None:
    # The final close reaches only a plan whose episodes walk (its last episode's aim); every other plan reads none.
    assert driver_weave_attempt.final_close(plan=SimpleNamespace(episode_idiom=""), brief=None, scoring=None) == ()


def check_sounded_strettos_writes_the_parts_onto_the_planned_stretto_entry() -> None:
    # The planned lead is part 1; the deployed stretto sounded part 2 then part 0 -- the entry carries
    # (2, 0), keeps its planned lead_voice, and every other entry is the plan's own object.
    plan = _plan([_entry(1, "statement"), _entry(5, "stretto", lead_voice=1), _entry(9, "statement")])
    out = driver_weave.sounded_strettos(plan, (_STRETTO_5,))
    assert out.entries[1] == dataclasses.replace(plan.entries[1], sounding_parts=(2, 0))
    assert out.entries[1].lead_voice == 1
    assert out.entries[0] is plan.entries[0] and out.entries[2] is plan.entries[2]
    assert plan.entries[1].sounding_parts is None, "the plan handed in is not mutated"


def check_sounded_strettos_without_a_record_returns_the_plan_itself() -> None:
    plan = _plan([_entry(5, "stretto")])
    assert driver_weave.sounded_strettos(plan, ()) is plan


@pytest.mark.parametrize("entries", [
    [_entry(5, "statement")],                       # the entry at the bar is not a stretto
    [_entry(1, "stretto"), _entry(9, "stretto")],   # no entry at the bar at all
])
def check_a_recorded_stretto_the_plan_did_not_schedule_is_refused(entries: list[EntrySpec]) -> None:
    # MUST-REJECT: the weave never deploys a stretto the plan did not schedule.
    with pytest.raises(AssertionError, match="recorded a stretto at bar 5"):
        driver_weave.sounded_strettos(_plan(entries), (_STRETTO_5,))


def check_a_second_record_for_one_stretto_entry_is_refused() -> None:
    # MUST-REJECT: each planned stretto deploys at most once.
    with pytest.raises(AssertionError, match="already carries sounding parts"):
        driver_weave.sounded_strettos(_plan([_entry(5, "stretto")]), (_STRETTO_5, _STRETTO_5))


# --- plannable: the first subject the planner plans (and, with a certificate, that it covers) ----------------------

def _first(monkeypatch, draws, replan):
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair", lambda *, model, brief, tracer, it=iter(draws[1:]): next(it))
    tracer = _Lines()
    found = driver_weave.first_plannable(brief=_Brief(seed=7), pair=draws[0], replan=replan, model=None,
                                         tracer=tracer)
    return found, tracer.lines


def check_a_drawn_subject_the_planner_refuses_gives_way_to_the_next(monkeypatch) -> None:
    drawn, plays = _triple(), _other_cs2(_triple(), -2)
    planned: list[GeneratedSubjectPair] = []
    (pair, plan, offset), lines = _first(monkeypatch, [drawn, plays], _refusing(drawn, AssertionError("64 draws"),
                                                                                planned))
    assert (pair, plan, offset) == (plays, _PlanOf(plays), 1)
    assert lines == ["L1 Plan for draw 1"], "only the plan that plans is traced"


def check_a_plannable_drawn_subject_is_offset_zero_and_traced_once(monkeypatch) -> None:
    drawn = _triple()
    (pair, plan, offset), lines = _first(monkeypatch, [drawn], _replan([]))
    assert (pair, plan, offset, lines) == (drawn, _PlanOf(drawn), 0, ["L1 Plan for draw 1"])


def check_a_planner_defect_that_is_not_a_refusal_propagates(monkeypatch) -> None:
    # MUST-REJECT: only the engine's refusal idiom (an assert) refuses a subject; any other error is a defect.
    broken, plays = _triple(), _other_cs2(_triple(), -2)
    with pytest.raises(TypeError, match="a defect"):
        _first(monkeypatch, [broken, plays], _refusing(broken, TypeError("a defect"), []))


def check_a_pool_the_planner_refuses_entirely_is_refused(monkeypatch) -> None:
    # MUST-REJECT: no fallback plan; the piece refuses with the frame named.
    monkeypatch.setattr(driver_weave, "_PLAN_WALK_CAP", 3)
    pairs = [_triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)]

    def refuse(*, pair, tracer):
        raise AssertionError("no plan")
    with pytest.raises(AssertionError, match="the planner refuses the first 3 subjects"):
        _first(monkeypatch, pairs, refuse)


def _certified(monkeypatch, draws, uncertified: set[int]):
    """``plannable`` with a certificate refusing the pairs at the indices in *uncertified*: its result and its lines."""
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair", lambda *, model, brief, tracer, it=iter(draws[1:]): next(it))
    tracer = _Lines()

    def certify(*, pair, plan):
        return plan, "a station with no candidate" if any(pair is draws[i] for i in uncertified) else None
    found = driver_weave.plannable(brief=_Brief(seed=7), pair=draws[0], replan=_replan([]), model=None, tracer=tracer,
                                   certify=certify)
    return found, tracer.lines


def check_an_uncertified_subject_gives_way_to_the_next_certified_one(monkeypatch) -> None:
    # The drawn subject plans but its certificate does not cover the plan: it is passed over BEFORE any weave, its plan
    # untraced, and the next certified subject is taken with its own plan.
    drawn, plays = _triple(), _other_cs2(_triple(), -2)
    (pair, plan, offset), lines = _certified(monkeypatch, [drawn, plays], {0})
    assert (pair, plan, offset) == (plays, _PlanOf(plays), 1)
    assert lines == ["L1 Plan for draw 2"], "the uncertified subject's plan states nothing"


def check_a_pool_no_subject_of_which_is_certified_is_refused(monkeypatch) -> None:
    # MUST-REJECT: every plannable subject uncertified -- the piece refuses, never weaves an uncertified one.
    monkeypatch.setattr(driver_weave, "_CERTIFIED_WALK_CAP", 3)
    pairs = [_triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)]
    with pytest.raises(AssertionError, match="no eligible subject was certified within 3 draws"):
        _certified(monkeypatch, pairs, {0, 1, 2})


def _certifying(monkeypatch: pytest.MonkeyPatch, weave) -> None:
    monkeypatch.setattr(driver_weave_attempt, "complex_from_scoring", lambda *, pair, scoring, homes: None)
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "certify_strettos", lambda *, cx, plan, stamps: (plan, None))
    monkeypatch.setattr(driver_weave_attempt, "uncovered", lambda *, cx, plan, stamps: None)
    monkeypatch.setattr(driver_weave_attempt, "weave_against", weave)


def check_a_certified_subject_the_executor_refuses_is_refused_with_a_complaint(monkeypatch, caplog) -> None:
    # MUST-REJECT: the certificate passes but the executor finds no candidate -- the subject is refused (so the walk
    # draws the next) and the certificate gap is complained about; nothing is woven around it.
    def dead(*, pair, plan, brief, scoring, homes):
        raise AssertionError("weave Dm: no candidate for the block at bar 4")
    _certifying(monkeypatch, dead)
    executed: dict = {}
    with caplog.at_level("WARNING"):
        plan, why = driver_weave_attempt.certify(
            pair=_triple(), plan=_Named("its plan"), brief=_Brief(seed=7), scoring=None, executed=executed)
    assert why is not None and "no candidate for the block at bar 4" in why
    assert executed == {} and "CERTIFICATE GAP" in caplog.text


def check_a_woven_certified_subject_is_kept_so_it_is_woven_once(monkeypatch) -> None:
    woven = ([], (), object())
    calls: list[int] = []
    _certifying(monkeypatch, lambda *, pair, plan, brief, scoring, homes: calls.append(1) or woven)
    executed: dict = {}
    _plan, why = driver_weave_attempt.certify(
        pair=_triple(), plan=_Named("its plan"), brief=_Brief(seed=7), scoring=None, executed=executed)
    assert why is None and executed["woven"] is woven and calls == [1]
