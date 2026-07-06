"""The per-leg engine knob (prelude_refactor_plan.md root (i), section 9.1).

Positive-technical: a form's per-leg ``engine:`` override reaches the compiled
plan (the step leg carries the rosalia's pinned basses) and the head-gate
judges the head under the engine each leg actually rides (score = render).
Negative-technical / FALSIFIABLE: the 9.1 legality rules each reject a fixture
-- a cadential oscillator past the opening leg, an unbendable hop, a
wrong-length engine list, and a final circle that does not close on degree 1.
"""

import pytest

from composition_model.fortspinnung_plan import compose_tower, prelude_form
from figuration.fortspinnung.engine_library import Engine, EngineStep, load_engine, load_register
from figuration.fortspinnung.forms_legality import can_bend, validate_leg
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.forms_parse import parse_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.head_gate import passes_gate, walk_metrics
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock

_C = Key(0, "major")
_G = Key(7, "major")
_DM = Key(2, "minor")


def _concert_raw() -> dict:
    """The ``concert`` recipe as a raw mapping -- the well-formed baseline each
    rejecting fixture mutates one leg of."""
    return {
        "register": "concert",
        "engine": "descending_fifths",
        "major_tour": [[6, "minor"], [2, "minor"], [5, "major"]],
        "minor_tour": [[3, "major"], [4, "minor"], [5, "minor"]],
        "textures": [
            {"intensity": "held", "chords_per_lead": 4},
            {"intensity": "ornament", "suspend": True},
            {"intensity": "sparse", "chords_per_lead": 3},
            {"intensity": "sparse", "chords_per_lead": 2},
            {"intensity": "pulse", "settle_to": "held", "solo_tail": 1},
        ],
    }


def check_concert_step_loads_with_the_step_leg() -> None:
    """The shipped A/B candidate resolves its per-leg override: the third leg
    rides the rosalia, every other leg the form default."""
    form = load_form("concert_step")
    assert form.leg_engines == (
        "descending_fifths", "descending_fifths", "descending_step",
        "descending_fifths", "descending_fifths"), form.leg_engines


def check_form_rejects_cadential_engine_past_the_opening_leg() -> None:
    """FALSIFIABLE (9.1 position rule): pedal_point on an interior leg throws
    at the data seam."""
    raw = _concert_raw()
    raw["textures"][2]["engine"] = "pedal_point"
    with pytest.raises(AssertionError, match="cadential"):
        parse_form("bad", raw)


def check_form_rejects_an_unbendable_hop() -> None:
    """FALSIFIABLE (9.1 bend rule): the home leg must bend to the submediant
    (C -> Am), and descending_step has no submediant-rooted chord."""
    raw = _concert_raw()
    raw["textures"][0]["engine"] = "descending_step"
    with pytest.raises(AssertionError, match="bend"):
        parse_form("bad", raw)


def check_final_leg_must_close_on_one() -> None:
    """FALSIFIABLE (9.1 close rule, synthetic engine): a final-leg circle
    ending off the tonic throws; and can_bend is honestly False for a circle
    that never reaches the next tonic's root."""
    open_ended = Engine(name="synth", circle=(
        EngineStep(degree=1, bass=None), EngineStep(degree=5, bass=None)))
    with pytest.raises(AssertionError, match="close"):
        validate_leg(form="synth", k=1, engine=open_ended, key=_G, nxt=None)
    assert not can_bend(engine=open_ended, key=_C, nxt=Key(9, "minor"))


def check_compile_prelude_threads_per_leg_engines() -> None:
    """The compiler consumes leg_engines: the step leg's steps carry the
    rosalia's pinned basses, the fifths leg stays free-bass; a wrong-length
    list and a non-opening cadential engine each throw."""
    lock = load_ending_lock()
    fifths, step = load_engine("descending_fifths"), load_engine("descending_step")
    plan = compile_prelude(journey=(_C, _G), engine=fifths, lock=lock,
                           leg_engines=(fifths, step))
    body = plan[:-len(lock)]   # the lock pins its own pedal bass; exclude it
    assert any(ps.step.bass is not None for ps in body if ps.key_pc == 7), (
        "the step leg should carry the rosalia's pinned basses; none found"
    )
    assert all(ps.step.bass is None for ps in body if ps.key_pc == 0), (
        "the fifths leg must stay free-bass"
    )
    with pytest.raises(AssertionError, match="one engine per journey key"):
        compile_prelude(journey=(_C, _G), engine=fifths, lock=lock,
                        leg_engines=(fifths,))
    with pytest.raises(AssertionError, match="OPENING leg"):
        compile_prelude(journey=(_C, _G), engine=fifths, lock=lock,
                        leg_engines=(fifths, load_engine("pedal_point")))


def check_the_gate_judges_the_step_leg_under_its_own_engine() -> None:
    """Positive-musical: composing the concert_step form yields a plan whose
    supertonic-minor leg rides the rosalia, and the chosen head SINGS (the
    full gate, at the form's OWN density calibration -- head_distinct_band
    replaces the global floor for banded forms) under descending_step in that
    leg's key -- the per-leg gate is score = render, never a fifths-only
    proxy."""
    form = load_form("concert_step")
    _ev, plan, head, _end = compose_full_prelude(
        home=_C, notes=5, repeats=2, form=form, voiced=False)
    dm = [ps for ps in plan if ps.key_pc == 2 and ps.mode == "minor"]
    assert any(ps.step.bass is not None for ps in dm), (
        "the Dm leg should ride the rosalia's pinned basses"
    )
    m = walk_metrics(head=head, key=_DM, engine=load_engine("descending_step"),
                     reg=load_register("concert"))
    assert passes_gate(m, distinct_floor=form.head_distinct_band[0]), m


def check_the_genre_seed_picks_the_form() -> None:
    """The wrapper's seed picks the FORM as well as the head (operator
    2026-07-05: both recipes are ear-approved equals, so seed variety reaches
    the harmonic gait): even seeds compose ``concert`` -- the canonical 42
    renders unchanged -- odd seeds ``concert_step``, and the pick routes to
    the REAL recipe (the odd-seed tower run equals the explicit
    concert_step compose, same run both sides -- a wiring invariant, not a
    byte-pin against history)."""
    assert prelude_form(42) == "concert" and prelude_form(43) == "concert_step"
    events, plan, head, end = compose_tower(_C, 43)
    ref = compose_full_prelude(home=_C, voiced=False, bass_climax=True,
                               applied=True, form=load_form("concert_step"),
                               final_repeats=1, seed=43)
    assert (events, plan, head.name, end) == (ref[0], ref[1], ref[2].name, ref[3])
