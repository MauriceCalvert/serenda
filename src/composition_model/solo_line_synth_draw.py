"""Draw the architecture the piece's LENGTH constrains (R10 stage S2; the triple's half is `solo_line_synth`).

    draw_form(plan=..., rules=..., bars=...) -> SynthForm

WHY THESE DRAWS LIVE HERE AND NOT WITH THE OTHERS, measured rather than argued. Drawing them before
the length was known rejected five draws in six over 1000 seeds, and the rejections were not the
family being strict -- they were the draw being blind. `bars_per_phase` ties the phase count to the
length so tightly that 42 bars admit exactly ONE count of the five attested and 88 bars admit three;
drawing a count against the open band 8-12 and testing it afterwards throws away four fifths of the
seeds to learn something arithmetic already knew.

So each quantity here is drawn from its own attested band INTERSECTED with what this length admits,
and an empty intersection is a refusal that names the length -- a prelude of that many bars is not
one the family's proportions can describe, which is a fact about the length, not a draw to retry.
That is the opposite of a clamp: nothing is moved into range, the range is computed before drawing.

WHAT IS STILL LEFT TO REJECT. Three quantities remain consequences of others and are checked after
the tiling rather than bounded before it (`solo_line_synth_bands`): the home share follows from the
departure and the return, the away regions' lengths from how the stretch between them is cut, and
the longest phase from the histogram draw. Those are the recombination's own risk, and R4's
objection was exactly that nobody has heard one -- so they reject audibly rather than quietly.
"""
from __future__ import annotations

import math
import random

from common.domain_form_rules import FormRules
from common.domain_synth import SynthForm, SynthPedal, SynthPlan

# The span draw's own stream, taken from the piece's seed so that the two plan-time callers
# (`plan_spine`, `build_spans`) see one architecture, as they do for the triple's half.
_SPANS_RNG_SALT = 4271


def _feasible(*, band: tuple[int, int], lo: int, hi: int, what: str, where: str) -> tuple[int, int]:
    """A band narrowed to what this length admits, refusing an empty intersection."""
    low, high = max(band[0], lo), min(band[1], hi)
    assert low <= high, (
        f"{where}: no {what} is both attested ({band[0]}-{band[1]}) and possible at this length "
        f"({lo}-{hi}); the length is outside what the family's proportions describe")
    return (low, high)


def _phase_shares(rng: random.Random, rules: FormRules, bars: int, where: str) -> tuple[float, ...]:
    """One length per phase, the COUNT drawn from what the piece's bars leave open."""
    band = _feasible(band=rules.phase_count, what="phase count", where=where,
                     lo=math.ceil(bars / rules.bars_per_phase[1]),
                     hi=math.floor(bars / rules.bars_per_phase[0]))
    drawn = rng.choices(rules.phase_centres, weights=rules.phase_weights, k=rng.randint(*band))
    total = sum(drawn)
    return tuple(share / total for share in drawn)


def _close_bars(rng: random.Random, rules: FormRules, bars: int, where: str) -> int:
    """The close's length. It PLACES the last pedal block (a law), so only the lengths that put that
    block inside its own attested band are drawn from."""
    last = rules.block_at[-1]
    fits = [length for length in range(rules.close_bars[0], rules.close_bars[1] + 1)
            if last[0] <= (bars - length) / bars <= last[1]]
    assert fits, (
        f"{where}: no close of {rules.close_bars[0]}-{rules.close_bars[1]} bars opens the last "
        f"pedal block within {last} in a piece of {bars} bars")
    return rng.choice(fits)


def _pedals(rng: random.Random, rules: FormRules, bars: int, close: int) -> tuple[SynthPedal, ...]:
    """Where each block opens, how long it runs, and which carry the home dominant.

    The LAST block has no placement -- the close opens on it -- and is therefore always late enough
    to be a dominant pedal, so a candidate always exists. The LONG block can never be that one: at
    0.193 of the piece it cannot start at 0.86 of it, and in the family it was the middle block at
    0.5. So the long block is an earlier dominant one or there is none, which is the geometry
    speaking, not a preference."""
    last = rules.pedal_blocks - 1
    ats = [rng.uniform(*rules.block_at[index]) for index in range(last)]
    candidates = [index for index, at in enumerate(ats) if at >= rules.dominant_at[0]] + [last]
    count = rng.randint(rules.dominant_count[0], min(rules.dominant_count[1], len(candidates)))
    dominant = sorted(rng.sample(candidates, count))
    early = [index for index in dominant if index != last
             and round(ats[index] * bars) + math.ceil(max(rules.long_fractions) * bars) <= bars - close]
    long_one = (early[0] if early and rng.randrange(rules.population) < rules.long_in_pieces
                else None)
    return tuple(
        SynthPedal(at=(ats[index] if index < last else None),
                   bars=None if index == long_one else rng.randint(
                       *(rules.dominant_ordinary if index in dominant else rules.block_bars)),
                   share=rng.choice(rules.long_fractions) if index == long_one else None,
                   home_dominant=index in dominant)
        for index in range(rules.pedal_blocks))


def draw_form(*, plan: SynthPlan, rules: FormRules, bars: int) -> SynthForm:
    """The architecture for this plan at this length, every draw bounded by what the bars admit."""
    where = f"{plan.where} at {bars} bars"
    rng = random.Random(plan.seed + _SPANS_RNG_SALT + bars)
    away = len(plan.itinerary) - 2
    departure = rng.randint(*_feasible(band=rules.first_departure, lo=2, hi=bars - away - 1,
                                       what="first departure", where=where))
    returns = rng.randint(*_feasible(
        band=(round(rules.final_return_at[0] * bars) + 1, round(rules.final_return_at[1] * bars) + 1),
        lo=departure + away, hi=bars, what="final return", where=where))
    close = _close_bars(rng, rules, bars, where)
    return SynthForm(bars=bars, first_departure=departure, final_return=returns,
                     away_shares=tuple(rng.uniform(*rules.away_length) for _ in range(away)),
                     phase_shares=_phase_shares(rng, rules, bars, where), close_bars=close,
                     pedals=_pedals(rng, rules, bars, close))
