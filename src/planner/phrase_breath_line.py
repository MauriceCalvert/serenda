"""The ADAPTER families under a phrase breath (stage BR, the BR design's S5, S5.3): the moving peer, the held support
and the leaping bass, each read through the breath's role table AT SOURCE -- G and L see the breath's onsets, its
onset contexts, its filtered candidates and order, and G its veto; never a trim of built output.

`BreathAdapter` is a family's `SpunAdapter` (`planner.spun_line_families`) whose window reads go through the role
table (`realizer.spun_breath.role_table`) as its CALLING family (the family of the span the window lies in):

- `onsets`: the family's own onsets before the breath, then the breath's (`RoleTable.onsets`);
- `onset`: the family's own onset context, re-timed by its role (`spun_breath.breath_onset`);
- `candidates` / `ordered`: the family's own, the leading tone admitted at a comma's last carried onset, each kept to
  the role (`realizer.spun_breath_filter`; an empty filter refuses, L030) -- the same filter on both, so the order
  still ranks every candidate;
- `vetoed`: the breath's role rules (`realizer.spun_breath_veto`), hard;
- `faulted`: the family's own D013 read, then a carried breath note's metric member (`metric_member`) -- warning
  kinds, ranked by G, never refused (2026-10-07); never on a priced (solved) walk.

On a window no breath touches every read is the family's own, unchanged. `breathing` wraps every adapter of a
`families` table; the fixed families (the suspension, the shadow) read the breath in their own window steps.
"""
from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, fields
from fractions import Fraction
from typing import Any

from planner.spun_line_families import FixedStep, SpunAdapter
from realizer.spun_breath import BreathRole, RoleTable, breath_onset, role_table
from realizer.spun_breath_filter import admitting, filtered
from realizer.spun_breath_veto import breath_vetoed, metric_member
from realizer.spun_request import SpunOnset, SpunWindow


@dataclass(frozen=True, eq=False)
class BreathAdapter(SpunAdapter):
    """A family's adapter read through the phrase breath (module docstring); *family* is its name, the role table's
    calling family."""
    family: str

    def roles(self, *, window: SpunWindow) -> RoleTable:
        return role_table(window=window, base=self.onsets_of(window), family=self.family)

    def role_of(self, *, onset: SpunOnset) -> BreathRole | None:
        return self.roles(window=onset.window).roles.get(onset.onset)

    def onsets(self, *, window: SpunWindow) -> tuple[Fraction, ...]:
        return self.roles(window=window).onsets

    def onset(self, *, window: SpunWindow, j: int, onsets: tuple[Fraction, ...]) -> SpunOnset:
        own: SpunOnset = self.onset_at(window, j, onsets)
        return breath_onset(onset=own, role=self.roles(window=window).roles.get(own.onset))

    def candidates(self, *, onset: SpunOnset) -> tuple[int, ...]:
        role: BreathRole | None = self.role_of(onset=onset)
        return self._kept(onset=onset, role=role, positions=self.cands(admitting(onset=onset, role=role)))

    def ordered(self, *, onset: SpunOnset, state: Hashable) -> tuple[int, ...]:
        role: BreathRole | None = self.role_of(onset=onset)
        return self._kept(onset=onset, role=role, positions=self.order(admitting(onset=onset, role=role), state))

    @staticmethod
    def _kept(*, onset: SpunOnset, role: BreathRole | None, positions: Sequence[int]) -> tuple[int, ...]:
        if role is None:
            return tuple(positions)
        return tuple(filtered(window=onset.window, onset=onset.onset, role=role, prev_midi=None, positions=positions))

    def vetoed(self, *, onset: SpunOnset, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        return breath_vetoed(onset=onset, role=self.role_of(onset=onset), picks=picks, pos=pos)

    def faulted(self, *, onset: SpunOnset, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        return super().faulted(onset=onset, picks=picks, pos=pos) or (not self.priced and metric_member(
            onset=onset, role=self.role_of(onset=onset), picks=picks, pos=pos))



def breathing(*, table: Mapping[str, SpunAdapter | FixedStep]) -> dict[str, BreathAdapter | FixedStep]:
    """*table* (`spun_line_families.families`) with every adapter read through the phrase breath as its family."""
    return {name: BreathAdapter(**{f.name: getattr(walk, f.name) for f in fields(walk)}, family=name)
            if isinstance(walk, SpunAdapter) else walk for name, walk in table.items()}
