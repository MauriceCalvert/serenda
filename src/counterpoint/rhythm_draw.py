# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws for the library fill (design S11.11).

The audition ruled the solver-chosen rhythm a 16th monoculture: the per-cell movement
rewards monetise "attack everywhere", and rhythm had no other owner. The old SG never
let the solver choose rhythm -- it drew/enumerated rhythm OUTSIDE the solve and solved
pitches; S3 sanctions exactly that ("rhythm enumeration may survive as a selection
input ... not as a gate"). Each fill draw takes its tail/CS durations from the CORPUS
note-value mix (duration_window.CORPUS_NOTE_VALUE_SHARE, the measured 46%/31%/8.7%
distribution -- D018: draw from a distribution, never a fixed number), restricted to
the window's legal set. Legality is untouched: rhythm stays a free variable of the
MODEL; the draw only selects which legal rhythm this library entry carries.
"""

import random
from fractions import Fraction

from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, DurationWindow


def draw_durations(
    rng: random.Random, budget: Fraction, window: DurationWindow,
) -> list[Fraction]:
    """A duration sequence filling *budget* exactly, each note drawn from the corpus
    note-value mix restricted to the window's legal set (values the corpus measured;
    the off-mix 3/16 is simply never drawn). Deterministic in *rng*."""
    values: list[Fraction] = [
        d for d in window.legal_durations if d in CORPUS_NOTE_VALUE_SHARE
    ]
    assert values, (
        f"no corpus note value lies in the window's legal set "
        f"{list(window.legal_durations)}; the window excludes the measured mix"
    )
    weights: list[float] = [CORPUS_NOTE_VALUE_SHARE[d] for d in values]
    out: list[Fraction] = []
    remaining: Fraction = budget
    assert budget >= 0 and (budget / window.unit).denominator == 1, (
        f"rhythm budget {budget} is off the {window.unit} grid"
    )
    while remaining > 0:
        fits: list[int] = [i for i, v in enumerate(values) if v <= remaining]
        # the grid unit is the smallest legal value and divides every budget, so at
        # least one value always fits
        i: int = rng.choices(fits, weights=[weights[j] for j in fits])[0]
        out.append(values[i])
        remaining -= values[i]
    return out
