"""A two-tune segment's PLAN PARAMETERS, in the units the plan (`common.domain_two_tune.TwoTuneBar`) and the fill
(`surface.two_tune_fill`) read (docs/Tier3_Design/scarlatti_two_tunes.md S3, T3): so the planner draws Scarlatti's own
choices rule by rule.

A row is (upper_first, fixed_upper, cell, move, degree):
- pair sequence: the partner's distance from the first note and the first note's move to the next pair, in scale steps;
- arpeggio: the upper tune's distance above the lower in CHORD TONES (counted on the expert label) and the lower
  tune's first move in chord tones (signed);
- pedal: which tune holds and its scale degree, the moving tune's start from it (scale steps, signed) and its first
  direction;
- chord + stepping: which tune takes the chord tones, the stepping tune's start from it and its first direction.
"""
from __future__ import annotations

from collections.abc import Sequence

from analysis.keyboard_grips_shape import Label, line_role
from analysis.pattern.pattern_points import Onset

Row = tuple[bool, bool, int, int, int]
_OTHER: str = "other"
_STEPS: int = 7


def chord_tones_between(lo: int, hi: int, label: Label) -> int:
    """How many chord tones of *label* lie above MIDI *lo* up to and including *hi*."""
    return sum(1 for m in range(lo + 1, hi + 1) if line_role(pc=m % 12, label=label) != _OTHER)  # lawcheck: L028 pitch-class wrap, an identity not a clock


def _sign(x: int) -> int:
    return 1 if x > 0 else -1


def segment_row(rule: str, notes: Sequence[Onset], roles: Sequence[str], labels: Sequence[Label]) -> Row | None:
    """The segment's row (module docstring), or None for a rule the plan does not draw."""
    lv: list[int] = [o.level for o in notes]
    mi: list[int] = [o.line for o in notes]
    upper_first: bool = mi[0] > mi[1]
    if rule == "pair sequence":
        return upper_first, False, lv[1] - lv[0], lv[2] - lv[0], 0
    lower: list[int] = mi[1::2] if upper_first else mi[0::2]
    upper: list[int] = mi[0::2] if upper_first else mi[1::2]
    if rule == "arpeggio":
        move: int = (_sign(lower[1] - lower[0]) * chord_tones_between(min(lower[:2]), max(lower[:2]), labels[2])
                     if len(lower) > 1 and lower[1] != lower[0] else 1)
        return upper_first, False, chord_tones_between(lower[0], upper[0], labels[0]), move, 0
    a, b = lv[0::2], lv[1::2]
    if rule == "pedal":
        held, moving = (a, b) if len(set(a)) == 1 else (b, a)
        fixed_upper: bool = held[0] > moving[0]
        step: int = next((y - x for x, y in zip(moving, moving[1:]) if y != x), 1)
        return upper_first, fixed_upper, moving[0] - held[0], _sign(step), held[0] % _STEPS + 1  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
    if rule == "chord + stepping":
        first_chord: bool = all(r != _OTHER for r in roles[0::2])
        fixed, moving = (a, b) if first_chord else (b, a)
        step = next((y - x for x, y in zip(moving, moving[1:]) if y != x), 1)
        return upper_first, fixed[0] > moving[0], moving[0] - fixed[0], _sign(step), 0
    return None
