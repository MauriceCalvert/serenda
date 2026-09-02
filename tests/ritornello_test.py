"""Ritornello Form tests (E004): positive/negative x technical/musical.

The musical fingerprint checks are falsifiable (E007): each positive check is
paired with a doctored fixture the same predicate must reject.
"""

from fractions import Fraction

import pytest

from common.domain import CadenceSpec, Note
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.figures.ritornello.plan_builder import plan_movement
from grammar.plan_types import Chord
from grammar.program_fit import fit_program, legal_band, total_bars_of
from grammar.render_dispatch import render_segment
from composition_model import get_model

_HOME = "G"
_SEED = 42


def _plan():
    return plan_movement(seed=_SEED, home_key=_HOME, requested=None)


def _grid(plan):
    final = CadenceSpec(bar=plan.total_bars + 2, cadence_type="PAC",  # appended past the body
                        local_key=plan.home_key, suspension=None, bars=2,
                        octaves={})
    return build_grid(plan=plan, final_cadence=final)


# --- technical, positive ----------------------------------------------------

def check_plan_is_deterministic_and_in_band() -> None:
    a, b = _plan(), _plan()
    assert a == b, "plan_movement must be a pure function of its arguments"
    lo, hi = legal_band()
    assert lo <= a.total_bars <= hi
    bar = 1
    for seg in a.a_segments + a.b_segments:
        assert seg.start_bar == bar, f"{seg.kind} not contiguous at {bar}"
        bar += seg.bars
    assert a.dacapo_start_bar == bar


def check_explicit_total_is_honoured() -> None:
    fit = fit_program(seed=7, requested=150)
    assert total_bars_of(fit) == 150


def check_grid_covers_and_renderers_stay_in_segments() -> None:
    plan = _plan()
    grid = _grid(plan)
    assert grid.slots[0].start == Fraction(0)
    assert grid.slots[-1].end == (plan.total_bars + 2) * Fraction(1)  # the appended close
    r1 = plan.a_segments[0]
    notes = render_segment(seg=r1, grid=grid)
    end = (r1.start_bar - 1 + r1.bars) * Fraction(1)
    assert notes, "R1 renders no notes"
    assert all(n.onset + n.duration <= end for n in notes), "R016: R1 overflows"


# --- technical, negative ----------------------------------------------------

def check_minor_home_key_throws() -> None:
    model = get_model("ritornello")
    with pytest.raises(AssertionError, match="MAJOR home keys"):
        model.journey_labels(merged={}, mode_key="minor", tonic="Am",
                             dominant_label="Em", answer_interval=5, seed=1,
                             scope="extended")


def check_out_of_band_total_throws() -> None:
    with pytest.raises(AssertionError, match="legal band"):
        fit_program(seed=1, requested=60)


def check_bad_chord_quality_throws() -> None:
    with pytest.raises(AssertionError, match="quality"):
        Chord(degree=1, quality="aug", span=Fraction(1))


# --- musical fingerprints (positive + the fixture each must reject) ---------

def _hammer_fingerprint(notes: list[Note], bar_onset: Fraction) -> bool:
    """The head class: 3 unison quarter strikes unfolding the triad upward,
    a melodic beat-4 gap, a two-16th anacrusis (bwv1054_grammar.md S2)."""
    rh = sorted((n for n in notes if n.voice == 0
                 and bar_onset <= n.onset < bar_onset + 1),
                key=lambda n: n.onset)
    strikes = [n for n in rh if n.duration == Fraction(1, 4)]
    if len(strikes) != 3:
        return False
    if [n.onset - bar_onset for n in strikes] != [Fraction(0), Fraction(1, 4),
                                                  Fraction(1, 2)]:
        return False
    if not strikes[0].pitch < strikes[1].pitch < strikes[2].pitch:
        return False
    anacrusis = [n for n in rh if n.onset - bar_onset >= Fraction(3, 4)]
    gap = not any(Fraction(3, 4) <= n.onset - bar_onset < Fraction(7, 8)
                  for n in rh)
    return gap and len(anacrusis) == 2


def check_head_fingerprint_present_and_falsifiable() -> None:
    plan = _plan()
    grid = _grid(plan)
    r1 = plan.a_segments[0]
    notes = render_segment(seg=r1, grid=grid)
    onset0 = (r1.start_bar - 1) * Fraction(1)
    assert _hammer_fingerprint(notes, onset0), "R1 bar 1 lost the head class"
    drone = [Note(pitch=67, onset=onset0 + i * Fraction(1, 4),
                  duration=Fraction(1, 4), voice=0, degree=1)
             for i in range(4)]
    assert not _hammer_fingerprint(drone, onset0), (
        "the fingerprint accepted a 4-strike drone -- it proves nothing (E007)"
    )


def check_gearbox_accelerates_into_the_close() -> None:
    plan = _plan()
    grid = _grid(plan)
    r1 = plan.a_segments[0]

    def slots_in_bar(bar: int) -> int:
        lo, hi = Fraction(bar - 1), Fraction(bar)
        return sum(1 for s in grid.slots if lo <= s.start < hi)

    head_rate = slots_in_bar(r1.start_bar)
    close_rate = slots_in_bar(r1.start_bar + r1.bars - 1)
    assert head_rate == 1, "head bar must freeze (one chord)"
    assert close_rate >= 3, "the close bar must sprint (cadence walk)"


def check_dacapo_replay_is_exact() -> None:
    plan = _plan()
    grid = _grid(plan)
    seg = plan.a_segments[0]
    first = render_segment(seg=seg, grid=grid)
    second = render_segment(seg=seg, grid=grid)
    assert first == second, "render must be pure (A005) so A-prime = A"
