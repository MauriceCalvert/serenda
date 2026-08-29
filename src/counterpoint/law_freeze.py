# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Freeze a voice to a committed line's realised pitches (design S8, the layered cs2).

The 2-voice library carries S and CS1 as `degrees + pitch_levels + alteration + home_key`
-- a contour, not a seated line. To solve CS2 against them (nvoice_cs2_source.md sec 3.1) the
two voices are PINNED, not re-solved: their attack pattern (law_rhythm), their absolute
diatonic `pos`, and their realised `midi` are all fixed cell by cell, so the model's only
free line is CS2 (voice 2). Each frozen voice is seated into its concert-MIDI band -- the
tessitura separation the sinfonia deploys (treble > inner > bass). The stored alteration IS
the slot's warrant (the line was realised through the same spelling table), so every frozen
(pos, midi) is in the cell's table by construction.

Seating is a PLACEHOLDER here: it centres the line in the band by trying whole-octave
placements and keeping the fitting one (never dividing a pitch gap by an octave -- L025).
Register-authority-per-voice seating is R5.4 / the realizer (dep b), which will own the octave
plan; this source only needs a legal seat that keeps the counterpoint (octave-invariant in its
interval classes) intact.
"""

from fractions import Fraction

from counterpoint.counterpoint_spelling import natural_midi, tonic_and_mode
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.model_grid import GridModel

# A fixed candidate range of whole-octave placements (semitone = 12 * k, diatonic = 7 * k),
# wide enough to reach any keyboard band from the degree-0-anchored line; NOT derived from the
# band bounds (L025: the octave is searched and kept, never measured off a pitch gap).
_SEAT_OCT_LO: int = -3
_SEAT_OCT_HI: int = 10


def seat_line(
    *, degrees: list[int], pitch_levels: list[int], alteration: list[int] | None,
    key: str, lo: int, hi: int,
) -> tuple[list[int], list[int]]:
    """Absolute (diatonic position, realised MIDI) per note, seated so every note lands in
    the compass [lo, hi] and the line sits as near the band centre as a whole-octave placement
    allows. Raises if no octave placement fits (the line's span exceeds the band)."""
    tonic_pc, mode = tonic_and_mode(key)
    alt: list[int] = list(alteration) if alteration is not None else [0] * len(degrees)
    pos0: list[int] = [(degrees[0] - 1) + (pl - pitch_levels[0]) for pl in pitch_levels]
    midi0: list[int] = [natural_midi(pos=p, tonic_pc=tonic_pc, mode=mode) + a
                        for p, a in zip(pos0, alt)]
    centre: float = (lo + hi) / 2
    best_k: int | None = None
    best_gap: float = 0.0
    for k in range(_SEAT_OCT_LO, _SEAT_OCT_HI + 1):
        shifted: list[int] = [m + 12 * k for m in midi0]
        if min(shifted) < lo or max(shifted) > hi:
            continue
        gap: float = abs((min(shifted) + max(shifted)) / 2 - centre)
        if best_k is None or gap < best_gap:
            best_k, best_gap = k, gap
    assert best_k is not None, (
        f"a line spanning MIDI [{min(midi0)}, {max(midi0)}] at octave 0 fits the voice "
        f"compass [{lo}, {hi}] at no whole-octave placement; it cannot be seated as frozen"
    )
    positions: list[int] = [p + 7 * best_k for p in pos0]
    midis: list[int] = [m + 12 * best_k for m in midi0]
    return positions, midis


def add_frozen_voice(
    gm: GridModel, v: int, *, degrees: list[int], durations: list[Fraction],
    pitch_levels: list[int], alteration: list[int] | None,
) -> None:
    """Pin voice *v* to a committed line: its drawn attack pattern, then its absolute
    `pos`/`midi` at each attack cell (sustains carry from _bind_spelling). The line fills
    the frame exactly -- the same budget-exact contract as law_rhythm's draw."""
    lo, hi = gm.frame.voice_ranges[v]
    positions, midis = seat_line(
        degrees=degrees, pitch_levels=pitch_levels, alteration=alteration,
        key=gm.frame.key, lo=lo, hi=hi,
    )
    add_attack_pattern(gm=gm, v=v, start_cell=0, durations=durations)
    unit: Fraction = gm.geom.unit
    at: Fraction = Fraction(0)
    for k, dur in enumerate(durations):
        cell: Fraction = at / unit
        assert cell.denominator == 1, f"frozen onset {at} is off the {unit} grid"
        gm.model.add(gm.pos[v][int(cell)] == positions[k])
        gm.model.add(gm.midi[v][int(cell)] == midis[k])
        at += dur
