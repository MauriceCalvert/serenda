"""Falsifiable tests for the Rameau ``pedal_leap`` bass idiom on the new fortspinnung Form
(the tower's leaping_head/held-pedal, ported to the spun_thread WHEEL).

The idiom rewrites the LOW-register line only: the BASS-led span's low figure rides a
WIDE-LEAP arch (``leap_arch``), and the SOPRANO-led span's low walk holds a SUSTAINED PEDAL
(``render_thread_bass(pedal=True)`` -- the chord root once per bar). Each check ships a fixture
a no-op knob (stepwise figure, per-strong-beat walk, or a root-free bass) would fail.
"""
from fractions import Fraction

from common.domain import GestureCell
from common.testing.dto_builders import a_grid, a_instrument, a_slot
from figuration.spun_thread_bass import _bass_pos, render_thread_bass
from figuration.spun_thread_figure import THREAD_GRAIN, leap_arch, thread_bar_figure

# A minor triad (A C E) in A minor, a wide RH window (from spun_thread_figure_test).
_PCS: frozenset[int] = frozenset({9, 0, 4})
_KEY_PC, _MODE = 9, "minor"
_RH_LOW, _RH_HIGH = 53, 89
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})
_LH = a_instrument(name="lh", sounding_low=29, sounding_high=65)


def _figure_span(model: GestureCell) -> int:
    """The MIDI span (max - min) of one bar of the threaded figure over ``model``."""
    notes, _last = thread_bar_figure(
        model=model, pcs=_PCS, key_pc=_KEY_PC, mode=_MODE,
        bar_start=Fraction(0), bar_end=Fraction(1), fig_low=_RH_LOW, fig_high=_RH_HIGH,
        open_target=71, prev_last=None, invert=False)
    mids = [m for _o, _d, m in notes]
    return max(mids) - min(mids)


def check_leap_arch_is_an_arched_all_leap_twin():
    """``leap_arch`` forces every contour interval to a LEAP (magnitude 2 so ``_rung_move``
    steps 2 rungs), the first half ascending and the second descending -- and keeps the length
    and coupled rhythm. Falsifiable: a pass-through leaves a stepwise (magnitude-1) interval, or
    a flat (all-ascending) sign pattern never arches back."""
    cell = GestureCell(intervals=(1, -1, 2, 0), durations=(THREAD_GRAIN,) * 5)
    arch = leap_arch(cell)
    assert arch.durations == cell.durations, "rhythm is untouched"
    assert len(arch.intervals) == len(cell.intervals), "length is untouched"
    assert all(abs(iv) == 2 for iv in arch.intervals), (arch.intervals, "every step is a leap")
    half = (len(cell.intervals) + 1) // 2
    assert all(iv > 0 for iv in arch.intervals[:half]), (arch.intervals, "first half ascends")
    assert all(iv < 0 for iv in arch.intervals[half:]), (arch.intervals, "second half descends")


def check_leap_arch_widens_the_low_figure():
    """The leap-arched figure sweeps WIDER than its stepwise twin (the whole point of the low
    carrier's leap). Falsifiable: a stepwise control model spans an octave or less while the
    leap twin spans wider -- an identity transform makes the two equal."""
    control = GestureCell(intervals=(1, -1, 1), durations=(THREAD_GRAIN,) * 4)
    leap = leap_arch(control)
    control_span = _figure_span(control)
    leap_span = _figure_span(leap)
    assert leap_span > control_span, (leap_span, control_span, "the leap must sweep wider")


def check_pedal_forces_the_root_even_when_a_chord_tone_is_preferred():
    """The sustained pedal holds the chord ROOT. Here the seam term would push the ordinary
    bass OFF the root (an octave against the seam figure is perfect, so it seats a third/sixth);
    the pedal must override and take the root anyway. Falsifiable: without ``pedal`` the bass
    avoids the root, so a knob that does nothing leaves ``m % 12 != 0``."""
    plain = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=72, fig_before=None,
        prev_bass=None, seam_fig=72, walk_target=52, fig_is_upper=True, inst=_LH)
    pedal = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=72, fig_before=None,
        prev_bass=None, seam_fig=72, walk_target=52, fig_is_upper=True, inst=_LH, pedal=True)
    assert plain % 12 != 0, (plain, "the ordinary bass leaves the root against a perfect seam")
    assert pedal % 12 == 0, (pedal, "the pedal must hold the root")


def check_pedal_holds_one_root_per_bar():
    """The sustained pedal strikes the chord root ONCE per bar (a held pedal), where the active
    bass strikes every strong beat (two per 4/4 bar). Over a two-bar C->G span the pedal emits
    two notes, one per bar, each the bar's own root. Falsifiable: a knob that does nothing keeps
    the four strong-beat notes, or a non-root pedal picks a chord tone off the root."""
    grid = a_grid(slots=(
        a_slot(start=Fraction(0), end=Fraction(1), root_pc=0, chord_pcs=_C_MAJOR),
        a_slot(start=Fraction(1), end=Fraction(2), local_key="C", root_pc=7,
               chord_pcs=frozenset({7, 11, 2})),
    ))
    # A minimal soprano figure spanning both bars (semiquavers high above the LH).
    fig_raw = [(Fraction(i, 16), THREAD_GRAIN, 72) for i in range(32)]
    common = dict(
        fig_raw=fig_raw, span_start=Fraction(0), span_end=Fraction(2), harmonic_grid=grid,
        bar_length=Fraction(1), metre=(4, 4), walk_target=52, fig_is_upper=True, inst=_LH)
    active = render_thread_bass(**common)
    pedal = render_thread_bass(**common, pedal=True)
    assert len(active) == 4, (len(active), "the active bass strikes both strong beats each bar")
    assert len(pedal) == 2, (len(pedal), "the pedal strikes once per bar")
    assert [o for o, _d, _m in pedal] == [Fraction(0), Fraction(1)], "one root per bar downbeat"
    assert pedal[0][2] % 12 == 0 and pedal[1][2] % 12 == 7, (pedal, "each note is the bar's root")
