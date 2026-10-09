"""The BINARY PLAN: the measured key journey of a piece in two halves (scarlatti_genre.md S2.6, S4 G1).

A generalisation of the periodic Form's medial -- not a second Form. Where the periodic dance tonicises the dominant
across a light medial at the midpoint and nothing else, the binary plan draws, from the mined table
(`planner.binary_plan_load`), each on one seeded stream:

1. the MEDIAL, at its measured count for the mode -- a key relation (`V`, `v`, `bIII`) or `half`, a half close at
   home (a first half that closes on its own tonic, `home`, is no medial and is never drawn);
2. the DOUBLE BAR, at a first-half fraction drawn from the measured sample;
3. for a modulating medial, where the first half SETTLES in the medial key, drawn from its mode's sample;
4. whether the second half REOPENS in the medial key (its measured share for that medial), and if so where it
   REGAINS home, drawn from the mode's sample; otherwise the second half opens at home.

Every fraction is drawn by `quantile_draw` from the measured sample TRUNCATED to what the form admits -- home stated
before the settle, the medial cadence inside the medial key, home regained by the final close -- never clamped after.
Pure: the plan is a function of the table, the home key, the bar counts and the seed, so the spine and the invariant
derive the same plan.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from common.constants_cadence import CADENCE_SLOT_DOUBLE_BAR, CADENCE_SLOT_PHRASE_ANTECEDENT
from common.constants_form import BINARY_MEDIAL_HALF, BINARY_MEDIAL_HOME, DEGREE_NAMES_BY_SEMITONE
from planner.binary_plan_load import BinaryModeTable, BinaryTable, load_binary_plan
from planner.key_planner import key_above
from planner.register_frame_quantile import quantile_draw
from theory.harmony import parse_key

# The plan's own seeded stream (A005), clear of every other axis read against one seed (constants_form's note).
_SALT: int = 907


@dataclass(frozen=True)
class BinaryPlan:
    """The drawn plan: the medial cadence's key, slot and bar, and the bar-anchored key journey."""
    medial: str
    medial_key: str
    medial_slot: str
    double_bar: int
    key_journey: tuple[tuple[int, str], ...]


def medial_key(*, home_key: str, medial: str) -> str:
    """The key a medial names: a degree relation above the home tonic in its case's mode, or home for `half`."""
    if medial == BINARY_MEDIAL_HALF:
        return home_key
    if medial in DEGREE_NAMES_BY_SEMITONE:
        return key_above(key=home_key, interval=DEGREE_NAMES_BY_SEMITONE.index(medial), minor=False)
    minors: tuple[str, ...] = tuple(d.lower() for d in DEGREE_NAMES_BY_SEMITONE)
    assert medial in minors, f"medial {medial!r} names no degree and is not {BINARY_MEDIAL_HALF!r}"
    return key_above(key=home_key, interval=minors.index(medial), minor=True)


def _fraction(*, rng: random.Random, values: tuple[float, ...], lo: float, hi: float, what: str) -> float:
    """A measured fraction drawn from the sample truncated to [lo, hi]; refused when the truncation is empty."""
    drawn: float = quantile_draw(rng=rng, values=list(values), lo=lo, hi=hi)
    assert lo <= drawn <= hi, (
        f"the binary plan's {what} sample {list(values)} holds no value in [{lo:.3f}, {hi:.3f}]: the piece is too short "
        f"for the measured form; lengthen the genre's body_bars_range")
    return drawn


def plan_for_piece(*, slice_name: str, home_key: str, body_bars: int, piece_bars: int, medial_span_max: int,
                   seed: int) -> BinaryPlan:
    """The plan of a periodic piece whose final close is appended after *body_bars* (it begins at the next bar):
    the table `slice_name` names, loaded. The spine draws it and the invariant re-derives it, the same pure call."""
    return plan_binary(table=load_binary_plan(slice_name=slice_name), home_key=home_key, piece_bars=piece_bars,
                       final_start=body_bars + 1, medial_span_max=medial_span_max, seed=seed)


def _drawable(table: BinaryModeTable) -> list[str]:
    return sorted(name for name in table.medials if name != BINARY_MEDIAL_HOME)


def plan_binary(*, table: BinaryTable, home_key: str, piece_bars: int, final_start: int, medial_span_max: int,
                seed: int) -> BinaryPlan:
    """The plan for a piece of *piece_bars* whose final close begins at *final_start*; the medial cadence may span up
    to *medial_span_max* bars ending at the double bar."""
    rng: random.Random = random.Random(seed + _SALT)
    mode: BinaryModeTable = table.modes[parse_key(key=home_key)[1]]
    names: list[str] = _drawable(mode)
    assert names, f"the binary plan's {parse_key(key=home_key)[1]} medials are all `home`: nothing to draw"
    medial: str = rng.choices(names, weights=[mode.medials[n].n for n in names])[0]
    key: str = medial_key(home_key=home_key, medial=medial)
    double_bar: int = round(piece_bars * _fraction(
        rng=rng, values=table.first_half, lo=(medial_span_max + 2) / piece_bars, hi=(final_start - 2) / piece_bars,
        what="first-half"))
    journey: list[tuple[int, str]] = [(1, home_key)]
    if medial == BINARY_MEDIAL_HALF:
        return BinaryPlan(medial=medial, medial_key=key, medial_slot=CADENCE_SLOT_PHRASE_ANTECEDENT,
                          double_bar=double_bar, key_journey=tuple(journey))
    settle: int = 1 + round(double_bar * _fraction(
        rng=rng, values=mode.settle, lo=1 / double_bar, hi=(double_bar - medial_span_max) / double_bar, what="settle"))
    journey.append((settle, key))
    share = mode.medials[medial]
    b_bars: int = piece_bars - double_bar
    if rng.random() < share.reopens / share.n:
        regain: int = double_bar + 1 + round(b_bars * _fraction(
            rng=rng, values=mode.regain, lo=1 / b_bars, hi=(final_start - double_bar - 1) / b_bars, what="regain"))
        journey.append((regain, home_key))
    else:
        journey.append((double_bar + 1, home_key))
    return BinaryPlan(medial=medial, medial_key=key, medial_slot=CADENCE_SLOT_DOUBLE_BAR, double_bar=double_bar,
                      key_journey=tuple(journey))
