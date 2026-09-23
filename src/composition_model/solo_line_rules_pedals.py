"""The PEDAL BLOCKS of a rules-built plan, and which one the apex sings over (R10 S9/S10).

    pedals(rng=..., rules=..., archetype=..., layout=..., spans=..., home_key=..., bars=...)

Split from `solo_line_rules_parts` at M008. Three promoted laws meet here and none of them is this
module's own invention:

* there are exactly `rules.pedal_blocks` of them (S3.1), each opening inside the family's own
  placement band;
* **the close opens on the LAST one** (S3.1), so that block's first bar is the archetype's closing
  phase's and is never drawn against a band;
* **WHICH block is the home dominant belongs to the ARCHETYPE** (S9.4 rule 4). A form that closes
  over the dominant sings its apex over its closing block; one that closes over the tonic sings it
  over an interior block, where the family's `opens_at` band meets that block's placement band.

That third rule is what the wiring found. Until it was read the last block was always the dominant,
so a tonic-closing form put a V pedal on the very bar the walk arrives home on -- and `solo_line_walk_anchors`
narrows that bar to the tonic and to the dominant at once, leaving no root and refusing every seed.

A block stands on the TONIC of the key region it opens in; the home-dominant block stands on the
HOME dominant, which is what "home-dominant pedal" means. Nothing stands on pitch class 0 any more:
everything did until this was wired, and a C pedal under every prelude in every key is invisible in
a C-major test. `model_midi` stays 0 -- it is the MODEL path's own cross-check field
(`solo_line_plan_parts.block`) and a rules-built block has no model file to check against.

NO PEDAL COVERS THE FINAL BAR. That bar is the piece's own stated sonority (S6a) and `solo_line_bass`
refuses a plan whose pedal reaches it, so the last block is cut short of the end rather than placed
and repaired.
"""
from __future__ import annotations

import random

from common.domain_archetype import (DOMINANT_DEGREE, TONIC_DEGREE, Archetype, ArchetypeLayout)
from common.domain_form_rules import FormRules
from common.domain_model_parts import PlanPedal, PlanRegion
from composition_model.solo_line_rules_parts import bar_at
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale
from theory.harmony_scale import parse_key


def pedals(*, rng: random.Random, rules: FormRules, archetype: Archetype, layout: ArchetypeLayout,
           spans: tuple[PlanRegion, ...], home_key: str,
           bars: int) -> tuple[tuple[PlanPedal, ...], int]:
    """The blocks in bar order, and the index of the one the apex sings over."""
    apex_block = _dominant_block(rules=rules, archetype=archetype)
    drawn = [(bar_at(fraction=rng.uniform(*_opens_at(rules=rules, index=index,
                                                     dominant=index == apex_block)), bars=bars),
              _length(rng=rng, rules=rules, bars=bars, dominant=index == apex_block),
              index == apex_block)
             for index in range(rules.pedal_blocks - 1)]
    last = rules.pedal_blocks - 1
    drawn.append((layout.phases[-1].first_bar,
                  _length(rng=rng, rules=rules, bars=bars, dominant=last == apex_block),
                  last == apex_block))
    spaced = _space(ordered=sorted(drawn), bars=bars)
    return tuple(_pedal(first=first, length=length, dominant=dominant, spans=spans,
                        home_key=home_key) for first, length, dominant in spaced), next(
        index for index, (_f, _l, dominant) in enumerate(spaced) if dominant)


def _dominant_block(*, rules: FormRules, archetype: Archetype) -> int:
    """Which block the apex sings over: the archetype's own fourth rule, read and never chosen."""
    last = rules.pedal_blocks - 1
    if archetype.closes_over == DOMINANT_DEGREE:
        return last
    reaching = [index for index in range(last) if rules.block_at[index][1] >= rules.dominant_at[0]]
    assert reaching, (
        f"{archetype.name} closes over the tonic, so the block its apex sings over is an interior "
        f"one -- and none of the interior placement bands {rules.block_at[:last]} reaches the "
        f"family's own home-dominant band {rules.dominant_at}")
    return reaching[-1]


def _opens_at(*, rules: FormRules, index: int, dominant: bool) -> tuple[float, float]:
    """Where one block may open: its placement band, narrowed by the home-dominant band where both
    must hold. Both are promoted, so their intersection is read rather than one preferred."""
    low, high = rules.block_at[index]
    if not dominant:
        return low, high
    found = (max(low, rules.dominant_at[0]), min(high, rules.dominant_at[1]))
    assert found[0] <= found[1], (
        f"block {index + 1}'s placement band {rules.block_at[index]} and the home-dominant band "
        f"{rules.dominant_at} do not meet, so the block the apex sings over has nowhere to open")
    return found


def _length(*, rng: random.Random, rules: FormRules, bars: int, dominant: bool) -> int:
    """A block's length in bars. Eight of the family's nine run three to five; the ninth is the ONE
    piece in three that takes a long home-dominant pedal instead, and seventeen bars is a fraction
    of its own piece rather than a count (`form_pedals.yaml` length.long_fractions)."""
    if not dominant:
        return rng.randint(*rules.block_bars)
    if rng.randrange(rules.population) >= rules.long_in_pieces:
        return rng.randint(*rules.dominant_ordinary)
    # lawcheck: L028 a fraction of the piece read back as its own bar count, exactly as `bar_at` does
    return max(rules.dominant_ordinary[1], round(rng.choice(rules.long_fractions) * bars))


def _space(*, ordered: list[tuple[int, int, bool]], bars: int) -> list[tuple[int, int, bool]]:
    """Pull each block back so none runs into the next, and none over the FINAL BAR."""
    out: list[tuple[int, int, bool]] = []
    for index, (first, length, dominant) in enumerate(ordered):
        ceiling = ordered[index + 1][0] - 1 if index + 1 < len(ordered) else bars - 1
        assert ceiling - first + 1 >= 1, (
            f"pedal block {index + 1} opens at bar {first} with no room before {ceiling}")
        out.append((first, min(length, ceiling - first + 1), dominant))
    return out


def _pedal(*, first: int, length: int, dominant: bool, spans: tuple[PlanRegion, ...],
           home_key: str) -> PlanPedal:
    """One block, standing on the degree its position gives it in the key it opens in.

    `changes_harmony` is true of every one because the family's own carry two to eight distinct
    chord roots above them (`form_pedals.yaml` home_dominant.distinct_roots): a pedal under changing
    harmony, never a drone."""
    key = home_key if dominant else next(r.key for r in spans if r.first_bar <= first <= r.last_bar)
    degree = DOMINANT_DEGREE if dominant else TONIC_DEGREE
    return PlanPedal(degree=degree,
                     pitch_class=natural_scale(parse_key(key))[NUMERALS.index(degree)],
                     model_midi=0, first_bar=first, last_bar=first + length - 1,
                     changes_harmony=True, block=dominant, holds_apex=dominant)
