"""Falsifiable tests for the threaded-spin per-bar figure (design 4.2, 4.5, 6).

The figure runs uniform semiquavers riding the chord-tone ladder, threaded across the barline
by step_below + the band refold, roving the chord by the fort model's contour with a per-cycle
rotation that de-correlates (kills the literal_repeat HARD fault). Each check ships a fixture a
plateauing, drifting, or looping figure would fail.
"""
from fractions import Fraction

from common.domain import GestureCell
from figuration.spun_thread_figure import THREAD_GRAIN, thread_bar_figure

# A minor triad (A C E) as chord-tone pitch classes; A minor key.
_PCS: frozenset[int] = frozenset({9, 0, 4})
_KEY_PC, _MODE = 9, "minor"
_RH_LOW, _RH_HIGH = 53, 89


def _bar(model, *, prev_last=None, invert=False):
    return thread_bar_figure(
        model=model, pcs=_PCS, key_pc=_KEY_PC, mode=_MODE,
        bar_start=Fraction(0), bar_end=Fraction(1), fig_low=_RH_LOW, fig_high=_RH_HIGH,
        open_target=64, prev_last=prev_last, invert=invert)


def check_uniform_semiquaver_currency_all_chord_tones_in_compass():
    """A 4/4 bar is 16 uniform semiquavers; every note is a chord tone (rides the ladder) and
    in compass (the ladder clamp is the net). Falsifiable: a cell-rhythm tiling gives non-1/16
    durations; a non-chord tone or an out-of-range note breaks the ladder invariant."""
    notes, _last = _bar(GestureCell(intervals=(1, -1, 2), durations=(THREAD_GRAIN,) * 4))
    assert len(notes) == 16, len(notes)
    assert all(d == THREAD_GRAIN for _o, d, _m in notes), "currency is uniform semiquavers"
    assert all(m % 12 in _PCS for _o, _d, m in notes), [m for _o, _d, m in notes]
    assert all(_RH_LOW <= m <= _RH_HIGH for _o, _d, m in notes), notes


def check_span_open_seats_near_the_register_target():
    """At the span's open (prev_last None) the first note seats near the register target, not
    at some arbitrary octave. Falsifiable: a mis-seated open lands an octave away."""
    notes, _last = _bar(GestureCell(intervals=(2, -2), durations=(THREAD_GRAIN,) * 3))
    assert abs(notes[0][2] - 64) <= 12, notes[0]


def check_consecutive_cycles_are_not_byte_identical():
    """A balanced contour (net 0) would make a plain cumulative walk LOOP -- the literal_repeat
    HARD fault. The per-cycle rotation de-correlates, so the first two cycles differ.
    Falsifiable: drop the rotation and the two cycles are byte-identical."""
    notes, _last = _bar(GestureCell(intervals=(1, -1), durations=(THREAD_GRAIN,) * 3))
    pitches = [m for _o, _d, m in notes]
    assert pitches[0:3] != pitches[3:6], pitches[0:6]


def check_threaded_bars_are_not_byte_identical():
    """Threading (step_below across bars) + the per-cycle rotation de-correlates consecutive
    bars, so a chain of bars over the SAME chord does NOT emit byte-identical bars -- the poor
    spun_gesture re-anchored every bar to a fixed target and, with a looping contour, repeated
    the bar verbatim (the literal_repeat HARD fault). Falsifiable: a fixed per-bar re-anchor
    with a balanced contour reproduces one bar three times."""
    model = GestureCell(intervals=(1, -1), durations=(THREAD_GRAIN,) * 3)
    prev = None
    bars: list[tuple[int, ...]] = []
    for b in range(4):
        notes, prev = thread_bar_figure(
            model=model, pcs=_PCS, key_pc=_KEY_PC, mode=_MODE,
            bar_start=Fraction(b), bar_end=Fraction(b + 1), fig_low=_RH_LOW,
            fig_high=_RH_HIGH, open_target=64, prev_last=prev, invert=False)
        bars.append(tuple(m for _o, _d, m in notes))
    assert len(set(bars)) >= 2, bars   # a pure re-anchor loop would give exactly one distinct bar


def check_invert_flips_the_contour_shape():
    """The bass-led span inverts the contour (seam de-correlation). The inverted bar's shape is
    the mirror of the direct bar's. Falsifiable: identical output ignores the invert flag."""
    model = GestureCell(intervals=(2, 1, -1), durations=(THREAD_GRAIN,) * 4)
    direct, _ = _bar(model, invert=False)
    inverted, _ = _bar(model, invert=True)
    assert [m for _o, _d, m in direct] != [m for _o, _d, m in inverted], "invert changes nothing"
