"""Key-distance and per-repetition transposition for episode sequences.

Circle-of-fifths mapping (pitch class -> signed fifths position) and the
signed diatonic transposition interval an episode applies per sequential
repetition.  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from theory.harmony import parse_key


# ---------------------------------------------------------------------------
# Circle-of-fifths mapping  (pitch class -> signed fifths position)
# ---------------------------------------------------------------------------

_FIFTHS_POS: dict[int, int] = {
    0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6,
    5: -1, 10: -2, 3: -3, 8: -4, 1: -5,
}


# ---------------------------------------------------------------------------
# Key distance
# ---------------------------------------------------------------------------


def _key_distance(from_key: str, to_key: str) -> int:
    """Signed distance on the circle of fifths between two keys.

    Positive = ascending (more sharps).  Minor keys are mapped to their
    relative major's key-signature position.  When from and to share the
    same key signature but differ in mode, returns -1 (major->minor) or
    +1 (minor->major) by convention.
    """
    from_pc, from_mode = parse_key(key=from_key)
    to_pc, to_mode = parse_key(key=to_key)

    from_pos: int = _FIFTHS_POS[from_pc]
    to_pos: int = _FIFTHS_POS[to_pc]

    # Minor keys: shift to relative-major key-signature position
    if from_mode == "minor":
        from_pos -= 3
    if to_mode == "minor":
        to_pos -= 3

    d: int = to_pos - from_pos

    # Same key signature, different mode: resolve by convention
    if d == 0 and from_mode != to_mode:
        return -1 if to_mode == "minor" else 1

    return d


# ---------------------------------------------------------------------------
# Transposition
# ---------------------------------------------------------------------------


def transposition_for(from_key: str, to_key: str, bars: int) -> int:
    """Signed diatonic transposition interval per repetition.

    Returns the transposition (in diatonic steps) to apply per sequential
    repetition so that the episode moves from *from_key* toward *to_key*.

    A genuine same-key gap (d == 0) returns 0: the sequence stays in place and
    its motion comes from the moving local harmony under it, NOT from a forced
    per-rep drift. The former `d == 0 -> return +-1` clamp made every same-key
    episode march a diatonic step higher on each repetition -- a monotone drift
    that walks the line out of its register over a long gap (and, paired with the
    floored rep count, was half of the noodling defect). A non-zero d whose
    per-bar rate merely ROUNDS to 0 still returns +-1, so a slow modulation makes
    at least one real step toward its target.
    """
    assert bars >= 1, f"bars must be >= 1, got {bars}"
    d: int = _key_distance(from_key=from_key, to_key=to_key)
    if d == 0:
        return 0
    raw: int = round(d / bars)
    if raw == 0:
        return 1 if d > 0 else -1
    if abs(raw) in {4, 5}:
        return -4
    return raw
