"""The sweep span realizer (realizer.realize_sweep; docs/Tier3_Design/toccata.md S6c.3, S6d.3)."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_SWEEP
from common.domain import FigurationSpec
from common.domain_sweep import LANDING_BASS, SWEEP_FAMILY_BROKEN_CHORD, SWEEP_FAMILY_SCALE, SweepDraw, SweepPlan
from common.domain_scoring import Scoring
from common.formation_load import load_formation
from common.testing.dto_builders import a_grid, a_instrument, a_slot
from realizer.realize_sweep import assign_hands, realize_sweep
from realizer.sweep_contour import planned_band

_I = dict(local_key="Cm", numeral="i", root_pc=0, chord_pcs=frozenset({0, 3, 7}))
_V = dict(local_key="Cm", numeral="V", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
          raised_natural_pcs=frozenset({10}))
_KEYBOARD = Scoring(assignments={
    0: a_instrument(name="rh", sounding_low=53, sounding_high=89, tessitura_high=84),
    1: a_instrument(name="lh", sounding_low=29, sounding_high=65, tessitura_low=41)},
    formation=load_formation("keyboard_2"))


def _draw(family: str, currency: Fraction, runs: tuple[int, ...]) -> SweepDraw:
    return SweepDraw(witness="W", family=family, currency=currency, bars=4, compass=40, apex_at=0.14, nadir_at=0.67,
                     start_height=0.81, end_height=0.21, scale_runs=runs, harmony_spans=2, landing_witness="H",
                     landing=LANDING_BASS, landing_step=1, next_root_degree=1, next_applied=False)


def _sweep(family: str = SWEEP_FAMILY_SCALE, currency: Fraction = Fraction(1, 32), runs=(7, 8, 8, 7)):
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(2), **_I),
                         a_slot(start=Fraction(2), end=Fraction(5), **_V)))
    spec = FigurationSpec(start_bar=1, bars=4, from_key="Cm", progression=(1, 1, 5, 5), figure_family=FIGURE_FAMILY_SWEEP,
                          sweep=SweepPlan(draw=_draw(family, currency, runs), groups=(2, 2), target=48))
    raw = realize_sweep(spec=spec, grid=grid, scoring=_KEYBOARD, metre=(4, 4))
    return sorted((n[0], v, n[2]) for v, notes in raw.items() for n in notes)


@pytest.mark.parametrize("family,currency,runs", [
    (SWEEP_FAMILY_SCALE, Fraction(1, 32), (7, 8, 8, 7)), (SWEEP_FAMILY_BROKEN_CHORD, Fraction(1, 16), ())])
def check_the_sweep_is_one_line_landing_a_semitone_below_its_target(family, currency, runs) -> None:
    line = _sweep(family, currency, runs)
    onsets = [o for o, _v, _p in line]
    assert len(onsets) == len(set(onsets)) == 4 / currency, "one note at a time, filling the four bars"
    assert line[-1][2] == 48 - 1, "the last note is the leading tone under the C3 target"
    assert max(p for *_r, p in line) - min(p for *_r, p in line) >= 31, "the line crosses the keyboard"


def check_every_sweep_note_lies_in_its_hands_range() -> None:
    ranges = {0: (53, 89), 1: (29, 65)}
    assert all(ranges[v][0] <= p <= ranges[v][1] for _o, v, p in _sweep())


def check_the_hand_changes_only_where_a_run_starts_or_leaves_the_hand() -> None:
    compasses = {0: (53, 89), 1: (29, 65)}
    pitches = [70, 68, 67, 65, 63, 62, 60, 58, 56, 55, 53, 51, 50, 48]
    hands = assign_hands(pitches=pitches, runs=[7, 7], compasses=compasses, first=0)
    assert hands == [0] * 7 + [1] * 7, "the second run leaves the right hand, so it moves whole to the left"
    across = assign_hands(pitches=[50, 55, 60, 66, 70], runs=[5], compasses=compasses, first=1)
    assert across == [1, 1, 1, 0, 0], "a run neither hand holds is cut where it leaves the left hand"


@pytest.mark.parametrize("family,currency,runs", [
    (SWEEP_FAMILY_SCALE, Fraction(1, 32), (7, 8, 8, 7)), (SWEEP_FAMILY_BROKEN_CHORD, Fraction(1, 16), ())])
def check_no_sweep_stretch_repeats_the_one_before(family, currency, runs) -> None:
    """The sequence's anchors move every run, so a beat (or two) never comes round again note for note."""
    pitches = [p for *_r, p in _sweep(family, currency, runs)]
    per_beat = int(Fraction(1, 4) / currency)
    for width in (per_beat, 2 * per_beat):
        assert not any(pitches[e - width:e] == pitches[e - 2 * width:e - width]
                       for e in range(2 * width, len(pitches) + 1)), (width, pitches)


def check_the_line_stays_inside_its_planned_band() -> None:
    plan = SweepPlan(draw=_draw(SWEEP_FAMILY_SCALE, Fraction(1, 32), (7, 8, 8, 7)), groups=(2, 2), target=48)
    low, high = planned_band(plan=plan, scoring=_KEYBOARD)
    assert all(low <= p <= high for *_r, p in _sweep()), (low, high)


def check_the_scale_sweep_has_no_augmented_second_over_the_dominant() -> None:
    """Over V in C minor (B natural raised) a run leaves out A-flat: A-flat to B is an augmented second."""
    line = _sweep()
    v_part = [p for o, _v, p in line if o >= 2]
    assert not any({a % 12, b % 12} == {8, 11} and abs(a - b) == 3 for a, b in zip(v_part, v_part[1:])), v_part


def check_a_sweep_without_its_plan_is_refused() -> None:
    spec = FigurationSpec(start_bar=1, bars=4, from_key="Cm", progression=(1, 1, 5, 5), figure_family=FIGURE_FAMILY_SWEEP)
    with pytest.raises(AssertionError, match="no SweepPlan"):
        realize_sweep(spec=spec, grid=a_grid(), scoring=_KEYBOARD, metre=(4, 4))


def check_a_sweep_plan_with_one_held_harmony_is_refused() -> None:
    with pytest.raises(AssertionError, match="groups"):
        SweepPlan(draw=_draw(SWEEP_FAMILY_SCALE, Fraction(1, 32), (7,)), groups=(4,), target=48)
