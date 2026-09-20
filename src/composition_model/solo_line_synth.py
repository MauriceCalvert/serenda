"""SYNTHESISE a solo line's architecture from the family's rules (R10 stage S2).

    synthesized_plan(slice_name=..., seed=..., mode=...) -> SynthPlan

This is what replaces `drawn_model`: instead of one Bach file supplying bar count, metre, phases,
itinerary, pedals, apex and close together, each quantity is drawn from `data/grammars/<slice>/
form*.yaml` and recombined. R4 forbade exactly that on the grounds that a mixed architecture has no
evidence behind it; R9 and R10 overruled it, and what replaces the evidence is the constraints
BETWEEN the quantities (checked in `solo_line_synth_spans`, once the piece has a length) and the ear.

PURE AND MEMOIZED ON `(slice, seed, mode)`, WHICH IS THE WHOLE CONTRACT. The architecture is derived
five times -- `pinned_metre` and `journey_labels` above the Form, `body_bars`, `plan_spine` and
`build_spans` inside it -- and the five agree only because the draw is a pure function of that
triple. The resolve-time hooks see nothing else: no home key, no compass, no length. So one RNG
stream is consumed here in a FIXED ORDER, and adding a draw in the middle of it changes every piece
after that point -- append, never insert.

ONE PROBABILITY, AND IT IS READ FROM THE DATA. Whether a piece has a figure window at all is
`windowed_pieces` out of `population` -- two of three. It is not written here as a literal: at n = 3
a share IS a count of pieces, and writing it as a decimal would claim a precision the family has
not got.
"""
from __future__ import annotations

import random
from functools import lru_cache

from common.domain_form_rules import FormMode, FormRules
from common.domain_synth import SynthPlan
from composition_model.solo_line_form_rules import load_form_rules

# This draw's own stream, so every hook that asks gets the same architecture (the `drawn_model`
# convention it replaces).
_SYNTH_RNG_SALT = 9203
# A degree may not follow itself -- two neighbouring regions on one degree are one region. With two
# or more attested degrees the retry terminates at once; this bounds it anyway (L021: never a loop
# that cannot end).
_REDRAW_LIMIT = 64


def _itinerary(rng: random.Random, band: FormMode) -> tuple[str, ...]:
    """The key backbone as degrees: home, the attested first departure, then a walk that never
    repeats a degree back to back, and home again."""
    names = [degree for degree, _count in band.away_counts]
    weights = [count for _degree, count in band.away_counts]
    assert len(names) > 1 or band.regions <= 3, (
        f"{band.mode}: {band.regions} regions from one attested degree {names} cannot avoid a repeat")
    degrees = [band.itineraries[0][0], rng.choice(band.first_away)]
    # The whole pool is drawn at once, so the stream advances by the same amount whatever the
    # itinerary needs: a rejected degree must not shift every later draw of the piece.
    for drawn in rng.choices(names, weights=weights, k=_REDRAW_LIMIT):
        if len(degrees) < band.regions - 1 and drawn != degrees[-1]:
            degrees.append(drawn)
    assert len(degrees) == band.regions - 1, (
        f"{band.mode}: {_REDRAW_LIMIT} draws filled only {len(degrees)} of {band.regions} regions; "
        f"the attested degrees {names} cannot fill one without repeating a degree back to back")
    return tuple(degrees + [degrees[0]])


@lru_cache(maxsize=None)
def synthesized_plan(*, slice_name: str, seed: int, mode: str) -> SynthPlan:
    """What the triple decides: the metre, the key itinerary, and whether the bar has a window.

    Memoized because five callers ask for it and a second draw would answer differently; keyed on
    exactly the triple the resolve-time hooks can see. Everything the piece's LENGTH constrains is
    drawn by `solo_line_synth_draw` instead -- see `SynthPlan` for why that boundary sits there."""
    rules = load_form_rules(slice_name=slice_name)
    rng = random.Random(seed + _SYNTH_RNG_SALT)
    metre = rng.choice(rules.metre)
    itinerary = _itinerary(rng, rules.mode(mode))
    windowed = rng.randrange(rules.population) < rules.windowed_pieces
    return SynthPlan(slice_name=slice_name, seed=seed, mode=mode, metre=metre, itinerary=itinerary,
                     figure_window=rng.choice(rules.figure_windows) if windowed else None)
