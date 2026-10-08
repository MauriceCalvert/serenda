# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Variations on a toccata idea: the PITCHES vary, the RHYTHM does not (docs/Tier3_Design/toccata/toccata_subject.md S3).

The operator (2026-10-08): *"i get the impression that the pitches can vary but the rhythm can't"*. Measured over the
nine toccata fugues (toccata_fragments.md S6.4, mined into fugue_ideas.yaml `variation`): an inner note value changes
in 1% of restatements, so every inner value is KEPT; the first value is halved at the measured odds (the restatement
then starts later, the rest of its rhythm unmoved), the last is the close's and is left to the caller. Each interval
is redrawn at the measured odds -- a step kept at `steps_kept`, a leap changed at `leaps_changed` -- into a class
drawn from the measured class -> class changes (the same class means the interval turns over), its size from the
classes' measured diatonic sizes. A variation that changes nothing or fails the single-line legality is drawn again,
`_TRIES` times, then refused (None).
"""
from __future__ import annotations

import random
from fractions import Fraction

from paired_ideas.paired_idea import Idea, chance, draw, legal, size_class
from paired_ideas.paired_rules import PairedRules

_TRIES: int = 200
_HALF: Fraction = Fraction(1, 2)


def _changed(interval: int, rules: PairedRules, rng: random.Random) -> int:
    """A changed interval: a class drawn from the measured changes out of the interval's class; the same class turns
    the interval over, another keeps its direction at the drawn size (a repeat has none)."""
    source: str = size_class(abs(interval))
    targets: dict[str, int] = {b: n for (a, b), n in rules.variation.changes.items() if a == source}
    if not targets:
        return interval
    target: str = draw(targets, rng)
    if target == source:
        return -interval
    size: int = draw(rules.sizes[target], rng)
    return size if interval >= 0 else -size


def _intervals(idea: Idea, rules: PairedRules, rng: random.Random) -> list[int]:
    out: list[int] = []
    for interval in idea.intervals:
        step: bool = abs(interval) == 1
        moves: bool = (not chance(rules.variation.steps_kept, rng)) if step else (
            abs(interval) >= 2 and chance(rules.variation.leaps_changed, rng))
        out.append(_changed(interval, rules, rng) if moves else interval)
    return out


def _rhythm(idea: Idea, rules: PairedRules, rng: random.Random) -> tuple[tuple[Fraction, ...], Fraction]:
    """The kept values, the first halved at the measured odds (the half moves into the lead)."""
    if not chance(rules.variation.first_value_changed, rng):
        return idea.values, idea.lead
    half: Fraction = idea.values[0] * _HALF
    return (half,) + idea.values[1:], idea.lead + half


def vary(idea: Idea, rules: PairedRules, first_degree: int, key: str, metre: tuple[int, int],
         rng: random.Random, *, keep_rhythm: bool = False) -> Idea | None:
    """A variation of *idea*: inner rhythm kept, intervals redrawn at the measured odds, legal from *first_degree*
    in *key*; it starts on the idea's own first level. None when every draw is refused. *keep_rhythm* keeps the
    first value too (no lead drawn): a caller whose line has no lead -- a woven statement, its countersubjects held to
    the subject's onsets (docs/Tier3_Design/toccata/toccata_implement.md S4a, V)."""
    for _ in range(_TRIES):
        levels: list[int] = [idea.levels[0]]
        for interval in _intervals(idea, rules, rng):
            levels.append(levels[-1] + interval)
        values, lead = (idea.values, idea.lead) if keep_rhythm else _rhythm(idea, rules, rng)
        varied = Idea(levels=tuple(levels), values=values, lead=lead)
        if varied.levels != idea.levels and legal(varied, first_degree, key, metre):
            return varied
    return None
