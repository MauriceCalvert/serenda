"""What a phrase breath HOLDS (stage BR, the BR design's S4.2, S5.3): the hold that never re-strikes.

- `continue_hold` (critique 2 music m1): a hold never re-strikes. Where the holding part's note just before P, in the
  same window, already sounds the hold's pitch up to P, the hold CONTINUES it as one RawNote from that note's onset
  (his exemplar steps into its hold; Bach's repeated cadential bass 5 5 | 1 is the re-strike this removes). Fill 1
  writes a lower runner's hold with it (`planner.spun_runner_plan`), fill 2 a lower principal's (`spun_lines`).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.domain_line_plan import RawNote


def continue_hold(notes: Sequence[RawNote], approach: Fraction) -> tuple[RawNote, ...]:
    """One window's onset-ordered *notes* with the hold struck at *approach* merged into its part's previous note
    where that note ends there on the hold's pitch; untouched otherwise (another pitch, or no such note before it)."""
    at = next((i for i, n in enumerate(notes) if n[0] == approach), 0)
    if at == 0:
        return tuple(notes)
    prev, hold = notes[at - 1], notes[at]
    if prev[0] + prev[1] != approach or prev[2] != hold[2]:
        return tuple(notes)
    return (*notes[:at - 1], (prev[0], prev[1] + hold[1], prev[2], prev[3]), *notes[at + 1:])

