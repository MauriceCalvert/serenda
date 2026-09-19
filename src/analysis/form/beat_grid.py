"""The BEAT grid of a movement, and what sounds on it -- the shared floor under the censuses.

Two measurements of this campaign ask the same question in the same units: at each beat of
the metre, what is each voice sounding? (`analysis.harmony.beat_verticals` for the octave
census, `analysis.form.episode_material` for the held-note reading.) The grid itself is
`theory.metre_beats.beat_onsets_in_range` -- the one definition of where a beat falls,
simple or compound -- and this adds the two things a censused read of the corpus needs
beside it: the exact Fraction of a stored offset, and the note a voice holds at a time.

OFFSETS ARE EXACT, OR REFUSED. The corpus stores an offset as a float derived from an exact
`Fraction(tick, 4 * ppq)`, so every real value lands on the fine grid and round-trips
bit-exactly; a value that does not is a corruption or a foreign file, and it is refused
naming the offset. There is no epsilon and no snapping here, for the corpus layer's own
reason (`quantise_grid.py`: a snap is a repair, and a repair downstream of the fact is
illegal -- D008/L021).
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.canonical_constants import GRID_FINE
from theory.metre_beats import beat_onsets_in_range


def as_fraction(value: float) -> Fraction:
    """A stored whole-note offset as the exact Fraction it was written from."""
    frac: Fraction = Fraction(value).limit_denominator(GRID_FINE)
    assert float(frac) == value, (
        f"offset {value!r} is not on the corpus's fine grid (1/{GRID_FINE}): it did not "
        f"come from a Fraction(tick, 4 * ppq), so this is not a canonical movement's note. "
        f"Nothing is snapped here -- fix the read, not the value")
    return frac


def beat_grid(*, metre: tuple[int, int], end: Fraction) -> tuple[Fraction, ...]:
    """Every beat onset in [0, end) of a movement in *metre*, in whole notes from its start."""
    assert end > 0, f"a movement's span must be positive, got {end}"
    return tuple(beat_onsets_in_range(start=Fraction(0), end=end, metre=metre))


def _live(rows: list[tuple[Fraction, Fraction, int]], t: Fraction) -> list[int]:
    """Every midi one voice sounds at *t*, ascending. The convention is the corpus's own
    half-open one, `offset <= t < offset + duration`; `duration` is the stored inter-onset
    interval, so a rest already shortened it and a held note in a polyphonic stream is
    truncated -- which is why a census built on this reports what the corpus states, not
    what a score would show."""
    assert all(a[0] <= b[0] for a, b in zip(rows, rows[1:])), (
        "beat_grid needs one voice's rows sorted by offset")
    return sorted(midi for offset, duration, midi in rows
                  if offset <= t < offset + duration)


def sounding_at(*, rows: list[tuple[Fraction, Fraction, int]], t: Fraction) -> "int | None":
    """The midi one voice sounds at *t*, or None when it is silent there.

    An ACTUATOR is one producer of sound, not one line, so it can sound a double stop; the
    TOP note is taken, because that is the line a two-voice reading of the stream follows,
    and `polyphony_at` reports how often the choice was made so a census can weigh it."""
    live: list[int] = _live(rows, t)
    return live[-1] if live else None


def polyphony_at(*, rows: list[tuple[Fraction, Fraction, int]], t: Fraction) -> int:
    """How many notes that voice sounds at *t*. More than one is a double stop, and the
    count is a fact about the encoding a reader of `sounding_at` must be told."""
    return len(_live(rows, t))
