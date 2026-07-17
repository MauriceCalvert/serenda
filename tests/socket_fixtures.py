"""Hand-built fixtures for the line-engine socket / carrier-swap dialogue (line_engine_socket.md S8).

A 4-chord dialogue stretch (I-IV-V-I in C) with one mid-stretch carrier swap, a simple injected runner,
and the over-constrained register that must THROW -- fed straight to the socket, milliseconds, no
pipeline. NOT a `_test.py` module, so pytest does not collect it; the socket test imports these.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicSlot
from theory.chord_ladder import chord_tone_ladder

from realizer.realize_dialogue import DialogueWindow
from realizer.realize_roles import LineRoles
from realizer.realize_window import ChordWindow

_HALF: Fraction = Fraction(1, 2)
# A I-IV-V-I progression in C -- diatonic triads (no raised leading tone), so the fixture exercises the
# dialogue without the raised-tone spelling path.
_PROG: tuple[tuple[int, frozenset[int], str, str], ...] = (
    (0, frozenset({0, 4, 7}), "T", "I"),
    (5, frozenset({5, 9, 0}), "PD", "IV"),
    (7, frozenset({7, 11, 2}), "D", "V"),
    (0, frozenset({0, 4, 7}), "T", "I"),
)
_SCHEDULE: tuple[bool, ...] = (True, True, False, False)   # the HIGH voice leads, then swaps at window 3


def _slot(*, root_pc: int, pcs: frozenset[int], start: Fraction, end: Fraction, func: str, num: str) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key="C", function=func, numeral=num, root_pc=root_pc,
        chord_pcs=pcs, raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def four_chord_windows() -> list[ChordWindow]:
    """The four chord windows of the dialogue stretch, one per half-note."""
    windows: list[ChordWindow] = []
    for i, (root, pcs, func, num) in enumerate(_PROG):
        start: Fraction = i * _HALF
        windows.append(ChordWindow(
            win_start=start, win_end=start + _HALF,
            slot=_slot(root_pc=root, pcs=pcs, start=start, end=start + _HALF, func=func, num=num),
        ))
    return windows


def simple_runner(win: ChordWindow, roles: LineRoles) -> list:
    """The injected runner: two chord tones nearest the lead's register (high if the lead is the upper
    voice, low otherwise), swept over the window -- a moving lead the follower answers."""
    anchor: int = 72 if roles.is_upper else 48
    ladder: list[int] = chord_tone_ladder(win.slot.chord_pcs, anchor, 7)
    assert ladder, f"runner fixture: no chord tone near {anchor} for {sorted(win.slot.chord_pcs)}"
    nearest: list[int] = sorted(sorted(ladder, key=lambda m: (abs(m - anchor), m))[:2])
    span: Fraction = win.win_end - win.win_start
    half: Fraction = span / 2
    return [(win.win_start, half, nearest[0], 1), (win.win_start + half, span - half, nearest[-1], 1)]


def dialogue_stretch() -> list[DialogueWindow]:
    """The scheduled stretch: four held-follower windows with one carrier swap (window 2 -> 3)."""
    return [
        DialogueWindow(window=w, lead_high=h, intensity="held")
        for w, h in zip(four_chord_windows(), _SCHEDULE)
    ]
