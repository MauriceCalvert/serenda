"""Explicit octave assignment primitives for the entry planner (L025).

Splits out of entry_planner.py under the M008 size law. Every note gets
one explicit octave; renderers never infer register. These are the
low-level (degree, octave) -> MIDI and anchor-octave routines the entry
planner's line/register layers build on.
"""

from common.constants import PL_ANCHOR_REGISTER_MARGIN_SEMITONES
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

MIDI_OCTAVE_MIN: int = 1
MIDI_OCTAVE_MAX: int = 7

# The whole-octave shifts a seam reseat may try either way (four octaves each
# side covers every real keyboard compass at any planner anchor). Shared by the
# final-cadence reseat (#0150) and the development-entry reseat.
MAX_SEAM_SHIFT_OCTAVES: int = 4


def seam_octave_shift(
    *,
    pitches: list[int],
    prev_pitch: int,
    max_leap: int,
    compass: tuple[int, int],
) -> int:
    """The minimal whole-octave shift (signed, in octaves) that brings a line's
    opening note (`pitches[0]`) within *max_leap* of the realised predecessor
    *prev_pitch* while keeping EVERY note of the line in *compass*; 0 when the seam
    is already within the ceiling, or when no shift both fits the compass and
    closes the seam (a genuine conflict the checker still reports). Whole-octave,
    so the line's internal intervals -- and every vertical interval CLASS against
    the other voice -- are preserved (L025): a reseat cannot create a parallel or
    a dissonance the un-shifted placement did not already have. Shared by the
    final-cadence reseat (#0150) and the development-entry reseat.

    THE FEASIBLE SHIFT SET IS SINGLE-SIGNED, and that is why a crossing-aware variant
    of this function would be vacuous (#0173, closed wontfix). A reseat only fires when
    `|d| > max_leap`, where `d = pitches[0] - prev_pitch`; for both a positive and a
    negative `k` to be feasible you would need `|d + 12k| <= max_leap` on each side, i.e.
    `|d| <= max_leap - 12` -- which contradicts `|d| > max_leap`. So every feasible shift
    has the same sign, minimal `|k|` is always the placement NEAREST the unshifted seat,
    and when the line shifts DOWN that is the HIGHEST feasible placement: already the
    least-crossing one available. A cap that rejected crossing placements could only
    remove options, never find a higher one, because none exists. Do not rebuild it;
    the live alternative is register work on the PREDECESSOR (stop the counter-subject
    tail diving), which is a different function entirely."""
    if abs(pitches[0] - prev_pitch) <= max_leap:
        return 0
    lo, hi = compass
    best: tuple[int, int, int] | None = None  # (|k|, gap, k)
    span: int = MAX_SEAM_SHIFT_OCTAVES
    for k in range(-span, span + 1):
        if k == 0 or not all(lo <= p + 12 * k <= hi for p in pitches):
            continue
        gap: int = abs(pitches[0] + 12 * k - prev_pitch)
        if gap <= max_leap and (best is None or (abs(k), gap, k) < best):
            best = (abs(k), gap, k)
    return best[2] if best is not None else 0


def _degree_octave_midi(degree: int, octave: int, key: str) -> int:
    """Natural-scale MIDI for an explicit (degree, octave) in *key*."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(
        pos=octave * 7 + (degree - 1), root_pc=root_pc, scale=scale,
    )


def assign_octaves(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
    first_target: int | None = None,
) -> list[int]:
    """One octave per degree, greedy nearest-octave with register preference.

    First note: the octave putting it closest to *first_target* (the
    register centre when None), within [lo, hi] (ValueError if none
    exists). Subsequent notes: prefer in-register octaves nearest the
    previous pitch; fall back to [lo-12, hi+12]; finally the globally
    nearest. Ties prefer the lower octave. L025-compliant: pitches come
    from explicit (degree, octave), never proximity inference at render
    time.
    """
    assert len(degrees) > 0, "assign_octaves: empty degree list"
    lo, hi = register
    assert lo < hi, f"assign_octaves: invalid register ({lo}, {hi})"
    centre: int = (lo + hi) // 2 if first_target is None else first_target

    octaves: list[int] = []
    first_candidates: list[tuple[int, int]] = []  # (octave, midi)
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        midi: int = _degree_octave_midi(degree=degrees[0], octave=o, key=key)
        if lo <= midi <= hi:
            first_candidates.append((o, midi))
    if not first_candidates:
        raise ValueError(
            f"No octave places degree {degrees[0]} in register ({lo}, {hi}) "
            f"for key {key!r}"
        )
    best_o, _best_midi = min(
        first_candidates, key=lambda t: (abs(t[1] - centre), t[0]),
    )
    octaves.append(best_o)

    prev_midi: int = _degree_octave_midi(degree=degrees[0], octave=best_o, key=key)
    for degree in degrees[1:]:
        all_octaves: list[tuple[int, int]] = [
            (o, _degree_octave_midi(degree=degree, octave=o, key=key))
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
        ]
        in_register: list[tuple[int, int]] = [
            (o, m) for o, m in all_octaves if lo <= m <= hi
        ]
        near_register: list[tuple[int, int]] = [
            (o, m) for o, m in all_octaves if lo - 12 <= m <= hi + 12
        ]
        pool: list[tuple[int, int]] = (
            in_register if in_register
            else near_register if near_register
            else all_octaves
        )
        o, m = min(pool, key=lambda t: (abs(t[1] - prev_midi), t[0]))
        octaves.append(o)
        prev_midi = m
    return octaves


def register_fits(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
) -> bool:
    """True if assign_octaves keeps every note inside *register*."""
    lo, hi = register
    if lo >= hi:
        return False
    first_possible: bool = any(
        lo <= _degree_octave_midi(degree=degrees[0], octave=o, key=key) <= hi
        for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
    )
    if not first_possible:
        return False
    octaves: list[int] = assign_octaves(degrees=degrees, key=key, register=register)
    pitches: list[int] = [
        _degree_octave_midi(degree=d, octave=o, key=key)
        for d, o in zip(degrees, octaves)
    ]
    return all(lo <= p <= hi for p in pitches)


def pl_anchored_octaves(
    degrees: list[int],
    pitch_levels: list[int],
    key: str,
    register: tuple[int, int],
    first_target: int | None = None,
    ceiling: int | None = None,
    floor: int | None = None,
) -> list[int]:
    """Octave-per-note from one anchor octave + the line's pitch levels.

    The anchor (first-note octave) is the one placing the opening pitch
    nearest *first_target* (register centre when None) with the whole
    line as close to the register as an octave shift allows; every
    other note's octave follows from pos = anchor_pos + (pl - pl0).
    Contour is exactly the pair's -- never re-derived (L025: explicit;
    D010: the validated relative motion is preserved by construction).

    *ceiling* and *floor* are the keyboard-wide tessitura band
    (#0018 OD-4 above; v1_5 OD-C below): a line wider than its
    register window must overflow somewhere, and overflow OUTSIDE
    the band outranks every other criterion -- lines may visit the
    extreme keys, never camp on them. With both bounds set the
    breach sum compresses excursions instead of diving.
    """
    assert len(degrees) == len(pitch_levels) and len(degrees) > 0
    lo, hi = register
    if first_target is not None:
        # Bounded coupling (v1_3_plan item 7, OD-4; #0015): the
        # vertical anchor holds WITHIN the voice's territory -- it may
        # pull the opening pitch at most a fifth beyond the register
        # edges, never drag the whole voice into the other's range.
        first_target = max(
            lo - PL_ANCHOR_REGISTER_MARGIN_SEMITONES,
            min(first_target, hi + PL_ANCHOR_REGISTER_MARGIN_SEMITONES),
        )
    centre: int = (lo + hi) // 2 if first_target is None else first_target

    def line_pitches(first_octave: int) -> list[int]:
        base: int = first_octave * 7 + (degrees[0] - 1)
        return [
            _midi_at_pos(pos=base + pl - pitch_levels[0], key=key)
            for pl in pitch_levels
        ]

    # Ranking: a register is a soft hint (L003) but the anchor target --
    # when given -- encodes a vertical relationship to the other voice,
    # which matters more than per-voice register fidelity. Tessitura
    # breaches outrank both (#0018).
    candidates: list[tuple[int, int, int, int]] = []  # (cap, |first-centre|, excess, octave)
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        pitches: list[int] = line_pitches(first_octave=o)
        excess: int = sum(
            max(0, lo - p) + max(0, p - hi) for p in pitches
        )
        cap_excess: int = (
            sum(max(0, p - ceiling) for p in pitches)
            if ceiling is not None else 0
        ) + (
            sum(max(0, floor - p) for p in pitches)
            if floor is not None else 0
        )
        candidates.append((cap_excess, abs(pitches[0] - centre), excess, o))
    if first_target is None:
        _cap, _dist, _excess, best_o = min(
            (c for c in candidates), key=lambda t: (t[0], t[2], t[1], t[3]),
        )
    else:
        _cap, _dist, _excess, best_o = min(candidates)
    return [
        (best_o * 7 + (degrees[0] - 1) + pl - pitch_levels[0]) // 7
        for pl in pitch_levels
    ]


def _midi_at_pos(pos: int, key: str) -> int:
    from theory.harmony import diatonic_pos_to_midi
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
