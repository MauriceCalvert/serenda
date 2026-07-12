"""FortspinnungModel registry-wrapper tests (prelude_refactor_plan.md 1a.1).

FUNCTIONAL checks only -- NOT byte-identity (operator ruling 2026-07-05: no
byte-identical tests; musical changes are meant to change the notes, and the
prelude is judged by ear, not by diffing bytes). These pin that the wrapper
COMPOSES a well-formed piece through compose(): a plan with zero SHARED cadences
(the tour's own close is the single PAC), a figuration tiling that covers every
bar, a contiguous modulating grid every note reads a slot from, real 1..7
degrees, and a falsifiable coverage invariant.
"""

from fractions import Fraction

import pytest

from common.domain import FigurationSpec
from composition_model.fortspinnung_sections import validate_fortspinnung_invariants
from fortspinnung_compose import compose_fortspinnung
from planner.harmonic_planner_lines import _figuration_bar_proto
from theory.grid_harmony import slot_at


def _compose_C():
    return compose_fortspinnung(
        home_key="C", seed=42, output_dir=None, trace=False, humanise_profile=None,
    )


def check_fortspinnung_plan_has_no_shared_cadence_and_tiles_the_bars() -> None:
    """The tour's own close is the single PAC, so the plan takes zero shared
    cadences; the figuration tiling covers every bar; the piece is 2.5-voice --
    the two lines plus a sparse fill voice under the fore-statement."""
    result = _compose_C()
    assert result.plan.cadences == [], "fortspinnung takes no SHARED cadence"
    assert not result.plan.entries and not result.plan.episodes
    assert result.plan.figurations, "the section tiling is empty"
    covered = sorted(
        b for fg in result.plan.figurations
        for b in range(fg.start_bar, fg.start_bar + fg.bars)
    )
    assert covered == list(range(1, result.plan.total_bars + 1)), (
        f"figuration tiling {covered} does not cover 1..{result.plan.total_bars}"
    )
    # 2.5 voices (operator 2026-07-08): voices 0/1 throughout, plus TWO inner FILL
    # voices (2, 3) completing the Vordersatz triad, sounding ONLY under the
    # statement and resting through the spin. Falsifiable: no fill -> voices 2/3
    # absent; a leaking fill -> voice 2/3 in the body.
    assert {n.voice for n in result.notes} == {0, 1, 2, 3}, (
        f"expected 2.5 voices (0/1 + two fills), got "
        f"{sorted({n.voice for n in result.notes})}"
    )
    fill = [n for n in result.notes if n.voice in (2, 3)]
    assert fill and max(n.onset for n in fill) < 3, (
        f"the fill voices must complete the fore-statement's triad and stay there "
        f"(opening bars), got {len(fill)} notes, last at "
        f"{max((n.onset for n in fill), default=None)}"
    )
    assert {n.voice for n in result.notes if n.onset >= 5} == {0, 1}, (
        "the spin must stay two sounding voices -- the fills are the statement's alone"
    )


def check_fortspinnung_grid_covers_every_note_and_degrees_are_diatonic() -> None:
    """Every note onset is covered by the modulating grid, and every derived
    degree is a real 1..7 diatonic degree."""
    result = _compose_C()
    grid = result.plan.harmonic_grid
    for n in result.notes:
        slot_at(grid=grid, onset=n.onset)          # asserts coverage
        assert 1 <= n.degree <= 7, f"note at {n.onset} has degree {n.degree}"


def check_fortspinnung_coverage_invariant_rejects_a_gap() -> None:
    """The coverage invariant is falsifiable: a figuration tiling with a hole
    raises (the validator is not vacuous)."""
    holed = [
        FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 1)),
        FigurationSpec(start_bar=4, bars=1, from_key="C", lead_voice=0, progression=(1,)),
    ]
    with pytest.raises(ValueError):
        validate_fortspinnung_invariants(holed, total_bars=4)


def check_fortspinnung_span_is_a_continuous_span_with_no_progression() -> None:
    """The fortspinnung section is a first-class CONTINUOUS span (#0152): ONE
    whole-piece section whose harmony lives in the modulating grid, not in a
    per-bar degree list. Guards against a regression to the pre-#0152
    ``(1,)*total_bars`` placeholder lie."""
    result = _compose_C()
    figs = result.plan.figurations
    assert len(figs) == 1 and figs[0].continuous, (
        f"expected ONE continuous fortspinnung span, got {figs!r}"
    )
    assert figs[0].progression == (), (
        f"a continuous span carries an EMPTY progression (its harmony is the grid); "
        f"got {figs[0].progression!r}"
    )


def check_continuous_figuration_spec_forbids_a_progression() -> None:
    """FigurationSpec invariant (#0152), falsifiable: a continuous span built WITH
    a per-bar progression is a placeholder lie and is rejected at construction, so
    the old ``(1,)*N`` fiction cannot creep back. The honest form (empty
    progression) constructs cleanly."""
    FigurationSpec(start_bar=1, bars=27, from_key="C", lead_voice=0,
                   progression=(), continuous=True)          # honest: constructs
    with pytest.raises(AssertionError):
        FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0,
                       progression=(1, 1), continuous=True)  # lie: rejected


def check_continuous_span_is_rejected_by_the_bar_proto_builder() -> None:
    """Defensive (#0152), falsifiable: a continuous span must NEVER reach the
    bar-quantised harmonic proto builder -- its harmony is the modulating grid, so
    the shared per-bar path is a category error. Feeding one in raises."""
    cont = FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0,
                          progression=(), continuous=True)
    with pytest.raises(AssertionError):
        _figuration_bar_proto(bar=1, figuration=cont, key="C", bl=Fraction(1))
