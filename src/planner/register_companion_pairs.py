"""The ORDER PAIRS a secondary forms in one chord window (stage KB3.8b; `prelude_voices_s2_plan.md` S2.12 / S2.13):
the ONE statement the register DP's companion rows (`planner.register_companion_rows`) and the ledger's companion
rows (`planner.register_companion_ledger`) both read, so the ledger proves exactly what the DP admitted (S2.13: "the
companion row and its hook are one predicate").

  companion_runner     the secondary and the runner, where they are a `Formation.order_pairs()` pair: the runner's
                       planned LANE extreme on the secondary's side (its high note when the secondary is above, its
                       low note when below -- `support_seat.planned_runner_lane`) at the pair's R7(b) floor;
  companion_companion  the secondary and the principal, where they are an order pair, at A2 (the runner's
                       `RegisterFrame.companion_floor`; the companions are adjacent only under an outer runner).

Each pair holds when its upper value less its lower value reaches the floor. The sides are the formation's, and a
side it leaves undecided (a cross-body `free`, T1) is refused here, never read as one side or the other. A floor is a
mined p10 of a gap, never negative (a negative floor would let the ledger's crossing check refuse what a pair admits).
Pure; no RNG.
"""
from dataclasses import dataclass

from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain import FigurationSpec, Scoring
from common.domain_register import RegisterFrame
from common.domain_register_ledger import PAIR_CLASS_COMPANION_COMPANION, PAIR_CLASS_COMPANION_RUNNER
from register.span_frame import texture_of
from register.support_seat import planned_runner_lane


@dataclass(frozen=True)
class CompanionPair:
    klass: str                # PAIR_CLASS_COMPANION_RUNNER | PAIR_CLASS_COMPANION_COMPANION
    upper: int                # the pair's parts, in body order
    lower: int
    other: int                # the secondary's partner: the runner (anchored) or the principal
    anchor: int | None        # companion_runner: the runner's lane extreme on the secondary's side; else None
    floor: float

    def holds(self, *, upper_value: float, lower_value: float) -> bool:
        return upper_value - lower_value >= self.floor


def companion_pairs(*, spec: FigurationSpec, part: int, bar: int, w: int, frame: RegisterFrame,
                    scoring: Scoring) -> tuple[CompanionPair, ...]:
    """The order pairs secondary *part* forms in chord window *w* of *bar* (module docstring)."""
    assert scoring.formation is not None, "companion pairs: the order pairs are the formation's; the scoring has none"
    texture = texture_of(spec=spec)
    runner, principal = texture.runner, texture.principal
    order = {frozenset(pair) for pair in scoring.formation.order_pairs()}
    out: list[CompanionPair] = []
    if frozenset((runner, part)) in order:
        assert (runner, part) in frame.pair_floors, (
            f"companion pairs: parts {runner} (runner) and {part} are an order pair the frame floors not "
            f"({sorted(frame.pair_floors)}) -- a 3-row frame floors every order pair (planner.register_companion_floors)")
        above = _above(scoring=scoring, part=part, against=runner)
        lo, hi = planned_runner_lane(spec=spec, bar=bar, w=w)
        out.append(_pair(klass=PAIR_CLASS_COMPANION_RUNNER, part=part, other=runner, above=above,
                         anchor=hi if above else lo, floor=frame.pair_floors[(runner, part)]))
    if frozenset((principal, part)) in order:
        assert runner in frame.companion_floor, (
            f"companion pairs: the companions are adjacent, so runner v{runner} is an outer part, but the frame states "
            f"A2 only for {sorted(frame.companion_floor)} (planner.register_companion_floors)")
        out.append(_pair(klass=PAIR_CLASS_COMPANION_COMPANION, part=part, other=principal,
                         above=_above(scoring=scoring, part=part, against=principal), anchor=None,
                         floor=frame.companion_floor[runner]))
    return tuple(out)


def _pair(*, klass: str, part: int, other: int, above: bool, anchor: int | None, floor: float) -> CompanionPair:
    assert floor >= 0.0, f"companion pairs: {klass} floor {floor} is negative -- a mined gap floor is never below 0"
    upper, lower = (part, other) if above else (other, part)
    return CompanionPair(klass=klass, upper=upper, lower=lower, other=other, anchor=anchor, floor=floor)


def _above(*, scoring: Scoring, part: int, against: int) -> bool:
    assert scoring.formation is not None
    side = scoring.formation.partner_side(against, part)
    assert side in (SIDE_ABOVE, SIDE_BELOW), (
        f"companion pairs: formation {scoring.formation.name!r} leaves part {part}'s side against part {against} "
        f"{side!r} -- a side T1 has not decided is never read as either")
    return side == SIDE_ABOVE
