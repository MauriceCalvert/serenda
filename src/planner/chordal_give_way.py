"""How a half bar of an Adagio's chordal body GIVES WAY where the search finds no choice for it (docs/Tier3_Design/
toccata/toccata_implement.md S4k.2): to its kind's next cell, else to its struck chord held. Split out of
`planner.chordal_search` at the M008 gate.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.cell_rows import Line
from planner.chordal_heads import ChordalRequest
from planner.idea_plan import Role


def _held(role: Role) -> Role:
    """*role* with its top and inner parts holding their heads: the struck chord alone (`_hold` holds the bass)."""
    return Role(replace(role.cell, top=Line((Fraction(0),), (0,)), inner=Line((), ())), "held")


def give_way(r: ChordalRequest, k: int, *, held: list[int], yielded: list[int]) -> ChordalRequest:
    """*r* with strike *k*'s half bar giving way: to its kind's next cell where it has one (`Role.alternates`, Bach's
    counts: a cell is a preference, and its kind's other cells come before the held chord, toccata_implement.md S4k.2),
    else to the struck chord held (`_hold`, the last resort). Recorded in *held* or *yielded*, traced."""
    role = r.roles[k]
    if not role.alternates:
        held.append(k)
        return _hold(r, k)
    yielded.append(k)
    nxt = Role(role.alternates[0], "yielded", alternates=role.alternates[1:])
    s = r.strikes[k]
    # The half bar's bass was planned from its cell's bass line (`chordal_bass`): kept where the new cell's is the
    # same, else the bass strikes its planned root and holds, as `plan_bass` does where a line cannot fit.
    bass = r.bass_notes if nxt.cell.bass == role.cell.bass else sorted(
        [n for n in r.bass_notes if not s.onset <= n[0] < s.onset + s.duration] + [(s.onset, s.duration, s.bass)])
    return replace(r, roles=r.roles[:k] + (nxt,) + r.roles[k + 1:], bass_notes=bass)


def _hold(r: ChordalRequest, k: int) -> ChordalRequest:
    """*r* with strike *k*'s role the struck chord held, its bass too (`_held`)."""
    s = r.strikes[k]
    return replace(r, roles=r.roles[:k] + (_held(r.roles[k]),) + r.roles[k + 1:],
                   bass_notes=sorted([n for n in r.bass_notes if not s.onset <= n[0] < s.onset + s.duration]
                                     + [(s.onset, s.duration, s.bass)]))


def giver(r: ChordalRequest, dead: int) -> int:
    """The half bar that gives way for a dead end at *dead*: the dead strike, or -- where it is held already -- the
    nearest earlier half bar still playing its cell (-1 where none is)."""
    return next((j for j in range(dead, -1, -1) if r.roles[j].kind != "held"), -1)


def yields(r: ChordalRequest, dead: int) -> bool:
    """Whether giving way at *dead* passes to another cell of its kind (`Role.alternates`) rather than HOLDING the
    chord: a cell for a cell is a preference's own step, and only the held chord, the last resort, earns the deeper
    search (S6ll)."""
    k: int = giver(r, dead)
    return k >= 0 and bool(r.roles[k].alternates)
