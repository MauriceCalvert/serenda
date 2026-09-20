"""The upper strand's WINDOW TABLES (S19; S3e's bar-line tables were `docs/Tier3_Design/cello_prelude.md` S13.3).

A move of the soprano is drawn from four measured factors and no more, because a fifth would state one
measurement twice -- the mistake S8.13's gate caught in the bass, where a member weight and a move weight
were multiplied although Bach ties them. What changed at S19 is the GRAIN, not the shape: the strand moves
once per FIGURE WINDOW, not once per bar, so the two factors that decide its class are read from the
model's own window-to-window line.

- **the coarse class.** Inside a bar the bass does not move, so there is nothing to condition on and the
  model's own `window_motion` says it outright (BWV 1007 holds 0.422, steps 0.301, leaps 0.277; BWV 1009
  leaps 0.406). At a BAR LINE the bass does move, and there the model's `by_bass_move` still governs --
  the one table that cannot be pooled, measured at bar lines and nowhere else: 1008, 1009, 1010 and 1012
  leap both strands together (bass leap to top leap 0.56-0.62 against their own 0.34-0.46 unconditional),
  and BWV 1007 inverts it, its bass leaping while its top steps.
- **the signed class within that coarse class** -- the MODEL's `window_motion.by_class`, measured on the
  soprano itself, which states direction and interval class in one table. This replaces the family's
  pooled `direction`: a bar-line direction table cannot speak for a move inside a bar.
- **the class each MEMBER is reached by** -- the family's `into_free`, read as it is written: within a
  member, how its lines were classed. A top LEAP lands on the root, a top STEP on the third, and a top
  that HOLDS becomes a non-chord tone: that last is the suspension, and the measurement names it unasked.
- **the size within the signed class** -- the family's step and leap histograms, renormalised INSIDE the
  class the model drew. A third is 3 or 4 semitones and a sixth 8 or 9; the model says which class, the
  family says where in it. Spreading the family's whole leap histogram over a class the model has already
  chosen would draw the size twice.

The model's own member counts are the emission weight of a window's offer (`solo_line_top._offer`), exactly
as the model's free-anchor counts are for the bass. Inside one class those two multiply to the family's
joint over (member, class) weighted by the model's own members -- which is why the family's table is read
as P(class | member) and never inverted: inverting it and ALSO weighing by the model's members counts the
member twice, and measured that way the roof was a non-chord tone 0.486 of the time against this model's
0.195.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain_top import COARSE_MOVES, SAME, TOP_MEMBERS, TOP_MOVES, PlanTop
from composition_model.solo_line_top_grammar import TopGrammar
from theory.melodic_motion import coarse_class, motion_class, size_name


@dataclass(frozen=True)
class TopTables:
    """`given_bass[bass class][top class]`: the model's share of each top class where the bass moved that
    way, read at a BAR LINE only. `inside[top class]`: the model's share of each class over its own
    window-to-window line, read inside a bar. `fine[coarse][signed class]`: the model's share of each
    signed class within its own coarse class. `class_of[member][signed coarse]`: the family's share of
    each signed coarse class among the lines reaching that member. `sizes[class name][semitones]`: the
    family's share of each size WITHIN the signed class the model drew."""
    given_bass: dict[str, dict[str, float]]
    inside:     dict[str, float]
    fine:       dict[str, dict[str, float]]
    class_of:   dict[str, dict[str, float]]
    sizes:      dict[str, dict[int, float]]

    def coarse_share(self, *, coarse: str, bass_move: int | None) -> float:
        """The model's share of `coarse`. `bass_move` is the bass's own move at a BAR LINE; None is a
        window inside a bar, where the bass has not moved and there is nothing to condition on."""
        if bass_move is None:
            return self.inside[coarse]
        return self.given_bass[coarse_class(bass_move)][coarse]

    def move_weight(self, *, move: int, member: str) -> float:
        """What one move is worth INSIDE its own coarse class: the model's share of the signed class it
        takes, how often a line reaching THIS member was classed that way, and the size it takes within
        that class. The coarse class's own share is applied by `onward`, over the pitches that survive
        this window's filters, so a class never gains mass by losing fewer of them."""
        coarse, signed = classes_of(move)
        return (self.fine[coarse].get(motion_class(move), 0.0)
                * self.class_of[member][signed] * self.size(move))

    def size(self, move: int) -> float:
        """The family's share of this move's size within the signed class the model drew; a repeat has no
        size to draw, and a class the family never wrote weighs nothing rather than borrowing."""
        if move == 0:
            return 1.0
        return self.sizes.get(size_name(abs(move)), {}).get(abs(move), 0.0)


def classes_of(move: int) -> tuple[str, str]:
    """A move's (coarse class, signed COARSE class); a repeat is its own in both. The signed coarse class
    is the family's `into_free` vocabulary -- five classes, not the mine's own interval names."""
    coarse = coarse_class(move)
    return coarse, coarse if coarse == SAME else f"{coarse}_{'up' if move > 0 else 'down'}"


def tables_of(*, grammar: TopGrammar, top: PlanTop) -> TopTables:
    """The four factors, derived once per piece from the promoted family and model numbers."""
    return TopTables(given_bass={c: _shares(top.tied(c)) for c in COARSE_MOVES},
                     inside=top.window_motion.coarse(),
                     fine={c: top.window_motion.within(c) for c in COARSE_MOVES},
                     class_of={m: _shares(grammar.into_free[m]) if sum(grammar.into_free[m].values())
                               else {c: 0.0 for c in TOP_MOVES} for m in TOP_MEMBERS},
                     sizes=_within_size_class(grammar.steps | grammar.leaps))


def _shares(counts: dict) -> dict[str, float]:
    total = sum(counts.values())
    assert total > 0, f"a bar-line table with no lines in it: {counts}"
    return {name: n / total for name, n in counts.items()}


def _within_size_class(sizes: dict[int, float]) -> dict[str, dict[int, float]]:
    """The family's sizes regrouped under the class each belongs to, each group summing to one. The model
    draws the class and the family places the size inside it, so neither states the other's measurement."""
    found: dict[str, dict[int, float]] = {}
    for size, share in sizes.items():
        found.setdefault(size_name(size), {})[size] = share
    return {name: {size: share / sum(group.values()) for size, share in group.items()}
            for name, group in found.items()}
