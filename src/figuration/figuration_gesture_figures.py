"""Gesture-family figure vocabulary (finding #118, P3): a per-bar tonal verb ->
a diatonic CONTOUR, a rhythm verb -> a per-bar RHYTHM pattern.

The realiser (figuration_gesture) turns the deployed gesture stream into notes. The
contour offsets are diatonic POSITIONS above the bar's chord-root base
(``figuration._skeleton.voice_base_pos``): each verb is a ZIGZAG (step, bounds) folded
to exactly the bar's note count, so even indices land chord tones (0 root, 2 third,
4 fifth) on the strong beats while a LONG busy bar traces a whole shape rather than
repeating a short cycle. The rhythm verb sets the bar's onset/duration pattern
(density), tiled to fill the bar exactly. Determinism (A005): pure functions, no RNG.
"""

from fractions import Fraction

# Tonal verb -> a diatonic ZIGZAG spec (step, lo, hi): step by `step`, folding
# (reversing) at the [lo, hi] bounds. Folding means a long busy bar traces a WHOLE shape
# (rise then return) rather than repeating a short cycle -- the "repetitive busy bar" the
# ear flagged. Even index -> even (chord-tone) offset on the strong indices (consonant).
# repeat is STATIC (a small broken third<->fifth zigzag), NOT identical notes.
_CONTOUR: dict[str, tuple[int, int, int]] = {
    "scale_up":   (1, 0, 7),      # rising diatonic run, folds down at the octave
    "scale_down": (-1, -7, 0),
    "skip_up":    (2, 0, 6),       # broken-chord thirds, folds
    "skip_down":  (-2, -6, 0),
    "neighbour":  (1, -1, 1),      # a turn around the chord tone
    "leap":       (3, -1, 6),      # wide steps (fourths), folds
    "repeat":     (2, 0, 4),       # static: a broken third<->fifth reiteration
}


def _fold(step: int, lo: int, hi: int, count: int) -> list[int]:
    """``count`` diatonic offsets from 0, stepping by ``step`` and folding (reversing)
    at the [lo, hi] bounds -- a zigzag that spans the bar without a short repeating
    cycle. Bounds must bracket 0 so the opening note is the chord-root base."""
    out: list[int] = []
    pos: int = 0
    direction: int = step
    for _ in range(count):
        out.append(pos)
        nxt: int = pos + direction
        if nxt > hi or nxt < lo:
            direction = -direction
            nxt = pos + direction
        pos = nxt
    return out

# Rhythm verb -> a duration CYCLE (whole-note units) tiled to fill the bar. sustain
# is the whole bar (one held note). The others repeat their cycle; the final note is
# clipped to the barline (defensive: any metre).
_RHYTHM_CYCLE: dict[str, tuple[Fraction, ...]] = {
    "run":     (Fraction(1, 16),),                                   # even sixteenths
    "plain":   (Fraction(1, 4),),                                    # steady crotchets
    "dotted":  (Fraction(3, 16), Fraction(1, 16)),                   # dotted-quaver + semiquaver
    "syncope": (Fraction(1, 8), Fraction(1, 4), Fraction(1, 8)),     # weak-beat accent (crosses the beat)
    "other":   (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)),     # crotchet + two quavers
}


def contour_offsets(tonal_verb: str, count: int) -> list[int]:
    """The per-note diatonic-position offsets for a bar of ``count`` notes -- the verb's
    zigzag folded to exactly ``count`` notes (no short repeating cycle)."""
    assert tonal_verb in _CONTOUR, (
        f"unknown tonal verb {tonal_verb!r}; extend _CONTOUR (valid: {sorted(_CONTOUR)})")
    step, lo, hi = _CONTOUR[tonal_verb]
    return _fold(step=step, lo=lo, hi=hi, count=count)


def rhythm_slots(rhythm_verb: str, bar_length: Fraction) -> list[tuple[Fraction, Fraction]]:
    """The bar's (onset-in-bar, duration) slots for a rhythm verb, tiling the cycle to
    fill ``bar_length`` exactly (the last slot clipped to the barline). ``sustain`` is
    one whole-bar note. Whole-note units, onsets relative to the bar start."""
    assert bar_length > 0, f"bar_length must be > 0, got {bar_length}"
    if rhythm_verb == "sustain":
        return [(Fraction(0), bar_length)]
    assert rhythm_verb in _RHYTHM_CYCLE, (
        f"unknown rhythm verb {rhythm_verb!r}; extend _RHYTHM_CYCLE "
        f"(valid: {sorted(_RHYTHM_CYCLE) + ['sustain']})")
    cycle: tuple[Fraction, ...] = _RHYTHM_CYCLE[rhythm_verb]
    slots: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = Fraction(0)
    index: int = 0
    while onset < bar_length:
        dur: Fraction = min(cycle[index % len(cycle)], bar_length - onset)
        slots.append((onset, dur))
        onset += dur
        index += 1
    return slots
