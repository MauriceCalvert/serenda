"""The subject draw RANKED by the opening's cell (docs/Tier3_Design/toccata/toccata_implement.md S4c item 8; toccata.md
S6p.1 rule 6: the opening plants the material the later sections use, 7 of Bach's works; S6p.4 item 3).

Where the brief carries the work's opening cell (`WovenIdioms.opening_cell`, signed diatonic intervals handed on by
the suite), the draw's pool is ordered by each row's subject HEAD's likeness to it -- per interval of the cell's
length, one point for the same direction and one for the same size class (repeat, step, third, wider) -- most alike
first, the seed's own walk order breaking ties (`subject_source_dcp_select`): a rank, never a screen. The draw then
takes the most alike row, and a weave substitution the next.
"""
from collections.abc import Sequence

from common.domain import ResolvedBrief
from subject_source_walk import walk_start

_THIRD: int = 2                 # diatonic: a third
_WIDER: int = 3                 # a fourth or more


def _size(interval: int) -> int:
    return min(abs(interval), _WIDER)


def _sign(interval: int) -> int:
    return (interval > 0) - (interval < 0)


def likeness(levels: Sequence[int], cell: Sequence[int]) -> int:
    """How alike the head of a subject sounding *levels* is to *cell* (module docstring)."""
    head: list[int] = [b - a for a, b in zip(levels, levels[1:])][:len(cell)]
    return sum(int(_sign(h) == _sign(c)) + int(_size(h) == _size(c)) for h, c in zip(head, cell))


def head_ranked(pool: list[dict], *, cell: Sequence[int], start: int) -> list[dict]:
    """*pool* in its seed walk order from *start*, then ordered most alike to *cell* first (stable: ties keep the
    walk); *pool* itself where there is no cell."""
    if not cell or not pool:
        return pool
    walk: list[dict] = pool[start % len(pool):] + pool[:start % len(pool)]  # lawcheck: L028 a pool index, not music
    return sorted(walk, key=lambda row: -likeness([int(v) for v in row["subject_pitch_levels"]], cell))


def ranked_walk(pool: list[dict], *, brief: ResolvedBrief) -> tuple[list[dict], int]:
    """The draw's pool and the index its walk starts at: the pool and its seed index as before
    (`subject_source_walk.walk_start`), or, where the brief carries an opening cell, the pool ranked by it
    (`head_ranked`) and walked from its head. The stems the suite's earlier movements played
    (`WovenIdioms.avoid_subjects`, toccata_implement.md S4e) are left out first: each movement its own subject."""
    avoid: tuple[str, ...] = brief.woven_idioms.avoid_subjects
    pool = [row for row in pool if str(row["stem"]) not in avoid] if avoid else pool
    assert pool, f"the subject pool holds only the stems the suite's earlier movements played: {avoid}"
    start: int = walk_start(brief=brief, n=len(pool))
    cell: tuple[int, ...] = brief.woven_idioms.opening_cell
    return (head_ranked(pool, cell=cell, start=start), 0) if cell else (pool, start)
