"""E12 plan_holds_for_played_pair (planner.plan_pair_agreement; docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7
"Substitution time"), REPORT-ONLY: every pair-derived plan field re-derived for the pair that PLAYED.

Tier A: a plan whose exposition is keyed by the planner's own `exposition_key` for a TONAL pair (its answer split into
key windows), checked against that pair (admit: zero disagreements) and a REAL-answer substitute (reject: the residue,
PLAN_PAIR_RESIDUE, unlawful since his R17); a mirror stretto, a stretto and a ledger ordinal the played pair does not certify.
Tier C: the real plan of every woven roster genre agrees with its own pair, and its draw-offset substitutes' residues
are all PLAN_PAIR_RESIDUE, and the plan the driver builds for a substitute (R17: compose's `_planned` re-plans it)
agrees with it.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from checker.woven_fidelity_types import BreachStatus, FidelityBreach
from common.constants import MINED_DIR
from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, HarmonicSlot, ResolvedBrief
from common.domain_deviation import Deviation
from common.testing.dto_builders import a_brief, a_cadence_spec, a_entry_spec, a_grid, a_pair, a_plan, a_slot
from counterpoint.answer_transposition import answer_step_runs
from exordium.exordium_recipe import answer_voices
from planner.entry_planner_answer import exposition_key
from planner.plan_pair_agreement import plan_pair_breaches
from theory.grid_harmony import natural_scale_pcs
from tests.woven_real_plans import IMITATIVE_GENRES, all_woven, substitute, substitute_pair, woven_plan

_TONAL: GeneratedSubjectPair = a_pair(subject_degrees=[1, 5, 4, 3], subject_pitch_levels=[0, 4, 3, 2])
_REAL: GeneratedSubjectPair = a_pair()
_BRIEF: ResolvedBrief = a_brief()


def _exposition(pair: GeneratedSubjectPair) -> list[EntrySpec]:
    """Two exposition entries keyed for *pair* by the planner's own function, as `entry_planner_spans` keys them."""
    voices, runs = answer_voices(_BRIEF.exordium), answer_step_runs(pair)
    keyed = [exposition_key(home=_BRIEF.home_key, index=i, voice=i, answer_type=pair.answer_type,
                            answer_voices=voices, answer_runs=runs) for i in (0, 1)]
    return [replace(a_entry_spec(bar=i + 1, lead_voice=i, local_key=key, cause="exposition"), key_windows=windows)
            for i, (key, windows) in enumerate(keyed)]


def _tonic(start: Fraction, end: Fraction, key: str, degree: int = 1) -> HarmonicSlot:
    return a_slot(start=start, end=end, local_key=key, root_pc=natural_scale_pcs(key)[degree - 1])


def _entry_slots(e: EntrySpec) -> list[HarmonicSlot]:
    """One tonic slot per key window of *e* (its whole bar where it has none)."""
    windows = e.key_windows or ((Fraction(0), e.local_key),)
    starts: list[Fraction] = [e.bar - 1 + offset for offset, _key in windows] + [Fraction(e.bar)]
    return [_tonic(lo, hi, key) for (_o, key), lo, hi in zip(windows, starts, starts[1:])]


def _plan(entries: list[EntrySpec], fit: dict[int, int] | None = None) -> FormalPlan:
    """*entries* then a cadence, over a grid of each entry window's tonic (so the slot fit compares nothing there: a
    grid tonic may be a key arrival, whatever the pair) -- save the bars *fit* roots on another degree."""
    bars: int = max(e.bar for e in entries) + 2
    slots = [s for e in entries for s in _entry_slots(e)] + [_tonic(Fraction(b - 1), Fraction(b), "C")
                                                              for b in range(max(e.bar for e in entries) + 1, bars + 1)]
    slots = [_tonic(s.start, s.end, s.local_key, (fit or {}).get(int(s.start) + 1, 1)) for s in slots]
    return a_plan(total_bars=bars, body_bars=bars, entries=entries, cadences=[a_cadence_spec(bar=bars)],
                  harmonic_grid=a_grid(slots=tuple(slots)))


def check_a_slot_fit_the_played_pair_contradicts_is_a_residue() -> None:
    # Subject D E F G (crotchets) on the strong beats sounds 2 and 4: its best fit is ii; the example pair's C D E C
    # sounds 1 and 3: I. A grid ii planned for the first pair is a residue under the second.
    planned = a_pair(subject_degrees=[2, 3, 4, 5], subject_pitch_levels=[1, 2, 3, 4])
    plan = _plan([a_entry_spec(bar=1, cause="exposition"), a_entry_spec(bar=2, cause="arrival")], fit={2: 2})
    assert _residues(plan, planned) == []
    found = _residues(plan, _REAL)
    assert [b.bar for b in found] == [2] and "entry-slot fit" in found[0].detail


def _residues(plan: FormalPlan, played: GeneratedSubjectPair, brief: ResolvedBrief = _BRIEF) -> list[FidelityBreach]:
    found = plan_pair_breaches(plan, brief, played)
    assert all((b.fact, b.member, b.status) == ("E12", Deviation.PLAN_PAIR_RESIDUE, BreachStatus.UNLAWFUL)
               for b in found), [b.line for b in found]
    return found


def check_the_tonal_fixture_splits_its_answer() -> None:
    assert _exposition(_TONAL)[1].key_windows and not _exposition(_REAL)[1].key_windows


def check_the_planned_pair_agrees_with_its_plan() -> None:
    assert _residues(_plan(_exposition(_TONAL)), _TONAL) == []


def check_a_real_substitute_for_a_tonal_plan_is_a_residue() -> None:
    found = _residues(_plan(_exposition(_TONAL)), _REAL)
    assert [(b.bar, b.part) for b in found] == [(2, 1)] and "exposition key" in found[0].detail


def _device(treatment: str, delay: Fraction | None, combination: int | None = None) -> FormalPlan:
    device = replace(a_entry_spec(bar=3, treatment=treatment, delay=delay, cause="pile"), combination=combination)
    return _plan([*_exposition(_REAL), device])


@pytest.mark.parametrize("treatment, offsets", [("mirror_stretto", "inversion_stretto_offsets"),
                                                ("stretto", "stretto_offsets")])
def check_a_delay_the_played_pair_does_not_certify_is_a_residue(treatment: str, offsets: str) -> None:
    certified = replace(_REAL, **{offsets: ((Fraction(1, 4), 0.5, 0.9),)})
    assert _residues(_device(treatment, Fraction(1, 4)), certified) == []
    found = _residues(_device(treatment, Fraction(1, 4)), _REAL)    # the example pair certifies no delay
    assert [b.bar for b in found] == [3] and f"{treatment} delay" in found[0].detail


def check_a_ledger_ordinal_the_played_pair_places_otherwise_is_a_residue() -> None:
    # The played pair certifies no stretto, so its ledger's ordinal 0 is its inversion, not the planned stretto.
    slices = sorted(p.parent.name for p in MINED_DIR.glob("*/entry_spacing.yaml"))
    brief = replace(_BRIEF, device_grammar=slices[0], stretto="optional")
    found = [b for b in _residues(_device("stretto", Fraction(1, 4), combination=0), _REAL, brief)
             if b.detail.startswith("treatment")]
    assert [b.bar for b in found] == [3]


# --- Tier C ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("seed", (1, 2))
@pytest.mark.parametrize("genre", IMITATIVE_GENRES)
def check_a_real_woven_plan_agrees_with_its_own_pair(genre: str, seed: int) -> None:
    found = woven_plan(genre, seed)
    if found is None:
        pytest.skip(f"{genre} seed {seed} is not woven")
    assert [b.line for b in plan_pair_breaches(found.spun.plan, found.spun.brief, found.pair)] == []


@pytest.mark.parametrize("genre", IMITATIVE_GENRES)
def check_a_substitute_reports_only_residues(genre: str) -> None:
    found = woven_plan(genre, 1)
    if found is None:
        pytest.skip(f"{genre} is not woven")
    _residues(found.spun.plan, substitute_pair(genre, 1, 1), found.spun.brief)


def check_every_substitute_agrees_with_the_plan_it_plays() -> None:
    """R17: a substitute plays the plan built for IT (the planner run on the substitute, as `driver._planned` runs
    it), which agrees with it field by field."""
    found = [(g, s) for g, s, f in all_woven()
             if plan_pair_breaches(substitute(g, s).spun.plan, f.spun.brief, substitute(g, s).pair)]
    assert found == []
