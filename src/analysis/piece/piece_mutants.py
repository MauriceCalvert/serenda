"""Five deliberately DEAD pieces -- mutation-testing the acceptance suite itself (E005).

A green suite that survives deliberate breakage proves nothing. E005 applies that to code;
`vm_implementation.md` T0b applies it to PIECES: build music that is unmistakably dead and
require the suite to reject it. Whatever a mutant survives is a hole in the instrument, and
the hole is the deliverable -- **some of these are EXPECTED to pass**, which is the point of
running them rather than a failure of the task.

| mutant | what its SURVIVAL proves |
|---|---|
| `loop`       | the suite cannot see repetition |
| `drone`      | it cannot see harmonic stasis |
| `drone_moving`| the same, with no repetition to catch it by accident (the E007 near-miss) |
| `sequence`   | it cannot see a sequence with no escape |
| `palindrome` | it cannot see shape |
| `random_walk`| it cannot tell counterpoint from music |

Each is built as `Row`s, so it runs through the SAME detector as Bach and as a real render
(`piece_boredom.profile`) with no special path -- a mutant the instrument had to be adapted
to see would not be evidence about the instrument.

Determinism: `random_walk` uses a fixed-seed `random.Random`, never the global module
state, so the mutant set is byte-stable across runs (A005's spirit; this is analysis, not
realisation, so no engine RNG rule is engaged).
"""
from __future__ import annotations

import random

from analysis.io.corpus_reader import Row, pitch_name

BAR_LEN: float = 1.0          # 4/4, whole-note units -- the metre every mutant is written in
_GRID: float = 0.0625         # semiquavers: the lattice the mutants are laid on
_NOTES_PER_BAR: int = 8
_BARS: int = 16
_UPPER: str = "v0"
_LOWER: str = "v1"

# A C major triad plus passing tones, in MIDI -- the material every mutant is built from, so
# the five differ in STRUCTURE and not in vocabulary.
_CELL: tuple[int, ...] = (60, 64, 67, 72, 71, 67, 64, 62)
_BASS: tuple[int, ...] = (36, 43, 40, 43, 36, 43, 40, 43)
_RANDOM_SEED: int = 1000
_WALK_STEPS: tuple[int, ...] = (-2, -1, 1, 2)

# Notes per bar, cycled, for the mutants whose deadness does NOT require a fixed density.
# WHY THIS EXISTS: built at a flat 8 notes a bar, every mutant was rejected partly for
# notes_per_bar_var == 0 and ambitus_spread == 0 -- artefacts of construction, not of the
# property under test, and `random_walk` was rejected for NOTHING ELSE. A mutant must be
# dead in exactly one way, or its rejection is unattributable. `loop` and `sequence` keep a
# flat density because identical and transposed bars have one BY CONSTRUCTION -- there the
# flatness is the mutant, not a confound.
_DENSITY_CYCLE: tuple[int, ...] = (6, 10, 8, 12, 7, 9, 11, 8)
# Bar-to-bar register displacement, so a varied-density mutant also moves through a
# realistic compass instead of sitting in one octave. Irregular and 16 long (not a divisor
# of the phrase window), so successive phrases reach differently -- a short repeating cycle
# gives every window the same reach and a near-zero spread, which is the same confound in
# another coordinate.
_REGISTER_CYCLE: tuple[int, ...] = (0, 3, 7, 12, 9, 5, 2, 6, 11, 14, 8, 4, 1, 5, 9, 3)


def _row(*, midi: int, offset: float, track: str, bar: int) -> Row:
    return Row(offset=round(offset, 6), midi=midi, duration=_GRID, track=track,
               bar=bar, beat=round((offset % BAR_LEN) * 4 + 1, 4), pitch=pitch_name(midi))


def _lay(pitches: list[list[int]], bass: "list[list[int]] | None" = None) -> list[Row]:
    """Bar-by-bar pitch lists -> Rows on the semiquaver lattice, upper voice plus bass."""
    out: list[Row] = []
    for b, bar_pitches in enumerate(pitches, start=1):
        start = (b - 1) * BAR_LEN
        for i, midi in enumerate(bar_pitches):
            out.append(_row(midi=midi, offset=start + i * _GRID, track=_UPPER, bar=b))
        if bass is not None:
            for i, midi in enumerate(bass[b - 1]):
                out.append(_row(midi=midi, offset=start + i * _GRID, track=_LOWER, bar=b))
    return out


def loop() -> list[Row]:
    """One bar, repeated sixteen times, verbatim. The literal-repeat law sees consecutive
    loops, so this is the mutant the pipeline is MOST likely to catch -- it is here as the
    control that proves the instrument is pointed at something."""
    return _lay([list(_CELL)] * _BARS, [list(_BASS)] * _BARS)


def drone() -> list[Row]:
    """A moving upper part over one held bass pitch, with no harmonic motion at all: the
    upper line walks its own cell, in a realistic density and compass, while nothing
    underneath ever changes chord. Only the HARMONY is dead."""
    upper = [[_CELL[(i + b) % len(_CELL)] + _REGISTER_CYCLE[b % len(_REGISTER_CYCLE)]
              for i in range(_DENSITY_CYCLE[b % len(_DENSITY_CYCLE)])]
             for b in range(_BARS)]
    bass = [[36] * _DENSITY_CYCLE[b % len(_DENSITY_CYCLE)] for b in range(_BARS)]
    return _lay(upper, bass)


def drone_moving() -> list[Row]:
    """The drone's NEAR MISS, and the reject fixture for the harmonic measures.

    `drone` above is caught by `recurrent_bars` -- but only because its upper cell cycles,
    so its bars recall each other. That is an accident of construction: it is rejected for
    REPEATING, not for its dead harmony, and a fixture that passes for the wrong reason
    checks nothing. Here the upper part never repeats a bar (a non-cycling walk through the
    scale) over the same immobile bass, so every repetition measure sits inside Bach and
    only a HARMONIC measure can catch it.

    Before `harmonic_vocabulary`/`harmonic_change` existed this mutant SURVIVED the whole
    dashboard. That is what makes it E007 evidence rather than decoration.
    """
    scale = (60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79)
    upper: list[list[int]] = []
    cursor = 0
    for b in range(_BARS):
        count = _DENSITY_CYCLE[b % len(_DENSITY_CYCLE)]
        # A cursor that never returns to a previous bar's start: no bar repeats another.
        upper.append([scale[(cursor + i) % len(scale)] + 12 * ((cursor + i) // len(scale) % 2)
                      for i in range(count)])
        cursor += count + 1
    bass = [[36] * _DENSITY_CYCLE[b % len(_DENSITY_CYCLE)] for b in range(_BARS)]
    return _lay(upper, bass)


def sequence() -> list[Row]:
    """Every bar the previous bar transposed by the same interval -- a sequence that never
    escapes. Shape recurrence at distance 1 with a constant shift, which is exactly what a
    literal-repeat check keyed on PITCH identity will miss."""
    step = 1
    upper = [[p + step * b for p in _CELL] for b in range(_BARS)]
    bass = [[p + step * b for p in _BASS] for b in range(_BARS)]
    return _lay(upper, bass)


def palindrome() -> list[Row]:
    """The first half restated backwards. Every bar is 'new' by pitch content, so a
    repetition check keyed on bar identity finds nothing; the piece still has no shape,
    because its second half is its first half walking home."""
    half = [[_CELL[(i + b) % len(_CELL)] + _REGISTER_CYCLE[b % len(_REGISTER_CYCLE)]
             for i in range(_DENSITY_CYCLE[b % len(_DENSITY_CYCLE)])]
            for b in range(_BARS // 2)]
    bass = [[_BASS[(i + b) % len(_BASS)] for i in range(_DENSITY_CYCLE[b % len(_DENSITY_CYCLE)])]
            for b in range(_BARS // 2)]
    return _lay(half + half[::-1], bass + bass[::-1])


def random_walk() -> list[Row]:
    """A stepwise random walk under a bass in contrary motion: clean voice-leading, no
    parallels, no leaps -- and no music. If the suite passes this, it is measuring
    counterpoint hygiene and calling the result quality."""
    rng = random.Random(_RANDOM_SEED)
    upper: list[list[int]] = []
    bass: list[list[int]] = []
    high, low = 67, 43
    for b in range(_BARS):
        bar_u: list[int] = []
        bar_b: list[int] = []
        for _ in range(_DENSITY_CYCLE[b % len(_DENSITY_CYCLE)]):
            step = rng.choice(_WALK_STEPS)
            # A realistic keyboard compass, deliberately: an unbounded walk wanders far
            # enough to be caught as registrally implausible, which would reject it for
            # its RANGE rather than for having no music in it -- the question this mutant
            # exists to ask.
            high = min(76, max(60, high + step))
            low = min(55, max(40, low - step))      # contrary motion by construction
            bar_u.append(high)
            bar_b.append(low)
        upper.append(bar_u)
        bass.append(bar_b)
    return _lay(upper, bass)


MUTANTS: dict[str, object] = {
    "loop": loop,
    "drone": drone,
    "drone_moving": drone_moving,
    "sequence": sequence,
    "palindrome": palindrome,
    "random_walk": random_walk,
}
