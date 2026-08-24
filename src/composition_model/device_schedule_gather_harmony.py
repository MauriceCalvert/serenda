"""The pre-cadence gather's CHROMATIC-ARC harmony (#0207).

Over the held dominant pedal the arpeggio's SUMMIT (its highest chord tone, two octaves up the
chord ladder -- realizer.realize_broken_chord) is what the ear tracks as the melodic arc. This
overrides the gather bars' harmonic-grid slots so those summits trace **4 -> #4 -> 5** to an apex:

  * ``V7`` (root = degree 5, the dominant) -- summit = the seventh = degree **4** (Am: D).
  * ``V7#4`` -- the same dominant with its seventh raised a semitone -- summit = **#4** (Am: D#),
    the chromatic tension spike (the leading tone of the dominant). The raise is declared through
    ``raised_natural_pcs`` (the slot alteration channel: emission/spell.py, grid_harmony_spelling),
    so it sounds AND spells as the raised natural, warranted like any functioning leading tone.
  * the tonic triad (root = degree 1) -- summit = degree **5** (Am: E), the apex; over the held
    dominant it sounds as a cadential i(6/4).

This is the corpus arc (BWV846 bars 27-29: over the G pedal the top steps F -> F# -> G, a dim7/V-of-V
spike into the apex; #0207). It is authored per-bar here rather than drawn through the degree->triad
resolver because that resolver produces standard triads/dominants and none of them puts #4 on the
arpeggio summit -- the chromatic step is a declared alteration, not a diatonic chord tone.

Pure and deterministic (A005): a function of the home key and the gather's bar span, no RNG. The
pedal itself (the held bass) is the ``D.pedal`` device; this decides only the harmony above it.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import (
    alterations_from_chord,
    dominant_triad_pcs,
    natural_scale_pcs,
    triad_pcs,
)

# The scale degree whose natural pc is the dominant seventh -- the summit of the V7 arpeggio and
# the natural the #4 spike raises. Degree 4 (the subdominant) IS the seventh of the dominant.
_SEVENTH_DEGREE: int = 4
_TONIC_DEGREE: int = 1
_SEMITONE: int = 1
_PC: int = 12

# The three arc chords, as bar KINDS. ``_arc_kinds`` lays them over the gather span.
_V7: str = "V7"
_V7_SHARP4: str = "V7#4"
_TONIC: str = "tonic"


def _arc_kinds(*, bars: int) -> list[str]:
    """The per-bar chord kind over a *bars*-long gather: the dominant seventh, then (from three
    bars up) the #4 spike as the penultimate bar, then the tonic apex last. A two-bar gather has
    no room for the spike and states the plain 4 -> 5 rise; the arc wants three."""
    assert bars >= 2, f"a gather needs at least two bars to state an arc, got {bars}"
    if bars == 2:
        return [_V7, _TONIC]
    return [_V7] * (bars - 2) + [_V7_SHARP4, _TONIC]


def _arc_chord(*, kind: str, home_key: str) -> tuple[frozenset[int], int, str, str]:
    """The (chord pcs, root pc, function, numeral) for one arc bar in *home_key*."""
    seventh_pc: int = natural_scale_pcs(key=home_key)[_SEVENTH_DEGREE - 1]
    dominant_pc: int = natural_scale_pcs(key=home_key)[_TONIC_DEGREE - 1 + 4]  # degree 5
    if kind == _V7:
        return dominant_triad_pcs(key=home_key) | {seventh_pc}, dominant_pc, "D", "V7"
    if kind == _V7_SHARP4:
        raised_seventh: int = (seventh_pc + _SEMITONE) % _PC
        return (
            dominant_triad_pcs(key=home_key) | {raised_seventh}, dominant_pc, "D", "V7",
        )
    assert kind == _TONIC, f"unknown arc chord kind {kind!r}"
    tonic_pc: int = natural_scale_pcs(key=home_key)[_TONIC_DEGREE - 1]
    return triad_pcs(key=home_key, root_degree=_TONIC_DEGREE), tonic_pc, "T", "i"


def apply_gather_arc_harmony(
    *, grid: HarmonicGrid, gather: "tuple[int, int] | None", home_key: str,
    bar_length: Fraction,
) -> HarmonicGrid:
    """The grid with the gather bars' slots replaced by the chromatic-arc chords (a new grid; the
    input is not mutated), or *grid* unchanged when *gather* is None. Each slot within the gather
    span keeps its own [start, end) -- so a half-bar granularity survives -- and takes the arc chord
    for the bar it falls in."""
    if gather is None:
        return grid
    gather_start, gather_bars = gather
    lo: Fraction = (gather_start - 1) * bar_length
    hi: Fraction = (gather_start + gather_bars - 1) * bar_length
    kinds: list[str] = _arc_kinds(bars=gather_bars)
    out: list[HarmonicSlot] = []
    for s in grid.slots:
        if not (s.start >= lo and s.end <= hi):
            out.append(s)
            continue
        bar_index: int = int(s.start / bar_length) - (gather_start - 1)
        chord, root_pc, function, numeral = _arc_chord(
            kind=kinds[bar_index], home_key=home_key)
        raised, lowered = alterations_from_chord(chord_pcs=chord, local_key=home_key)
        out.append(replace(
            s, local_key=home_key, function=function, numeral=numeral, root_pc=root_pc,
            chord_pcs=chord, raised_natural_pcs=raised, lowered_natural_pcs=lowered,
            is_dominant_prep=True,
        ))
    return HarmonicGrid(slots=tuple(out))
