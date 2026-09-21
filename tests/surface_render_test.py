"""The "minutes" acceptance test -- a new sub-genre as a recipe + one primitive (surface_algebra.md S8).

The design succeeds iff, after the seed, a new lead+accompaniment sub-genre whose sound is a
recombination of existing primitives is a `SurfaceRecipe` + ONE new rhythm primitive, composes clean,
and reaches an audition. The SICILIANO is that proof: it reuses `voice_led_cantabile` / `pulsing_triad`
/ `voice_led_veto` / `keyboard_4voice` verbatim and adds only `dotted_compound`. Rendered here in
isolation (a hand-built grid/spec/scoring, milliseconds, no CP-SAT pipeline) it must render four clean
voices, be byte-reproducible (A005), strike the cradle-rock twice a bar (Bob), and carry the dotted
lilt. The arioso recipe proves the SEED wraps the existing primitives (the same engine, cantabile).

The second half is the PRECONDITION half (#0372): the dispatch demanded a head and an AriosoPlan of
every recipe, though only `voice_led_cantabile` reads either. Each rejection fixture below withholds
exactly one input and pins the refusal to the primitive that consumes it.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import AriosoPlan, FigurationSpec
from surface.surface_render import render_surface

from tests.surface_fixtures import (
    ARIOSO_RECIPE, SICILIANO_BL, SICILIANO_METRE, SICILIANO_RECIPE, am_grid, arioso_plan,
    harpsichord4_scoring, melisma_plan, melody_led_spec,
)

_BARS: int = 8


def _render_spec(spec: FigurationSpec):
    """The siciliano recipe over a caller-built spec (its rhythm, dotted_compound, reads NO plan)."""
    return render_surface(
        recipe=SICILIANO_RECIPE, spec=spec, scoring=harpsichord4_scoring(), bar_length=SICILIANO_BL,
        metre=SICILIANO_METRE, harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL),
    )


def _render_siciliano():
    return _render_spec(melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS)))


def check_siciliano_renders_four_clean_voices() -> None:
    notes = _render_siciliano()
    voices: set[int] = {n.voice for n in notes}
    assert voices == {0, 1, 2, 3}, (
        f"the siciliano is a melody + pulsing triad on harpsichord4 -- four voices; got {sorted(voices)}"
    )


def check_siciliano_is_byte_reproducible() -> None:
    a = [(n.onset, n.pitch, n.duration, n.voice) for n in _render_siciliano()]
    b = [(n.onset, n.pitch, n.duration, n.voice) for n in _render_siciliano()]
    assert a == b, "the engraved siciliano surface must be byte-reproducible per fixture (A005)"


def check_siciliano_accompaniment_rocks_twice_a_bar() -> None:
    # Bob: strike the triad on the dotted-crotchet macro-beat (two per bar), never the quaver, or it
    # chugs. Passing metre=(6,8) makes the reused pulse strike twice -- the strangler-fig win.
    notes = _render_siciliano()
    for voice in (1, 2, 3):
        strikes: int = len([n for n in notes if n.voice == voice])
        assert strikes == 2 * _BARS, (
            f"accompaniment voice {voice} struck {strikes} times, expected {2 * _BARS} (two dotted-beat "
            f"strikes per bar over {_BARS} bars) -- the cradle-rock, not a quaver chug"
        )


def check_siciliano_melody_carries_the_dotted_lilt() -> None:
    notes = _render_siciliano()
    mel_durs: set[Fraction] = {n.duration for n in notes if n.voice == 0}
    assert Fraction(3, 16) in mel_durs, (
        f"the siciliano melody must carry the long-short-long lilt (a dotted-eighth 3/16); got "
        f"durations {sorted(mel_durs)}"
    )


def check_arioso_recipe_renders_the_seed_surface_clean() -> None:
    # The SEED: the same engine, the cantabile rhythm -- the arioso as a recipe over the shared
    # primitives, four clean voices in 4/4 (proves the wrappers reproduce the arioso surface).
    spec = melody_led_spec(bars=_BARS, plan=arioso_plan(bars=_BARS))
    notes = render_surface(
        recipe=ARIOSO_RECIPE, spec=spec, scoring=harpsichord4_scoring(), bar_length=Fraction(1),
        metre=(4, 4), harmonic_grid=am_grid(bars=_BARS, bl=Fraction(1)),
    )
    assert {n.voice for n in notes} == {0, 1, 2, 3}


# ---- the preconditions belong to the primitives that read them (#0372) ---------------------------


def check_a_head_derived_deployment_refuses_a_span_with_no_head() -> None:
    # Exactly what every production planner leaves: `head_name` at its "" sentinel (periodic.py
    # draws no head). The refusal must come from the deployment that SINGS one, and must not be a
    # default head.
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    spec = replace(spec, gait_variant=replace(
        spec.gait_variant, head_name="", head_intervals=(), head_durations=(),
    ))
    with pytest.raises(AssertionError, match="voice_led_cantabile SINGS a head"):
        _render_spec(spec)


def check_a_head_derived_deployment_refuses_a_span_with_no_arioso_plan() -> None:
    # This recipe's rhythm (dotted_compound) reads NO plan, so a missing plan can only be refused by
    # the deployment -- proof the dispatch's blanket demand is gone.
    spec = replace(melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS)), arioso_plan=None)
    with pytest.raises(AssertionError, match="voice_led_cantabile reads the AriosoPlan"):
        _render_spec(spec)


def check_a_named_head_carrying_no_shape_is_refused_where_it_is_minted() -> None:
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    spec = replace(spec, gait_variant=replace(spec.gait_variant, head_intervals=()))
    with pytest.raises(AssertionError, match="carries no head_intervals"):
        _render_spec(spec)


def check_an_arioso_class_over_a_mismatched_rhythm_refuses_instead_of_truncating() -> None:
    # A SUSTAIN bar yields two pitches; the siciliano's lilt cell has six onsets. The emit zip used
    # to drop the bar's last four onsets silently (L030) -- it must name the mismatch instead.
    spec = melody_led_spec(
        bars=_BARS, plan=AriosoPlan(bar_class=("sustain",) * _BARS, voicing_rank=0),
    )
    with pytest.raises(AssertionError, match="rhythm onsets"):
        _render_spec(spec)
