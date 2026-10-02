"""The YIELD hand-off on a new formation (stage KB3.3, `output/nvoice_parts/kb3/design_kb33.md`, his ruling (a) by the
summary session's delegation, 2026-10-02 night; nvoice_parts.md S4.3).

`yield` = the outgoing part A is held (<= 1 onset) through the incoming turn B's first bar. The texture plan
GUARANTEES it where the texture can hold A, and plans the rest unmarked and counted ("every hand-off the texture can
hold is marked"):
- A sits as the incoming first span's SECONDARY: it keeps its drawn role and material for the span and takes
  `first_bar_hold` -- the hold is ONE bar's, the role the span's (fill 3, KB3.8, realises both);
- A is its PRINCIPAL and the span's family can hold (a dialogue peer, a held or suspension principal, a pedal whose
  first bar's holder is a drone): the principal keeps its role and material and takes `first_bar_hold`;
- otherwise (a walk pedal, a parallel shadow, a leaping bass, a co-run on which A runs on, or A RESTING -- a solo
  turn seats every non-runner T): unmarked.

`seat_yield` writes the seat fact right after `plan_texture`; `mark_yield` writes the mark from it, beside
`stamp_echo`; `held_handoffs` checks every holdable hand-off carries both and returns the unmarked ones for the census.
Fill 3 (KB3.8) realises a secondary's hold and fill 2 a principal's; until then the render refuses a sounding
secondary.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain_texture_preset import HandoffPolicy
from planner.echo_stamp import stamp_echo
from realizer.realize_companion_draw import HOLDER_DRONE
from tracer import Tracer
from common.constants import (FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PEDAL,
                              FIGURE_FAMILY_SUSPENSION)
from common.constants_texture import HANDOFF_MARK_YIELD, SEAT_CLASS_PRINCIPAL, SEAT_CLASS_SECONDARY, SEAT_ROLE_TACET
from common.domain import FigurationSpec
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from common.domain_span_texture import SeatRole, SpanTexture

# The principal families whose first bar can hold one note (design S"Design (a)"); a pedal holds only on a drone.
_HOLDING_FAMILIES: frozenset[str] = frozenset({FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_SUSPENSION})


def owner_changes(owners: OwnerSchedule) -> list[tuple[OwnerTurn, int]]:
    """(the incoming turn, the outgoing part A) for every owner change."""
    turns = owners.turns
    return [(t, turns[i - 1].owner) for i, t in enumerate(turns) if i and t.owner != turns[i - 1].owner]


def _holds(texture: SpanTexture, outgoing: int) -> SeatRole | None:
    """A's seat in *texture* if the texture can hold A through its first bar, held; else None."""
    seat = next(s for s in texture.seats if s.part == outgoing)
    if seat.role == SEAT_ROLE_TACET:
        return None
    if seat.klass == SEAT_CLASS_SECONDARY:
        return replace(seat, first_bar_hold=True)
    if seat.klass != SEAT_CLASS_PRINCIPAL:
        return None
    family = texture.principal_family
    if family in _HOLDING_FAMILIES or (family == FIGURE_FAMILY_PEDAL and texture.holder_by_bar[0] == HOLDER_DRONE):
        return replace(seat, first_bar_hold=True)
    return None


def seat_yield(*, figurations: list[FigurationSpec], owners: OwnerSchedule) -> list[FigurationSpec]:
    """*figurations* with the outgoing part held in each holdable hand-off's incoming first span."""
    first: dict[int, int] = {t.start: a for t, a in owner_changes(owners)}
    out: list[FigurationSpec] = []
    for spec in figurations:
        texture = spec.texture
        assert texture is not None, f"seat_yield runs after plan_texture; the span at bar {spec.start_bar} has none"
        held = _holds(texture, first[spec.start_bar]) if spec.start_bar in first else None
        out.append(spec if held is None else replace(spec, texture=replace(texture, seats=tuple(
            held if s.part == held.part else s for s in texture.seats))))
    return out


def _held(figurations: list[FigurationSpec], turn: OwnerTurn, outgoing: int) -> bool:
    span = next((f for f in figurations if f.start_bar == turn.start), None)
    assert span is not None and span.texture is not None, (
        f"the turn at bar {turn.start} opens no planned span: a turn starts where a span starts")
    return any(s.part == outgoing and s.first_bar_hold for s in span.texture.seats)


def mark_yield(*, owners: OwnerSchedule, figurations: list[FigurationSpec]) -> OwnerSchedule:
    """*owners* with `yield` on every hand-off whose incoming first span holds the outgoing part (the seat fact)."""
    held = {t.start for t, a in owner_changes(owners) if _held(figurations, t, a)}
    return replace(owners, turns=tuple(replace(t, mark=t.mark | {HANDOFF_MARK_YIELD}) if t.start in held else t
                                       for t in owners.turns))


def held_handoffs(*, owners: OwnerSchedule, figurations: list[FigurationSpec]) -> tuple[int, ...]:
    """The plan check on a formation whose yield is hard: every hand-off whose texture CAN hold its outgoing part is
    held (the seat fact) and marked; returns the start bars of the hand-offs the texture cannot hold (unmarked, the
    census's count)."""
    unmarked: list[int] = []
    for turn, outgoing in owner_changes(owners):
        span = next((f for f in figurations if f.start_bar == turn.start), None)
        assert span is not None and span.texture is not None, (
            f"the turn at bar {turn.start} opens no planned span: a turn starts where a span starts")
        holdable = _holds(span.texture, outgoing) is not None
        held = _held(figurations, turn, outgoing)
        assert holdable == held == (HANDOFF_MARK_YIELD in turn.mark), (
            f"the hand-off v{outgoing} -> v{turn.owner} at bar {turn.start}: holdable {holdable}, held {held}, marked "
            f"{HANDOFF_MARK_YIELD in turn.mark} -- seat_yield and mark_yield run on every plan whose yield is hard, "
            f"after plan_texture, and every holdable hand-off is held and marked (S4.3, his ruling (a))")
        if not holdable:
            unmarked.append(turn.start)
    return tuple(unmarked)


def seat_handoffs(*, figurations: list[FigurationSpec], owners: OwnerSchedule,
                  policy: HandoffPolicy) -> list[FigurationSpec]:
    """The seat facts the preset's hard marks need, right after `plan_texture` (a report-only policy seats none)."""
    return seat_yield(figurations=figurations, owners=owners) if policy.hard(HANDOFF_MARK_YIELD) else figurations


def mark_handoffs(*, owners: OwnerSchedule, figurations: list[FigurationSpec], policy: HandoffPolicy,
                  bar_length: Fraction, tracer: Tracer) -> OwnerSchedule:
    """Every mark of the preset's palette on *owners*: `echo` by cell identity (reported, `stamp_echo`), `yield` off
    the seat facts where it is hard, then the hard check (`held_handoffs`), its unmarked count TRACED for the census
    (D003). Run after fill 1."""
    owners = stamp_echo(owners=owners, figurations=figurations, palette=policy.palette, bar_length=bar_length)
    if not policy.hard(HANDOFF_MARK_YIELD):
        return owners
    owners = mark_yield(owners=owners, figurations=figurations)
    unmarked = held_handoffs(owners=owners, figurations=figurations)
    changes = len(owner_changes(owners))
    tracer.trace_decision(f"L2 Hand-offs: {changes - len(unmarked)} of {changes} held (yield); unmarked -- the texture "
                          f"cannot hold the outgoing part -- at bars {list(unmarked)}")
    return owners
