# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Pure key / order / breath combinatorics for the weave engine (design weaver_implementation_plan).

The itinerary's coordinate arithmetic, with no gate and no placement: the diatonic level a key
station transposes to, the certified candidate orders that put the subject in a chosen voice, and the
grammar-legal breath candidates that dovetail an entry. These are the coordinates certification
transport is free to vary (weave_solution_from_fable.md sec 1); ``weaver_station`` deploys them and
the gate disposes.
"""
from itertools import permutations

from common.constants import NOTE_LETTERS


def level_for_key(home_key: str, local_key: str) -> int:
    """The diatonic step between two key roots' letters, folded to ``[-3, 3]`` (octave-equivalent --
    the seat picks the register). ``+2`` is the mediant of a minor home; ``-3`` a home->dominant."""
    assert home_key[:1] in NOTE_LETTERS and local_key[:1] in NOTE_LETTERS, (home_key, local_key)
    step: int = (NOTE_LETTERS.index(local_key[0]) - NOTE_LETTERS.index(home_key[0])) % 7
    return step - 7 if step > 3 else step


def entry_orders(lead_voice: int, n: int) -> list[tuple[int, ...]]:
    """The certified candidate orders placing the subject (line 0) at register position
    ``lead_voice``, the countersubjects filling the remaining positions -- tried in this fixed order
    by the first-fit gate-repair. The complex is octave-invertible, so every order is counterpoint
    admissible; the choice is a seating/voicing one the gate and the consort compass settle."""
    assert 0 <= lead_voice < n, (lead_voice, n)
    rem_positions: list[int] = [p for p in range(n) if p != lead_voice]
    out: list[tuple[int, ...]] = []
    for perm in permutations(range(1, n)):
        order: list[int] = [0] * n
        for pos, line_id in zip(rem_positions, perm):
            order[pos] = line_id
        out.append(tuple(order))
    return out


def entry_breaths(order: tuple[int, ...], lead_voice: int) -> list[dict[int, tuple[int, int]]]:
    """The grammar-legal breath candidates for an entry, in escalating order: none, then a head-rest
    on the accompaniment voices (dovetail the countersubjects in after the subject), then a tail-rest
    on them (resolve them early). The subject voice is never breathed -- it must sing whole."""
    others: list[int] = [v for v in range(len(order)) if v != lead_voice]
    return [{}, {v: (1, 0) for v in others}, {v: (0, 1) for v in others}]
