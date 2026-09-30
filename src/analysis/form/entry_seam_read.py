"""How Bach's voices cross an ENTRY SEAM: from an episode's last beat into the next entry.

The measurement behind the entry-seam law (`counterpoint.entry_seam_law`; fingerprints W1
S4.7c). At each join -- the corpus's own `tTheme` episode row ending where an entry row begins --
every voice's move from its last note before the join into its first note at or after it is
classed by the LAW'S OWN classifier (`join_move`), so the measurement tests the law as written.
Both pitches of a move are spelled in the key the corpus states for the ARRIVAL's bar (`tKeyArea`).

A PAIR of voices is judged for parallel perfects across the join only where BOTH attack at the
join: a voice holding across it makes the next vertical oblique, and its later move belongs to the
entry, not to the seam.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker_parallels import is_parallel_perfect_pair
from counterpoint.entry_seam_law import join_move

Rows = list[tuple[Fraction, Fraction, int]]


@dataclass(frozen=True)
class VoiceAtJoin:
    """One voice at one join: its register rank (0 = top), whether it carries the entry, its last
    pitch before the join and first two at or after it, whether it attacks AT the join, the class."""
    rank: int
    enters: bool
    last: int
    first: int
    second: int | None
    attacks: bool
    move: str


@dataclass(frozen=True)
class JoinRead:
    """One join: its onset, every voice at it, and its pairs (attacking together / in parallel)."""
    join: Fraction
    voices: tuple[VoiceAtJoin, ...]
    attacking_pairs: int
    parallel_pairs: int


def _voice(*, rows: Rows, rank: int, enters: bool, join: Fraction,
           key_at: Callable[[Fraction], str]) -> VoiceAtJoin | None:
    """The voice's read, or None when it sounds nothing on one side of the join. At a chord in one
    actuator the voice's own edge is read: its top note if it is the top voice, else its lowest."""
    edge = max if rank == 0 else min
    before = [r for r in rows if r[0] < join]
    after = [r for r in rows if r[0] >= join]
    if not before or not after:
        return None
    last = edge((r for r in before if r[0] == before[-1][0]), key=lambda r: r[2])
    first = edge((r for r in after if r[0] == after[0][0]), key=lambda r: r[2])
    later = [r for r in after if r[0] > first[0]]
    second = edge((r for r in later if r[0] == later[0][0]), key=lambda r: r[2]) if later else None
    move: str = join_move(last=last[2], first=first[2],
                          second=second[2] if second is not None else None, key=key_at(first[0]))
    return VoiceAtJoin(rank=rank, enters=enters, last=last[2], first=first[2],
                       second=second[2] if second is not None else None,
                       attacks=first[0] == join, move=move)


def read_join(*, voices: list[Rows], entering: frozenset[int], join: Fraction,
              key_at: Callable[[Fraction], str]) -> JoinRead:
    """One join read. *voices* are in register order, top first; *entering* holds the indices of
    the voices that carry the entry."""
    read = [_voice(rows=rows, rank=i, enters=i in entering, join=join, key_at=key_at)
            for i, rows in enumerate(voices)]
    present = [v for v in read if v is not None]
    together = [(a, b) for i, a in enumerate(present) for b in present[i + 1:]
                if a.attacks and b.attacks]
    return JoinRead(
        join=join, voices=tuple(present), attacking_pairs=len(together),
        parallel_pairs=sum(1 for a, b in together if is_parallel_perfect_pair(
            a1=a.last, b1=b.last, a2=a.first, b2=b.first)))
