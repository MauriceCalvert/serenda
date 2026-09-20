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
# The length draw's own stream, kept apart so that adding it did not move any other draw.
_LENGTH_RNG_SALT = 6607
# A bounded redraw: the phase set is drawn from the support its own band admits, and a
# count at which the histogram cannot reach that band is a refusal, never a loosened band.
_REDRAW_LIMIT = 64


def _feasible(*, band: tuple[int, int], lo: int, hi: int, what: str, where: str) -> tuple[int, int]:
    """A band narrowed to what this length admits, refusing an empty intersection."""
    low, high = max(band[0], lo), min(band[1], hi)
    assert low <= high, (
        f"{where}: no {what} is both attested ({band[0]}-{band[1]}) and possible at this length "
        f"({lo}-{hi}); the length is outside what the family's proportions describe")
    return (low, high)


def _phase_counts(*, rules: FormRules, bars: int) -> tuple[int, int]:
    """The phase counts this length leaves open, before any draw: the attested band narrowed."""
    return (max(rules.phase_count[0], math.ceil(bars / rules.bars_per_phase[1])),
            min(rules.phase_count[1], math.floor(bars / rules.bars_per_phase[0])))


def _closes(*, rules: FormRules, bars: int) -> list[int]:
    """The close lengths that open the last pedal block inside its own attested placement."""
    last = rules.block_at[-1]
    return [length for length in range(rules.close_bars[0], rules.close_bars[1] + 1)
            if last[0] <= (bars - length) / bars <= last[1]]


def admissible_lengths(*, rules: FormRules, lo: int, hi: int) -> tuple[int, ...]:
    """The lengths in `lo..hi` an architecture can actually be built at (operator ruling 2026-09-20).

    The Form owns `body_bars`, so it draws a length its own architecture ADMITS rather than being
    handed one and rejecting it. Only the length-only constraints are decidable here -- a phase
    count must exist, and a close length must exist that opens the last pedal block where the
    family opens it. The rest (the home share, the away regions, the longest phase) depend on draws
    this cannot see, so they still reject; what this removes is every refusal that was arithmetic
    about the length alone, which was most of them."""
    assert 1 <= lo <= hi, f"a length range of {lo}..{hi}"
    return tuple(bars for bars in range(lo, hi + 1)
                 if _phase_counts(rules=rules, bars=bars)[0] <= _phase_counts(rules=rules, bars=bars)[1]
                 and _closes(rules=rules, bars=bars))


def draw_bars(*, plan: SynthPlan, rules: FormRules, lo: int, hi: int) -> int:
    """A length for this piece, drawn from the ones its architecture admits."""
    lengths = admissible_lengths(rules=rules, lo=lo, hi=hi)
    assert lengths, (
        f"{plan.where}: no length in {lo}..{hi} admits an architecture -- the family's proportions "
        f"describe no prelude of that size, and there is nothing to draw")
    return random.Random(plan.seed + _LENGTH_RNG_SALT).choice(lengths)


def _phase_shares(rng: random.Random, rules: FormRules, bars: int, where: str) -> tuple[float, ...]:
    """One length per phase, the COUNT drawn from what the bars leave open and the SET from what the
    family's longest-phase band admits.

    THE HISTOGRAM CANNOT BE SAMPLED INDEPENDENTLY AND NORMALISED, which is not obvious and cost a
    measurement to find. It pools thirty phases from pieces of 8, 10 and 12 phases, so its own mean
    share is 0.099 -- a ten-phase piece. Draw twelve from it and the set sums to about 1.19, and
    normalising then divides every share by that: the longest phase lands near 0.116 where the
    family's floor is 0.127. The count and the share distribution are NOT independent, and sampling
    them as if they were makes every long piece flatter than any prelude the family wrote.

    So the set is drawn from the support the family's own band admits, which is the same move the
    operator's length ruling makes one level up: draw what is admissible rather than draw blind and
    reject. Its own sub-stream, so a redraw never moves the pedal blocks that follow it."""
    counts = _phase_counts(rules=rules, bars=bars)
    band = _feasible(band=rules.phase_count, lo=counts[0], hi=counts[1],
                     what="phase count", where=where)
    count = rng.randint(*band)
    shares = random.Random(rng.random())
    sets = [shares.choices(rules.phase_centres, weights=rules.phase_weights, k=count)
            for _ in range(_REDRAW_LIMIT)]
    fits = [drawn for drawn in sets
            if rules.longest_phase[0] <= max(drawn) / sum(drawn) <= rules.longest_phase[1]]
    assert fits, (
        f"{where}: {_REDRAW_LIMIT} draws of {count} phases never put the longest between "
        f"{rules.longest_phase[0]} and {rules.longest_phase[1]}; at this count the family's "
        f"histogram cannot reach its own band, which is a fact about the two together")
    return tuple(share / sum(fits[0]) for share in fits[0])


def _close_bars(rng: random.Random, rules: FormRules, bars: int, where: str) -> int:
    """The close's length. It PLACES the last pedal block (a law), so only the lengths that put that
    block inside its own attested band are drawn from."""
    fits = _closes(rules=rules, bars=bars)
    assert fits, (
        f"{where}: no close of {rules.close_bars[0]}-{rules.close_bars[1]} bars opens the last "
        f"pedal block within {rules.block_at[-1]} in a piece of {bars} bars")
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
