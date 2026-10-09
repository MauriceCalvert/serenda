"""The CLOSE ORDER (docs/Tier3_Design/nvoice_parts.md S9.1 S02/A37, S48; the parts core's K6): the order a close's
lines map onto a piece's parts, top line first -- each body's parts in the body's own order, the bodies by their
first part (the interim across bodies until W plans the gather seats), the foundation last. A retrieved final's line
k sounds in the k-th seated part of this order and seats in its compass: the draw's seat filter
(`FinalCadenceRequest.compasses`) and the render (`cadence.cadence_gesture_render.render_retrieved`) read the ONE
order (L017). The loader keeps the foundation the formation's last part (`common.formation_rules`), so the last
compass is the foundation's (`cadence.final_seat.floored_compasses` floors it)."""
from common.domain import Scoring
from common.domain_formation import Formation
from playability.playability_reach_model import InstrumentReach


def close_order(formation: Formation) -> tuple[int, ...]:
    """*formation*'s parts in close order: each body's order, the bodies by their first part, the foundation last."""
    bodies = sorted(formation.bodies, key=lambda b: min(formation.index(name) for name in b.order))
    foundation: int = formation.foundation()
    ordered: list[int] = [formation.index(name) for body in bodies for name in body.order]
    return tuple(p for p in ordered if p != foundation) + (foundation,)


def close_parts(*, scoring: Scoring) -> tuple[int, ...]:
    """The parts *scoring* seats, in close order (a placeholder part it does not seat is skipped)."""
    assert scoring.formation is not None, (
        "a close's lines map onto the piece's parts in close order, but this scoring carries no formation; score "
        "the piece from its formation binding (driver_scoring.scoring_from_formation)")
    return tuple(p for p in close_order(scoring.formation) if p in scoring.assignments)


def close_body_reach(*, scoring: Scoring) -> InstrumentReach | None:
    """The hands of the ONE player who carries every seated close part -- the body of the formation that states a
    hand span and seats them all (keyboard_3, keyboard_4_hands), at that span over the whole keyboard -- else None.
    Its close keeps Bach's keyboard spacing as one body and is drawn only where these hands hold it (toccata.md S6g,
    S6g.1); separate players seat each line in its own compass."""
    from playability.playability_hand_reach import reach_bodies  # function-level: playability imports common
    parts: set[int] = set(close_parts(scoring=scoring))
    return next((body.reach for body in reach_bodies(scoring) if parts <= set(body.voices)), None)


def close_one_body(*, scoring: Scoring) -> bool:
    """Whether the close is drawn and seated as ONE body, Bach's own spacing (the `keyboard_voices` row): one player's
    hand-spanned body carries every seated part (`close_body_reach`, its hands then also hold it), or the formation
    states its parts sound on one keyboard (`Formation.close_one_body`: the woven fugue's four players on one
    harpsichord, toccata_implement.md S4h.3) -- and then every seated part rides one instrument."""
    if close_body_reach(scoring=scoring) is not None:
        return True
    if not scoring.formation.close_one_body:
        return False
    stems: set[str] = {scoring.assignments[p].stem for p in close_parts(scoring=scoring)}
    assert len(stems) == 1, (
        f"formation {scoring.formation.name!r} states close_one_body (its parts sound on one keyboard), but this "
        f"scoring seats its close on {sorted(stems)}: bind every part to the one keyboard instrument, or bind a "
        f"formation that does not state it")
    return True


def close_compasses(*, scoring: Scoring) -> tuple[tuple[int, int], ...]:
    """The seated parts' compasses in close order, as the CHECKER gates on them: `Scoring.voice_compass()`, the
    per-BODY range (a keyboard's two hands union into the one instrument they share), the bound a `range` fault is
    measured against -- the per-hand sounding range is the narrower musical seat."""
    compass: dict[int, tuple[int, int]] = scoring.voice_compass()
    return tuple(compass[part] for part in close_parts(scoring=scoring))
