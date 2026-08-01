"""Falsifiable tests for the pedal phase's SCALE cascade (#0165, and the arch's #0246).

The pedal renderer realised the arpeggio family only -- ``_figure_tones`` returns exactly
three positions and the role wave cycles them -- so a five-bar pedal arrival stated three
pitches per two-bar unit. The mined upper-verb distribution over real pedal points is about
60% arpeggio / 40% scale, and the missing 40% is the cascade these tests cover.

The D013 fixture #0165 asks for is here, and it is the load-bearing one: the finding's own
2026-07-19 skip note predicted "build -> compose -> hit a parallel_perfect", and the
re-diagnosis argued the risk applies to WALK bars only, since a drone is oblique.
``check_a_cascade_over_a_moving_bass_does_make_parallels`` proves the danger is real, and
``check_a_cascade_over_the_drone_makes_none`` proves the drone-only restriction is what
removes it. Either alone would be decoration.
"""
import dataclasses
from fractions import Fraction

import pytest

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from common.testing.dto_builders import a_figuration_spec, a_slot
from composition_model.pedal_surface import draw_pedal_scale_bars
from figuration._skeleton import key_pos_midi
from figuration.figuration_pedal_scale import bar_scale_notes

_POS_MIDI = key_pos_midi("C")
_BAR: Fraction = Fraction(1)
_METRE: tuple[int, int] = (4, 4)

# A voiced tone stack for a C-major bar: anchor at diatonic 30 (E4), mid 32 (G4), peak 35
# (C5) -- the shape ``_figure_tones`` hands the bar builders.
_TONES: list[int] = [30, 32, 35]


class _Rng:
    """A deterministic stand-in for the planner's RngSource: ``randrange`` returns a fixed
    value, so a test can force every candidate bar into (or out of) the cascade without
    depending on which seed happens to draw what."""

    def __init__(self, value: int) -> None:
        self._value = value

    def randrange(self, stop: int) -> int:
        return self._value


def _cascade(*, bars: int = 2, bar: int = 2) -> list[tuple]:
    spec = dataclasses.replace(a_figuration_spec(start_bar=1, bars=bars), figure_family="pedal")
    return bar_scale_notes(
        bar=bar, spec=spec, slot=a_slot(), tones=_TONES, bar_start=Fraction(bar - 1),
        bar_length=_BAR, metre=_METRE, pos_midi=_POS_MIDI,
    )


def check_the_cascade_runs_stepwise_and_only_leaps_to_restart():
    """Pass one: the notes descend by a diatonic STEP, not by chord-tone leaps. The only
    permitted jump is the cascade RESTART -- the run reaches the anchor and re-opens on the
    peak, which is what tiles a six-position run across a longer attack budget -- plus the
    forced final close. Falsifiable against the arpeggio branch, every one of whose
    consecutive figure notes leaps a third or more."""
    notes = _cascade()
    midis: list[int] = [m for _o, _d, m, _g in notes]
    peak: int = _POS_MIDI(_TONES[2])
    assert midis[0] == peak, "the cascade must open on the peak"
    for i in range(len(midis) - 2):                     # the last step is the forced close
        stepwise: bool = 0 < midis[i] - midis[i + 1] <= 2
        restart: bool = midis[i + 1] == peak
        assert stepwise or restart, (
            f"note {i} -> {i + 1} moves {midis[i]} -> {midis[i + 1]}, neither a diatonic "
            f"step down nor a restart on the peak: {midis}")


def check_the_cascade_keeps_the_d013_endpoint_invariant():
    """It OPENS on the peak and CLOSES on the anchor, exactly as the role wave forces, so
    the bar seam and the span->cadence seam stay imperfect against the bass. Falsifiable: a
    builder that simply tiled the run would end wherever the run happened to reach."""
    notes = _cascade()
    midis: list[int] = [m for _o, _d, m, _g in notes]
    assert midis[0] == _POS_MIDI(_TONES[2]), "opens on the peak"
    assert midis[-1] == _POS_MIDI(_TONES[0]), "closes on the anchor"


def check_the_cascade_covers_more_than_the_three_chord_tones():
    """#0246's complaint stated as a measurement: the arpeggio branch can only ever sound
    the three stack tones, and this is what the extra pitches are for. Falsifiable: a
    cascade built from the stack alone would tie the arpeggio at three."""
    midis = {m for _o, _d, m, _g in _cascade()}
    assert len(midis) > 3, f"the cascade sounded only {sorted(midis)}"


def check_a_degenerate_tone_stack_is_refused():
    """Peak and anchor a single step apart is a neighbour figure, not a scale; labelling it
    one would be a D003 lie, so the builder asserts and names the planner as the fix.
    Falsifiable: a silent degeneration returns a two-note oscillation instead."""
    spec = dataclasses.replace(a_figuration_spec(start_bar=1, bars=2), figure_family="pedal")
    with pytest.raises(AssertionError, match="too close for a scale run"):
        bar_scale_notes(
            bar=2, spec=spec, slot=a_slot(), tones=[30, 30, 31], bar_start=Fraction(1),
            bar_length=_BAR, metre=_METRE, pos_midi=_POS_MIDI,
        )


def check_a_cascade_over_a_moving_bass_does_make_parallels():
    """THE D013 FIXTURE. The configuration the design excludes is genuinely dangerous: run
    the cascade against a bass descending stepwise beneath it and the shared parallel
    authority reports faults. This is the fault #0165 predicted a naive build would hit."""
    upper: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=0, degree=1)
        for o, d, m, _g in _cascade()
    ]
    moving: list[Note] = [
        Note(pitch=n.pitch - 12, onset=n.onset, duration=n.duration, voice=1, degree=1)
        for n in upper
    ]
    assert find_pair_parallels(upper, moving), (
        "a stepwise run over a bass moving with it must parallel -- if this passes, the "
        "fixture no longer proves the drone-only restriction is load-bearing")


def check_a_cascade_over_the_drone_makes_none():
    """...and the restriction is what removes it: the same cascade over a HELD pedal is
    oblique against everything, and oblique motion is not a D013 parallel. Clean by
    construction, never by repairing a note."""
    upper: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=0, degree=1)
        for o, d, m, _g in _cascade()
    ]
    drone: list[Note] = [
        Note(pitch=48, onset=Fraction(1), duration=Fraction(1, 2), voice=1, degree=1),
        Note(pitch=48, onset=Fraction(3, 2), duration=Fraction(1, 2), voice=1, degree=1),
    ]
    assert not find_pair_parallels(upper, drone), (
        "a run over a held pedal cannot parallel -- the bass never moves")


def check_the_draw_never_selects_a_walk_bar():
    """The planner-side half of the same invariant: with EVERY candidate drawn in, the walk
    bars are still absent. Falsifiable: a draw that filtered afterwards, or not at all,
    returns them."""
    span = dataclasses.replace(a_figuration_spec(start_bar=1, bars=8), figure_family="pedal")
    drawn = draw_pedal_scale_bars(
        spans=[span], rng=_Rng(0), walk_bars=frozenset({3, 4, 5}))
    assert drawn == frozenset({2, 6, 7, 8}), drawn


def check_the_draw_leaves_the_spans_opening_bar_to_the_arpeggio():
    """A span's first bar carries the seam guard into the span, and the guard was measured
    against the arpeggio's role wave; the cascade enters from the second bar. Falsifiable:
    a draw over the whole span includes bar 1."""
    span = dataclasses.replace(a_figuration_spec(start_bar=1, bars=4), figure_family="pedal")
    assert 1 not in draw_pedal_scale_bars(spans=[span], rng=_Rng(0))


def check_no_bar_is_drawn_when_the_mined_share_is_missed():
    """The draw is a real weighted decision, not an always-on switch: an rng that never
    lands under the mined share yields no cascade at all, which is the byte-identical
    all-arpeggio path. Falsifiable: a draw ignoring the weight returns every bar."""
    span = dataclasses.replace(a_figuration_spec(start_bar=1, bars=6), figure_family="pedal")
    assert draw_pedal_scale_bars(spans=[span], rng=_Rng(99)) == frozenset()
