"""The SECTIONAL Form planned whole (docs/Tier3_Design/toccata.md S6d.2, S6h.3): `build_sections` reached through the
driver's own chain up to the plan, the chordal body `plan_chordal` searched under it, and the four-part support
rendered by `realize_inner_support` -- the layer the unit tests of its pieces (the body's cells and costs, the support's
certification, the inner parts' costs) stop short of.

Every genre the roster offers on the Form today is swept (M010 names none), in one major and one minor key. Properties
only, never a comparison with an earlier compose (E008), and each ships the case it must REJECT: a spine planned from
another draw, a support span stripped of its plan.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_CHORDAL, FIGURE_FAMILY_STRUCK_SUPPORT, FIGURE_FAMILY_SWEEP
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief, Scoring
from common.section_parts import section_parts
from composition_model.sectional_layout import piece_layout
from composition_model.sectional_plan import build_sections
from realizer.realize_support import realize_support
from tests.genre_fixture import roster_genres_of
from theory.grid_harmony import slot_at
from theory.metre import bar_length

_FORM: str = "sectional"
# One major and one minor key, each at a seed that composes on today's roster (the approved pair, S4i).
_KEYS: tuple[tuple[str, int], ...] = (("C", 1002), ("Dm", 1000))
_PITCH_CLASSES: int = 12
# Each section family and the plan its spans carry; every other plan field stays None.
_PLAN_OF: dict[str, str] = {FIGURE_FAMILY_SWEEP: "sweep", FIGURE_FAMILY_STRUCK_SUPPORT: "support",
                            FIGURE_FAMILY_CHORDAL: "chordal"}

Planned = tuple[ResolvedBrief, Scoring, FormalPlan]


def _plan(*, genre: str, key: str, seed: int) -> Planned:
    """The driver's own chain up to the plan, and nothing after it (development_ruler_test's `_plan`); the sectional
    Form states no subject. Imported here, so the module collects without the whole planner."""
    from brief.brief_resolver import resolve
    from composition_model import get_model
    from driver_resolve import _resolve_scoring
    from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
    from planner import formal_planner
    from tracer import NULL_TRACER
    brief_dict: dict = {"genre": genre, "home_key": key, "seed": seed}
    brief: ResolvedBrief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    scoring: Scoring = _resolve_scoring(brief=brief, humanise_profile=None)[0]
    plan: FormalPlan = formal_planner.plan(
        brief=brief, pair=None, scoring=scoring,
        tension_curve=resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect),
        tracer=NULL_TRACER, model=get_model(brief.composition_model))
    return brief, scoring, plan


@pytest.fixture(name="planned", scope="module",
                params=[(g, k, s) for g in roster_genres_of(form=_FORM) for k, s in _KEYS],
                ids=lambda p: f"{p[0]}-{p[1]}-{p[2]}")
def _planned(request: pytest.FixtureRequest) -> Planned:
    genre, key, seed = request.param
    return _plan(genre=genre, key=key, seed=seed)


def _spans(plan: FormalPlan, family: str) -> list[FigurationSpec]:
    return sorted((f for f in plan.figurations if f.figure_family == family), key=lambda f: f.start_bar)


# --- build_sections ------------------------------------------------------------------------------------------------

def check_the_spans_tile_the_body_each_carrying_its_familys_plan(planned: Planned) -> None:
    """The spans run from bar 1 to the body's end without a gap or an overlap, and each carries the plan of its own
    family and no other (the realizers read only theirs)."""
    _brief, _scoring, plan = planned
    spans = sorted(plan.figurations, key=lambda f: f.start_bar)
    assert spans[0].start_bar == 1 and spans[0].figure_family == FIGURE_FAMILY_SWEEP
    assert all(a.start_bar + a.bars == b.start_bar for a, b in zip(spans, spans[1:])), (
        f"the spans {[(f.start_bar, f.bars) for f in spans]} leave a gap or overlap")
    assert spans[-1].start_bar + spans[-1].bars - 1 == plan.body_bars
    for f in spans:
        carried = {field for field in _PLAN_OF.values() if getattr(f, field) is not None}
        assert carried == {_PLAN_OF[f.figure_family]}, (
            f"the {f.figure_family} span at bar {f.start_bar} carries {sorted(carried)}")


def check_a_spine_planned_from_another_draw_is_refused(planned: Planned) -> None:
    """REJECT: cadences whose body is a bar longer than the layout's -- the spine and the spans from two draws."""
    brief, scoring, plan = planned
    final = max(plan.cadences, key=lambda c: c.bar)
    shifted = [replace(c, bar=c.bar + 1) if c is final else c for c in plan.cadences]
    with pytest.raises(AssertionError, match="planned from another draw"):
        build_sections(brief=brief, scoring=scoring, cadences=shifted, key_journey=piece_layout(brief=brief).journey,
                       total_bars=plan.body_bars + 1, content_rng=random.Random(0))


# --- plan_chordal (the body every chordal span shares) -------------------------------------------------------------

def check_every_chordal_span_shares_one_plan_and_every_part_sounds_in_each(planned: Planned) -> None:
    _brief, _scoring, plan = planned
    spans = _spans(plan, FIGURE_FAMILY_CHORDAL)
    assert spans, "the body plans no chordal span"
    body = spans[0].chordal
    assert all(f.chordal is body for f in spans), "the chordal body is planned ONCE across its key areas"
    assert body.tried > 0
    for f in spans:
        start, end = (f.start_bar - 1) * plan.bar_length, (f.start_bar - 1 + f.bars) * plan.bar_length
        silent = [p for p, notes in body.notes_in(start=start, end=end).items() if not notes]
        assert not silent, f"parts {silent} are silent through the chordal span at bar {f.start_bar}"


def check_no_two_parts_attack_one_key_together(planned: Planned) -> None:
    """An attack on a key another part sounds is a HARD rule of the search (S6l.14, `planner.chordal_keys`): at every
    onset the parts attack, their keys differ."""
    _brief, _scoring, plan = planned
    body = _spans(plan, FIGURE_FAMILY_CHORDAL)[0].chordal
    attacks: dict[Fraction, list[int]] = {}
    for line in body.lines.values():
        for onset, _duration, pitch in line:
            attacks.setdefault(onset, []).append(pitch)
    doubled = {o: ps for o, ps in attacks.items() if len(set(ps)) < len(ps)}
    assert not doubled, f"two parts attack one key at {sorted(doubled)[:4]}"


# --- realize_inner_support (the opening's four parts) --------------------------------------------------------------

def check_the_opening_support_sounds_every_part_and_its_inner_parts_on_chord_tones(planned: Planned) -> None:
    """Rendered, the opening's support sounds the runner, every inner part and the bass inside its span; at every
    strike each inner part sounds a tone of that slot's chord (its heads are drawn from the chord, `head_sets`)."""
    brief, scoring, plan = planned
    opening = _spans(plan, FIGURE_FAMILY_STRUCK_SUPPORT)[0]
    roles = section_parts(scoring=scoring)
    assert {line.part for line in opening.support.inner} == set(roles.inner), "the opening plans every inner part"
    raw = realize_support(spec=opening, grid=plan.harmonic_grid, scoring=scoring, metre=brief.metre)
    bar: Fraction = bar_length(metre=brief.metre)
    start, end = (opening.start_bar - 1) * bar, (opening.start_bar - 1 + opening.bars) * bar
    for part in (opening.lead_part, roles.foundation) + roles.inner:
        notes = raw.get(part, [])
        assert notes and all(start <= n[0] < end for n in notes), f"part {part} sounds outside or not at all"
    for strike in opening.support.strikes:
        chord = slot_at(grid=plan.harmonic_grid, onset=strike.onset).chord_pcs
        for part in roles.inner:
            sounding = [n[2] for n in raw[part] if n[0] <= strike.onset < n[0] + n[1]]
            assert sounding and sounding[0] % _PITCH_CLASSES in chord, (  # lawcheck: L028 pc
                f"part {part} sounds {sounding} at the strike at {strike.onset}, off the chord {sorted(chord)}")


def check_a_support_span_without_its_plan_is_refused(planned: Planned) -> None:
    """REJECT: the struck-support realizer renders only the plan stamped on its span."""
    brief, scoring, plan = planned
    opening = _spans(plan, FIGURE_FAMILY_STRUCK_SUPPORT)[0]
    with pytest.raises(AssertionError, match="carries no SupportPlan"):
        realize_support(spec=replace(opening, support=None), grid=plan.harmonic_grid, scoring=scoring,
                        metre=brief.metre)


def check_a_support_without_inner_parts_is_refused(planned: Planned) -> None:
    """REJECT: a support sounds its inner parts as voices (S6e); the two-part support is gone, so a plan without them
    is refused rather than rendered as a lone bass."""
    brief, scoring, plan = planned
    opening = _spans(plan, FIGURE_FAMILY_STRUCK_SUPPORT)[0]
    with pytest.raises(AssertionError, match="has no inner parts"):
        realize_support(spec=replace(opening, support=replace(opening.support, inner=())), grid=plan.harmonic_grid,
                        scoring=scoring, metre=brief.metre)
