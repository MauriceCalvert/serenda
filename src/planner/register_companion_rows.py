"""The ROWS of a joint secondary node (stage KB3.8a.2, `output/nvoice_parts/kb3/design_kb38a_rev.md` revision c;
`prelude_voices_s2_plan.md` S2.12, `prelude_voices.md` S4.5 "admissible"), re-keyed by PART: one chord window's
`admissible` hook over the principal's seat and the secondary's member seat m.

  apex_supremacy    the frame's apex rule at the secondary's voice;
  companion_runner  R7(b), an `order_pairs()` row: a secondary ADJACENT to the runner in the body's order sits on its
                    side of the runner's LANE in this window -- the runner's planned notes on the line-plan door
                    (`support_seat.planned_runner_lane`) -- by the pair's re-derived floor (`RegisterFrame.pair_floors`):
                    below, lane_lo - m >= floor; above, m - lane_hi >= floor. Not adjacent: no row (the principal
                    between them carries A1, and `a2` holds the secondary to it);
  a2                an `order_pairs()` row: a secondary ADJACENT to the principal sits on its side of the principal's
                    SOUNDING seat by A2 (`RegisterFrame.companion_floor` of the runner -- outer whenever the two
                    companions are adjacent);
  a4                (`planner.register_companion_alloc`) holdability, when every part is on one body;
  a3                (`planner.register_companion_alloc`) pitch-class allocation, wrapped around the rows above.

The principal's SOUNDING seat is its node seat at w=0 and, at w>=1, the seat fill 2 derives from it
(`register_later_windows.derived_principal_seat`, A007) -- computed when a row reads it, never at build time, so a
window the principal cannot clear is the w=0 node's named L030 first. Each failed row is named `<row> v{part} bar
{b} w{w}`, so the solver's empty-node refusal lists which. Pure; no RNG.
"""
from collections.abc import Callable, Mapping


from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain import FigurationSpec, Scoring
from common.domain_register import RegisterFrame
from register.span_frame import texture_of
from register.support_seat import planned_runner_lane

Hook = Callable[[Mapping[int, int]], tuple[str, ...]]
Sounding = Callable[[int], int]      # the principal's node seat -> its sounding seat in this window


def companion_rows(*, spec: FigurationSpec, part: int, bar: int, w: int, frame: RegisterFrame, scoring: Scoring,
                   sounding: Sounding) -> Hook:
    """The apex, companion_runner and a2 rows of the secondary *part* in chord window *w* of *bar* (docstring)."""
    texture = texture_of(spec=spec)
    runner, principal = texture.runner, texture.principal
    order = _order_pairs(scoring=scoring)
    tag = f"v{part} bar {bar} w{w}"
    runner_row = _runner_row(spec=spec, part=part, bar=bar, w=w, frame=frame, scoring=scoring) if frozenset(
        (runner, part)) in order else None
    a2_floor = _a2_floor(frame=frame, runner=runner) if frozenset((principal, part)) in order else None
    above_principal = _side(scoring=scoring, of=part, against=principal) == SIDE_ABOVE

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        m = seats[part]
        rows = [f"apex_supremacy {tag}"] if frame.breaks_apex(voice=part, bar=bar, hi=m) else []
        rows += [f"companion_runner {tag}"] if runner_row is not None and not runner_row(m) else []
        gap = (m - sounding(seats[principal])) if above_principal else (sounding(seats[principal]) - m)
        return tuple(rows + ([f"a2 {tag}"] if a2_floor is not None and gap < a2_floor else []))
    return failed


def _runner_row(*, spec: FigurationSpec, part: int, bar: int, w: int, frame: RegisterFrame,
                scoring: Scoring) -> Callable[[int], bool]:
    """R7(b) on this window: whether member m clears the runner's lane by the pair's floor on its own side."""
    runner = texture_of(spec=spec).runner
    assert (runner, part) in frame.pair_floors, (
        f"companion_runner: parts {runner} (runner) and {part} are an order pair but the frame floors no such pair "
        f"({sorted(frame.pair_floors)}) -- a frame drawn from a 3-row artefact floors every order pair "
        f"(planner.register_companion_floors)")
    floor = frame.pair_floors[(runner, part)]
    lo, hi = planned_runner_lane(spec=spec, bar=bar, w=w)
    below = _side(scoring=scoring, of=part, against=runner) == SIDE_BELOW
    return (lambda m: lo - m >= floor) if below else (lambda m: m - hi >= floor)


def _a2_floor(*, frame: RegisterFrame, runner: int) -> float:
    assert runner in frame.companion_floor, (
        f"a2: the companions are adjacent, so runner v{runner} is an outer part, but the frame states A2 only for "
        f"{sorted(frame.companion_floor)} (planner.register_companion_floors)")
    return frame.companion_floor[runner]


def _order_pairs(*, scoring: Scoring) -> frozenset[frozenset[int]]:
    assert scoring.formation is not None, "companion rows: the order pairs are the formation's; the scoring has none"
    return frozenset(frozenset(pair) for pair in scoring.formation.order_pairs())


def _side(*, scoring: Scoring, of: int, against: int) -> str:
    assert scoring.formation is not None, "companion rows: a side is the formation's; the scoring has none"
    return scoring.formation.partner_side(against, of)


