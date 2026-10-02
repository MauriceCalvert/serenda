"""A FIXED family's note at a phrase breath's hold or landing (stage BR, the BR design's S5.4; generalised at stage
A3b, `output/nvoice_parts/a3b/design.md` S4.1, critique 1's M5): the role's member at the family's OWN planned seat --
the window's support seat, root or third -- in the seat's own octave, never another (L025: the register plan owns the
octave, the member may be chosen among the seat's own, an octave never).

One selection for every family that has no ranking to carry a breath's approach rhythm over a held note -- the parallel
shadow (`spun_parallel_breath.shadow_seat`) -- each naming itself as *who*. The co-runner's breath rows are BR's over
its solved adapter since A3b.2.
Refused (L030) where the family is asked to CARRY, where the landing at its own seat would re-strike the pitch it just
played, and where the note is out of compass or across the figure.
"""
from __future__ import annotations

from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_LAND
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from realizer.spun_breath import BreathRole
from realizer.spun_breath_filter import filtered, just_played
from realizer.spun_request import SpunOnset
from realizer.spun_vertical import on_own_side


def seat_member(*, onset: SpunOnset, role: BreathRole, prev_pos: int | None, who: str) -> int:
    """*who*'s position at a breath *role*: the role's member at its own seat, in the seat's own octave (module
    docstring); *prev_pos* is its last position (the re-strike veto's)."""
    window, seat = onset.window, onset.window.seat
    tag: str = f"window {window.key} onset {onset.onset}: {who} v{window.part}"
    assert role.kind != BREATH_ROLE_CARRY, (
        f"{tag} is asked to carry the phrase breath's approach rhythm, but it has no ranking to carry it over a held "
        f"note. The breath's carrier must be a family that moves (the peer), or the phrase end is unsuitable: re-plan "
        f"the breath (BR design S5.4, L030)")
    own: list[int] = filtered(window=window, onset=onset.onset, role=role, prev_midi=None,
                              positions=[seat.base_pos + d for d in range(DIATONIC_DEGREE_COUNT)])
    played: int | None = just_played(window=window, prev_pos=prev_pos)
    fresh: list[int] = seat_members(onset=onset, role=role, prev_pos=prev_pos)
    assert fresh, (
        f"{tag}'s landing at its own seat ({[seat.pos_midi(p) for p in own]}) is the pitch it just played ({played}), "
        f"and a landing never re-strikes; no other octave may stand in (L025). Re-seat the window's support seat so its "
        f"own root or third differs from its last note, or the phrase end is unsuitable for this texture (L030)")
    midi: int = seat.pos_midi(fresh[0])
    assert seat.compass[0] <= midi <= seat.compass[1] and on_own_side(
        midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above), (
        f"{tag}'s {role.kind} at its own seat sounds {midi}, outside its compass {seat.compass} or across the figure "
        f"(clear {window.clear_midi}): re-seat the window's support seat, or the phrase end is unsuitable (L030)")
    return fresh[0]


def seat_members(*, onset: SpunOnset, role: BreathRole, prev_pos: int | None) -> list[int]:
    """The role's members at the onset's own seat a landing may take: never the pitch just played (the re-strike
    veto). Empty is `seat_member`'s refusal; `realizer.spun_parallel_probe` asks it without refusing."""
    window, seat = onset.window, onset.window.seat
    own: list[int] = filtered(window=window, onset=onset.onset, role=role, prev_midi=None,
                              positions=[seat.base_pos + d for d in range(DIATONIC_DEGREE_COUNT)])
    played: int | None = just_played(window=window, prev_pos=prev_pos)
    return [p for p in own if role.kind != BREATH_ROLE_LAND or seat.pos_midi(p) != played]
