"""The woven plan's plan-time contract (planner.woven_plan_contract, planner.woven_plan_fields; docs/Tier3_Design/fortspinnung/
plan_fidelity_spec.md S7 "Plan time"): checks R4, H6, H7, Q1-Q4, E13's plan half, E15's plan half and the K1 census.

Tier A: one hand-built woven-shaped plan (`_plan`: the surface fixture's three entries, one C-major episode over a
half-bar grid, a closing cadence) and one MUTATION per must-reject row; each pending member pinned. Tier C: the real
plan prefix of every woven roster genre (`tests.woven_real_plans`, never a named genre, M010) at seeds 1..2 holds the
contract, its pending fields are strict xfails per ruling, and K1's census runs seeds 1..8.
"""
import re
from collections import Counter
from dataclasses import make_dataclass, replace
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import yaml

from checker.woven_fidelity_types import BreachStatus, FidelityBreach
from common.constants import ROTATION_LEAD_STRATEGIES
from common.domain import EntrySpec, FormalPlan, ResolvedBrief
from common.domain_deviation import Deviation
from common.domain_development import PREP_DEVICE
from common.domain_presence import PresenceRest
from common.imitative_parts import lead_cycle
from common.testing.dto_builders import (a_brief, a_cadence_spec, a_entry_spec, a_episode_spec, a_grid, a_scoring,
                                         a_slot)
from planner.episode_sequence_draw import _TABLE as EPISODE_STEP_TABLE
from planner.woven_plan_contract import field_breaches, woven_plan_breaches
from planner.woven_plan_fields import PENDING_FIELDS, WOVEN_READERS
from tests.formed_scoring import formed
from tests.woven_real_plans import IMITATIVE_GENRES, all_woven, woven_plan
from tests.woven_surface_fixture import faithful_plan

_HALF: Fraction = Fraction(1, 2)
_SCORING = formed(a_scoring(), formation="keyboard_2")   # two parts; part 1 is the foundation
_SRC: Path = Path(__file__).resolve().parents[1] / "src"


def _plan(**changes: object) -> FormalPlan:
    """The faithful three entries, then a C episode over bars 4-5 (roots I IV V I by half bar), then a PAC at 6-7."""
    roots: tuple[int, ...] = (0, 5, 7, 0)
    episode_slots = tuple(a_slot(start=3 + i * _HALF, end=3 + (i + 1) * _HALF, root_pc=pc) for i, pc in enumerate(roots))
    grid = a_grid(slots=(*faithful_plan().harmonic_grid.slots, *episode_slots, a_slot(start=Fraction(5), end=Fraction(30))))
    plan = replace(faithful_plan(), total_bars=7, body_bars=7, harmonic_grid=grid, cadences=[a_cadence_spec(bar=7)],
                   episodes=[a_episode_spec(start_bar=4, bars=2, from_key="C", to_key="C", harmonic_progression=(1, 4, 5, 1))])
    return replace(plan, **changes)


def _brief(**changes: object) -> ResolvedBrief:
    return replace(a_brief(), **changes)


def _of(fact: str, breaches: list[FidelityBreach]) -> list[FidelityBreach]:
    return [b for b in breaches if b.fact == fact]


def _check(plan: FormalPlan | None = None, brief: ResolvedBrief | None = None) -> list[FidelityBreach]:
    return woven_plan_breaches(plan or _plan(), brief or _brief(), scoring=_SCORING)


def _unrecorded_fields(breaches: list[FidelityBreach]) -> list[str]:
    return [b.detail for b in _of("R4", breaches) if b.status == BreachStatus.UNRECORDED]


# --- R4 woven_plan_field_whitelist -------------------------------------------------------------------------------

def check_r4_admits_the_hand_plan() -> None:
    assert _unrecorded_fields(_check()) == []


def check_r4_refuses_a_breath_plan() -> None:
    found = _unrecorded_fields(_check(plan=_plan(breath_plan=object())))
    assert len(found) == 1 and found[0].startswith("FormalPlan.breath_plan")


def check_r4_refuses_an_exchange_interval_and_e13_names_it() -> None:
    plan = _plan(episodes=[replace(_plan().episodes[0], exchange_interval=10)])
    breaches = _check(plan=plan)
    assert [d.split(" ")[0] for d in _unrecorded_fields(breaches)] == ["EpisodeSpec.exchange_interval"]
    assert [(b.bar, b.status) for b in _of("E13", breaches)] == [(4, BreachStatus.UNRECORDED)]


def check_r4_refuses_a_new_field_until_it_is_listed() -> None:
    novel = make_dataclass("EntrySpec", [("novel", int, 0)], bases=(EntrySpec,), frozen=True)
    entry = novel(**{**vars(a_entry_spec(cause="exposition")), "novel": 1})
    found = _unrecorded_fields(field_breaches(_plan(entries=[entry]), _brief()))
    assert [d.split(" ")[0] for d in found] == ["EntrySpec.novel"]


def check_r4_reports_a_modulating_device_pending() -> None:
    plan = _plan(episodes=[replace(_plan().episodes[0], device="D.modulate")])
    found = [b for b in _of("R4", _check(plan=plan)) if b.detail.startswith("EpisodeSpec.device")]
    assert len(found) == 1 and "pending S7" in found[0].detail and found[0].member is None


def check_r4_admits_the_dominant_prep_device() -> None:
    plan = _plan(episodes=[replace(_plan().episodes[0], device=PREP_DEVICE)])
    assert not [b for b in _of("R4", _check(plan=plan)) if b.detail.startswith("EpisodeSpec.device")]


@pytest.mark.parametrize("field", ["carry", "start_offset", "overhang"])
def check_r4_refuses_a_non_zero_offset_unrecorded_r5(field: str) -> None:
    """His R5: a woven plan carries no start_offset / overhang / carry (the fields left PENDING_FIELDS), so one
    populated is an unrecorded breach of the whitelist."""
    entry = replace(faithful_plan().entries[2], **{field: Fraction(1, 8)})
    plan = _plan(entries=[*faithful_plan().entries[:2], entry])
    found = [b for b in _of("R4", _check(plan=plan)) if b.detail.startswith(f"EntrySpec.{field}")]
    assert [(b.member, b.status, b.bar) for b in found] == [(None, BreachStatus.UNRECORDED, 3)]


def check_r4_pins_the_episode_pair_pending_r18() -> None:
    found = {b.detail.split(" ")[0]: (b.member, b.status) for b in _of("R4", _check())}
    assert found["EpisodeSpec.follower_voice"] == (Deviation.UNREAD_EPISODE_PAIR, BreachStatus.PENDING)


def check_r4_admits_the_resolver_default_and_refuses_another_cell_source() -> None:
    assert _unrecorded_fields(_check(brief=_brief(cell_source="mined"))) == []
    assert [d.split(" ")[0] for d in _unrecorded_fields(_check(brief=_brief(cell_source="elsewhere")))] == [
        "ResolvedBrief.cell_source"]


def check_a_presence_rest_for_a_breath_is_refused_at_construction() -> None:
    # R4's fourth must-reject row: the domain refuses the cause itself (PRESENCE_REST_CAUSES), before any plan holds it.
    with pytest.raises(AssertionError):
        PresenceRest(part=0, start=Fraction(0), end=Fraction(1, 4), cause="breath")


def _reads(module: str, field: str) -> bool:
    """Whether *module* (dotted, under src/) reads `.field` -- how each WOVEN_READERS row is confirmed."""
    path: Path = _SRC / (module.replace(".", "/") + ".py")
    return path.is_file() and re.search(r"\." + re.escape(field) + r"\b", path.read_text(encoding="utf-8")) is not None


def check_every_listed_reader_reads_its_field() -> None:
    assert [k for k, module in WOVEN_READERS.items() if not _reads(module, k.split(".")[1])] == []


def check_the_reader_confirmation_refuses_a_module_that_does_not_read() -> None:
    assert not _reads("weave.weaver", "climax_bar") and not _reads("weave.no_such_module", "entries")


# --- H6 / H7 -----------------------------------------------------------------------------------------------------

def _with_slot(index: int, **changes: object) -> FormalPlan:
    """The hand plan with episode half bar *index*'s slot changed."""
    slots = list(_plan().harmonic_grid.slots)
    at: int = next(i for i, s in enumerate(slots) if s.start == 3 + index * _HALF)
    slots[at] = replace(slots[at], **changes)
    return _plan(harmonic_grid=a_grid(slots=tuple(slots)))


def check_h6_admits_the_hand_plan() -> None:
    assert _of("H6", _check()) == []


def check_h6_refuses_a_half_bar_off_its_progression() -> None:
    found = _of("H6", _check(plan=_with_slot(1, root_pc=2)))
    assert [(b.bar, b.status) for b in found] == [(4, BreachStatus.UNRECORDED)]


@pytest.mark.parametrize("marker", [{"is_dominant_prep": True}, {"seam_grade": "approach", "numeral": "V/V"}])
def check_h6_admits_a_marked_override(marker: dict[str, object]) -> None:
    assert _of("H6", _check(plan=_with_slot(3, root_pc=2, **marker))) == []


def check_h7_refuses_a_modulating_episode() -> None:
    plan = _plan(episodes=[replace(_plan().episodes[0], to_key="G")])
    assert [b.bar for b in _of("H7", _check(plan=plan))] == [4]


def check_h7_refuses_a_foreign_slot_in_the_window() -> None:
    assert [b.bar for b in _of("H7", _check(plan=_with_slot(2, local_key="G", root_pc=7)))] == [4]


def check_h7_admits_the_hand_plan() -> None:
    assert _of("H7", _check()) == []


# --- Q1 -----------------------------------------------------------------------------------------------------------

def check_q1_refuses_a_bar_length_off_the_metre() -> None:
    assert len(_of("Q1", _check(plan=_plan(bar_length=Fraction(3, 4))))) == 1


def check_q1_admits_the_metre() -> None:
    assert _of("Q1", _check()) == []


# --- Q2 -----------------------------------------------------------------------------------------------------------

def _slice() -> str:
    """The first slice of the mined episode-step table (data, never a named genre)."""
    return next(iter(yaml.safe_load(EPISODE_STEP_TABLE.read_text(encoding="utf-8"))["slices"]))


def _sequenced(step: int, device: str, bars: int, second_device: str | None = None) -> FormalPlan:
    first = a_episode_spec(start_bar=4, bars=bars, from_key="C", to_key="C")
    return _plan(episodes=[replace(first, sequence_step=step, device=device),
                           replace(first, start_bar=4 + bars, sequence_step=step, device=second_device or device)])


def check_q2_refuses_a_repeat_the_lawful_set_did_not_force() -> None:
    found = _of("Q2", _check(plan=_sequenced(3, "link", 1), brief=_brief(episode_sequences=_slice())))
    assert [(b.bar, b.status) for b in found] == [(5, BreachStatus.UNRECORDED)]


def check_q2_admits_a_repeat_the_drift_cap_forced() -> None:
    # Six one-bar units: a step of 1 drifts 5 > the cap, so a falling D.sequence panel may only fall a fifth.
    assert _of("Q2", _check(plan=_sequenced(3, "D.sequence.down", 6), brief=_brief(episode_sequences=_slice()))) == []


def check_q2_skips_a_genre_with_no_episode_sequences() -> None:
    assert _of("Q2", _check(plan=_sequenced(3, "link", 1))) == []


def check_q2_excepts_the_dominant_prep() -> None:
    plan = _sequenced(3, "link", 1, second_device=PREP_DEVICE)
    assert _of("Q2", _check(plan=plan, brief=_brief(episode_sequences=_slice()))) == []


# --- Q3 -----------------------------------------------------------------------------------------------------------

def check_q3_refuses_an_octave_answer_interval_over_a_dominant_answer() -> None:
    """Bound 2026-12-15: an octave exposition planned out of the home key is a breach, no longer a pending ruling."""
    found = _of("Q3", _check(brief=_brief(answer_interval=8)))   # the hand plan answers in G at bar 2
    assert len(found) == 1 and "bound" in found[0].detail and found[0].status == BreachStatus.UNRECORDED


def check_q3_admits_a_fifth_answer_interval() -> None:
    assert _of("Q3", _check(brief=_brief(answer_interval=5))) == []


# --- Q4 -----------------------------------------------------------------------------------------------------------

def _stretto_by(part: int) -> FormalPlan:
    entry = replace(faithful_plan().entries[2], treatment="stretto", lead_voice=part, delay=Fraction(1, 4))
    return _plan(entries=[*faithful_plan().entries[:2], entry])


@pytest.mark.parametrize("law", sorted(ROTATION_LEAD_STRATEGIES))
def check_q4_refuses_a_rotation_stretto_led_by_a_manual(law: str) -> None:
    found = _of("Q4", _check(plan=_stretto_by(0), brief=_brief(lead_strategy=law)))
    assert [(b.bar, b.part) for b in found] == [(3, 0)]


def check_q4_admits_the_foundation_lead_and_another_law() -> None:
    law: str = sorted(ROTATION_LEAD_STRATEGIES)[0]
    assert _of("Q4", _check(plan=_stretto_by(1), brief=_brief(lead_strategy=law))) == []
    assert _of("Q4", _check(plan=_stretto_by(0), brief=_brief(lead_strategy="round_robin"))) == []


# --- E13 / E15 ----------------------------------------------------------------------------------------------------

def check_e13_refuses_a_brief_deploying_an_exchange() -> None:
    assert [b.bar for b in _of("E13", _check(brief=_brief(deploy_exchange=(8,))))] == [0]


def check_e13_admits_a_plan_claiming_none() -> None:
    assert _of("E13", _check()) == []


def check_e15_refuses_overlapping_entries() -> None:
    entries = [a_entry_spec(bar=1, entry_bars=2, cause="exposition"), a_entry_spec(bar=2, lead_voice=1, cause="trade")]
    assert [(b.bar, b.part) for b in _of("E15", _check(plan=_plan(entries=entries)))] == [(2, 1)]


def check_e15_admits_the_hand_plan() -> None:
    assert _of("E15", _check()) == []


# --- Tier C: real woven plans --------------------------------------------------------------------------------------

_SEEDS: tuple[int, ...] = (1, 2)
_PENDING_R4 = re.compile(r"^(?P<key>\w+\.\w+) populated at [^:]+: pending (?P<ruling>\w+) ")


@pytest.mark.parametrize("seed", _SEEDS)
@pytest.mark.parametrize("genre", IMITATIVE_GENRES)
def check_real_woven_plan_holds_the_contract(genre: str, seed: int) -> None:
    found = woven_plan(genre, seed)
    if found is None:
        pytest.skip(f"{genre} seed {seed} is not woven")
    breaches = woven_plan_breaches(found.spun.plan, found.spun.brief, scoring=found.spun.scoring)
    unexpected = [b.line for b in breaches if not _PENDING_R4.match(b.detail)]
    assert unexpected == []


@cache
def _pending_counts() -> Counter[str]:
    """Each pending ruling's populated-field count over every woven plan at Tier C's seeds."""
    counts: Counter[str] = Counter()
    for _genre, _seed, found in all_woven(_SEEDS):
        for b in field_breaches(found.spun.plan, found.spun.brief):
            match = _PENDING_R4.match(b.detail)
            counts.update([match.group("ruling")] if match else [])
    return counts


@pytest.mark.parametrize("ruling", [pytest.param(r, marks=pytest.mark.xfail(strict=True, reason=r))
                                    for r in sorted({p.ruling for p in PENDING_FIELDS.values()})])
def check_no_woven_plan_populates_a_pending_field(ruling: str) -> None:
    # The PLANNED fact: no woven plan populates a field the woven path cannot read. Strict xfail per ruling: when a
    # ruling is given and its fields go, the XPASS is loud and the field leaves PENDING_FIELDS in that commit.
    assert _pending_counts()[ruling] == 0


def check_no_woven_plan_answers_out_of_key_under_an_octave_interval() -> None:
    # his R12 (2026-10-05) removed answer_interval 8 from the fugal woven genres; the invention keeps it, BOUND
    # (2026-12-15): its pair answers at the octave, so its exposition plans no entry out of the home key.
    assert [(g, s) for g, s, f in all_woven(_SEEDS)
            if _of("Q3", woven_plan_breaches(f.spun.plan, f.spun.brief, scoring=f.spun.scoring))] == []


# --- K1 tier_d_fact_coverage ------------------------------------------------------------------------------------

_K1_SEEDS: tuple[int, ...] = tuple(range(1, 9))
FACT_KINDS: tuple[str, ...] = ("presence rest", "interior cadence", "inversion", "stretto", "mirror", "slid entry",
                               "dominant_prep episode", "free part")


def planned_kinds(found) -> set[str]:
    """The fact kinds one real woven plan plans."""
    plan, treatments = found.spun.plan, {e.treatment for e in found.spun.plan.entries}
    return {kind for kind, planned in (
        ("presence rest", bool(plan.presence_rests)),
        ("interior cadence", any(c.bar <= plan.body_bars for c in plan.cadences)),
        ("inversion", "inversion" in treatments), ("stretto", "stretto" in treatments),
        ("mirror", "mirror_stretto" in treatments), ("slid entry", any(e.start_offset > 0 for e in plan.entries)),
        ("dominant_prep episode", any(e.device == PREP_DEVICE for e in plan.episodes)),
        ("free part", len(lead_cycle(found.spun.scoring.formation)) > found.pair.line_count)) if planned}


def plannable_kinds(found, draws: list) -> set[str]:
    """The kinds the genre CAN plan on these seeds, derived from its brief (its yaml), its formation and the subjects
    its seeds DRAW, never hand-named: a stretto (and the slide a delayed entry makes) needs a drawn subject that
    certifies a stretto offset, a mirror one that certifies an inversion stretto offset -- the yaml allowing a device
    the draw never certifies plans none (measured 2026-10-05: three woven genres draw no stretto-certifying subject on
    seeds 1..8, though 71 of the frame's 347 rows certify one; Tier D's seed selection is S8.5's)."""
    brief, formation = found.spun.brief, found.spun.scoring.formation
    stretto: bool = any(w.pair.stretto_offsets for w in draws)
    cannot = {kind for kind, excluded in (
        ("interior cadence", brief.continuous_flow),
        ("mirror", not brief.deploy_mirror_stretto or not any(w.pair.inversion_stretto_offsets for w in draws)),
        ("stretto", brief.stretto == "none" or not stretto),
        # His R5 (2026-10-05, spec S11): start_offset / overhang / carry are DELETED for woven plans, so a woven plan
        # is never required to plan a slide (measured 2026-10-06: no seed 1..24 of the three-part genres plans one).
        ("slid entry", True),
        ("presence rest", dict(formation.handoff_marks).get("entry", 0.0) == 0.0),
        ("free part", len(lead_cycle(formation)) <= found.pair.line_count)) if excluded}
    return set(FACT_KINDS) - cannot


def greedy_cover(per_seed: dict[int, set[str]], wanted: set[str]) -> list[int]:
    """The fewest seeds (greedy) whose plans together plan every kind of *wanted* they can."""
    chosen: list[int] = []
    left: set[str] = wanted & set().union(*per_seed.values())
    while left:
        best: int = max(per_seed, key=lambda s: (len(per_seed[s] & left), -s))
        chosen.append(best)
        left -= per_seed[best]
    return chosen


def check_greedy_cover_refuses_a_missing_kind() -> None:
    # K1's must-reject: presence rests plannable but planned by no seed are left over, by name.
    per_seed = {1: {"inversion"}, 2: {"inversion", "stretto"}}
    wanted = {"inversion", "stretto", "presence rest"}
    assert greedy_cover(per_seed, wanted) == [2]
    assert wanted - set().union(*(per_seed[s] for s in greedy_cover(per_seed, wanted))) == {"presence rest"}


def _planned_or_form_refused(genre: str, seed: int):
    """The seed's woven plan, or None where the planner REFUSES its form by name (`driver_weave.form_refusal`: "choose
    another seed") -- the one refusal a sweep may step over. Seed 3 of fugue and trio is such a seed since the 2026-11-23
    renames (fugue4 -> fugue, 106ac80e5 trio): the genre name salts the draw, and that seed's key areas leave no
    development walk without a W1 run above Bach's bound. Any other refusal still fails the sweep."""
    try:
        return woven_plan(genre, seed)
    except AssertionError as refusal:
        assert "a seed whose FORM cannot be planned" in str(refusal), refusal
        return None


@pytest.mark.parametrize("genre", IMITATIVE_GENRES)
def check_k1_every_plannable_fact_kind_is_planned_by_some_seed(genre: str) -> None:
    if woven_plan(genre, _K1_SEEDS[0]) is None:
        pytest.skip(f"{genre} is not woven")
    plans = {seed: found for seed in _K1_SEEDS if (found := _planned_or_form_refused(genre, seed)) is not None}
    assert _K1_SEEDS[0] in plans, f"{genre}: woven at seed 1 but not at every seed"
    assert 2 * len(plans) > len(_K1_SEEDS), f"{genre}: the planner's form refusal took most of {list(_K1_SEEDS)}"
    per_seed: dict[int, set[str]] = {seed: planned_kinds(found) for seed, found in plans.items()}
    wanted: set[str] = plannable_kinds(plans[_K1_SEEDS[0]], list(plans.values()))
    cover: list[int] = greedy_cover(per_seed, wanted)
    missing: set[str] = wanted - set().union(*(per_seed[s] for s in cover))
    assert not missing, f"{genre}: plannable but planned by no seed of {list(_K1_SEEDS)}: {sorted(missing)} (cover {cover})"
