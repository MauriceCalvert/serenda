"""Hand-built fill-1 fixtures for the phrase-breath runner tests (stage BR, the BR design's S4): one two-bar spun span
in C major on the two-part keyboard (4/4, the felt beat a crotchet), its runner windows as fill 1 reads them
(`planner.spun_runner_plan.runner_windows`), and a hand-written `PhraseBreath` landing in bar 2 -- every geometry
written out here, never produced by the planner under test.

The grids put bar 2's harmony where each tier needs it: the full comma V -> I at the half bar (V [1, 3/2), I
[3/2, 2)); the thinning comma V -> I after one felt beat (V [1, 5/4), I [5/4, 2)); the plain landing on a whole tonic
bar after IV; the split tonic bar (I [1, 7/4), I [7/4, 2)) whose landing at W's start puts P in the window before.
The soprano (part 0) runs above the bass (part 1) at register target C5; the bass runs below at C3. `seconds` and
`motion` are the walk's records, which fill 1 never reads: they are written as 30 s.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants_breath import BREATH_KIND_PHRASE, BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_breath import PhraseBreath
from common.testing.dto_builders import a_figuration_spec, a_grid, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from planner.figure_register_trajectory import BarSeat
from planner.spun_runner_geometry import RunnerWindow
from planner.spun_runner_plan import runner_windows

METRE: tuple[int, int] = (4, 4)
FELT: Fraction = Fraction(1, 4)
SCORING = a_keyboard_scoring()
SOPRANO, BASS = 0, 1
# A semiquaver cell: its approach rhythm is quavers (augmented, under a felt beat).
SEMIQUAVERS: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 16),) * 4)
# A crotchet cell: augmented it would last a felt beat, so the approach keeps its own crotchets.
CROTCHETS: GestureCell = GestureCell(intervals=(1, -1), durations=(Fraction(1, 4),) * 3)
_TARGETS: dict[int, tuple[int, int]] = {SOPRANO: (72, 72), BASS: (48, 48)}

COMMA, THINNING, PLAIN, SPLIT = "comma", "thinning", "plain", "split"


def _v(start: Fraction, end: Fraction) -> HarmonicSlot:
    return a_slot(start=start, end=end, function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))


def _iv(start: Fraction, end: Fraction) -> HarmonicSlot:
    return a_slot(start=start, end=end, function="PD", numeral="IV", root_pc=5, chord_pcs=frozenset({5, 9, 0}))


GRIDS: dict[str, HarmonicGrid] = {
    COMMA: a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)), _v(Fraction(1), Fraction(3, 2)),
                         a_slot(start=Fraction(3, 2), end=Fraction(2)))),
    THINNING: a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)), _v(Fraction(1), Fraction(5, 4)),
                            a_slot(start=Fraction(5, 4), end=Fraction(2)))),
    PLAIN: a_grid(slots=(_iv(Fraction(0), Fraction(1)), a_slot(start=Fraction(1), end=Fraction(2)))),
    SPLIT: a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)), a_slot(start=Fraction(1), end=Fraction(7, 4)),
                         a_slot(start=Fraction(7, 4), end=Fraction(2)))),
}


def span(*, lead: int, cell: GestureCell = SEMIQUAVERS, family: str | None = None, key: str = "C") -> FigurationSpec:
    """The two-bar span led by *lead*, textured, in *family* (the dialogue where None), framed in *key* (its naturals
    are its positions' pitches: G major's hold the C-major chords, with F# for F)."""
    spec = replace(a_figuration_spec(start_bar=1, bars=2, lead_part=lead, from_key=key,
                                     gait_variant=a_variant(register_targets=_TARGETS[lead])),
                   spun_cell=cell, figure_family=family)
    return a_textured(spec=spec, scoring=SCORING)


def windows(*, kind: str, lead: int, cell: GestureCell = SEMIQUAVERS, family: str | None = None,
            key: str = "C") -> dict[int, list[RunnerWindow]]:
    """The runner's windows of the span over the *kind* grid."""
    return runner_windows(figurations=[span(lead=lead, cell=cell, family=family, key=key)], grid=GRIDS[kind],
                          scoring=SCORING, metre=METRE)


def breath(*, kind: str, span_wholes: Fraction = Fraction(1, 2)) -> PhraseBreath:
    """Bar 2's breath on the *kind* grid: the full comma landing at 3/2 (P = 1); the thinning comma arriving at 5/4
    and landing at 3/2 (P = 1); the plain landing at the barline less *span_wholes* inside the tonic bar (P = the
    landing less the span); on the split grid, the plain landing at W's start 7/4 with P = 3/2 in the window before."""
    barline = Fraction(2)
    landing = {COMMA: Fraction(3, 2), THINNING: Fraction(3, 2), PLAIN: barline - span_wholes,
               SPLIT: Fraction(7, 4)}[kind]
    window_start = {COMMA: Fraction(3, 2), THINNING: Fraction(5, 4), PLAIN: Fraction(1), SPLIT: Fraction(7, 4)}[kind]
    tier = {COMMA: BREATH_TIER_COMMA, THINNING: BREATH_TIER_THINNING}.get(kind, BREATH_TIER_PLAIN)
    arrival = window_start if kind == THINNING else None
    span_now = barline - landing
    release = {Fraction(1, 2): Fraction(1, 8), Fraction(1, 4): Fraction(1, 16)}[span_now]
    approach = max(Fraction(1), (arrival or landing) - span_now)
    return PhraseBreath(
        bar=2, kinds=frozenset({BREATH_KIND_PHRASE}), tier=tier, window_start=window_start, barline=barline,
        release=barline - release, landing=landing, arrival=arrival, approach=approach, span=span_now, felt=FELT,
        seconds=Fraction(30), root_pc=0, upper_landing_pc=0 if tier == BREATH_TIER_COMMA else 4,
        dominant_root_pc=None if tier == BREATH_TIER_PLAIN else 7, motion=Fraction(30), preferred_over=None)


# One register seat per bar: fill 1's carry (M1c) is offered shift 0 alone -- today's octave -- on every bar a
# fixture plans (the BarSeat a real plan's register decision hands it).
ONE_SEAT: dict[int, BarSeat] = {bar: BarSeat(home=60, seats=(60,), chosen=60) for bar in range(1, 33)}
