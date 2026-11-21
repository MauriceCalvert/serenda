"""Verify a planned ground before scoping the literal-repeat scan."""

from checker.piece_checker_faults import PieceFault
from common.domain_ground import PlannedGround
from common.domain_note import Note


def check_ground(*, ground: PlannedGround | None, notes: list[Note]) -> list[PieceFault]:
    if ground is None:
        return []
    sounded = [n for n in notes if n.voice == ground.voice and ground.overlaps(n.onset, n.duration)]
    actual = sorted((n.onset, n.duration, n.pitch) for n in sounded)
    if tuple(actual) == ground.events() and not any(n.ornament or n.grip for n in sounded):
        return []
    return [PieceFault(kind="ground_mismatch", onset=ground.start, voices=(ground.voice,),
                       detail="the reserved ground differs in attack, duration, pitch or articulation from its plan")]
