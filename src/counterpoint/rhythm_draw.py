# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws for the library fill (design S11.11).

The audition ruled the solver-chosen rhythm a 16th monoculture: the per-cell movement
rewards monetise "attack everywhere", and rhythm had no other owner. The old SG never
let the solver choose rhythm -- it drew/enumerated rhythm OUTSIDE the solve and solved
pitches; S3 sanctions exactly that ("rhythm enumeration may survive as a selection
input ... not as a gate"). Each fill draw takes its durations from a measured note-value
mix (D018: draw from a distribution, never a fixed number), restricted to the window's
legal set -- PER VOICE: the subject tail from the SOPRANO mix
(duration_window.CORPUS_NOTE_VALUE_SHARE, 46%/31%/8.7%), the countersubject from the
slower BASS mix (CS_NOTE_VALUE_SHARE, 1/8-dominant) so the CS stops matching the
subject's speed. Legality is untouched: rhythm stays a free variable of the MODEL; the
draw only selects which legal rhythm this library entry carries.
"""

import random
from fractions import Fraction

from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, DurationWindow


def draw_durations(
    rng: random.Random, budget: Fraction, window: DurationWindow,
    note_value_share: dict[Fraction, float] = CORPUS_NOTE_VALUE_SHARE,
) -> list[Fraction]:
    """A duration sequence filling *budget* exactly, each note drawn from *note_value_share*
    restricted to the window's legal set (values the corpus measured; a value off the mix is
    simply never drawn). Deterministic in *rng*. *note_value_share* defaults to the SOPRANO
    mix; the countersubject passes the slower BASS mix (CS_NOTE_VALUE_SHARE) so the two voices
    do not share a speed."""
    values: list[Fraction] = [
        d for d in window.legal_durations if d in note_value_share
    ]
    assert values, (
        f"no note value of the mix lies in the window's legal set "
        f"{list(window.legal_durations)}; the window excludes the measured mix"
    )
    weights: list[float] = [note_value_share[d] for d in values]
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
