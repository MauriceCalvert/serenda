"""The LANE: one voice's planned seat in one chord window (prelude_voices.md S4.3 WindowLane, S10 C14).

The register plan's per-window seat, stamped where the render reads it: `GaitVariant.lanes`, keyed
voice -> (bar, window index) -> WindowLane, replaced the per-bar `walk_targets`/`walk_window` pair
(register_authority_specs.md S13.7). S1.0 builds the fields RQ15 rules in -- `target`, `lo`, `hi`,
`derived` and `tie_from_previous`; `members` and `quality_owner` join at S2, with their first reader.
Written by `planner.register_lanes`; read by `register.support_seat.support_target` (the seat's aim)
and the moving peer (`realizer.spun_dialogue`, the lane's bounds as a ranked key). Both REQUIRE it: every
spun span is laned since S1.1a (prelude_voices.md S10), when prelude_arch, the last plan-less spinner,
joined the register plan.
"""
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class WindowLane:
    target: int                      # the seat the voice is aimed at (MIDI, seat space)
    lo: int                          # the window's sounding bounds -- the plan's BarWindow
    hi: int
    derived: bool                    # the principal's LATER window of a split bar, derived from its first
    tie_from_previous: bool = False  # a secondary tied into this window (N >= 3; never set at S1.0)

    def __post_init__(self) -> None:
        assert self.lo <= self.hi, f"lane window inverted: [{self.lo}, {self.hi}]"


# The lane door: voice -> (bar, window index) -> lane, stamped on every spun span (S1.1a).
LaneDoor = Mapping[int, Mapping[tuple[int, int], WindowLane]]
