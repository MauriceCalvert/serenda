"""Falsifiable checks for the gesture realiser + its figure vocabulary (finding #118,
P3). The figure vocab must be consonant-by-construction (even index -> chord tone) and
tile the bar; the realiser must keep the melody wholly above the bass (no crossing,
L004) and give the melody real DIRECTION (not a flat stutter). The model's DIRECTION
plan must derive an ascend-then-descend need from the register trajectory.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import GestureStreamPlan
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot
from composition_model.gesture_stream_direction import (
    _density_needs,
    _gather_signals,
    _late_arch_signals,
    _needs,
)
from figuration.figuration_gesture import render_gesture
from figuration.figuration_gesture_figures import contour_offsets, rhythm_slots

_GEN_TONAL = ("scale_up", "scale_down", "skip_up", "skip_down", "neighbour", "leap", "repeat")


def check_contour_offsets_shape_the_line() -> None:
    assert contour_offsets("scale_up", 8) == [0, 1, 2, 3, 4, 5, 6, 7]
    # `repeat` is STATIC but a broken third<->fifth reiteration (folds at the fifth), not
    # identical notes -- so a busy repeat bar does not machine-gun one pitch.
    assert contour_offsets("repeat", 6) == [0, 2, 4, 2, 0, 2]
    assert len(set(contour_offsets("repeat", 6))) > 1
    # A LONG bar traces a whole zigzag, never a short repeating cycle: over 16 notes the
    # scale run must NOT be two identical octave runs (the "repetitive busy bar").
    long_run = contour_offsets("scale_up", 16)
    assert long_run[:8] != long_run[8:], long_run
    # Every verb keeps EVEN indices on EVEN (chord-tone) offsets -- consonance by
    # construction; a verb that put an odd offset on a strong index would fail here.
    for verb in _GEN_TONAL:
        offs = contour_offsets(verb, 8)
        assert all(offs[i] % 2 == 0 for i in range(0, 8, 2)), (verb, offs)


def check_rhythm_slots_tile_the_bar_exactly() -> None:
    bar = Fraction(1, 1)
    for verb in ("run", "plain", "dotted", "syncope", "other"):
        slots = rhythm_slots(verb, bar)
        assert sum(dur for _onset, dur in slots) == bar, (verb, slots)
        assert all(dur > 0 for _onset, dur in slots), (verb, slots)
    assert rhythm_slots("sustain", bar) == [(Fraction(0), bar)]
    assert len(rhythm_slots("run", bar)) > len(rhythm_slots("plain", bar))


def _plan(n: int, bass_leads: tuple[bool, ...]) -> GestureStreamPlan:
    return GestureStreamPlan(
        melody_tonal=("scale_up",) * n, melody_rhythm=("run",) * n,
        bass_tonal=("scale_up",) * n, bass_rhythm=("sustain",) * n,
        melody_targets=(72,) * n, bass_targets=(48,) * n, bass_leads=bass_leads)


def _render(n: int, bass_leads: tuple[bool, ...]) -> list:
    spec = replace(a_figuration_spec(start_bar=1, bars=n), gesture_stream=_plan(n, bass_leads))
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(n)),))
    return render_gesture(
        spec=spec, scoring=a_scoring(), bar_length=Fraction(1, 1), harmonic_grid=grid)


def check_render_gesture_keeps_melody_above_bass_with_direction() -> None:
    notes = _render(6, (False,) * 6)              # melody leads every bar
    v0 = [note.pitch for note in notes if note.voice == 0]
    v1 = [note.pitch for note in notes if note.voice == 1]
    assert v0 and v1, notes
    assert min(v0) > max(v1), (min(v0), max(v1))   # melody wholly above bass (no crossing)
    assert len(set(v0)) > 1, v0                     # the melody moves (not a flat stutter)
    assert len(v1) == 6                              # a held-root bass is one note per bar


def check_conversation_trades_the_figure_to_the_bass() -> None:
    """When bass_leads, the BASS carries the figure (many notes) while the melody HOLDS
    (one per bar); voice 0 stays above voice 1 either way (oblique, no crossing)."""
    notes = _render(4, (True,) * 4)               # bass leads every bar
    v0 = [note.pitch for note in notes if note.voice == 0]   # melody: holds
    v1 = [note.pitch for note in notes if note.voice == 1]   # bass: figures
    assert len(v0) == 4, v0                          # melody holds one note per bar
    assert len(v1) > len(v0), (len(v0), len(v1))   # the bass now carries the running figure
    assert min(v0) > max(v1), (min(v0), max(v1))   # voice 0 still above voice 1


def check_direction_need_ascends_then_descends() -> None:
    """An arch register trajectory yields +1 needs on the way up, -1 on the way down --
    the DIRECTION signal the deployer biases on. A flat trajectory would give all 0/1."""
    needs = _needs((60, 64, 68, 66, 62))
    assert needs[0] == 1 and needs[1] == 1 and needs[2] == 1, needs
    assert needs[3] == -1 and needs[4] == -1, needs


def check_melody_arc_peaks_late_not_mid() -> None:
    """The WTC melody arc climaxes at the dominant-preparation seam (~70%), NOT the
    middle -- the line ascends through most of the piece. A symmetric mid-peak arch
    (the pre-WTC shape) would peak at n//2 and fail this."""
    n = 20
    sig = _late_arch_signals(n)
    assert len(sig) == n, sig
    peak = max(range(n), key=lambda i: sig[i])
    assert peak >= n // 2 + 2, (peak, sig)          # late apex, reject the symmetric mid-peak
    assert sig[0] < 0 and sig[-1] < 0, sig           # low at both ends, high at the late apex


def check_bass_gathers_to_a_held_low_pedal() -> None:
    """The WTC bass SINKS to a low pedal and HOLDS it -- a monotone non-increasing
    descent, flat at the floor across the close. A symmetric arch (rise then fall back
    to the middle) is non-monotone and would fail here."""
    n = 20
    sig = _gather_signals(n)
    assert len(sig) == n, sig
    assert all(sig[i] >= sig[i + 1] for i in range(n - 1)), sig   # monotone descent, never an arch
    assert sig[0] > sig[-1], sig                                  # sinks: starts high, ends low
    assert sig[-1] == -1 and sig[-2] == -1, sig                   # low pedal HELD flat at the close


def check_density_is_uniform_busy_then_thins() -> None:
    """The WTC moto perpetuo runs uniform note-currency and breaks it once, at the
    terminal cadence (the final phrase thins). The pre-WTC symmetric density arch was
    SPARSE at bar 0 (a start-stop opening); this must be BUSY from the very top."""
    n = 16
    density = _density_needs(n)
    assert len(density) == n, density
    assert density[0] == 1, density                               # busy from the top (reject sparse-start arch)
    assert density[: n - 4] == [1] * (n - 4), density             # uniform-busy body
    assert density[-1] == -1 and density[-2] == -1, density       # thins across the final phrase
