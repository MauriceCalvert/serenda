"""The LINE PROFILE of a solved second-voice family (stage A3b.2, `output/nvoice_parts/a3b/design.md` revision 4.1 F2):
what the exact solve (`planner.spun_line_problem`, `spun_line_tiers`, `spun_line_moves`) reads per family, in place
of the one `bass` flag M1w branched on.

| field | the peer | the drawn bass | the co-run |
|---|---|---|---|
| `pinned` -- a pinned onset's note | `pinned_pick` (the plan's root) | `bass_pinned` | the bar's root at the seat |
| `drawn` -- each onset's contour move | none | its Bach model's (`drawn_move`) | its derivation's |
| `max_step` -- the `leap` cost's cap | a sixth | an octave | a sixth |
| `tritone_change` / `tritone_every` / `tritone_seam` | yes / no / yes | no / no / no | no / yes / yes |
| `floor` / `lane` | no / yes | yes / no | no / no (its band is the register's reach) |
| `attack` | no | no | yes |
| `rocks` -- a rock state, the `seesaw` term | yes (since the weighted sum: Bob's churn) | yes | no |
| `above_apex` -- the `apex` term | the planned apex of an UPPER part | never | never |
| `exits` -- a `d013` across the turn's EXIT seam | never | never | into the following shadow (`exit_parallel`) |
| `binder` -- the walk's order once solved | `solved_order` | `bass_order` | `corun_order` |

The peer's and the drawn bass's rows restate M1w's two branches exactly, so every solve they make is unchanged.
Every family's candidates are the seat's NATURAL pitches, the co-run's too: a chord's to-be-raised tone is excluded,
as the peer excludes it (revision 4.2 N2), so every vertical read is in one pitch space.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from realizer.spun_request import SpunOnset


# The TURN rules (`LineProfile.turn`, A3b.3): which reversal `persist` charges -- every one (the peer, the drawn
# bass), one by LEAP only (the co-run's stepwise line: Bach's 821/863/868 seconds turn by step 22 of 23, 4 of 9,
# 18 of 30), or none (the co-run's chord outline: 860's arpeggio turns by leap 35 of 35).
TURN_EVERY: str = "every"
TURN_LEAP: str = "leap"
TURN_FREE: str = "free"
TURNS: tuple[str, ...] = (TURN_EVERY, TURN_LEAP, TURN_FREE)


@dataclass(frozen=True)
class LineProfile:
    """One solved family's reads (module docstring)."""
    name: str
    pinned: Callable[[SpunOnset], int]
    drawn: Callable[[SpunOnset], int | None]
    binder: Callable[..., list[int]]
    max_step: int
    turn: str
    tritone_change: bool
    tritone_every: bool
    tritone_seam: bool
    floor: bool
    lane: bool
    attack: bool
    rocks: bool                     # the solve carries a ROCK state and prices `seesaw` (the drawn bass, the peer)
    chordal_free: bool              # `attack` spares a dissonance between two chord tones (the outline)
    above_apex: Callable[[SpunOnset, int], bool] = field(default=lambda onset, pos: False)  # the `apex` term
    exits: Callable[[SpunOnset, int], bool] = field(default=lambda onset, pos: False)  # a `d013` at the exit seam

    def __post_init__(self) -> None:
        assert not (self.floor and self.lane), f"line profile {self.name!r}: a floor and a lane are two families' reads"
        assert self.max_step > 0, f"line profile {self.name!r}: a step cap of {self.max_step} admits no move"
        assert self.turn in TURNS, f"line profile {self.name!r}: the turn rule {self.turn!r} is not one of {TURNS}"


def no_contour(onset: SpunOnset) -> None:
    """A family with no drawn contour."""
    del onset

