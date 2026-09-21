"""The PARTS of a rules-built plan: regions, pedal blocks, the apex and the close (R10 S9/S10).

Each is built from the promoted rules and the drawn archetype layout, never from a model file.
`solo_line_rules_plan` assembles them into the `ModelPlan` the rest of the Form already reads.

WHAT IS STILL BORROWED, and it is named here so nobody has to grep for it: the five SURFACE tables
(`bass`, `top`, `clock`, `figure`, `weave`), the close's final intervals, the apex's climb and
`block_tile_end` still come from a model file. They are the fields S6.4 measured as having no
piece-free source, and S4/S5 are the work that replaces them. The FORM is the rules'; the SURFACE
is not yet.
"""
from __future__ import annotations

import math
import random

from common.domain_archetype import ArchetypeLayout
from common.domain_form_rules import FormRules
from common.domain_model_parts import PlanPedal, PlanRegion

# The law's own reading of a pedal block's placement: `(first_bar - 1) / bars`, as arc.yaml states it.
_HOME, _DOMINANT = "I", "V"


def bar_at(*, fraction: float, bars: int) -> int:
    """The 1-based bar a mined fraction names."""
    return round(fraction * bars) + 1


def regions(*, rng: random.Random, rules: FormRules, itinerary: tuple[str, ...],
            key_path: list[str], bars: int) -> tuple[PlanRegion, ...]:
    """The key regions tiled over the piece: home, the away stretch, home again.

    The itinerary is the resolver's own -- it came from `journey_labels` and the brief resolved it
    into `key_path` -- so the degrees and the keys are zipped, never re-derived."""
    away = len(itinerary) - 2
    assert away >= 1, (
        f"the itinerary {itinerary} leaves {away} region(s) away from home; a prelude goes somewhere "
        f"and comes back, so it holds at least three regions")
    floor, ceiling = _away_band(rules=rules, bars=bars, parts=away)
    shortest, longest = _away_span(rules=rules, bars=bars, parts=away, floor=floor, ceiling=ceiling)
    departure = rng.randint(*rules.first_departure)
    wanted = bar_at(fraction=rng.uniform(*rules.final_return_at), bars=bars) - departure
    returns = departure + min(longest, max(shortest, wanted))
    assert returns <= bars, (
        f"a {bars}-bar piece departing at {departure} cannot hold an away stretch of {shortest} "
        f"bars: its home share band is {rules.home_share} and its first departure "
        f"{rules.first_departure}")
    # One edge per region and one past the end: home opens at 1, the away stretch runs from
    # `departure` cut into `away` parts, and home returns at `returns`.
    edges = ([1, departure] + _cuts(rng=rng, first=departure, last=returns, parts=away,
                                    floor=floor, ceiling=ceiling) + [returns, bars + 1])
    spans = list(zip(edges, edges[1:]))
    return tuple(
        PlanRegion(degree=degree, key=key, first_bar=first, last_bar=last - 1,
                   entry=() if index == 0 else ("pivot",))
        for index, (degree, key, (first, last)) in enumerate(zip(itinerary, key_path, spans,
                                                                 strict=True)))


def _away_band(*, rules: FormRules, bars: int, parts: int) -> tuple[int, int]:
    """One away region's length in bars, from the family's own `away_length_fraction` of a piece.

    The band exists precisely so the boundaries BETWEEN the away regions are not invented, and
    reading it is what stops a one-bar key region -- a modulation shorter than the ear that would
    have to hear it."""
    low, high = rules.away_length
    floor = max(1, math.ceil(low * bars))
    ceiling = max(floor, math.floor(high * bars))
    assert parts * floor <= bars, (
        f"a {bars}-bar piece cannot hold {parts} away regions of {floor} bars; its away-length band "
        f"is {rules.away_length}")
    return floor, ceiling


def _away_span(*, rules: FormRules, bars: int, parts: int, floor: int,
               ceiling: int) -> tuple[int, int]:
    """How many bars the whole away stretch may run, where its two promoted laws agree.

    `home_share` bounds it from outside -- what is not home is away -- and `away_length_fraction`
    bounds it from inside, being per region. Reading only the second is what let a 46-bar piece put
    two two-bar regions away and come home 0.90 of its own bars, outside the family's 0.667-0.810."""
    outside = (math.ceil((1 - rules.home_share[1]) * bars), math.floor((1 - rules.home_share[0]) * bars))
    shortest, longest = max(parts * floor, outside[0]), min(parts * ceiling, outside[1])
    assert shortest <= longest, (
        f"a {bars}-bar piece with {parts} away regions has no away stretch both inside its home "
        f"share {rules.home_share} ({outside} bars) and inside its away length {rules.away_length} "
        f"({parts * floor}-{parts * ceiling} bars)")
    return shortest, longest


def _cuts(*, rng: random.Random, first: int, last: int, parts: int, floor: int,
          ceiling: int) -> list[int]:
    """The `parts - 1` interior boundaries of the away stretch, every region inside the band.

    The spare bars are handed out one at a time to regions still under the ceiling, rather than
    sampling boundaries and retrying until they fit: a draw that can fail is a draw that gets
    retried, and a rejection loop hides the band it keeps failing."""
    lengths = [floor] * parts
    for _ in range(last - first - parts * floor):
        room = [index for index, length in enumerate(lengths) if length < ceiling]
        assert room, f"{last - first} bars will not divide into {parts} regions of at most {ceiling}"
        lengths[rng.choice(room)] += 1
    at = first
    out: list[int] = []
    for length in lengths[:-1]:
        at += length
        out.append(at)
    return out


def pedals(*, rng: random.Random, rules: FormRules, layout: ArchetypeLayout,
           bars: int) -> tuple[tuple[PlanPedal, ...], int]:
    """The three pedal blocks and which of them carries the dominant.

    The LAST one is placed by law -- the close opens on it -- and the archetype's own closing phase
    is what says where that is, so the two layers meet here rather than being reconciled later."""
    close_opens = layout.phases[-1].first_bar
    firsts = [bar_at(fraction=rng.uniform(*rules.block_at[index]), bars=bars)
              for index in range(rules.pedal_blocks - 1)] + [close_opens]
    lengths = [rng.randint(*rules.block_bars) for _ in range(rules.pedal_blocks - 1)]
    lengths.append(min(rng.randint(*rules.dominant_ordinary), bars - close_opens + 1))
    ordered = sorted(zip(firsts, lengths))
    spaced = _space(ordered=ordered, bars=bars)
    block = len(spaced) - 1
    return tuple(
        PlanPedal(degree=_DOMINANT if index == block else _HOME,
                  pitch_class=0, model_midi=0, first_bar=first, last_bar=first + length - 1,
                  changes_harmony=True, block=index == block, holds_apex=index == block)
        for index, (first, length) in enumerate(spaced)), block


def _space(*, ordered: list[tuple[int, int]], bars: int) -> list[tuple[int, int]]:
    """Pull each block back so none runs into the next, keeping every one at least a bar long."""
    out: list[tuple[int, int]] = []
    for index, (first, length) in enumerate(ordered):
        ceiling = ordered[index + 1][0] - 1 if index + 1 < len(ordered) else bars
        room = ceiling - first + 1
        assert room >= 1, f"pedal block {index + 1} at bar {first} has no room before {ceiling}"
        out.append((first, min(length, room)))
    return out
