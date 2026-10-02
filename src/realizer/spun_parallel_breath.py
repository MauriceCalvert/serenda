"""The parallel SHADOW's reads of a phrase breath (stage BR, the BR design's S5.4), inside its own window step
(`realizer.spun_parallel.spin_bar_parallel`), at source -- never a trim of its built output.

Its onsets are the breath's role table over its struck notes (the shadow the CALLING family). Over P it partners the
runner's slowed approach as today, the locked sixth of each struck note. At a breath role -- a hold or a landing -- it
takes the role's member at its OWN seat (the window's planned support seat), the root or the third, never the locked
sixth and never another octave (`shadow_seat`; L025: the register plan owns the octave, the member may be chosen
among the seat's own, an octave never). Refused (L030) where that note is out of compass or across the figure, where
the landing at its own seat would re-strike the pitch the shadow just played, and where the shadow is asked to CARRY
the approach rhythm: it has no ranking and no figure to shadow over a held note (measured 0 in Q1, each). The
selection is every fixed family's (`realizer.spun_seat_member.seat_member`, generalised at A3b for the co-runner).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from realizer.spun_breath import BreathRole, RoleTable, breath_onset, role_table
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_seat_member import seat_member
from realizer.spun_vertical import spun_onset


def shadow_roles(*, window: SpunWindow, base: Sequence[Fraction]) -> RoleTable:
    """The shadow's onsets in *window* under its breath (*base*: its struck notes' onsets), and their roles."""
    return role_table(window=window, base=base, family=FIGURE_FAMILY_PARALLEL)


def shadow_breath_onset(*, window: SpunWindow, j: int, onsets: Sequence[Fraction], role: BreathRole) -> SpunOnset:
    """Onset *j*'s context at a breath role: it sounds to the role's end, a hold or a landing strong."""
    return breath_onset(onset=spun_onset(window=window, j=j, onsets=onsets, end=role.end), role=role)


def shadow_seat(*, onset: SpunOnset, role: BreathRole, prev_pos: int | None) -> int:
    """The shadow's note at a breath role: the role's member at its own seat, in the seat's own octave (module
    docstring)."""
    return seat_member(onset=onset, role=role, prev_pos=prev_pos, who="the parallel shadow")
