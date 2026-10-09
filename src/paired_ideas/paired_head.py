# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The capriccio subject's HEAD: a short line of mixed values, drawn interval by interval from Bach's toccata fugues.

docs/Tier3_Design/toccata/toccata_subject.md S2. The RHYTHM and the start in the bar are one mined head's, drawn among
the heads of the metre with at least two values; the first and last DEGREES are drawn from every head's (the last
restricted to the tonic triad); each INTERVAL is drawn from the joins table by what it joins, a SHORT note (the head's
shortest value) or a LONG one, the last note counting long. A draw that misses the drawn last degree or fails the
single-line legality is drawn again, `_TRIES` times, then refused (None): never patched (D008/L021).
"""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from theory.metre import bar_length
from paired_ideas.paired_idea import Idea, degree_at, draw, legal
from paired_ideas.paired_rules import Head, PairedRules

_TRIES: int = 400
_TONIC_TRIAD: frozenset[int] = frozenset({1, 3, 5})


@dataclass(frozen=True)
class DrawnHead:
    idea: Idea
    first_degree: int
    start_in_bar: Fraction


def join_of(values: tuple[Fraction, ...], i: int) -> str:
    """What interval i joins: 'short' or 'long' for the note left and the note reached (the last counts long)."""
    short: Fraction = min(values)
    left: str = "short" if values[i] == short else "long"
    right: str = "short" if i + 1 < len(values) and values[i + 1] == short else "long"
    return f"{left}-{right}"


def binary(values: tuple[Fraction, ...]) -> bool:
    """True when every value lies on the binary grid (a power-of-two denominator); False for a triplet grid.
    One line keeps one subdivision, so a head and a cell are drawn only on the same grid."""
    return all(v.denominator & (v.denominator - 1) == 0 for v in values)


def head_templates(rules: PairedRules, metre: tuple[int, int]) -> tuple[Head, ...]:
    """The mined heads that lend a rhythm in *metre*: on the binary grid, at least two note values (gesture_legal's
    variety rule), and short enough to be restated a bar later with its last note held."""
    found: tuple[Head, ...] = tuple(h for h in rules.heads if h.metre == metre and len(set(h.values)) > 1
                                    and binary(h.values) and sum(h.values, Fraction(0)) < bar_length(metre=metre))
    assert found, f"no mined toccata head in {metre[0]}/{metre[1]} on the binary grid with two note values inside a " \
                  f"bar; the metres mined are {sorted({h.metre for h in rules.heads})}"
    return found


def joins_of(heads: tuple[Head, ...]) -> dict[str, dict[int, int]]:
    """The heads' diatonic intervals counted by what they join (`join_of`): the table every interval is drawn from.
    Built from the heads the rhythm is drawn among, so a line keeps their idiom (no repeated-note subject's habits)."""
    table: dict[str, Counter] = {}
    for head in heads:
        for i, interval in enumerate(head.intervals):
            table.setdefault(join_of(head.values, i), Counter())[interval] += 1
    return {join: dict(counts) for join, counts in table.items()}


def compose_head(rules: PairedRules, joins: dict[str, dict[int, int]], key: str, metre: tuple[int, int],
                 rng: random.Random) -> DrawnHead | None:
    """A head: a mined rhythm, fresh intervals drawn from *joins*, legal and ending on a drawn tonic-triad degree;
    None when refused."""
    template: Head = rng.choice(head_templates(rules, metre))
    first: int = draw(Counter(h.first_degree for h in rules.heads), rng)
    endings: Counter = Counter(h.last_degree for h in rules.heads if h.last_degree in _TONIC_TRIAD)
    assert endings, "no mined head ends on the tonic triad"
    last: int = draw(endings, rng)
    values: tuple[Fraction, ...] = template.values + (max(template.values),)
    for _ in range(_TRIES):
        levels: list[int] = [0]
        for i in range(len(template.values)):
            levels.append(levels[-1] + draw(joins[join_of(template.values, i)], rng))
        idea = Idea(levels=tuple(levels), values=values)
        if degree_at(first, levels[-1]) == last and legal(idea, first, key, metre):
            return DrawnHead(idea=idea, first_degree=first, start_in_bar=template.start_in_bar)
    return None


