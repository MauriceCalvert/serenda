# Degree convention: 1-based. Duration convention: whole-note units.

"""The ornament's OFF-BEAT fill (docs/Tier3_Design/partite_genre.md S5, S13.7): the quaver between two tones of the
ornamented tune -- a passing step, a neighbour round a repeat, a turn -- and the rule that a tune's repeated cell is
never filled the same way three times running. Split from `cantus_ornament` (M008).
"""
from collections.abc import Callable
from fractions import Fraction


def _between(prev: int, nxt: int) -> int:
    """An off-beat between two tones: a passing step toward the next, an upper neighbour round a repeated tone, a
    turn away from a next tone one step off."""
    gap: int = nxt - prev
    if gap == 0:
        return prev + 1
    return prev - gap if abs(gap) == 1 else prev + (gap > 0) - (gap < 0)


def off_beats(*, pos: list[int | None], onsets: list[Fraction], contexts: list[tuple], bar: Fraction,
              playable: Callable[[Fraction, int], bool] | None = None) -> None:
    """Fill every off-beat left in *pos*: the default `_between`, unless the same CONTEXT (the tune note, the note
    after it, the place inside it) was filled within a *bar* before -- then the next of (default, lower neighbour,
    upper neighbour), so a tune's repeated cell is never filled the same way three times running (S13.7)."""
    last: dict[tuple, tuple[Fraction, int]] = {}
    for i in range(len(pos)):
        if pos[i] is not None:
            continue
        prev: int = pos[i - 1]
        fills: list[int] = list(dict.fromkeys((
            _between(prev, pos[i + 1] if i + 1 < len(pos) and pos[i + 1] is not None else prev), prev - 1, prev + 1)))
        if playable is not None:
            fills = [p for p in fills if playable(onsets[i], p)]
            if not fills and playable(onsets[i], prev):
                fills = [prev]
            assert fills, f"No playable tune fill fits at {onsets[i]}."
        seen: tuple[Fraction, int] | None = last.get(contexts[i])
        k: int = (seen[1] + 1) % len(fills) if seen is not None and onsets[i] - seen[0] < bar else 0
        pos[i] = fills[k]
        last[contexts[i]] = (onsets[i], k)
