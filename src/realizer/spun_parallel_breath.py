"""The parallel SHADOW's reads of a phrase breath (stage BR, the BR design's S5.4), inside its own window step
(`realizer.spun_parallel.spin_bar_parallel`), at source -- never a trim of its built output.

Its onsets are the breath's role table over its struck notes (the shadow the CALLING family). Over P it partners the
runner's slowed approach as today, the locked sixth of each struck note. At a breath role -- a hold or a landing -- it
takes the role's member at its OWN seat (the window's planned support seat), the root or the third, never the locked
sixth and never another octave (`shadow_seat`; L025: the register plan owns the octave, the member may be chosen
among the seat's own, an octave never). Refused (L030) where that note is out of compass or across the figure, where
the landing at its own seat would re-strike the pitch the shadow just played, and where the shadow is asked to CARRY
the approach rhythm: it has no ranking and no figure to shadow over a held note (measured 0 in Q1, each).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_LAND
from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL
from realizer.spun_breath import BreathRole, RoleTable, breath_onset, role_table
from realizer.spun_breath_filter import filtered, just_played
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import on_own_side, spun_onset


def shadow_roles(*, window: SpunWindow, base: Sequence[Fraction]) -> RoleTable:
    """The shadow's onsets in *window* under its breath (*base*: its struck notes' onsets), and their roles."""
    return role_table(window=window, base=base, family=FIGURE_FAMILY_PARALLEL)


def shadow_breath_onset(*, window: SpunWindow, j: int, onsets: Sequence[Fraction], role: BreathRole) -> SpunOnset:
    """Onset *j*'s context at a breath role: it sounds to the role's end, a hold or a landing strong."""
    return breath_onset(onset=spun_onset(window=window, j=j, onsets=onsets, end=role.end), role=role)


def shadow_seat(*, onset: SpunOnset, role: BreathRole, prev_pos: int | None) -> int:
    """The shadow's note at a breath role: the role's member at its own seat, in the seat's own octave (module
    docstring)."""
    window, seat = onset.window, onset.window.seat
    assert role.kind != BREATH_ROLE_CARRY, (
        f"window {window.key} onset {onset.onset}: the parallel shadow v{window.part} is asked to carry the phrase "
        f"breath's approach rhythm, but it has no ranking and no figure to shadow over a held note. The breath's "
        f"carrier must be a family that moves (the peer), or the phrase end is unsuitable: re-plan the breath "
        f"(BR design S5.4, L030)")
    own: list[int] = filtered(window=window, onset=onset.onset, role=role, prev_midi=None,
                              positions=[seat.base_pos + d for d in range(DIATONIC_DEGREE_COUNT)])
    played: int | None = just_played(window=window, prev_pos=prev_pos)
    fresh: list[int] = [p for p in own if role.kind != BREATH_ROLE_LAND or seat.pos_midi(p) != played]
    assert fresh, (
        f"window {window.key} onset {onset.onset}: the parallel shadow v{window.part}'s landing at its own seat "
        f"({[seat.pos_midi(p) for p in own]}) is the pitch it just played ({played}), and a landing never re-strikes; "
        f"no other octave may stand in (L025). Re-seat the window's support seat so its own root or third differs "
        f"from the shadow's last note, or the phrase end is unsuitable for this texture (BR design S5.4, L030)")
    midi: int = seat.pos_midi(fresh[0])
    assert seat.compass[0] <= midi <= seat.compass[1] and on_own_side(
        midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above), (
        f"window {window.key} onset {onset.onset}: the parallel shadow v{window.part}'s {role.kind} at its own seat "
        f"sounds {midi}, outside its compass {seat.compass} or across the figure (clear {window.clear_midi}): re-seat "
        f"the window's support seat, or the phrase end is unsuitable for this texture (BR design S5.4, L030)")
    return fresh[0]
