"""The OUTCOMES the context miner and the scorecard can be asked about besides the chord (W4-03): the line reaching
an onset by a LEAP, split by whether the previous step on its staff did. Read from `pattern_context`'s rows."""
from __future__ import annotations


LEAP_VALUES: frozenset[str] = frozenset({"leap_up", "leap_down"})
LEAP_HIDDEN: tuple[str, ...] = ("motion_in", "partner")      # what a leap outcome must not see: itself, chord material


def leap_outcome(rows: list[dict[str, str]], staff: list[int], piece: list[int]) -> tuple[list[bool], list[bool]]:
    """The LINE outcome (W4-04): per onset, whether its line pitch is reached by a leap (wider than a major third), and
    whether the previous onset of its staff in its piece was -- the persistence split, as `prev` is for chords."""
    leap: list[bool] = [r["motion_in"] in LEAP_VALUES for r in rows]
    last: dict[tuple[int, int], bool] = {}
    before: list[bool] = []
    for i, (st, pc) in enumerate(zip(staff, piece)):
        before.append(last.get((pc, st), False))
        last[(pc, st)] = leap[i]
    return leap, before
