"""The MOVES of a ground line: one note to the next, inside a window's chord and scale and the band it may sound in
(`docs/Tier3_Design/chaconne/_readme.md` S8.4).

A contour token names a move: a direction (`+` or `-`) and a kind -- `s` a step on the window's scale, `t` a third to
a chord member, `L` a leap of a fourth or more to a chord member, `0` a repeat. Every move is the best LOCAL option:
the nearest pitch of its kind in its direction, else the same kind turned the other way, else the nearest chord member
in the band. Nothing is searched and nothing is undone (`../plan_execute.md`).
"""
from __future__ import annotations

from theory.grid_harmony import alterations_from_chord, natural_scale_pcs

_PITCH_CLASSES = 12
_STEP = (1, 2)
_THIRD = (3, 4)
_LEAP = 5
_REPEAT = "0"


def window_scale(*, key: str, chord_pcs: frozenset[int]) -> frozenset[int]:
    """The key's natural scale with every natural the chord raises, raised."""
    raised = alterations_from_chord(chord_pcs=chord_pcs, local_key=key)
    return frozenset((pc + 1) % _PITCH_CLASSES if pc in raised else pc  # lawcheck: L028 pitch-class fold
                     for pc in natural_scale_pcs(key=key))


def nearest_member(*, pitch: int, chord_pcs: frozenset[int], low: int, high: int, avoid: int | None = None) -> int:
    """The chord member in [low, high] nearest `pitch`, the lower on a tie, never `avoid` while another exists."""
    members = [p for p in range(low, high + 1) if p % _PITCH_CLASSES in chord_pcs]  # lawcheck: L028 pitch-class fold
    assert members, f"no chord member of {sorted(chord_pcs)} between MIDI {low} and {high}: the plan seats no band"
    pool = [p for p in members if p != avoid] or members
    return min(pool, key=lambda p: (abs(p - pitch), p))


def move(*, pitch: int, token: str, chord_pcs: frozenset[int], scale: frozenset[int], low: int, high: int) -> int:
    """The pitch the contour token `token` reaches from `pitch` inside [low, high]."""
    if token == _REPEAT and low <= pitch <= high:
        return pitch
    direction = 1 if token.startswith("+") else -1
    for sign in (direction, -direction):
        found = _reach(pitch=pitch, kind=token[-1], sign=sign, chord_pcs=chord_pcs, scale=scale, low=low, high=high)
        if found is not None:
            return found
    return nearest_member(pitch=pitch, chord_pcs=chord_pcs, low=low, high=high, avoid=pitch)


def _reach(*, pitch: int, kind: str, sign: int, chord_pcs: frozenset[int], scale: frozenset[int],
           low: int, high: int) -> int | None:
    """The nearest pitch of `kind` from `pitch` in direction `sign` inside [low, high], or None."""
    def inside(p: int) -> bool:
        return low <= p <= high

    if kind == "s":
        steps = [pitch + sign * d for d in _STEP if (pitch + sign * d) % _PITCH_CLASSES in scale]  # lawcheck: L028 pitch-class fold
        return next((p for p in steps if inside(p)), None)
    span = range(_THIRD[0], _THIRD[-1] + 1) if kind == "t" else range(_LEAP, _PITCH_CLASSES + 1)
    hits = [pitch + sign * d for d in span if (pitch + sign * d) % _PITCH_CLASSES in chord_pcs]  # lawcheck: L028 pitch-class fold
    return next((p for p in hits if inside(p)), None)
