"""Where an episode solve's search emptied, as data (D003, #0377).

The two DP solves -- the single line (`solver_path._find_path`) and the joint pair
(`solver_pair.solve_episode_pair`) -- return None when one column of the search keeps no
state: every transition out of the previous column's surviving beam was vetoed by a hard
constraint, or the column offered no legal pitch at all. Their callers used to learn only
"infeasible", so a rejected piece could not say WHY without a debugger. A caller that passes
an ``infeasible_out`` list now receives one `SolveDeath` for that column: its onset and beat,
each voice's candidate pitch levels there and the pitch levels the surviving states sounded
going in, and how many transitions each hard constraint rejected in it -- so the constraint
that emptied the domain is named by the solver itself.

The counts are diagnostic only: no veto, cost or path choice reads them, so a solve that
reports a death realises exactly what it realised before (byte-identical music).
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class VoiceAtDeath:
    """One voice at the column that emptied. `candidates` are the pitch levels its attack could
    take there (a pinned knot's single level, a soft knot's window, a free position's compass);
    empty when the voice sustains through the onset. `sounding` are the distinct pitch levels the
    surviving states of the previous column sounded in this voice."""
    attacks: bool
    candidates: tuple[int, ...]
    sounding: tuple[int, ...]


@dataclass(frozen=True)
class SolveDeath:
    """The column a DP solve could not extend. `voices` is (leader, follower) for a pair solve and
    the one solved line for a single-voice solve. `vetoes` names each hard constraint that rejected
    at least one transition into this column, with its count (a transition counts once, against the
    first constraint that vetoed it); empty when the column had no candidate to veto."""
    onset: Fraction
    beat: str
    states: int
    voices: tuple[VoiceAtDeath, ...]
    vetoes: tuple[tuple[str, int], ...]


def sounding(states: Iterable[tuple[int, ...]], index: int) -> tuple[int, ...]:
    """The distinct pitch levels the DP *states* hold at *index* (a state's currently-sounding
    slot for one voice), in pitch order."""
    return tuple(sorted({state[index] for state in states}))


def solve_death(
    *, onset: Fraction, beat: str, states: int, voices: tuple[VoiceAtDeath, ...], **vetoes: int,
) -> SolveDeath:
    """A `SolveDeath` from the emptied column's facts and its per-constraint veto counts (keyword
    per constraint, in the solver's evaluation order), keeping only the constraints that fired."""
    return SolveDeath(
        onset=onset, beat=beat, states=states, voices=voices,
        vetoes=tuple((name, count) for name, count in vetoes.items() if count > 0),
    )
