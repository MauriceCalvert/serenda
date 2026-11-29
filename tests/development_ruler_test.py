"""THE RULER (W1 layout settle, LS2.4): no plan carries a W1 run of equal gaps above Bach's bound.

Bob's sentence made falsifiable -- after the exposition *"the subject returns in G every three
bars, like a clock striking"*. The statistic is in SUBJECT LENGTHS: consecutive gaps above
`1 + 1/4` of a subject, each within 1/4 of the run's first. A run of forced gaps alone is the key
planner's journey and is named, never conditioned. The bound is Bach's own longest run over the
slice, read from the committed `entry_spacing.yaml` by the same statistic.

It REPLACES the bar-bin envelope check, which admitted the failed duetto's list (its 2-3 bin at
0.571 against a p90 of 0.667): bins in bars compared with Bach's bars, across his subjects of 1/2
to 6 3/8 bars, were never commensurate. The unit fixtures are authored; the plan-level sweep is
compose-free and reads the areas off the plan (E008: nothing is compared with past output).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import _ROOT, MIN_EPISODE_BARS
from common.domain import FormalPlan, GeneratedSubjectPair, ResolvedBrief
from planner.development_ruler import bach_bound, equal_gap_run, forced_gaps
from tests.genre_fixture import form_field, roster_genres_of

_FORM: str = "imitative"
_SLICE: str = form_field(form=_FORM, field="device_grammar")
_SEEDS: tuple[int, ...] = (1, 1000, 1001, 1002, 1003, 1004)
_KEYS: tuple[str, ...] = ("C", "G")
# What a development refusal must name (LS2.2 / build step 13): the key areas it could not seat,
# and that it never shortened a block or relaxed the bound to compose. Any other refusal is not
# the layout's and fails the sweep.
_REFUSAL_NAMES: tuple[str, ...] = ("key area", "(L021)")
# The other refusal a one-subject plan may name, since c8761d3ee (2026-11-22): an entry this subject cannot seat free of
# checker ERRORs. It is the SUBJECT's, not the layout's -- the driver's plan walk draws the next subject past it
# (plan_execute.md S7.4.1 (C)) -- and this test plans the one drawn subject with no walk.
_SUBJECT_REFUSAL: str = "the subject cannot carry this entry"
# The failed duetto G/1's whole entry list at a 1-bar subject (the gate read): gaps
# 1 1 3 3 3 3 3 4 3 3 1 1 1 3 4 5 -- five equal 3-bar gaps, a W1 run of 5.
_DUETTO_G1: tuple[int, ...] = (1, 2, 3, 6, 9, 12, 15, 18, 22, 25, 28, 29, 30, 31, 34, 38, 43)


def _gaps(*, bars: tuple[int, ...] | list[int], entry_bars: int = 1) -> list[Fraction]:
    return [Fraction(b - a, entry_bars) for a, b in zip(bars, bars[1:])]


def _sl(*values: int | Fraction | str) -> list[Fraction]:
    return [Fraction(v) for v in values]


# ---------------------------------------------------------------------------
# The statistic
# ---------------------------------------------------------------------------


def check_the_failed_duettos_clock_is_rejected() -> None:
    """MUST REJECT: the list Bob heard as a clock is a W1 run of 5, above Bach's bound."""
    w1, journey = equal_gap_run(gaps_sl=_gaps(bars=_DUETTO_G1))
    assert (w1, journey) == (5, 0)
    assert w1 > bach_bound(slice_name=_SLICE)


def check_an_exposition_chain_is_exempt() -> None:
    """Entries one subject apart ARE equal spacing, and Bach writes them: exempt, not a run."""
    assert equal_gap_run(gaps_sl=_gaps(bars=[1, 2, 3, 4])) == (0, 0)


def check_the_exempt_band_is_inclusive_of_a_subject_and_a_quarter() -> None:
    """At or below `1 + 1/4` SL is the pile class widened by the tolerance; just above is a run."""
    assert equal_gap_run(gaps_sl=_sl("5/4", "5/4", "5/4")) == (0, 0)
    assert equal_gap_run(gaps_sl=_sl("3/2", "3/2", "3/2")) == (3, 0)


def check_a_gap_within_a_quarter_of_the_first_extends_the_run() -> None:
    assert equal_gap_run(gaps_sl=_sl(3, "13/4", 3)) == (3, 0)


def check_a_gap_half_a_subject_off_breaks_the_run() -> None:
    assert equal_gap_run(gaps_sl=_sl(3, "7/2", 3)) == (1, 0)


def check_a_run_is_anchored_on_its_own_first_gap() -> None:
    """3, 13/4, 7/2, 7/2: 7/2 is half a subject from 3 but a quarter from 13/4, so the run that
    starts at 13/4 is three long. A scan that only restarts where a run breaks misses it."""
    assert equal_gap_run(gaps_sl=_sl(3, "13/4", "7/2", "7/2")) == (3, 0)


def check_a_forced_index_outside_the_gaps_is_refused() -> None:
    """MUST REJECT."""
    with pytest.raises(AssertionError, match="fall outside"):
        equal_gap_run(gaps_sl=_sl(3, 3), forced=frozenset({2}))


# ---------------------------------------------------------------------------
# Forced gaps: the journey's own clock
# ---------------------------------------------------------------------------


def check_five_three_bar_areas_are_the_journeys_run_not_w1s() -> None:
    """Five 3-bar areas at a 1-bar subject (minimum 3) each seat their arrival cell and nothing
    else: every gap is forced, so the run of 5 is the journey's and W1's is 0."""
    bars = [4, 7, 10, 13, 16, 19]
    forced = forced_gaps(
        bars=bars, area_starts=[4, 7, 10, 13, 16], area_lengths=[3, 3, 3, 3, 3],
        arrivals=[7, 10, 13, 16, 19], minimum=3)
    assert forced == frozenset({0, 1, 2, 3, 4})
    assert equal_gap_run(gaps_sl=_gaps(bars=bars), forced=forced) == (0, 5)


def check_a_six_bar_areas_clock_is_w1s() -> None:
    """MUST REJECT: a 6-bar area (2 x minimum) seats more than its arrival, so 18, 21, 24 are W1's
    own gaps; with the forced 24 -> 27 they make a W1 run of 3, above Bach's bound (the sinfonia
    C/1000 walk the fifth condition rejects)."""
    bars = [18, 21, 24, 27]
    forced = forced_gaps(
        bars=bars, area_starts=[18, 24], area_lengths=[6, 3], arrivals=[24, 27], minimum=3)
    assert forced == frozenset({2})
    w1, _journey = equal_gap_run(gaps_sl=_gaps(bars=bars), forced=forced)
    assert w1 == 3
    assert w1 > bach_bound(slice_name=_SLICE)


def check_a_w1_gap_extending_a_journey_clock_is_w1s_run() -> None:
    """Three forced gaps make a journey clock of 3 on their own; W1's gap after them extends it,
    so the whole run of 4 is W1's -- and the journey's 3 is still named."""
    assert equal_gap_run(gaps_sl=_sl(3, 3, 3, 3), forced=frozenset({0, 1, 2})) == (4, 3)


def check_a_gap_to_an_entry_that_is_not_the_next_arrival_is_not_forced() -> None:
    """A short area's first gap is forced only when it reaches the next arrival directly."""
    assert forced_gaps(
        bars=[10, 12, 15], area_starts=[10], area_lengths=[5], arrivals=[15],
        minimum=3) == frozenset()


def check_an_unordered_entry_list_is_refused() -> None:
    """MUST REJECT."""
    with pytest.raises(AssertionError, match="not strictly ascending"):
        forced_gaps(bars=[4, 7, 7, 10], area_starts=[4], area_lengths=[3], arrivals=[7],
                    minimum=3)


# ---------------------------------------------------------------------------
# The bound: Bach's, from the artefact
# ---------------------------------------------------------------------------


def check_the_bound_is_bachs_longest_run_recomputed_from_the_artefact() -> None:
    """Recomputed here from the committed file itself, each work's ruled gaps over its own
    subject; below the failed duetto's 5."""
    doc = yaml.safe_load(
        (_ROOT / "data" / "mined" / _SLICE / "entry_spacing.yaml").read_text(encoding="utf-8"))
    ruled: str = doc["population"]["population_ruling"]
    runs: list[int] = []
    for data in doc["per_work"].values():
        subject = Fraction(str(data["subject_whole_notes"])) / Fraction(*data["metre"])
        runs.append(equal_gap_run(
            gaps_sl=[Fraction(str(g)) / subject for g in data[ruled]["gaps_bars"]])[0])
    assert bach_bound(slice_name=_SLICE) == max(runs)
    assert bach_bound(slice_name=_SLICE) < equal_gap_run(gaps_sl=_gaps(bars=_DUETTO_G1))[0]


def _authored(*, tmp_path: Path, per_work: str) -> Path:
    path = tmp_path / "entry_spacing.yaml"
    path.write_text(
        f"population: {{population_ruling: exact}}\nper_work:\n{per_work}", encoding="utf-8")
    return path


def check_an_authored_slice_gives_its_own_bound(tmp_path: Path) -> None:
    """A 2-bar subject with gaps 6 6 2 4 4 4 bars: 3 3 1 2 2 2 SL, so the longest run is 3."""
    path = _authored(tmp_path=tmp_path, per_work=(
        '  W: {metre: [4, 4], subject_whole_notes: "2", '
        'exact: {gaps_bars: ["6", "6", "2", "4", "4", "4"]}}\n'))
    assert bach_bound(slice_name="fixture", path=path) == 3


def check_a_work_without_its_ruled_gaps_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: faulty data refuses, naming the work and the missing list."""
    path = _authored(tmp_path=tmp_path, per_work=(
        '  W: {metre: [4, 4], subject_whole_notes: "1", all: {gaps_bars: ["3"]}}\n'))
    with pytest.raises(AssertionError, match="carries no `exact.gaps_bars` list"):
        bach_bound(slice_name="fixture", path=path)


def check_a_slice_with_no_gap_above_the_band_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: a bound of 0 would refuse every development gap -- faulty data, re-mine."""
    path = _authored(tmp_path=tmp_path, per_work=(
        '  W: {metre: [4, 4], subject_whole_notes: "1", exact: {gaps_bars: ["1", "1"]}}\n'))
    with pytest.raises(AssertionError, match="re-mine the slice"):
        bach_bound(slice_name="fixture", path=path)


# ---------------------------------------------------------------------------
# Plan level: every roster genre on the Form, compose-free
# ---------------------------------------------------------------------------


def _plan(
    *, genre: str, seed: int, key: str,
) -> tuple[ResolvedBrief, GeneratedSubjectPair, FormalPlan]:
    """The driver's own chain up to the plan, and nothing after it. Imported here, not at the
    top, so the unit fixtures above collect without the whole planner (the distribution test's
    convention)."""
    from brief.brief_resolver import resolve
    from composition_model import get_model
    from driver_resolve import _resolve_scoring
    from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
    from planner import formal_planner
    from tracer import NULL_TRACER
    brief_dict: dict = {"genre": genre, "home_key": key, "seed": seed}
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    model = get_model(brief.composition_model)
    pair = model.generate_pair(brief=brief, tracer=NULL_TRACER)
    assert pair is not None, f"{genre} seed {seed} in {key} drew no subject pair"
    plan: FormalPlan = formal_planner.plan(
        brief=brief, pair=pair, scoring=_resolve_scoring(brief=brief, humanise_profile=None)[0],
        tension_curve=resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect),
        tracer=NULL_TRACER, model=model)
    return brief, pair, plan


def _runs_of(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, plan: FormalPlan,
) -> tuple[int, int]:
    """(W1 run, journey run) of the plan's whole entry list, its areas read off the plan: the
    arrival entries cut the development, the peroration ends it, interior cadences own their
    bars."""
    from planner.development_tiler import segments_of
    from planner.entry_planner_spans import _entry_bars
    entry_bars: int = _entry_bars(pair)
    bars: list[int] = sorted({e.bar for e in plan.entries})
    perorations: list[int] = [e.bar for e in plan.entries if e.cause == "peroration"]
    assert len(perorations) == 1 and perorations[0] == bars[-1], (
        f"the plan's entries end {bars[-3:]} and its perorations are {perorations}")
    arrivals: list[int] = sorted({e.bar for e in plan.entries if e.cause == "arrival"})
    areas: list[range] = segments_of(
        first_bar=1 + brief.voice_count * entry_bars, last_bar=perorations[0] - 1,
        boundaries=frozenset(arrivals),
        cadence_bars=frozenset(
            bar for c in plan.cadences for bar in range(c.bar - c.bars + 1, c.bar + 1)))
    forced: frozenset[int] = forced_gaps(
        bars=bars, area_starts=[a.start for a in areas], area_lengths=[len(a) for a in areas],
        arrivals=arrivals + perorations, minimum=entry_bars + MIN_EPISODE_BARS)
    return equal_gap_run(gaps_sl=_gaps(bars=bars, entry_bars=entry_bars), forced=forced)


@pytest.mark.parametrize("genre", roster_genres_of(form=_FORM))
def check_no_composing_plan_carries_a_w1_run_above_bachs_bound(genre: str) -> None:
    """Every seed and key: a plan that composes stays within the bound (the fifth condition), a
    plan that refuses names its key areas, and at least one plan per genre composes."""
    composed: int = 0
    refusals: list[str] = []
    for seed in _SEEDS:
        for key in _KEYS:
            try:
                brief, pair, plan = _plan(genre=genre, seed=seed, key=key)
            except AssertionError as refusal:
                refusals.append(f"seed {seed} {key}: {refusal}")
                continue
            w1, _journey = _runs_of(brief=brief, pair=pair, plan=plan)
            bound: int = bach_bound(slice_name=brief.device_grammar)
            assert w1 <= bound, (
                f"{genre} seed {seed} in {key}: a W1 run of {w1} equal gaps above Bach's "
                f"{bound} -- the draw's fifth condition is mis-wired (LS5 hard stop 3)")
            composed += 1
    strays = [r for r in refusals if _SUBJECT_REFUSAL not in r and not all(name in r for name in _REFUSAL_NAMES)]
    assert not strays, f"{genre}: refusals that are not the layout's key-area refusal: {strays}"
    assert composed, f"{genre}: no plan composed over seeds {_SEEDS} x keys {_KEYS}: {refusals}"
