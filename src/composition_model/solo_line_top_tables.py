"""The upper strand's BAR-LINE TABLES (S3e, `docs/Tier3_Design/cello_prelude.md` S13.3).

A bar line of the top is drawn from four measured factors and no more, because a fifth would state one
measurement twice -- the mistake S8.13's gate caught in the bass, where a member weight and a move weight
were multiplied although Bach ties them:

- **the class, given the BASS's class at the same bar line** -- the MODEL's `by_bass_move`, three-way both
  sides. This is the one table that cannot be pooled: 1008, 1009, 1010 and 1012 leap both strands together
  (bass leap to top leap 0.56-0.62 against their own 0.34-0.46 unconditional), and BWV 1007 inverts it
  (0.136 against 0.271 -- its bass leaps while its top steps, 0.500 of the time).
- **the direction within that class** -- the family's, summed over the members it reached.
- **the class each MEMBER is reached by** -- the family's `into_free`, read as it is written: within a
  member, how its lines were classed. A top LEAP lands on the root, a top STEP on the third, and a top that
  HOLDS becomes a non-chord tone: that last is the suspension, and the measurement names it unasked.
- **the size within the class** -- the family's step and leap histograms.

The model's own member counts are the emission weight of a bar's offer (`solo_line_top._offer`), exactly as
the model's free-anchor counts are for the bass. Inside one class those two multiply to the family's joint
over (member, class) weighted by the model's own members -- which is why the family's table is read as
P(class | member) and never inverted: inverting it and ALSO weighing by the model's members counts the
member twice, and measured that way the roof was a non-chord tone 0.486 of the time against this model's
0.195.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain_top import COARSE_MOVES, SAME, TOP_MEMBERS, TOP_MOVES, PlanTop
from composition_model.solo_line_top_grammar import TopGrammar

# A bar line moving the top by at most this many semitones is a STEP, beyond it a LEAP (census statistic 9).
STEP_SEMITONES = 2
_STEP, _LEAP = "step", "leap"


@dataclass(frozen=True)
class TopTables:
    """`given_bass[bass class][top class]`: the model's share of each top class where the bass moved that
    way. `direction[fine]`: the family's share of that signed class within its own coarse class.
    `class_of[member][fine]`: the family's share of each signed class among the lines reaching that member.
    `steps` and `leaps`: per size in semitones, the family's share within its class."""
    given_bass:   dict[str, dict[str, float]]
    direction:    dict[str, float]
    class_of:     dict[str, dict[str, float]]
    steps:        dict[int, float]
    leaps:        dict[int, float]

    def size(self, move: int) -> float:
        """The family's share of this bar line's size within its class; a repeat has no size to draw."""
        if move == 0:
            return 1.0
        table = self.steps if abs(move) <= STEP_SEMITONES else self.leaps
        return table.get(abs(move), 0.0)


def coarse_of(move: int) -> str:
    """The three-way class the two strands are tied by, direction dropped."""
    return SAME if move == 0 else _STEP if abs(move) <= STEP_SEMITONES else _LEAP


def classes_of(move: int) -> tuple[str, str]:
    """A bar line's (coarse class, signed class); a repeat is its own in both."""
    coarse = coarse_of(move)
    return coarse, coarse if coarse == SAME else f"{coarse}_{'up' if move > 0 else 'down'}"


def tables_of(*, grammar: TopGrammar, top: PlanTop) -> TopTables:
    """The four factors, derived once per piece from the promoted family and model numbers."""
    counts = {fine: float(sum(grammar.into_free[m][fine] for m in TOP_MEMBERS)) for fine in TOP_MOVES}
    return TopTables(given_bass={c: _shares(top.tied(c)) for c in COARSE_MOVES},
                     direction=_within_class(counts),
                     class_of={m: _shares(grammar.into_free[m]) if sum(grammar.into_free[m].values())
                               else {c: 0.0 for c in TOP_MOVES} for m in TOP_MEMBERS},
                     steps=grammar.steps, leaps=grammar.leaps)


def _shares(counts: dict) -> dict[str, float]:
    total = sum(counts.values())
    assert total > 0, f"a bar-line table with no lines in it: {counts}"
    return {name: n / total for name, n in counts.items()}


def _within_class(counts: dict[str, float]) -> dict[str, float]:
    """Each signed class's share of its own coarse class, so the coarse draw is not made twice."""
    pools = {coarse: sum(counts[fine] for fine in TOP_MOVES if fine.startswith(coarse))
             for coarse in COARSE_MOVES}
    return {fine: counts[fine] / pools[_coarse_name(fine)] if pools[_coarse_name(fine)] else 0.0
            for fine in TOP_MOVES}


def _coarse_name(fine: str) -> str:
    return SAME if fine == SAME else fine.split("_")[0]
