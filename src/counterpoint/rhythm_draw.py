# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws for the countersubject fills (design S11.11).

The audition ruled the solver-chosen rhythm a 16th monoculture: the per-cell movement
rewards monetise "attack everywhere", and rhythm had no other owner. The old SG never
let the solver choose rhythm -- it drew/enumerated rhythm OUTSIDE the solve and solved
pitches; S3 sanctions exactly that ("rhythm enumeration may survive as a selection
input ... not as a gate"). Each fill draw takes a countersubject's durations from a
measured note-value mix (D018: draw from a distribution, never a fixed number),
restricted to the window's legal set: the slower BASS mix (CS_NOTE_VALUE_SHARE,
1/8-dominant), so a countersubject does not run at a subject's speed. The subject's own
rhythm is COMPOSED (counterpoint.gesture_rhythm), never drawn here. Legality is
untouched: rhythm stays a free variable of the MODEL; the draw only selects which legal
rhythm this library entry carries.

THE CLOSE (operator ruling 2026-09-30, countersubject_close.md). A countersubject
strikes its LAST note together with its subject's last note and holds it to the end of the frame
(`draw_closing_durations`), so the lines arrive together. Without it the last note was whatever
value the budget had left: a one-bar draw ended on a sixteenth 53% of the time against the mix's
21%, heard as the countersubject lagging behind a subject that had already arrived.
"""

import random
from fractions import Fraction

from counterpoint.duration_window import DurationWindow


def draw_durations(
    *, rng: random.Random, budget: Fraction, window: DurationWindow,
    note_value_share: dict[Fraction, float],
) -> list[Fraction]:
    """A duration sequence filling *budget* exactly, each note drawn from *note_value_share*
    restricted to the window's legal set (values the corpus measured; a value off the mix is
    simply never drawn). Deterministic in *rng*. The fills pass the BASS mix
    (duration_window.CS_NOTE_VALUE_SHARE); the mix is named at every call, never defaulted."""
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


def draw_closing_durations(
    *, rng: random.Random, budget: Fraction, window: DurationWindow,
    note_value_share: dict[Fraction, float], close: Fraction,
) -> list[Fraction]:
    """A countersubject rhythm over *budget* that CLOSES with its subject: the fill drawn from
    *note_value_share* over everything before the subject's last note, then *close* -- the subject's
    own last value -- struck with it and held to the end. *close* need not be a mix value (a
    subject may end on a dotted quaver, and an imported one on a note held past a semibreve); it must lie
    on the window's grid and inside the budget. A close longer than the window's longest note needs the
    caller to lift the countersubject's sustain cap to it (`close_cap_cells`)."""
    assert Fraction(0) < close < budget, (
        f"the subject's closing value {close} must fall inside the {budget} budget with room before it")
    assert (close / window.unit).denominator == 1, (
        f"the subject's closing value {close} is off the countersubject window's {window.unit} grid; the close "
        f"cannot be struck on it")
    return draw_durations(rng=rng, budget=budget - close, window=window,
                          note_value_share=note_value_share) + [close]


def close_cap_cells(*, window: DurationWindow, close: Fraction) -> int:
    """The countersubject's sustain cap in grid cells once it holds the subject's last value *close*: the
    window's own longest note, or the close where it is longer (an imported subject held to the frame's end)."""
    cells: Fraction = close / window.unit
    assert cells.denominator == 1, f"the closing value {close} is off the {window.unit} grid"
    return max(window.max_cells, int(cells))
