"""The TWO-TUNE plan of one bar (docs/Tier3_Design/scarlatti_two_tunes.md S5): which rule writes it and its drawn
choices, carried per piece-bar on the FigurePlan (`two_tunes`) and executed by `surface.two_tune_fill`. Positions are
scale steps in the bar's local key; a pair is a beat note and its partner.

- PAIR SEQUENCE: `cell` is the partner's planned distance from the beat note (signed: -2 a falling 3rd), `move` the
  beat note's step from pair to pair (signed, never 0). The partner falls when `cell` < 0, so the beat note is the
  upper tune. The partner takes the chord tone within a step of its planned place, so the tunes' distance moves with
  the harmony rather than running parallel (the operator, 2026-10-11: parallel tunes are heard as one line).
- ARPEGGIO: both tunes on chord tones; the upper tune `cell` chord tones above the lower -- fewer than three, since
  an octave apart they are one tune doubled; each tune moves `move` chord tones a pair (signed; the direction turns at
  the compass edge).
- PEDAL: the tune `fixed_upper` names holds a chord tone of scale degree `degree`; the other starts `cell` steps from it
  (signed: + above) and steps by `move` (+1 / -1) a pair.
- CHORD + STEPPING: the tune `fixed_upper` names takes chord tones, `move` chord tones a pair; the other starts `cell`
  steps from it and steps the same way.
- TRIPLE: three notes, the beat note x, a leap of `cell` steps up to a chord tone, then x - 1 (K2 b21: D5 A5 C#5).

`start` opens a topic (its first bar); later bars continue the tunes where the bar before left them -- or, with
`restate`, RESTATE the bar before's figure moved by that many scale steps (Scarlatti states a one-bar figure and says
it again: 59% of his 3/8 topics, the operator's ear 2026-10-11 "the two tunes are there but never repeated").
`two_tune_faults` is the one statement of what makes a plan a two-tune figure: the plan refuses any fault, and the
planner draws only from the measured rows that have none.
"""
from __future__ import annotations

from dataclasses import dataclass

TWO_TUNE_PAIR_SEQUENCE: str = "pair_sequence"
TWO_TUNE_ARPEGGIO: str = "arpeggio"
TWO_TUNE_PEDAL: str = "pedal"
TWO_TUNE_CHORD_STEPPING: str = "chord_stepping"
TWO_TUNE_TRIPLE: str = "triple"
TWO_TUNE_RULES: frozenset[str] = frozenset({TWO_TUNE_PAIR_SEQUENCE, TWO_TUNE_ARPEGGIO, TWO_TUNE_PEDAL,
                                            TWO_TUNE_CHORD_STEPPING, TWO_TUNE_TRIPLE})
_MIN_SPACING: int = 2                                # a beat note's partner at least a 3rd away (S2.1 (6))
_MIN_LEAP: int = 3                                   # a triple leaps a 4th or more
_DEGREES: int = 7
_OCTAVE_CHORD_TONES: int = 3                         # a triad's three tones span the octave


def two_tune_faults(*, rule: str, upper_first: bool, cell: int, move: int, fixed_upper: bool = False,
                    degree: int = 0) -> list[str]:
    """What keeps the choices from being a two-tune figure (empty: nothing)."""
    out: list[str] = [] if rule in TWO_TUNE_RULES else [f"unknown rule {rule!r}"]
    if rule == TWO_TUNE_PAIR_SEQUENCE and not (abs(cell) >= _MIN_SPACING and move != 0 and (move - cell) * cell < 0):
        out.append(f"cell {cell}, move {move}: a pair sequence needs a cell of a 3rd or more and a move that turns the "
                   f"line back toward the beat note's side")
    if rule == TWO_TUNE_PAIR_SEQUENCE and upper_first != (cell < 0):
        out.append("a pair sequence's beat note is the upper tune iff its cell falls")
    if rule == TWO_TUNE_ARPEGGIO and not cell > abs(move) >= 1:
        out.append(f"an arpeggio's upper tune must lie beyond where the lower moves next: cell {cell} > move {move}")
    if rule == TWO_TUNE_ARPEGGIO and cell >= _OCTAVE_CHORD_TONES:
        out.append(f"cell {cell}: tunes a triad's octave apart are one tune doubled, not two (the operator, 2026-10-11)")
    if rule in (TWO_TUNE_PEDAL, TWO_TUNE_CHORD_STEPPING) and not (
            abs(cell) >= _MIN_SPACING and abs(move) == 1 and (cell > 0) != fixed_upper):
        out.append(f"cell {cell}, move {move}, fixed_upper {fixed_upper}: the moving tune starts a 3rd or more from "
                   f"the fixed tune, on its far side, and steps by 1")
    if rule == TWO_TUNE_PEDAL and not 1 <= degree <= _DEGREES:
        out.append(f"a pedal holds a scale degree 1-7, got {degree}")
    if rule == TWO_TUNE_TRIPLE and not (cell >= _MIN_LEAP and not upper_first):
        out.append(f"a triple opens on its beat note and leaps up a 4th or more, got {cell}")
    return out


@dataclass(frozen=True)
class TwoTuneBar:
    """One bar of a two-tune topic (module docstring)."""
    rule: str
    start: bool
    upper_first: bool
    cell: int
    move: int
    fixed_upper: bool = False
    degree: int = 0
    restate: int | None = None                       # this bar restates the bar before's figure moved by these steps

    def __post_init__(self) -> None:
        faults: list[str] = two_tune_faults(rule=self.rule, upper_first=self.upper_first, cell=self.cell,
                                            move=self.move, fixed_upper=self.fixed_upper, degree=self.degree)
        assert not faults, f"not a two-tune figure: {'; '.join(faults)}"
        assert self.restate is None or not self.start, "a topic's first bar states its figure; it restates nothing"
