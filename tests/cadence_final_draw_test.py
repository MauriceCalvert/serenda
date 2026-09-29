"""The final cadence's own draw and the shared-draw contract (finding #0346, E007).

`final_span_bars` narrows a PIECE length to the body (`--bars`, the mined total) and
`build_cadence_spec` builds the final the close engine appends; both read `draw_final_cadence`.
These fixtures make that contract falsifiable: the span read up front equals the span the planner
appends across a matrix of mode, metre, surface motion and seed; the final does not move when the
number of interior cadences does; and a diverged final is refused by the plan-time gate.

The template close sounds on the formation's FIRST part and its FOUNDATION (nvoice_parts.md S9.1 S51/S53, the
parts core's K6), so the scoring carries its formation and a formation-less one is refused.

No genre is named (M010): the brief-level inputs are built directly.
"""
import inspect
import random
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants import (
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_SPAN_END,
    CADENCE_TEMPLATES_PATH,
    SEED_CADENCE_VARIANT_SALT,
)
from common.close_order import close_compasses
from common.domain import CadenceSpec, DramaturgicArc, Instrument, Scoring
from common.formation_load import load_formation
from planner import arc_planner
from planner.cadence_final_draw import (
    FinalCadenceRequest,
    appended_close_bars,
    assert_final_span_agrees,
    draw_final_cadence,
    final_span_bars,
    final_variant,
)
from planner.cadence_planner import build_cadence_spec, plan_cadences
from tests.formed_scoring import with_foundation

_SEEDS: range = range(1000, 1012)
_KEYS: tuple[str, ...] = ("C", "Am")
_METRES: tuple[tuple[int, int], ...] = ((4, 4), (3, 4))
# None -> the family-drawn template close; 1/8 -> a retrieved Bach final (every mode x metre above has
# drawable finals at that motion: 6 to 19 two-voice finals close an 8th body, measured 2026-09-17).
_SUBDIVISIONS: tuple[Fraction | None, ...] = (None, Fraction(1, 8))
_BODY_BARS: int = 24
_TEMPLATES = CADENCE_TEMPLATES_PATH


def _hand(*, name: str, low: int, high: int) -> Instrument:
    """One harpsichord hand, its own body (so its own compass)."""
    return Instrument(name=name, sounding_low=low, sounding_high=high, written_low=low, written_high=high,
                      transposition=0, monophonic=False, body=name, stem="harpsichord", gm_program=6)


def _scoring() -> Scoring:
    """The two-hand harpsichord on its formation (`keyboard_2`, the foundation the left hand)."""
    return Scoring(assignments={0: _hand(name="harpsichord_rh", low=53, high=89),
                                1: _hand(name="harpsichord_lh", low=29, high=65)},
                   preferences={0: "high", 1: "low"}, formation=load_formation("keyboard_2"))


def _arc(body_bars: int) -> DramaturgicArc:
    return arc_planner.plan_arc(total_bars=body_bars, curve_name="arch", scoring=_scoring())


def _request(*, key: str, metre: tuple[int, int], subdivision: Fraction | None,
             seed: int) -> FinalCadenceRequest:
    return FinalCadenceRequest(local_key=key, metre=metre, voice_count=2, final_family="authentic",
                               running_subdivision=subdivision, seed=seed, authentic_frame=False,
                               # #0481: the final is filtered for a legal seat, so the request
                               # states the compasses -- _scoring()'s own, in close order (K6).
                               compasses=close_compasses(scoring=_scoring()))


def _plan(*, request: FinalCadenceRequest, journey: list[tuple[int, str]], body_bars: int,
          continuous: bool) -> list[CadenceSpec]:
    return plan_cadences(
        key_journey=journey, arc=_arc(body_bars), body_bars=body_bars, metre=request.metre,
        scoring=_scoring(), templates_path=_TEMPLATES, inversion_interval=7,
        cadence_rng=random.Random(request.seed + SEED_CADENCE_VARIANT_SALT), final=request,
        continuous=continuous)


def check_the_span_read_up_front_is_the_span_the_planner_appends() -> None:
    """THE shared-draw contract: `final_span_bars` == `plan_cadences(...)[-1].bars` for every
    (mode, metre, motion, seed), on both the retrieved and the template path."""
    paths: set[str] = set()
    for key in _KEYS:
        for metre in _METRES:
            for subdivision in _SUBDIVISIONS:
                for seed in _SEEDS:
                    request = _request(key=key, metre=metre, subdivision=subdivision, seed=seed)
                    specs = _plan(request=request, journey=[(1, key)], body_bars=_BODY_BARS,
                                  continuous=True)
                    final = specs[-1]
                    span = final_span_bars(request=request, templates_path=_TEMPLATES)
                    assert final.slot == CADENCE_SLOT_FINAL, (key, metre, subdivision, seed)
                    assert final.bars == span, (key, metre, subdivision, seed, final.bars, span)
                    assert final.bar == _BODY_BARS + span, (key, metre, subdivision, seed)
                    assert_final_span_agrees(cadences=specs, request=request,
                                             templates_path=_TEMPLATES)
                    paths.add("retrieved" if final.retrieved is not None else "template")
    assert paths == {"retrieved", "template"}, paths


def _identity(spec: CadenceSpec) -> tuple:
    return (spec.bars, spec.cadence_type, spec.template, spec.retrieved, spec.weight,
            spec.soprano_close, spec.voicing, spec.third_quality, spec.local_key)


def check_the_final_does_not_move_when_the_interior_count_does() -> None:
    """The latent defect the own stream cures: a final drawn off the shared stream was a function
    of how many interiors preceded it. Here the SAME request plans once with no interior cadence
    and once with several (a longer, modulating body) -- the final must be the same final."""
    for subdivision in _SUBDIVISIONS:
        for seed in _SEEDS:
            request = _request(key="C", metre=(4, 4), subdivision=subdivision, seed=seed)
            bare = _plan(request=request, journey=[(1, "C")], body_bars=_BODY_BARS,
                         continuous=True)
            longer: int = _BODY_BARS + 6
            busy = _plan(request=request, body_bars=longer, continuous=False,
                         journey=[(1, "C"), (8, "G"), (15, "Am"), (22, "F"), (26, "C")])
            assert len(bare) == 1, bare
            assert len(busy) > 1, "the modulating body must keep at least one interior cadence"
            assert _identity(bare[-1]) == _identity(busy[-1]), (subdivision, seed)
            assert busy[-1].bar == longer + busy[-1].bars


def check_a_diverged_final_is_refused() -> None:
    """MUST-REJECT: the plan-time gate refuses a final whose span is not the request's -- the
    request stated twice and differently, or the pre-#0346 final drawn off another stream."""
    base = _request(key="C", metre=(4, 4), subdivision=None, seed=1000)
    specs = _plan(request=base, journey=[(1, "C")], body_bars=_BODY_BARS, continuous=True)
    span: int = specs[-1].bars
    other = next((replace(base, seed=s) for s in range(1001, 1400)
                  if final_span_bars(request=replace(base, seed=s), templates_path=_TEMPLATES)
                  != span), None)
    assert other is not None, "no seed in range draws a final of a different span"
    with pytest.raises(AssertionError, match="spine appended a"):
        assert_final_span_agrees(cadences=specs, request=other, templates_path=_TEMPLATES)
    diverged = [*specs[:-1], replace(specs[-1], bars=5 - span)]
    with pytest.raises(AssertionError, match="spine appended a"):
        assert_final_span_agrees(cadences=diverged, request=base, templates_path=_TEMPLATES)
    with pytest.raises(AssertionError, match="spine appended a"):
        assert_final_span_agrees(cadences=specs, request=None, templates_path=_TEMPLATES)
    with pytest.raises(AssertionError, match="spine appended a"):
        assert_final_span_agrees(cadences=[], request=base, templates_path=_TEMPLATES)


def check_a_form_with_no_final_appends_nothing() -> None:
    assert appended_close_bars(request=None, templates_path=_TEMPLATES) == 0
    assert_final_span_agrees(cadences=[], request=None, templates_path=_TEMPLATES)


def check_build_cadence_spec_refuses_a_final_without_its_request() -> None:
    """MUST-REJECT: the final slot is drawn from the request and an interior never takes one, and a
    request naming another key than the spine places the final in is refused."""
    request = _request(key="C", metre=(4, 4), subdivision=None, seed=1000)
    kw = dict(bar=_BODY_BARS, tension=0.5, arc=_arc(_BODY_BARS), scoring=_scoring(),
              total_bars=_BODY_BARS, metre=(4, 4), templates_path=_TEMPLATES,
              inversion_interval=7, cadence_rng=random.Random(0))
    with pytest.raises(AssertionError, match="without a final-cadence request"):
        build_cadence_spec(slot=CADENCE_SLOT_FINAL, local_key="C", final=None, **kw)
    with pytest.raises(AssertionError, match="with a final-cadence request"):
        build_cadence_spec(slot=CADENCE_SLOT_SPAN_END, local_key="C", final=request, **kw)
    with pytest.raises(AssertionError, match="one statement of the final"):
        build_cadence_spec(slot=CADENCE_SLOT_FINAL, local_key="G", final=request, **kw)


def _middle_foundation() -> Scoring:
    """Three hands on a three-part keyboard whose foundation is moved onto the MIDDLE part (a unit fixture the
    loader refuses: its foundation is not the last part), so the first part, the foundation, the register bass
    and the last part are three different reads."""
    return Scoring(assignments={0: _hand(name="rh", low=53, high=89), 1: _hand(name="mid", low=41, high=77),
                                2: _hand(name="lh", low=29, high=65)},
                   preferences={0: "high", 1: "mid", 2: "low"},
                   formation=with_foundation(load_formation("keyboard_3_rh"), part=1))


def _interior(*, scoring: Scoring) -> CadenceSpec:
    """An interior (template) close at the body's end, on *scoring*."""
    return build_cadence_spec(
        bar=_BODY_BARS, slot=CADENCE_SLOT_SPAN_END, local_key="C", tension=0.5,
        arc=arc_planner.plan_arc(total_bars=_BODY_BARS, curve_name="arch", scoring=scoring), scoring=scoring,
        total_bars=_BODY_BARS, metre=(4, 4), templates_path=_TEMPLATES, inversion_interval=7,
        cadence_rng=random.Random(0))


def check_the_template_close_sounds_on_the_first_part_and_the_foundation() -> None:
    """S51/S53 (K6): the template's two lines are keyed by the formation's first part and its FOUNDATION. With the
    foundation on the middle part the octaves name parts 0 and 1 -- a register-bass or last-part read names 2."""
    scoring = _middle_foundation()
    spec = _interior(scoring=scoring)
    assert spec.template is not None and spec.retrieved is None, "an interior close is a template close"
    assert set(spec.octaves) == {scoring.formation.first_in_order(), scoring.formation.foundation()} == {0, 1}, (
        spec.octaves)
    assert set(_interior(scoring=_scoring()).octaves) == {0, 1}, "the keyboard: the right hand and the left"


def check_the_template_close_refuses_a_scoring_with_no_formation() -> None:
    """MUST-REJECT: the close's lines are the formation's, so a formation-less scoring is refused by name rather
    than read by register rank."""
    with pytest.raises(AssertionError, match="a template close sounds on the formation's first part"):
        _interior(scoring=replace(_scoring(), formation=None))


def check_the_final_reads_nothing_the_body_decides() -> None:
    """Structural: no parameter through which a body length, an arc or the interiors' stream could
    reach the final's identity -- so its span is expressible before the body exists."""
    assert set(inspect.signature(final_variant).parameters) == {"seed"}
    assert set(inspect.signature(draw_final_cadence).parameters) == {"request", "templates_path"}
    names = {f.name for f in fields(FinalCadenceRequest)}
    assert not names & {"body_bars", "total_bars", "arc", "cadence_rng", "tension"}, names
    request = _request(key="Am", metre=(3, 4), subdivision=None, seed=1003)
    assert (draw_final_cadence(request=request, templates_path=_TEMPLATES)
            == draw_final_cadence(request=request, templates_path=_TEMPLATES))
