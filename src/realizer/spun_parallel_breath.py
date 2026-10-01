"""The parallel SHADOW's reads of a phrase breath (stage BR, the BR design's S5.4), inside its own window step
(`realizer.spun_parallel.spin_bar_parallel`), at source -- never a trim of its built output.

Its onsets are the breath's role table over its struck notes (the shadow the CALLING family). Over P it partners the
runner's slowed approach as today, the locked sixth of each struck note. At a breath role -- a hold or a landing -- it
takes the role's member at its OWN seat (the window's planned support seat), the root or the third, never the locked
sixth and never the pitch it just played (`shadow_seat`; L025: the seat's own octave first, the one below and the one
above only past the pitch just played). Refused (L030) where that note is out of compass or across the figure, and
where the shadow is asked to CARRY the approach rhythm: it has no ranking and no figure to shadow over a held note
(measured 0 in Q1, both).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_CARRY, BREATH_SHADOW_SEAT_OCTAVES
from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL
from realizer.spun_breath import BreathRole, RoleTable, breath_onset, role_table
from realizer.spun_breath_filter import filtered
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import on_own_side, spun_onset


def shadow_roles(*, window: SpunWindow, base: Sequence[Fraction]) -> RoleTable:
    """The shadow's onsets in *window* under its breath (*base*: its struck notes' onsets), and their roles."""
    return role_table(window=window, base=base, family=FIGURE_FAMILY_PARALLEL)


def shadow_breath_onset(*, window: SpunWindow, j: int, onsets: Sequence[Fraction], role: BreathRole) -> SpunOnset:
    """Onset *j*'s context at a breath role: it sounds to the role's end, a hold or a landing strong."""
    return breath_onset(onset=spun_onset(window=window, j=j, onsets=onsets, end=role.end), role=role)


def shadow_seat(*, onset: SpunOnset, role: BreathRole, prev_pos: int | None) -> int:
    """The shadow's note at a breath role: the role's member at its own seat (module docstring)."""
    window, seat = onset.window, onset.window.seat
    assert role.kind != BREATH_ROLE_CARRY, (
        f"window {window.key} onset {onset.onset}: the parallel shadow v{window.part} is asked to carry the phrase "
        f"breath's approach rhythm, but it has no ranking and no figure to shadow over a held note. The breath's "
        f"carrier must be a family that moves (the peer), or the phrase end is unsuitable: re-plan the breath "
        f"(BR design S5.4, L030)")
    pool: list[int] = [seat.base_pos + d + DIATONIC_DEGREE_COUNT * k
                       for d in range(DIATONIC_DEGREE_COUNT) for k in BREATH_SHADOW_SEAT_OCTAVES]
    pos: int = filtered(window=window, onset=onset.onset, role=role, positions=pool, prev_pos=prev_pos)[0]
    midi: int = seat.pos_midi(pos)
    assert seat.compass[0] <= midi <= seat.compass[1] and on_own_side(
        midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above), (
        f"window {window.key} onset {onset.onset}: the parallel shadow v{window.part}'s {role.kind} at its own seat "
        f"sounds {midi}, outside its compass {seat.compass} or across the figure (clear {window.clear_midi}): re-seat "
        f"the window's support seat, or the phrase end is unsuitable for this texture (BR design S5.4, L030)")
    return pos
