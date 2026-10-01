"""The SUSPENSION's reads of a phrase breath (stage BR, the BR design's S5.4), inside its own window step
(`realizer.spun_suspension.spin_bar_suspension`), at source -- never a trim of its built output.

Its strikes are the breath's role table over its own (`window_strikes`, the suspension the CALLING family): a held
family, it lands on its OWN last strike in W at or before the landing and holds it to the release, and at a comma
it holds or carries as the role table says. It never leans at a hold, a carry or a landing onset (so it never
suspends across the landing), and its ranked positions there are kept to the role, never the pitch just played
(its threaded position, else its seed) and, as the upper part, a step from it into its landing.
"""
from __future__ import annotations

from collections.abc import Sequence

from common.constants_figuration import FIGURE_FAMILY_SUSPENSION
from realizer.spun_breath import BreathRole, RoleTable, breath_onset, role_table
from realizer.spun_breath_filter import filtered, just_played
from realizer.spun_request import SpunOnset, SpunWindow, window_strikes
from realizer.spun_vertical import sustained_onset


def suspension_roles(*, window: SpunWindow) -> RoleTable:
    """The suspension's strikes in *window* under its breath, and their roles."""
    return role_table(window=window, base=window_strikes(window), family=FIGURE_FAMILY_SUSPENSION)


def suspension_onset(*, table: RoleTable, window: SpunWindow, j: int) -> tuple[SpunOnset, BreathRole | None]:
    """Strike *j*'s onset context, sustained to the next strike and re-timed by its role, with the role."""
    role: BreathRole | None = table.roles.get(table.onsets[j])
    return breath_onset(onset=sustained_onset(window, j, table.onsets), role=role), role


def suspension_positions(*, onset: SpunOnset, role: BreathRole | None, ranked: Sequence[int],
                         prev_pos: int | None) -> list[int]:
    """The suspension's *ranked* positions at a strike, kept to its role there: at its landing never the pitch it just
    played (its threaded *prev_pos*, else its seed) and, as the upper part, a step from it -- a held family steps into
    its own last strike (the BR design's S7.2), refused (L030) where none of its positions does."""
    if role is None:
        return list(ranked)
    return filtered(window=onset.window, onset=onset.onset, role=role, positions=ranked,
                    prev_midi=just_played(window=onset.window, prev_pos=prev_pos))
