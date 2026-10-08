"""The walking support part's CONSONANT SKIP (toccata_implement.md S4h): a walk of `n` notes over a struck support's
slot moves by STEP, and may once SKIP A THIRD between two tones of its chord.

Bach's walking inner parts step, and skip a third between two tones of their chord: 911/1 b5, the tenor's
G3 F3 E-flat3 F3 D3 E-flat3 E3 F3 A-flat3 (the last move F3-A-flat3 inside the diminished seventh); 910/1 b22, the quarters'
B3-G-sharp3. A skip between chord tones lands no non-chord tone, so every non-chord tone stays a passing or neighbour
note, entered and left by step -- his walking-bass ruling (beat consonance and passing-tone treatment hard, S6f.2)
holds. The step-only walk refused it, and with it every slot whose next chord lies no even number of steps away
(910's two notes a half bar reach only 0 or 2): D/1006, G/1001, D minor/1002 refused their openings, measured
exhaustively, with no hard-legal support left (S4h).

The skip is the search's LAST preference (`planner.support_inner_search`): a support is planned by steps alone wherever
it can be, exactly as before; only a support no step-only walk can plan is searched again with the skip allowed, and
there a step path still wins every slot where one passes (`support_inner.walk`), and a head set reached by steps is
tried before one reached only with the skip (`planner.support_inner_rank`). The skip's unit is added to the price.
"""
from __future__ import annotations

from common.domain import HarmonicSlot
from realizer.line_steps import scale_positions, sounding
from register.skeleton import PosMidi

SKIP: int = 2                   # a third, in scale positions (911/1 b5 F3-A-flat3, 910/1 b22 B3-G-sharp3)
_PITCH_CLASSES: int = 12
_TOP_KEY: int = 127             # the scale ladder spans every key


def _chord_tone(*, pos: int, pm: PosMidi, slot: HarmonicSlot) -> bool:
    return sounding(pos=pos, pm=pm, slot=slot) % _PITCH_CLASSES in slot.chord_pcs  # lawcheck: L028 pitch class


def skip_paths(*, pm: PosMidi, slot: HarmonicSlot, start: int, target: int, n: int) -> list[list[int]]:
    """Every path of *n* positions from *start* to *target* inclusive with exactly ONE skip: each other move a step
    on the slot's scale ladder, the skip a third whose departure is a tone of the slot's chord and whose arrival is one
    too (or is *target*, the next head, a tone of the next chord by construction)."""
    ladder: frozenset[int] = frozenset(scale_positions(pm=pm, slot=slot, lo=0, hi=_TOP_KEY))
    out: list[list[int]] = []

    def go(path: list[int], skipped: bool) -> None:
        left: int = n - len(path)
        here: int = path[-1]
        if left == 0:
            if here == target and skipped:
                out.append(list(path))
            return
        if abs(target - here) > left + (0 if skipped else SKIP - 1):
            return
        for move in (1, -1) if skipped else (1, -1, SKIP, -SKIP):
            q: int = here + move
            skip: bool = abs(move) == SKIP
            on: bool = q == target if left == 1 else q in ladder
            if on and (not skip or _chord_tone(pos=here, pm=pm, slot=slot) and (
                    left == 1 or _chord_tone(pos=q, pm=pm, slot=slot))):
                go(path + [q], skipped or skip)

    go([start], False)
    return out


def reach(*, pm: PosMidi, slot: HarmonicSlot, start: int, target: int, moves: int, skip: bool) -> int | None:
    """What a walk of *moves* moves over *slot* pays to reach *target* from *start*: 0 by steps alone (within reach,
    the same parity), 1 with its one consonant skip where *skip* allows one, None where neither reaches it."""
    distance: int = abs(target - start)
    if distance <= moves and (moves - distance) % 2 == 0:  # lawcheck: L028 a parity of step counts
        return 0
    return 1 if skip and skip_paths(pm=pm, slot=slot, start=start, target=target, n=moves + 1) else None
