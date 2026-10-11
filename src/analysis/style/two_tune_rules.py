"""The RULES a two-tune segment is built by (docs/Tier3_Design/scarlatti_two_tunes.md S3): each rebuilds a segment
exactly from its scale levels (`Onset.level`) and its notes' chord roles (`analysis.keyboard_grips_shape.line_role`:
root, third, fifth, seventh or `other`). Even and odd notes are the two tunes.

- ARPEGGIO: every note a chord tone.
- PAIR SEQUENCE: a two-note cell moved by one constant step (not zero); the cell may widen or narrow by one step.
- PEDAL: one tune holds one level throughout.
- CHORD + STEPPING: one tune on chord tones only, the other moving by step (or holding) and not standing still.
- BOTH STEP: both tunes move by a step every time.

The first rule that holds names the segment (this order); `two_tune_segments` cuts a run where its rule changes.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence

Rule = Callable[[Sequence[int], Sequence[str]], bool]
OTHER: str = "other"                                 # line_role's name for a pitch outside the chord


def _moves(t: Sequence[int]) -> list[int]:
    return [b - a for a, b in zip(t, t[1:])]


def arpeggio(lv: Sequence[int], roles: Sequence[str]) -> bool:
    return all(r != OTHER for r in roles)


def pair_sequence(lv: Sequence[int], roles: Sequence[str]) -> bool:
    cells: list[tuple[int, int]] = [(lv[k], lv[k + 1]) for k in range(0, len(lv) - 1, 2)]
    if len(cells) < 2:
        return False
    inner: list[int] = [b - a for a, b in cells]
    steps: set[int] = {cells[k + 1][0] - cells[k][0] for k in range(len(cells) - 1)}
    return max(inner) - min(inner) <= 1 and len(steps) == 1 and steps != {0}


def pedal(lv: Sequence[int], roles: Sequence[str]) -> bool:
    return len(set(lv[0::2])) == 1 or len(set(lv[1::2])) == 1


def chord_and_stepping(lv: Sequence[int], roles: Sequence[str]) -> bool:
    for chord_tune, other in ((0, 1), (1, 0)):
        t: Sequence[int] = lv[other::2]
        if all(r != OTHER for r in roles[chord_tune::2]) and all(abs(m) <= 1 for m in _moves(t)) and len(set(t)) > 1:
            return True
    return False


def both_step(lv: Sequence[int], roles: Sequence[str]) -> bool:
    return all(abs(m) == 1 for m in _moves(lv[0::2]) + _moves(lv[1::2]))


RULES: tuple[tuple[str, Rule], ...] = (
    ("arpeggio", arpeggio), ("pair sequence", pair_sequence), ("pedal", pedal),
    ("chord + stepping", chord_and_stepping), ("both step", both_step))


def rule_of(lv: Sequence[int], roles: Sequence[str]) -> str | None:
    """The first rule that rebuilds the segment, or None."""
    return next((name for name, rule in RULES if rule(lv, roles)), None)
