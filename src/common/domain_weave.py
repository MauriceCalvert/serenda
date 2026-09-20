# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The WEAVE of a model piece: how its two strands and its arpeggiation share a figure window's slots.

`docs/Tier3_Design/cello_prelude.md` S21 (S4e), the operator's ruling of 2026-09-20. A Form that follows a
model does not draw a figure and read strands off it; it PLACES the two strands at their own slots and
fills what is left. `PlanWeave` is what that placing is drawn from, and every number in it is the model's
own -- the family's shapes are no longer the generator, so nothing here is pooled.

`rows` is one per slot of the figure window: how often that slot sounds the window's BASS, how often it
sounds its TOP, and the chord function of every note that is neither. The shares do not sum to one,
because a strand's pitch may sound at several slots of the same window -- 1.381 slots for BWV 1007's bass
and 2.070 for its top -- which `strikes_bass` and `strikes_top` count directly.

`forced_share` is the measurement that makes the arpeggiation writable without a contour model of its own:
for an inner chord tone, the seats of its own member strictly between the window's two extremes number
exactly ONE 0.79 to 0.99 of the time. Fix the strands and the harmony and the filler follows.
`two_seats_lower_share` breaks the remainder, and it is the only free choice left in the surface.
"""
from dataclasses import dataclass

from common.domain_bass import ANCHOR_MEMBERS, NON_CHORD

# The chord functions a slot's note may state, in the order the mine counts them.
WEAVE_MEMBERS: tuple[str, ...] = ANCHOR_MEMBERS + (NON_CHORD,)
# Each member as DIATONIC STEPS above the chord's own root -- the grain the line is seated in, where the
# grid raises what the chord declares (`solo_line_cell_weights` reads its triad the same way).
MEMBER_STEPS: dict[str, tuple[int, ...]] = {"root": (0,), "third": (2,), "fifth": (4,), "seventh": (6,),
                                            NON_CHORD: (1, 3, 5)}
_SHARES = ("bass_share", "top_share")


@dataclass(frozen=True)
class WeaveSlot:
    """One slot of the figure window: how often it sounds each strand, and what it states when it sounds
    neither. `members` counts the notes the mine saw at this slot by chord function."""
    slot:       int
    notes:      int
    bass_share: float
    top_share:  float
    members:    tuple[tuple[str, int], ...]

    def __post_init__(self) -> None:
        assert type(self.slot) is int and self.slot >= 0, f"a slot is 0-based, got {self.slot!r}"
        assert self.notes > 0, f"slot {self.slot}: the mine saw {self.notes} notes there"
        assert all(0.0 <= s <= 1.0 for s in (self.bass_share, self.top_share)), (
            f"slot {self.slot}: {_SHARES} are shares, got {self.bass_share}, {self.top_share}")
        assert tuple(name for name, _n in self.members) == WEAVE_MEMBERS and all(
            type(n) is int and n >= 0 for _name, n in self.members), (
            f"slot {self.slot}: members {self.members} must count each of {WEAVE_MEMBERS} in order")
        assert sum(n for _name, n in self.members) > 0, f"slot {self.slot}: no note states anything"

    def member(self, name: str) -> int:
        return dict(self.members)[name]


@dataclass(frozen=True)
class PlanWeave:
    """The model's whole weave: its slots, how many of them each strand sounds in one window, and how much
    choice the arpeggiation has once the strands and the harmony are fixed."""
    rows:                  tuple[WeaveSlot, ...]
    strikes_bass:          tuple[tuple[int, int], ...]
    strikes_top:           tuple[tuple[int, int], ...]
    forced_share:          float
    two_seats_lower_share: float

    def __post_init__(self) -> None:
        assert self.rows and tuple(r.slot for r in self.rows) == tuple(range(len(self.rows))), (
            f"the weave's slots must run 0..{len(self.rows) - 1} in order, got "
            f"{[r.slot for r in self.rows]}")
        for name, table in (("strikes_bass", self.strikes_bass), ("strikes_top", self.strikes_top)):
            assert table and all(type(k) is int and k >= 0 and type(n) is int and n > 0
                                 for k, n in table), (
                f"{name} {table} must count how many slots a strand sounded, each count seen")
        assert 0.0 <= self.forced_share <= 1.0 and 0.0 <= self.two_seats_lower_share <= 1.0, (
            f"forced_share {self.forced_share} and two_seats_lower_share "
            f"{self.two_seats_lower_share} are shares")

    @property
    def slots(self) -> int:
        return len(self.rows)

    def strikes(self, *, bass: bool) -> tuple[tuple[int, int], ...]:
        """How many of a window's slots the strand sounded, as (slots, windows) counts."""
        return self.strikes_bass if bass else self.strikes_top
