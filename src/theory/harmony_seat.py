"""Compass seating on the octave grid and diatonic pitch-level bounds."""

from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    degrees_to_midi_with_octave,
    diatonic_pos_to_midi,
)


def _diatonic_step_semitones(scale: tuple[int, ...], step: int) -> int:
    """Semitone offset of diatonic position `step` (0-based, may exceed 7 or be
    negative) measured from position 0, with each 7 steps adding an octave."""
    octaves, deg_idx = divmod(step, 7)
    return 12 * octaves + scale[deg_idx]


def _max_semitone_width(scale: tuple[int, ...], diatonic_span: int) -> int:
    """The WIDEST semitone reach any window of `diatonic_span` consecutive
    diatonic steps can span in `scale` (worst case over every start degree).
    A subject whose pitch-level span is `diatonic_span` realises to AT MOST
    this many semitones, whichever degrees it actually touches."""
    assert diatonic_span >= 0, (
        f"diatonic_span must be non-negative, got {diatonic_span}"
    )
    if diatonic_span == 0:
        return 0
    return max(
        _diatonic_step_semitones(scale=scale, step=start + diatonic_span)
        - _diatonic_step_semitones(scale=scale, step=start)
        for start in range(7)
    )


# A line of semitone width W seats inside a compass of C semitones at SOME
# integer octave iff the octave-grid interval [lo - min_pitch, hi - max_pitch]
# (length C - W) contains a multiple of 12. An interval of length >= 11 spans
# 12 consecutive integers, so it ALWAYS does -- independent of the line's pitch
# classes, hence independent of which key it is transposed into. The subject is
# stated in every voice across the whole key journey, so this key-independent
# slack is what R014 needs from a blanket budget: a width with this much slack
# seats on the integer-octave grid in every voice at every transposition, with
# no boundary note left a semitone outside (#0098). 11 = 12 - 1 (a semitone
# short of an octave). Module-private by reach (only the budget below reads it).
_OCTAVE_GRID_SEAT_SLACK: int = 11


def max_diatonic_span_for_semitones(compass_semitones: int) -> int:
    """The largest diatonic-step span guaranteed to octave-SEAT inside
    `compass_semitones` regardless of which degrees the line touches, its mode,
    or the key it is transposed into.

    The subject generator's line-span budget is in DIATONIC steps, but a
    voice's playable compass is in SEMITONES (its instrument's range). A
    diatonic step is one or two semitones, so a span of D diatonic steps can
    realise as wide as `_max_semitone_width(D)` semitones. Range is a hard
    invariant the generator must prevent at source (R014, D010, A006), and the
    realiser places each voice on the 12-semitone OCTAVE grid -- so a line
    merely no-wider-than the compass is NOT enough: a line wider than
    `compass - _OCTAVE_GRID_SEAT_SLACK` can leave one boundary note a semitone
    outside the compass at every integer octave (#0098). The budget is the
    largest D whose worst-case width still seats with that slack, over BOTH
    scale modes (the journey may visit either)."""
    assert compass_semitones >= 0, (
        f"compass_semitones must be non-negative, got {compass_semitones}; "
        f"fix the instrument range feeding this"
    )
    seatable_width: int = max(0, compass_semitones - _OCTAVE_GRID_SEAT_SLACK)
    budget: int = 0
    while all(
        _max_semitone_width(scale=scale, diatonic_span=budget + 1) <= seatable_width
        for scale in (MAJOR_SCALE_ST, MINOR_SCALE_ST)
    ):
        budget += 1
    return budget


def line_seats_in_compass(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    compass: tuple[int, int],
) -> bool:
    """Can the realised line (its actual pitch classes, in `home_key`) be
    seated by SOME integer octave entirely inside `compass` = (lo, hi)?

    The realiser places a voice on the 12-semitone octave grid, so the only
    freedom is which integer octave the line opens in -- shifting the WHOLE line
    by 12. A line whose semitone width fits the compass may still leave one
    boundary note a semitone outside it at every integer octave when its pitch
    classes straddle the grid (#0098). This is the EXACT, key-aware seat
    predicate: there exists an octave whose realised line lies wholly in
    compass. The generator prevents the defect with the blanket span budget
    (`max_diatonic_span_for_semitones`, whose slack guarantees seating in any
    key); this function is the precise check the #0098 falsifiability fixture
    uses to exhibit the old over-wide subject the budget must now forbid."""
    lo, hi = compass
    assert lo < hi, f"compass {compass} must have lo < hi"
    # Realise at a reference octave, then test every 12-semitone shift: the
    # line seats iff some shift lands the whole [minp, maxp] inside [lo, hi].
    line: list[int] = degrees_to_midi_with_octave(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        opening_degree=opening_degree, opening_octave=REFERENCE_SEAT_OCTAVE,
    )
    minp: int = min(line)
    maxp: int = max(line)
    if maxp - minp > hi - lo:
        return False  # wider than the compass: no octave seats it
    # 12k must satisfy lo - minp <= 12k <= hi - maxp; some multiple of 12 lies
    # in that (non-empty, width >= 0) interval iff its endpoints span one.
    return any(
        lo <= minp + 12 * k and maxp + 12 * k <= hi
        for k in range(-MAX_SEAT_OCTAVE_SHIFT, MAX_SEAT_OCTAVE_SHIFT + 1)
    )


# `line_seats_in_compass` realises at a fixed reference octave and then tries
# every 12-semitone shift; the reference is mid-keyboard so a full +/- shift
# range stays in valid MIDI. Module-private by reach.
REFERENCE_SEAT_OCTAVE: int = 4
MAX_SEAT_OCTAVE_SHIFT: int = 8


def nearest_diatonic_pos(
    target_midi: int,
    root_pc: int,
    scale: tuple[int, ...],
) -> int:
    """The diatonic position (the `diatonic_pos_to_midi` frame) whose realised pitch lies nearest
    *target_midi*; on a tie (a target exactly between two adjacent scale steps) the LOWER position,
    deterministically. The inverse the arpeggio carrier needs to turn a MIDI register centre into a
    pitch-level frame (`episode.render_certified_arpeggio._register_frame`)."""
    assert 0 <= target_midi <= 127, f"target MIDI {target_midi} outside [0, 127]"
    # Positions whose octave lies within two octaves of the target's cover every candidate; the
    # scan is bounded and exhaustive within that window.
    lo_pos: int = max(0, (target_midi // 12 - 3) * 7)  # lawcheck: L028 MIDI octave index -> diatonic octave (x7 positions), a frame conversion
    best: tuple[int, int] = min(
        (abs(diatonic_pos_to_midi(pos=p, root_pc=root_pc, scale=scale) - target_midi), p)
        for p in range(lo_pos, lo_pos + 35)
    )
    return best[1]


def compute_diatonic_bounds(
    lo: int,
    hi: int,
    root_pc: int,
    mode: str,
    opening_degree: int,
    opening_octave: int,
) -> tuple[int, int]:
    """Return (pl_lo, pl_hi) such that all pitch levels in [pl_lo, pl_hi]
    produce MIDI pitches within [lo, hi].

    Walk-the-scale algorithm from pitch_realization_spec Rule 1.
    """
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_pos: int = opening_octave * 7 + (opening_degree - 1)
    opening_midi: int = diatonic_pos_to_midi(
        pos=base_pos, root_pc=root_pc, scale=scale,
    )
    assert lo <= opening_midi <= hi, (
        f"Opening MIDI {opening_midi} outside instrument range [{lo}, {hi}]: "
        f"degree={opening_degree}, octave={opening_octave}, root_pc={root_pc}, mode={mode}"
    )

    # Walk upward
    max_iterations: int = 200
    pl_hi: int = 0
    for _ in range(max_iterations):
        pos: int = base_pos + pl_hi + 1
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if midi > hi:
            break
        pl_hi += 1
    else:
        assert False, f"compute_diatonic_bounds: upward walk exceeded {max_iterations} iterations"

    # Walk downward
    pl_lo: int = 0
    for _ in range(max_iterations):
        pos = base_pos + pl_lo - 1
        midi = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if midi < lo:
            break
        pl_lo -= 1
    else:
        assert False, f"compute_diatonic_bounds: downward walk exceeded {max_iterations} iterations"

    assert pl_lo <= 0 <= pl_hi, (
        f"Impossible bounds: pl_lo={pl_lo}, pl_hi={pl_hi} "
        f"(opening should be in range)"
    )
    return (pl_lo, pl_hi)
