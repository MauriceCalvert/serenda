"""figure_memory_f4_surface -- F4's reader, which F5 shares (figure_memory.md sec 2.1 F4, F5).

One movement of TWO actuators as its UPPER and LOWER voice, exact, on the beat-parallels archive's conventions
(`_archive/beat-parallels/c2b_bach/bach_run.py:59-72`, `gcore.py:75-112`, harvested here):
  * the upper voice is the actuator with the higher MEAN midi over its notes (the `deco_context` convention of
    `analysis.io.movement_voices.mean_midi`); `tActuator.ordinal` is MIDI order and says nothing. A tie cannot
    tell the two apart and is refused;
  * each note is (offset, duration, midi) in exact whole notes: the stored `Offset` and the stored inter-onset
    `Duration`, each as the Fraction it was written from (`analysis.form.beat_grid.as_fraction`, which refuses a
    value off the corpus's fine grid). A double stop is one voice sounding two notes, kept;
  * a voice SOUNDS at t the notes with onset <= t < onset + duration, and reads the TOP one (the top-note
    convention, `gcore.py:101-111` with conv="top");
  * the movement spans `bars` = the end of its last sounding note over the bar length (`gcore.py:216-217`), the
    denominator of every per-100-bars rate F4 and F5 stage.
A pure function of `FmMovement`, so the M1.1 reporter reads ours through it unchanged (sec 2.1 "Ours").
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from analysis.form.beat_grid import as_fraction
from figure_memory_corpus import FmActuator, FmMovement, PopulationRead
from figure_memory_item import Corpus
from theory.metre import bar_length

VOICES = 2    # F4 and F5 read a two-voice surface: the slower voice and the walk are pair readings


@dataclass(frozen=True)
class Row:
    offset: Fraction      # whole notes from the movement's notated start
    duration: Fraction    # the stored inter-onset interval, never notation
    midi: int

    @property
    def end(self) -> Fraction:
        return self.offset + self.duration


class Voice:
    """One actuator's notes by (offset, midi), with the reads the measures make (`gcore.Voice`)."""

    def __init__(self, rows: list[Row], *, label: str) -> None:
        assert rows, f"{label}: a voice with no notes has no surface to read"
        assert all(r.duration > 0 for r in rows), (
            f"{label}: a note with no duration sounds nowhere; the corpus's Duration must be positive -- rebuild "
            f"canonical.db (tools\\corpus\\build_canonical.cmd), never skip the note")
        self.label: str = label
        self.rows: list[Row] = sorted(rows, key=lambda r: (r.offset, r.midi))
        self.offs: list[Fraction] = [r.offset for r in self.rows]
        self.longest: Fraction = max(r.duration for r in self.rows)
        self.onsets: list[Fraction] = sorted(set(self.offs))
        self.mean_midi: float = sum(r.midi for r in self.rows) / len(self.rows)

    def live(self, t: Fraction) -> list[Row]:
        """The notes sounding at t: onset <= t < end."""
        lo, hi = bisect_right(self.offs, t - self.longest), bisect_right(self.offs, t)
        return [r for r in self.rows[lo:hi] if r.end > t]

    def attack(self, t: Fraction) -> list[Row]:
        """The notes struck at t (more than one at a double stop)."""
        return self.rows[bisect_left(self.offs, t):bisect_right(self.offs, t)]

    def next_onset(self, t: Fraction) -> Fraction | None:
        i = bisect_right(self.onsets, t)
        return self.onsets[i] if i < len(self.onsets) else None

    def top_at(self, t: Fraction) -> int | None:
        """The top sounding pitch at t, or None when the voice is silent."""
        live = self.live(t)
        return max(r.midi for r in live) if live else None


@dataclass(frozen=True)
class Surface:
    metre: tuple[int, int]
    upper: Voice
    lower: Voice
    bars: Fraction    # the last note's end over the bar length

    @property
    def voices(self) -> tuple[Voice, Voice]:
        return (self.upper, self.lower)


def _voice(a: FmActuator, label: str) -> Voice:
    return Voice([Row(as_fraction(n.offset), as_fraction(n.duration), n.midi) for n in a.notes], label=label)


def surface(m: FmMovement) -> Surface:
    """The movement as (upper, lower), refused unless it sounds exactly two actuators of different mean pitch."""
    assert len(m.actuators) == VOICES, (
        f"{m.key.label}: {len(m.actuators)} actuators; F4/F5 read a {VOICES}-voice surface. Register a population "
        f"of `voices: {VOICES}` movements for them (data/selection/populations.yaml), never pick two actuators")
    lower, upper = sorted((_voice(a, f"{m.key.label} actuator {a.ordinal}") for a in m.actuators),
                          key=lambda v: v.mean_midi)
    assert lower.mean_midi < upper.mean_midi, (
        f"{m.key.label}: both actuators average midi {upper.mean_midi}, so neither is the upper voice. The "
        f"mean-pitch convention cannot read this movement: take it out of the population")
    end = max(r.end for v in (upper, lower) for r in v.rows)
    return Surface(metre=m.metre, upper=upper, lower=lower, bars=end / bar_length(metre=m.metre))


def surfaces(corpus: Corpus, name: str) -> tuple[PopulationRead, list[tuple[FmMovement, Surface]]]:
    """A named population read once (its registered refusals counted), each movement with its surface."""
    read = corpus.population(name)
    return read, [(m, surface(m)) for m in read.movements]


def per_100_bars(count: int, bars: Fraction) -> float:
    """`count` events per 100 bars of span (the archive's `report.per100`)."""
    assert bars > 0, f"a rate per 100 bars needs a positive span, got {bars}"
    return float(100 * count / bars)  # lawcheck: L028 a rate: events counted per 100 bars of span, not a musical quantity
