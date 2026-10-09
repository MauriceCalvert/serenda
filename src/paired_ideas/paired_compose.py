# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The capriccio fugue's subject + countersubject, as BWV 911's fugue lays them out
(docs/Tier3_Design/toccata/toccata_subject.md).

One voice, alone: the HEAD, the head again a bar later at pitch, then the COUNTERSUBJECT (a cell sequenced by step and
a run) from the first beat of the cell's grid after the second head. The second head's last note is held up to it.
The whole line passes the single-line legality too. An attempt that is refused at any step is drawn again,
`_ATTEMPTS` times, then the compose is REFUSED by assertion, naming the seed (L021: no degraded result).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction

from theory.metre import bar_length
from paired_ideas.paired_cs import cell_templates, compose_cs
from paired_ideas.paired_head import DrawnHead, compose_head, head_templates, joins_of
from paired_ideas.paired_idea import Idea, draw, legal
from paired_ideas.paired_rules import Cell, PairedRules

_ATTEMPTS: int = 50


@dataclass(frozen=True)
class PairedSubject:
    """The composed material: the head, the countersubject, and the line that states them (head, head, cs)."""
    key: str
    metre: tuple[int, int]
    first_degree: int
    start_in_bar: Fraction
    head: Idea
    cs: Idea
    cs_onset: Fraction       # the countersubject's first onset, from the line's first note
    line: Idea


def _cs_onset(head: Idea, bar: Fraction, start: Fraction, grid: Fraction) -> Fraction:
    """The first grid point strictly after the second head's last onset, measured from the line's first note
    (*start* is that note's place in its bar)."""
    last: Fraction = start + bar + sum(head.values[:-1], Fraction(0))
    return (last // grid + 1) * grid - start


def _line(head: Idea, cs: Idea, bar: Fraction, cs_onset: Fraction) -> Idea:
    held_first: Fraction = bar - sum(head.values[:-1], Fraction(0))
    held_second: Fraction = cs_onset - bar - sum(head.values[:-1], Fraction(0))
    assert held_first > 0 and held_second > 0, f"the head ({sum(head.values[:-1])}) overruns its bar ({bar})"
    values = head.values[:-1] + (held_first,) + head.values[:-1] + (held_second,) + cs.values
    return Idea(levels=head.levels + head.levels + cs.levels, values=values)


def _attempt(rules: PairedRules, key: str, metre: tuple[int, int], rng: random.Random) -> PairedSubject | None:
    joins: dict[str, dict[int, int]] = joins_of(head_templates(rules, metre))
    drawn: DrawnHead | None = compose_head(rules, joins, key, metre, rng)
    if drawn is None:
        return None
    bar: Fraction = bar_length(metre=metre)
    cell: Cell = rng.choice(cell_templates(rules, bar))
    onset: Fraction = _cs_onset(drawn.idea, bar, drawn.start_in_bar, sum(cell.values, Fraction(0)))
    start: int = drawn.idea.levels[-1] + draw(joins["long-long"], rng)
    cs: Idea | None = compose_cs(cell, joins, start, drawn.first_degree, key, metre, rng)
    if cs is None:
        return None
    line: Idea = _line(drawn.idea, cs, bar, onset)
    if not legal(line, drawn.first_degree, key, metre):
        return None
    return PairedSubject(key=key, metre=metre, first_degree=drawn.first_degree, start_in_bar=drawn.start_in_bar,
                         head=drawn.idea, cs=cs, cs_onset=onset, line=line)


def compose_paired_subject(rules: PairedRules, key: str, metre: tuple[int, int], seed: int) -> PairedSubject:
    """The subject + countersubject for *seed*; refused by assertion when every attempt is refused."""
    rng = random.Random(seed)
    found: PairedSubject | None = None
    for _ in range(_ATTEMPTS):
        found = _attempt(rules, key, metre, rng)
        if found is not None:
            break
    assert found is not None, (
        f"capriccio subject refused: seed {seed} in {key} {metre[0]}/{metre[1]} found no legal head + countersubject "
        f"in {_ATTEMPTS} attempts; try another seed, or check the mined rules")
    return found
