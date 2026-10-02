"""One spun bar's planned figure ENTRY (docs/Tier3_Design/praeludium_figure_entry.md): the chord member its figure
opens on and the whole octaves its figure seat moves from the register trajectory's root.

Planned by fill 1 of the line plan (the carry, `planner.spun_runner_carry`; the programme is LINE's b0,
`planner.spun_runner_line.approved_line`) for a
texture whose preset declares `figure_entry: voice_led`, and recorded on that bar's runner window
(`common.domain_line_plan.RunnerPlan`: its opening member and shift) for the FIGURE alone: the second voice's seat
stays the trajectory's. A bar the plan does not name opens as every other genre's does.
"""
from dataclasses import dataclass

# The members an entry may open on, as diatonic offsets over the seated root: the third and the fifth. Never the
# root: a figure above its bass opening on the root doubles the downbeat root at the octave
# (`realizer.spun_cell._UPPER_FIGURE_OPENING`'s reason).
FIGURE_ENTRY_MEMBERS: tuple[int, ...] = (2, 4)
# The octave shifts an entry may take, in whole octaves; the planner admits one only where the shifted root is a
# compass seat within `REGISTER_LEASH` of the bar's register home (`planner.figure_register_trajectory.
# admitted_shifts`).
FIGURE_ENTRY_SHIFTS: tuple[int, ...] = (-1, 0, 1)


@dataclass(frozen=True)
class FigureEntry:
    member: int     # diatonic offset over the seated root the bar's figure opens on (FIGURE_ENTRY_MEMBERS)
    shift: int      # whole octaves the figure's seat moves from the trajectory's root (FIGURE_ENTRY_SHIFTS)

    def __post_init__(self) -> None:
        assert self.member in FIGURE_ENTRY_MEMBERS and self.shift in FIGURE_ENTRY_SHIFTS, (
            f"figure entry (member {self.member}, shift {self.shift}) is outside members {FIGURE_ENTRY_MEMBERS} "
            f"and shifts {FIGURE_ENTRY_SHIFTS}: the entry plan chooses among those alone")
