"""Guards for the woven body's substitute-on-refuse loop and the weave material (finding #0376).

The pool's answer-clean walk can hand several draw offsets the same subject, and the weave is
deterministic (A005): a subject whose weave MATERIAL already refused must not be woven again.
REJECT halves (E007): a draw with DIFFERENT material after a refusal IS woven, and two pairs that
differ in a line have different material.

The deployed-stretto record (nvoice_parts.md S10.6 item 150): the loop returns the strettos the weave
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

# The woven body's realisation record, empty: the loop only carries it out with the pair that played.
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
    other = dataclasses.replace(pair, answer_type="tonal", cs1_transform="retrograde",
                                stretto_offset=Fraction(1, 8), subject_alteration=[0] * 13)
    assert pair_material(pair) == pair_material(other)


def check_pair_material_differs_when_a_line_differs() -> None:
    pair = _triple()
    assert pair_material(pair) != pair_material(_other_cs2(pair, -2))
    assert pair_material(pair) != pair_material(dataclasses.replace(pair, home_key="Dm"))


def check_from_pair_builds_the_complex_from_the_material() -> None:
    pair = _triple()
    lines, key, metre = pair_material(pair)
    band = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
    cx = from_pair(pair=pair, compass=band, bands=band, centres={0: 72, 1: 60, 2: 48},
                   parts=WeaveParts(order=(0, 1, 2), first=0, foundation=2))
    assert [(ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines] == list(lines)
    assert (cx.key, cx.metre) == (key, metre)


@dataclasses.dataclass(frozen=True)
class _Brief:
    seed: int
    draw_offset: int = 0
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


_DRAW0: _Named = _Named("draw 0 plan")


def _replan(planned: list[GeneratedSubjectPair]):
    """A fake ``Replan``: records each pair it plans, states one line naming its call, returns ``_PlanOf(pair)``."""
    def replan(*, pair, tracer):
        planned.append(pair)
        tracer.trace_decision(f"L1 Plan for draw {len(planned)}")
        return _PlanOf(pair)
    return replan


@dataclasses.dataclass(frozen=True)
class _Run:
    played: GeneratedSubjectPair
    plan: object
    woven: list[tuple[GeneratedSubjectPair, object]]
    planned: list[GeneratedSubjectPair]
    stamped: list[object]
    lines: list[str]


def _substitute(monkeypatch, draws: list[GeneratedSubjectPair], plays: GeneratedSubjectPair) -> _Run:
    """Run the loop over ``draws`` (the first is the pair passed in with the plan ``"draw 0 plan"``, the rest the
    re-draws) with a weave that refuses every pair but ``plays``."""
    woven: list[tuple[GeneratedSubjectPair, object]] = []
    planned: list[GeneratedSubjectPair] = []
    stamped: list[object] = []
    redraws = iter(draws[1:])
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair", lambda *, model, brief, tracer: next(redraws))

    def realise(*, pair, scoring, plan, homes, stamps, close):
        woven.append((pair, plan))
        return ([Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)], (), _NO_RECORD) \
            if pair is plays else None
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes", realise)
    # No real plan here: the interior stamps record the plan they were stamped from.
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: stamped.append(plan) or ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    tracer: _Lines = _Lines()
    played, plan, strettos, _record = driver_weave._weave_body_substituting(
        brief=_Brief(seed=7), plan=_DRAW0, first=0, replan=_replan(planned), pair=draws[0], scoring=None, model=None,
        all_notes=[], tracer=tracer)
    assert strettos == (), strettos
    return _Run(played, plan, woven, planned, stamped, tracer.lines)


def check_a_repeated_refused_subject_is_not_woven_again(monkeypatch) -> None:
    refused, plays = _triple(), _other_cs2(_triple(), -2)
    repeat = dataclasses.replace(refused)          # a fresh object, the same material
    run = _substitute(monkeypatch, [refused, repeat, repeat, plays], plays)
    assert run.played is plays
    assert [p for p, _plan in run.woven] == [refused, plays], [pair_material(p)[0][2] for p, _plan in run.woven]
    assert run.planned == [plays], "a repeated refused material is not planned again either"


def check_a_different_subject_after_a_refusal_is_woven(monkeypatch) -> None:
    first, second, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    run = _substitute(monkeypatch, [first, second, plays], plays)
    assert run.played is plays
    assert len(run.woven) == 3, run.woven


# --- R17: every substitute plays its own plan ------------------------------------------------------

def check_each_substitute_is_woven_against_its_own_plan_and_returns_it(monkeypatch) -> None:
    first, second, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    run = _substitute(monkeypatch, [first, second, plays], plays)
    assert run.woven == [(first, _DRAW0), (second, _PlanOf(second)), (plays, _PlanOf(plays))], run.woven
    assert run.stamped == [_DRAW0, _PlanOf(second), _PlanOf(plays)], "each plan's own cadences are stamped"
    assert run.plan == _PlanOf(plays), "the plan that comes back is the one that played"


def check_only_the_playing_substitutes_plan_reaches_the_trace(monkeypatch) -> None:
    # MUST-REJECT half: the refused substitute's plan (draw 1) states nothing; the player's (draw 2) is replayed
    # after the L2w Re-plan line.
    first, second, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    run = _substitute(monkeypatch, [first, second, plays], plays)
    assert run.lines == [
        "L2w Re-plan: the subject at draw_offset 2 plays its own plan (R17), stated below; the plan above was the "
        "subject's at draw_offset 0",
        "L1 Plan for draw 2"], run.lines


def _refusing(refuses: GeneratedSubjectPair, error: Exception, planned: list[GeneratedSubjectPair]):
    """A ``Replan`` that raises *error* for *refuses* and plans every other pair."""
    inner = _replan(planned)

    def replan(*, pair, tracer):
        if pair is refuses:
            raise error
        return inner(pair=pair, tracer=tracer)
    return replan


def _run_refusing(monkeypatch, draws, plays, replan):
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair", lambda *, model, brief, tracer, it=iter(draws[1:]): next(it))
    woven: list[GeneratedSubjectPair] = []

    def realise(*, pair, scoring, plan, homes, stamps, close):
        woven.append(pair)
        return ([], (), _NO_RECORD) if pair is plays else None
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes", realise)
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    played, plan, _s, _r = driver_weave._weave_body_substituting(
        brief=_Brief(seed=7), plan=_DRAW0, first=0, replan=replan, pair=draws[0], scoring=None, model=None,
        all_notes=[], tracer=_Lines())
    return played, plan, woven


def check_a_substitute_the_planner_refuses_is_refused_like_a_weave_refusal(monkeypatch) -> None:
    first, unplannable, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    planned: list[GeneratedSubjectPair] = []
    played, plan, woven = _run_refusing(monkeypatch, [first, unplannable, plays], plays,
                                        _refusing(unplannable, AssertionError("no anchor"), planned))
    assert (played, plan) == (plays, _PlanOf(plays))
    assert woven == [first, plays], "the unplannable substitute is never woven"


def check_a_planner_defect_that_is_not_a_refusal_propagates(monkeypatch) -> None:
    # MUST-REJECT: only the engine's refusal idiom (an assert) refuses a subject; any other error is a defect.
    first, broken, plays = _triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)
    with pytest.raises(TypeError, match="a defect"):
        _run_refusing(monkeypatch, [first, broken, plays], plays, _refusing(broken, TypeError("a defect"), []))


def check_the_drawn_subject_that_plays_is_not_planned_again(monkeypatch) -> None:
    pair = _triple()
    run = _substitute(monkeypatch, [pair], pair)
    assert (run.plan, run.planned, run.lines) == (_DRAW0, [], []), run


# --- the deployed-stretto record (design item 150) ------------------------------------------------

_STRETTO_5: DeployedStretto = DeployedStretto(bar=5, lead=2, follower=0, delay=Fraction(1, 2))


def _no_replan(*, pair, tracer):
    raise AssertionError("the drawn pair played; nothing is re-planned")


def check_the_loop_returns_and_traces_the_deployed_strettos(monkeypatch: pytest.MonkeyPatch) -> None:
    # The weave's record rides out of the loop with the pair that played, one L2w line per stretto.
    pair = _triple()
    note = Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)
    deployed = (_STRETTO_5, DeployedStretto(bar=9, lead=2, follower=0, delay=Fraction(1, 4)))
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes",
                        lambda *, pair, scoring, plan, homes, stamps, close: ([note], deployed, _NO_RECORD))
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    tracer: _Lines = _Lines()
    all_notes: list[Note] = []
    played, _plan, strettos, _record = driver_weave._weave_body_substituting(
        brief=_Brief(seed=7), plan=_Named("no plan"), first=0, replan=_no_replan, pair=pair, scoring=None, model=None,
        all_notes=all_notes, tracer=tracer)
    assert played is pair and strettos == deployed and all_notes == [note]
    assert tracer.lines == [
        "L2w Stretto bar 5: the subject sounded in v2 and, 1/2 later, in v0",
        "L2w Stretto bar 9: the subject sounded in v2 and, 1/4 later, in v0"], tracer.lines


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


def check_the_homes_are_drawn_once_on_the_seed_traced_and_kept_across_a_substitution(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """T1d.1, his R16: the parts' homes are the PLAN's (drawn once on the seed where the plan is finalised), traced,
    and handed to every weave attempt -- a substitute re-draws the material (draw_offset), never the homes."""
    drawn = PartHomes(homes=(PartHome(part=0, centre=74, half_width=5),))
    first, plays = _triple(), _other_cs2(_triple(), -2)
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair", lambda *, model, brief, tracer: plays)
    given: list[PartHomes] = []

    def realise(*, pair, scoring, plan, homes, stamps, close):
        given.append(homes)
        return ([Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)], (), _NO_RECORD) \
            if pair is plays else None
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes", realise)
    # No plan here: the loop's interior stamps (965c40c0a) read none -- a continuous genre's, empty.
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    tracer: _Lines = _Lines()
    driver_weave._weave_body_substituting(brief=_Brief(seed=7), plan=_Named("homed", part_homes=drawn), first=0,
                                          replan=_replan([]), pair=first, scoring=None, model=None, all_notes=[],
                                          tracer=tracer)
    assert given == [drawn, drawn], given
    assert tracer.lines[0] == "L2w Home part 0: centre 74, window (69, 79) (drawn)", tracer.lines


# --- first_plannable: the drawn subject is substitute 0 ----------------------------------------------------------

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


def check_a_pool_the_planner_refuses_entirely_is_refused(monkeypatch) -> None:
    # MUST-REJECT: no fallback plan; the piece refuses with the frame named.
    monkeypatch.setattr(driver_weave, "_PLAN_WALK_CAP", 3)
    pairs = [_triple(), _other_cs2(_triple(), -4), _other_cs2(_triple(), -2)]

    def refuse(*, pair, tracer):
        raise AssertionError("no plan")
    with pytest.raises(AssertionError, match="the planner refuses the first 3 subjects"):
        _first(monkeypatch, pairs, refuse)


def check_the_loop_starts_at_the_first_plannable_offset(monkeypatch) -> None:
    # The weave refuses the subject at offset 2; the next draw it asks for is offset 3.
    asked: list[int] = []
    at2, at3 = _triple(), _other_cs2(_triple(), -2)
    monkeypatch.setattr(driver_weave_attempt, "_draw_pair",
                        lambda *, model, brief, tracer: asked.append(brief.draw_offset) or at3)
    monkeypatch.setattr(driver_weave_attempt.weave_realise, "realise_notes",
                        lambda *, pair, scoring, plan, homes, stamps, close: ([], (), _NO_RECORD) if pair is at3 else None)
    monkeypatch.setattr(driver_weave_attempt, "interior_stamps", lambda *, plan, brief, scoring: ())
    monkeypatch.setattr(driver_weave_attempt, "final_close", lambda *, plan, brief, scoring: ())
    played, plan, _s, _r = driver_weave._weave_body_substituting(
        brief=_Brief(seed=7), plan=_Named("offset 2 plan"), first=2, replan=_replan([]), pair=at2, scoring=None, model=None,
        all_notes=[], tracer=_Lines())
    assert (played, plan, asked) == (at3, _PlanOf(at3), [3])
