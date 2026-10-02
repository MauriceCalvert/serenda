"""Hand-built FINISHED line-plan doors for the phrase-breath gesture asserts (stage BR, the BR design's S7.2): fill 1's
runner windows over `tests/breath_runner_fixture.py`'s two-bar span (C major, 4/4, the felt beat a crotchet, the
breath in bar 2 = [1, 2), released at 15/8; at a span of one felt beat landing at 7/4, released at 31/16), and the
principal's windows written here by hand, so each must-reject fixture differs from a passing door by the one note
its rule names. Every geometry is written out; no fill 2 runs.

A `Scene` is one span after fill 1 (the door stamped on it); `door` writes the principal's windows (and, where a
fixture replaces them, the runner's: a replaced runner window drops its `BreathTouch`, whose landing invariant the
fixture means to break, and None removes it); `check` runs `assert_breathed` on the breath.
"""
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import FigurationSpec
from common.domain_lane import WindowLane
from common.domain_line_plan import LinePlan, PlannedWindow, RawNote
from common.testing.dto_builders import a_brief
from planner.phrase_breath_assert import assert_breathed
from planner.register_lanes import stamp_lanes
from planner.spun_runner_plan import plan_spun_runners
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import planned_support_seat_at
from tests import breath_runner_fixture as fx
from theory.metre import bar_length

# The rotation preset the hand-built spans plan under (the runner opening on its third above, the foundation's root).
TEXTURE: str = "runner_companions_2v"
WHOLE, HALF, QUARTER, EIGHTH, SIXTEENTH = Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 16)
COMMA, THINNING, PLAIN, SPLIT = fx.COMMA, fx.THINNING, fx.PLAIN, fx.SPLIT
SOPRANO, BASS = fx.SOPRANO, fx.BASS
# C major's degrees by pitch class (the door's notes are natural).
_DEGREE: dict[int, int] = {0: 1, 2: 2, 4: 3, 5: 4, 7: 5, 9: 6, 11: 7}
# A seat target for the shadow's lane (the bass register of tests/breath_runner_fixture.py).
_SHADOW_TARGET: int = 48
_LANE_REACH: int = 12

Notes = tuple[RawNote, ...]


def n(onset: Fraction, duration: Fraction, midi: int) -> RawNote:
    """A natural C-major note."""
    return onset, duration, midi, _DEGREE[midi % 12]


ONE, THREE_HALVES = Fraction(1), Fraction(3, 2)
LAND = Fraction(3, 8)   # the landing at 3/2 held to the release at 15/8

# Passing principals, keyed (bar, w) over each grid's windows: a lower principal under the plain breath (F2 | G2, then
# C3), an upper one over it (C5 | G5 F5, then E5, its step a quaver), a lower comma hold (C3 | G2 held, C3), an upper
# comma carry (E5 | E5 D5 C5 B4, C5); at the thinning comma the bass holds G2 into the arrival 5/4 and lands there on
# C3, and the upper carry D5 B4 | C5 D5 resolves at the arrival and lands on E5.
BAR1_LOW, BAR1_HIGH = (n(Fraction(0), WHOLE, 41),), (n(Fraction(0), WHOLE, 72),)
PLAIN_LOW = {(1, 0): BAR1_LOW, (2, 0): (n(ONE, HALF, 43), n(THREE_HALVES, LAND, 48))}
PLAIN_HIGH = {(1, 0): BAR1_HIGH, (2, 0): (n(ONE, Fraction(3, 8), 79), n(Fraction(11, 8), EIGHTH, 77),
                                          n(THREE_HALVES, LAND, 76))}
COMMA_LOW = {(1, 0): (n(Fraction(0), WHOLE, 48),), (2, 0): (n(ONE, HALF, 43),), (2, 1): (n(THREE_HALVES, LAND, 48),)}
COMMA_HIGH = {(1, 0): (n(Fraction(0), WHOLE, 76),), (2, 0): tuple(
    n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate((76, 74, 72, 71))), (2, 1): (n(THREE_HALVES, LAND, 72),)}
THIN_LOW = {(1, 0): (n(Fraction(0), WHOLE, 48),), (2, 0): (n(ONE, QUARTER, 43),),
            (2, 1): (n(Fraction(5, 4), Fraction(5, 8), 48),)}
THIN_HIGH = {(1, 0): (n(Fraction(0), WHOLE, 76),), (2, 0): (n(ONE, EIGHTH, 74), n(Fraction(9, 8), EIGHTH, 71)),
             (2, 1): (n(Fraction(5, 4), EIGHTH, 72), n(Fraction(11, 8), EIGHTH, 74), n(THREE_HALVES, LAND, 76))}


@dataclass(frozen=True)
class Scene:
    """One span after fill 1, its *kind* of breath (tests/breath_runner_fixture.py) and the breath's span."""
    kind: str
    span: Fraction
    spans: list[FigurationSpec]

    @property
    def runner(self) -> int:
        return texture_of(spec=self.spans[0]).runner

    @property
    def principal(self) -> int:
        return texture_of(spec=self.spans[0]).principal

    def runner_window(self, key: tuple[int, int]) -> PlannedWindow:
        return self.spans[0].gait_variant.line_plan[self.runner][key]


def scene(*, kind: str, lead: int, family: str | None = None, span: Fraction = HALF) -> Scene:
    """Fill 1 over the *kind* grid, the span led by *lead* in *family*, breathing in bar 2."""
    spans = plan_spun_runners(figurations=[fx.span(lead=lead, family=family)], harmonic_grid=fx.GRIDS[kind],
                              scoring=fx.SCORING, brief=replace(a_brief(metre=fx.METRE), texture=TEXTURE),
                              seats=fx.ONE_SEAT, breaths=(fx.breath(kind=kind, span_wholes=span),))
    return Scene(kind=kind, span=span, spans=spans)


def laned(s: Scene) -> Scene:
    """*s* with its principal's lane stamped at the landing window of bar 2 (the shadow's own seat reads it): the seat
    the support's own rule picks there for the bass register, so the lane proves itself (`planned_support_seat`)."""
    spec = s.spans[0]
    slot = bar_windows(bar=2, bar_length=bar_length(metre=fx.METRE), grid=fx.GRIDS[s.kind])[0].slot
    base = planned_support_seat_at(slot=slot, spec=spec, bar=2, w=0, frame_key="C",
                                   sup_inst=fx.SCORING.assignments[s.principal], sup_target=_SHADOW_TARGET)
    target = key_pos_midi("C")(base)
    lane = WindowLane(target=target, lo=target - _LANE_REACH, hi=target + _LANE_REACH, derived=False)
    return replace(s, spans=[replace(spec, gait_variant=stamp_lanes(gv=spec.gait_variant,
                                                                    lanes={s.principal: {(2, 0): lane}}))])


def own_root(s: Scene) -> int:
    """The MIDI of the root at the principal's planned support seat in bar 2's landing window (the lane's target)."""
    return s.spans[0].gait_variant.lanes[s.principal][(2, 0)].target


def door(s: Scene, principal: dict[tuple[int, int], Notes],
         runner: dict[tuple[int, int], Notes | None] | None = None) -> dict[int, dict[tuple[int, int], PlannedWindow]]:
    """The finished door: fill 1's runner windows (those in *runner* replaced, or removed where None) and the
    principal's windows holding *principal*, keyed (bar, w) over the *kind* grid's chord windows."""
    spec = s.spans[0]
    seat = next(seat for seat in texture_of(spec=spec).seats if seat.part == s.principal)
    windows = {(bar, w): win for bar in (1, 2) for w, win in enumerate(
        bar_windows(bar=bar, bar_length=bar_length(metre=fx.METRE), grid=fx.GRIDS[s.kind]))}
    mine = {key: PlannedWindow(klass=seat.klass, role=seat.role, win_start=windows[key].win_start,
                               win_end=windows[key].win_end, notes=notes, runner=None,
                               line=LinePlan(family=spec.figure_family, solver="greedy", departures=(), residuals=()))
            for key, notes in principal.items()}
    fill1 = dict(spec.gait_variant.line_plan[s.runner])
    for key, notes in (runner or {}).items():
        fill1[key] = None if notes is None else replace(fill1[key], notes=notes, breath=None)
    return {s.runner: {key: w for key, w in fill1.items() if w is not None}, s.principal: mine}


def check(s: Scene, plan: dict[int, dict[tuple[int, int], PlannedWindow]]) -> None:
    """`assert_breathed` on *plan* with the scene's breath."""
    assert_breathed(door=plan, breaths=[fx.breath(kind=s.kind, span_wholes=s.span)], figurations=s.spans,
                    harmonic_grid=fx.GRIDS[s.kind], scoring=fx.SCORING, metre=fx.METRE)
