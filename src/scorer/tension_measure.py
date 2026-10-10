"""Measure the tension curve a piece ACTUALLY realises, off its emitted notes (#0207).

`DramaturgicArc` plans `climax_bar` and `tension_curve` and nothing downstream consumes
them, so the arc validates while being inaudible -- the falsifiable-but-inaudible trap E007
exists to catch. This is step 4 of that finding's fix, and it is the step that makes the
other three checkable: without a reader there is no way to tell a piece that hit its arc
from one that ignored it.

READS THE NOTES AND NOTHING ELSE. Not the plan, not the grid, not the trace. That is the
whole point: a measurement that consulted the plan would agree with the plan by
construction. It is why harmonic rhythm is absent from the carriers here despite being one
of the carriers the finding names -- harmonic rhythm is only knowable from the HarmonicGrid,
which is a plan artefact, so reading it would contaminate the measurement with the intent it
is supposed to test. The three carriers below are all recoverable from the sounding surface.

The curve is one value per bar on `DramaturgicArc.tension_curve`'s own convention (index 0 =
bar 1), so the two are directly comparable -- which is the point.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.curve import leaky_integrate, normalise
from common.domain import Note
from theory.voice_line import voice_lines

# Farbood temporal integration: tension is a windowed response, so a bar carries into its
# successors. Higher = longer memory. Module-private: nothing else measures tension.
_RETENTION: float = 0.5
# Interval classes (semitones mod 12) heard as dissonant. The fourth (5) is contextually
# dissonant and is NOT counted -- over a two-voice baroque surface it is far more often a
# passing consonance, and counting it would report tension that is simply the idiom.
_DISSONANT: frozenset[int] = frozenset({1, 2, 6, 10, 11})


@dataclass(frozen=True)
class TensionCarriers:
    """The three per-bar carriers, each already scaled into [0, 1] by its own peak, so a
    combined curve is not dominated by whichever happens to have the largest raw units."""
    register: tuple[float, ...]
    density: tuple[float, ...]
    dissonance: tuple[float, ...]


def _bar_of(*, note: Note, bar_length: Fraction) -> int:
    return int(note.onset / bar_length)


def _sounding(*, notes: list[Note], at: Fraction) -> list[int]:
    return [n.pitch for n in notes if n.onset <= at < n.onset + n.duration]


def _dissonance_of(*, bar_notes: list[Note]) -> float:
    """The fraction of this bar's simultaneities that sound a dissonant interval class."""
    onsets = sorted({n.onset for n in bar_notes})
    if not onsets:
        return 0.0
    dissonant: int = 0
    for at in onsets:
        pitches = _sounding(notes=bar_notes, at=at)
        pairs = [(a, b) for i, a in enumerate(pitches) for b in pitches[i + 1:]]
        if any(abs(a - b) % 12 in _DISSONANT for a, b in pairs):
            dissonant += 1
    return dissonant / len(onsets)


def _by_bar(*, notes: list[Note], bar_length: Fraction, total_bars: int) -> dict[int, list[Note]]:
    """*notes* bucketed by the bar they attack in, every bar of the piece present (an empty bar an empty list)."""
    by_bar: dict[int, list[Note]] = {bar: [] for bar in range(total_bars)}
    for note in notes:
        bar = _bar_of(note=note, bar_length=bar_length)
        if 0 <= bar < total_bars:
            by_bar[bar].append(note)
    return by_bar


def carriers(*, notes: list[Note], bar_length: Fraction,
             total_bars: int) -> TensionCarriers:
    """The three carriers, per bar, read off the emitted stream."""
    assert total_bars >= 1, f"total_bars must be >= 1, got {total_bars}"
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    by_bar: dict[int, list[Note]] = _by_bar(notes=notes, bar_length=bar_length, total_bars=total_bars)
    # REGISTER is the top voice's LINE (theory.voice_line, the line rule, L017): the height of its melody, not of the
    # members struck with it (a grip tone below the line would pull it down). Density and dissonance read every
    # sounding note: a struck chord IS denser, and its members sound against the other parts.
    line_by_bar: dict[int, list[Note]] = _by_bar(
        notes=[n for line in voice_lines(notes=notes).values() for n in line],
        bar_length=bar_length, total_bars=total_bars)
    top = [min((n.voice for n in by_bar[b]), default=0) for b in range(total_bars)]
    register = tuple(
        float(sum(n.pitch for n in line_by_bar[b] if n.voice == top[b])
              / max(1, sum(1 for n in line_by_bar[b] if n.voice == top[b])))
        for b in range(total_bars))
    density = tuple(float(len(by_bar[b])) for b in range(total_bars))
    dissonance = tuple(_dissonance_of(bar_notes=by_bar[b]) for b in range(total_bars))
    return TensionCarriers(register=normalise(curve=register),
                           density=normalise(curve=density),
                           dissonance=normalise(curve=dissonance))


def measure_tension(*, notes: list[Note], bar_length: Fraction,
                    total_bars: int) -> tuple[float, ...]:
    """The realised tension curve: the three carriers averaged, temporally integrated, and
    scaled to [0, 1]. SHAPE is what is comparable -- the Farbood model is calibrated for a
    full texture and this reads a two-voice one, so the absolute level means nothing."""
    measured = carriers(notes=notes, bar_length=bar_length, total_bars=total_bars)
    blended = tuple((r + d + s) / 3.0 for r, d, s in
                    zip(measured.register, measured.density, measured.dissonance))
    # Seeded from the FIRST bar, not from rest: a piece does not begin at zero
    # tension, and a zero seed makes any piece appear to rise through its opening
    # bars whatever it actually does -- a nonexistent arch, reported confidently.
    integrated = leaky_integrate(curve=blended, retention=_RETENTION,
                                 initial=blended[0] if blended else 0.0)
    return normalise(curve=integrated)
