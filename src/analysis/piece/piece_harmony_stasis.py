"""Harmonic STASIS, measured without a single harmony label (T0b).

The drone mutant asks whether the suite can see dead harmony. Chord IDENTITY cannot answer
it here -- that needs a harmonic reading (`tHarmony`, `decorate`), which for a render runs
through `analysis/device/ingest.py`, T5a's deliverable, never built (T5a was retired
2026-09-15). Stasis does not need
identity: whether the sounding pitch classes CHANGE bar to bar is recoverable from raw
`Row`s on both sides, with no decoration and no new I/O.

Three measures, because one does not do it. `harmonic_vocabulary` counts how much harmony a
piece owns and `harmonic_change` how often it moves -- a piece alternating two chords for
ever scores low on the first and high on the second, so neither substitutes for the other.
`bass_change` is separate again, and the drone mutant is why: over a held bass a moving
upper part keeps the whole-texture pc-set changing every bar, so both texture measures read
healthy while the harmony is dead. Measuring the bass apart from the texture is what
separates "the harmony moves" from "something moves over a harmony that does not".

Split from `piece_boredom` under M008 (that module reached its statement cap); these are its
harmonic half and are imported back into `Profile`.
"""
from __future__ import annotations

from analysis.io.corpus_reader import Row
from analysis.piece.piece_boredom_types import Unchecked
from analysis.piece.piece_recurrence import bar_streams

# The octave, as a modulus. A pitch class is `midi % _PC`: a coordinate change, not a
# musical quantity, which is why the arithmetic here crosses no unit (L028).
_PC: int = 12


def _pcs(notes: list[Row]) -> set[int]:
    return {r.midi % _PC for r in notes}


def bar_pc_sets(rows: list[Row], bar_len: float) -> list[frozenset[int]]:
    """Each bar's set of sounding pitch classes, in bar order."""
    bars = bar_streams(rows, bar_len)
    out: list[frozenset[int]] = []
    for _, streams in sorted(bars.items()):
        sounding: set[int] = set()
        for notes in streams.values():
            sounding |= _pcs(notes)
        out.append(frozenset(sounding))
    return out


def bar_bass_pcs(rows: list[Row], bar_len: float) -> list[int]:
    """Each bar's LOWEST sounding pitch class, in bar order."""
    bars = bar_streams(rows, bar_len)
    out: list[int] = []
    for _, streams in sorted(bars.items()):
        lowest = min(r.midi for notes in streams.values() for r in notes)
        out.append(lowest % _PC)
    return out


def harmonic_vocabulary(rows: list[Row], *, bar_len: float) -> "float | Unchecked":
    """Distinct bar pitch-class sets / bars -- how much harmony the piece owns.

    A piece stating one chord for its whole length scores near 1/bars however busy its
    surface is, which is exactly the drone: a moving part over dead harmony."""
    sets = bar_pc_sets(rows, bar_len)
    if len(sets) < 2:
        return Unchecked("harmonic_vocabulary", f"{len(sets)} bar(s) -- needs at least 2")
    return round(len(set(sets)) / len(sets), 4)


def harmonic_change(rows: list[Row], *, bar_len: float) -> "float | Unchecked":
    """Share of bar-to-bar transitions where the sounding pitch-class set changes."""
    sets = bar_pc_sets(rows, bar_len)
    if len(sets) < 2:
        return Unchecked("harmonic_change", f"{len(sets)} bar(s) -- needs a transition")
    moved = sum(1 for a, b in zip(sets, sets[1:]) if a != b)
    return round(moved / (len(sets) - 1), 4)


def bass_change(rows: list[Row], *, bar_len: float) -> "float | Unchecked":
    """Share of bar transitions where the lowest sounding pitch class changes.

    Not redundant with `harmonic_change`, and the drone mutant is the proof: a moving upper
    part changes the bar's pc-set every bar, so the texture measures read healthy while the
    bass never leaves one note -- a pedal held for a whole piece rather than a phrase."""
    lows = bar_bass_pcs(rows, bar_len)
    if len(lows) < 2:
        return Unchecked("bass_change", f"{len(lows)} bar(s) -- needs a transition")
    moved = sum(1 for a, b in zip(lows, lows[1:]) if a != b)
    return round(moved / (len(lows) - 1), 4)


# The campaign's shipped chromaticism gate (harmonic_grammar_campaign.md S5.12): a movement
# this long or longer must reach PCS_FLOOR distinct pitch classes. Both numbers are measured
# -- the floor rejects 3.0% of corpus movements in the band, and the length conditioning is
# not optional (every real prelude below the floor is short, 12-44 bars).
PCS_GATE_MIN_BARS: int = 32
PCS_FLOOR: int = 10


def distinct_pcs(rows: list[Row]) -> int:
    """How many of the twelve pitch classes the piece uses at all.

    **The KEY-FREE chromaticism measure, and the only one this instrument can compute.** The
    obvious measure -- the share of notes outside the local key -- needs a local key per note,
    and the `.note` artefact carries none: its columns are offset, midi, duration, track, bar,
    beat, pitch. `local_key` is stamped on the internal `Note` at spelling time (#0179) and does
    not survive to the file, so a chromatic RATE is not computable on our side, exactly as
    `figure_mix` is not. Reading it against the HOME key instead would be a different measure
    wearing the same name: the campaign measured that substitution as inflating the rate by
    +1.35pp, because every real modulation then reads as chromatic.

    Counting pitch classes needs no key at all, which is why the campaign chose it for the
    shipped gate -- key-free, "so no home-key or detector error can contaminate it". It is the
    measure that speaks directly to "a key it never leaves": the seed Bob heard as inert used
    SEVEN pitch classes across 69 bars, and 97% of corpus movements of 32+ bars use ten or more.
    """
    return len({r.midi % _PC for r in rows})
