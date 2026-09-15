"""Whole-piece surface profile: the instrument for BOREDOM (vm_implementation.md T0b).

E004's negative fixtures reject a bad RUN. Boredom is not a run-scale property -- it is
repetition, flat density, flat register and a small vocabulary across a whole piece -- so
no per-run contract can see any of it, and neither can the round-trip (a perfect loop
round-trips perfectly). This module is what looks.

**One detector, both sides.** Every measure here takes `list[Row]`, and both readers
produce `Row`: `note_reader.load_note` for what the composer just emitted,
`canonical_reader.load_movement` for Bach. The comparison is OURS against BACH, never
against our own past output -- that would be a golden file (E008, permanently removed
from this repo). A classifier bias afflicting both sides cancels in the difference, which
is what made `F.scale direction` being identical across two corpora 10x apart in size
diagnostic in #0293; turned around, a difference measured under the SAME instrument is
signal.

**Why the recurrence histogram is not optional.** The literal-repeat law sees only
CONSECUTIVE loops, so a 40%-verbatim piece with its repeats scattered scores zero errors.
The VM makes that more likely by construction: `Dist.pick` is `spread()[index % 100]` and
`stream_index` is linear in the run ordinal, so currency, contour and run length all
recur with period 100 runs -- about 25 bars at four runs a bar. A 30-bar prelude can hold
a full parameter recurrence, and where the harmonic plan revisits the same root there,
the bar comes out identical.

**A measure that cannot be computed REFUSES** (vm_implementation.md S3.1, the rule
`analysis/proof/roundtrip.py` states in its own scope note): too few bars, a piece below
`MIN_NOTES`, a fact this layer cannot reach. `Unchecked` is not a zero and must never be
read as a pass -- the distinction between "this holds" and "this was not checked".

Recurrence matching itself is NOT rebuilt: `piece_recurrence` already owns bar
signatures and recall matching under transposition and voice exchange, with its own
reject fixtures (A007).
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass

from analysis.io.corpus_reader import Row
from analysis.piece.piece_boredom_types import Unchecked
from analysis.piece.piece_harmony_stasis import (
    bass_change, distinct_pcs, harmonic_change, harmonic_vocabulary)
from analysis.piece.piece_recurrence import MIN_NOTES, Recall, bar_streams, recalls, signature

# A profile needs enough bars for "how often does a bar come back" to mean anything. Below
# this the histogram is a handful of pairs and reads as noise either way.
MIN_BARS: int = 8

# The window, in bars, that `ambitus_spread` treats as a phrase. The piece's own phrase
# structure is not recoverable from notes alone -- an authored window is honest where an
# inferred boundary would be a guess (D018 does not bite: this measures, it never composes).
PHRASE_BARS: int = 4


@dataclass(frozen=True)
class Profile:
    """One piece under the boredom instrument. `float | Unchecked` throughout: a measure
    reports its own refusal rather than the caller inferring one from a sentinel."""
    bars: int
    notes: int
    notes_per_bar: float
    notes_per_bar_var: "float | Unchecked"
    distinct_shapes: "int | Unchecked"
    shape_ratio: "float | Unchecked"          # distinct shapes / bars carrying a shape
    recurrence: "dict[int, int] | Unchecked"  # distance in bars -> matching pair count
    recurrent_bars: "float | Unchecked"       # share of bars in at least one recall
    ambitus_spread: "float | Unchecked"       # semitone stdev of per-phrase ambitus
    distinct_pcs: int                         # pitch classes used at all (KEY-FREE, S5.12)
    harmonic_vocabulary: "float | Unchecked"  # distinct bar pc-sets / bars
    harmonic_change: "float | Unchecked"      # share of bar transitions that move
    bass_change: "float | Unchecked"          # share of transitions the BASS pc moves on
    figure_mix: Unchecked                     # always: see `figure_mix_refusal`


def _shape_of(streams: dict[str, list[Row]], bar: int, bar_len: float,
              grid: float) -> "tuple | None":
    """One bar's shape across every stream carrying enough notes to mean something --
    the same signature `piece_recurrence` matches on, so the two agree by construction."""
    parts = tuple(sorted((track, signature(notes, (bar - 1) * bar_len, grid))
                         for track, notes in streams.items() if len(notes) >= MIN_NOTES))
    return parts or None


def distinct_shapes(rows: list[Row], *, bar_len: float, grid: float) -> "tuple[int, int]":
    """(distinct bar shapes, bars carrying one). Four distinct shapes against Bach's
    twenty-two is boredom, measured -- no new oracle, no ear spent."""
    bars = bar_streams(rows, bar_len)
    shapes = [s for bar, streams in sorted(bars.items())
              if (s := _shape_of(streams, bar, bar_len, grid)) is not None]
    return len(set(shapes)), len(shapes)


def recurrence_histogram(found: list[Recall]) -> dict[int, int]:
    """Distance in bars -> how many bar pairs match at it. The scattered-repeat detector
    the literal-repeat law cannot be: distance 1 is the consecutive loop it already sees,
    and everything above it is what it misses."""
    out: dict[int, int] = {}
    for r in found:
        d = r.bar_b - r.bar_a
        out[d] = out.get(d, 0) + 1
    return dict(sorted(out.items()))


def recurrent_share(found: list[Recall], bars: int) -> float:
    """Share of bars taking part in at least one recall, literal or transposed. A piece
    that is largely itself repeated scores high however its repeats are spaced.

    **DO NOT READ A LOW NUMBER AS HEALTH.** Measured 2026-08-07 (vm_migration.md S6a):
    prelude/C/1003 scored 0.209 -- comfortably inside Bach's 0 .. 0.686 band -- and a blind
    ear called it *"one figure, ninety-six times ... not a phrase, a wheel"*. **Bach repeats
    bars MORE than we do.** What differs is that his repeats are material and ours are a
    wheel, and this measure counts recurrence without weighing it. Inside the band is
    necessary and not sufficient; that is now measured on real output, not inferred from the
    `random_walk` mutant that predicted it.
    """
    assert bars > 0, f"recurrent_share: a piece has no bars ({bars!r})"
    touched = {b for r in found for b in (r.bar_a, r.bar_b)}
    return round(len(touched) / bars, 4)


def ambitus_spread(rows: list[Row], *, bar_len: float) -> "float | Unchecked":
    """Standard deviation, in semitones, of the realised ambitus of each PHRASE_BARS-bar
    window. Near zero is a line that never goes anywhere -- flat register, which no
    per-run contract can see."""
    bars = bar_streams(rows, bar_len)
    if not bars:
        return Unchecked("ambitus_spread", "no barred rows")
    numbered = sorted(bars)
    windows = [numbered[i:i + PHRASE_BARS] for i in range(0, len(numbered), PHRASE_BARS)]
    reaches: list[int] = []
    for window in windows:
        pitches = [r.midi for b in window for notes in bars[b].values() for r in notes]
        if pitches:
            reaches.append(max(pitches) - min(pitches))
    if len(reaches) < 2:
        return Unchecked("ambitus_spread",
                         f"{len(reaches)} phrase window(s) of {PHRASE_BARS} bars -- "
                         f"a spread needs at least 2")
    return round(statistics.pstdev(reaches), 4)


def figure_mix_refusal() -> Unchecked:
    """The figure-type mix REFUSES, and the reason is structural rather than a gap here.

    `figure_shapes.classify` partitions `Tok`s, and a `Tok` carries `deg`, `chordtone` and
    `susp` -- DECORATION facts, produced against a harmonic reading, not recoverable from
    a `.note`. The module that would build them for a render is `analysis/device/ingest.py`,
    which `vm_implementation.md` T5a specified and which was never built (T5a was retired
    2026-09-15, so nothing schedules it now).

    So this measure is unavailable for OUR side, and a figure mix measured on Bach alone
    is not a comparison. It refuses as one measure rather than the profile refusing whole
    (S3.1): every other measure here is computable on both sides today.
    """
    return Unchecked(
        "figure_mix",
        "needs decorated Toks (deg/chordtone/susp); analysis/device/ingest.py is T5a's "
        "and is not built, so the mix is not computable for a render",
    )


def profile(rows: list[Row], *, bar_len: float, grid: float) -> "Profile | Unchecked":
    """The whole-piece profile, or a refusal when the piece is too small to profile.

    `bar_len` is the CALLER's: bar-shape recurrence at a distance is not comparable
    across metres, so pooling metres blindly would report a difference that is only a
    change of bar. The caller derives it per piece and keeps the comparison within a
    metre.
    """
    assert bar_len > 0, f"profile: bar_len must be > 0 whole notes, got {bar_len!r}"
    assert grid > 0, f"profile: grid must be > 0 whole notes, got {grid!r}"
    if len(rows) < MIN_NOTES:
        return Unchecked("profile", f"{len(rows)} notes, below MIN_NOTES ({MIN_NOTES})")
    bars = bar_streams(rows, bar_len)
    n_bars = len(bars)
    if n_bars < MIN_BARS:
        return Unchecked("profile", f"{n_bars} bars, below MIN_BARS ({MIN_BARS})")
    per_bar = [sum(len(ns) for ns in streams.values()) for _, streams in sorted(bars.items())]
    found = recalls(rows, bar_len=bar_len, grid=grid)
    n_shapes, carrying = distinct_shapes(rows, bar_len=bar_len, grid=grid)
    shapes: "int | Unchecked" = n_shapes
    ratio: "float | Unchecked" = (
        round(n_shapes / carrying, 4) if carrying else
        Unchecked("shape_ratio", f"no bar carries {MIN_NOTES}+ notes in any stream"))
    if not carrying:
        shapes = Unchecked("distinct_shapes",
                           f"no bar carries {MIN_NOTES}+ notes in any stream")
    return Profile(
        bars=n_bars,
        notes=len(rows),
        notes_per_bar=round(len(rows) / n_bars, 4),
        notes_per_bar_var=round(statistics.pvariance(per_bar), 4),
        distinct_shapes=shapes,
        shape_ratio=ratio,
        recurrence=recurrence_histogram(found),
        recurrent_bars=recurrent_share(found, n_bars),
        ambitus_spread=ambitus_spread(rows, bar_len=bar_len),
        distinct_pcs=distinct_pcs(rows),
        harmonic_vocabulary=harmonic_vocabulary(rows, bar_len=bar_len),
        harmonic_change=harmonic_change(rows, bar_len=bar_len),
        bass_change=bass_change(rows, bar_len=bar_len),
        figure_mix=figure_mix_refusal(),
    )
