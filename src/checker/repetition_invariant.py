"""The repetition invariant (operator ruling 2026-08-14).

A bar's shape may repeat once TRANSPOSED (B1, then B1+1), but the third consecutive
bar must change BOTH melody and rhythm. Encoded as two independent run-length bounds
on consecutive bars of ONE voice:

  - RHYTHM axis: the note-duration profile may not stay identical for > MAX_RUN bars.
  - MELODY axis: the interval contour (successive semitone intervals -- transposition-
    invariant, so a transposed repeat counts as identical) may not stay identical for
    > MAX_RUN bars.

A run of MAX_RUN+1 bars identical on an axis is a fault on that axis. MAX_RUN = 2:
B1 and its transposed repeat B1+1 are legal; B1+2 must differ. Requiring BOTH axes to
break within any 3-bar window is the falsifiable form of "B1+2 changes melody AND
rhythm": neither the contour nor the rhythm may be constant across three bars.

This is DISTINCT from the literal-repeat hard fault (both voices byte-identical bars):
that is a stronger, whole-texture check owned elsewhere. This one bounds single-voice
monotony under transposition, and catches the measured prelude fault -- a whole-piece
run of identical all-sixteenth bars is a rhythm-axis run of the piece's length.

Pure and representation-agnostic: it takes per-bar `BarShape`s already extracted from
whichever surface (realised notes or plan). The thin reader that builds them from the
realised note stream lives with the checker wiring; this module never reads notes.
"""
from __future__ import annotations

from collections.abc import Callable, Hashable
from dataclasses import dataclass
from fractions import Fraction

# B1 and one transposed repeat (B1+1) are legal; the third bar must change. A run of
# identical-shape bars longer than this is the fault. Operator ruling 2026-08-14.
MAX_RUN: int = 2

# The two axes. CALIBRATION against the Bach prelude slice (2026-08-14): the MELODY (contour)
# bound holds for 94% of prelude leads -- their contour turns over almost every bar -- but the
# RHYTHM bound is corpus-refuted: a uniform rhythm under a moving contour is the DEFINING
# figuration-prelude technique (BWV 846's lead holds one rhythm for 32 bars; 62% of prelude
# leads and the median prelude break a rhythm bound). So the live checker runs the melody axis
# only (`_MELODY_ONLY`); the rhythm axis stays available for analysis and for a deliberate
# supra-Bach choice (operator decision, pending).
_AXES: tuple[str, ...] = ("rhythm", "melody")
_MELODY_ONLY: tuple[str, ...] = ("melody",)


@dataclass(frozen=True)
class BarShape:
    """One voice's shape in one bar."""
    bar: int
    contour: tuple[int, ...]        # successive melodic intervals (semitones); transposition-invariant
    rhythm: tuple[Fraction, ...]    # successive note durations, in onset order


@dataclass(frozen=True)
class RepetitionFault:
    voice: int
    axis: str          # "rhythm" or "melody"
    start_bar: int     # first bar of the offending run
    run: int           # its length (always > the bound that flagged it)


def contour_of(pitches: tuple[int, ...]) -> tuple[int, ...]:
    """The transposition-invariant melodic contour: successive semitone intervals.
    A one-note (or empty) bar has an empty contour."""
    return tuple(pitches[i + 1] - pitches[i] for i in range(len(pitches) - 1))


def repetition_faults(
    shapes_by_voice: dict[int, list[BarShape]],
    max_run: int = MAX_RUN,
    axes: tuple[str, ...] = _AXES,
) -> list[RepetitionFault]:
    """Every run of > `max_run` consecutive bars identical on an `axes` axis, per voice.

    A bar with a different note-count yields a different-length contour/rhythm tuple,
    so it never matches a neighbour -- a genuine change breaks the run. Bars within a
    voice must be given in strictly ascending bar order. `axes` selects which bounds to
    apply; the live checker passes `("melody",)` (see the calibration note above), the
    default runs both for analysis."""
    assert set(axes) <= set(_AXES), f"unknown axis in {axes}; known: {_AXES}"
    key_of: dict[str, Callable[[BarShape], Hashable]] = {
        "rhythm": lambda s: s.rhythm,
        "melody": lambda s: s.contour,
    }
    faults: list[RepetitionFault] = []
    for voice in sorted(shapes_by_voice):
        shapes: list[BarShape] = shapes_by_voice[voice]
        bars: list[int] = [s.bar for s in shapes]
        assert bars == sorted(set(bars)), (
            f"voice {voice} bars must be strictly ascending and unique; got {bars}"
        )
        for axis in axes:
            faults.extend(_axis_runs(
                voice=voice, shapes=shapes, axis=axis,
                key=key_of[axis], max_run=max_run,
            ))
    return faults


def _axis_runs(
    *, voice: int, shapes: list[BarShape], axis: str,
    key: Callable[[BarShape], Hashable], max_run: int,
) -> list[RepetitionFault]:
    """Maximal runs of consecutive bars sharing `key`, longer than `max_run`."""
    out: list[RepetitionFault] = []
    n: int = len(shapes)
    i: int = 0
    while i < n:
        j: int = i + 1
        while j < n and key(shapes[j]) == key(shapes[i]):
            j += 1
        run: int = j - i
        if run > max_run:
            out.append(RepetitionFault(
                voice=voice, axis=axis, start_bar=shapes[i].bar, run=run,
            ))
        i = j
    return out
