"""The planned TEXTURE of a spun-path Form (prelude_voices.md S4.3): who owns the figure, bar by bar. The
genre's texture PRESET, which names the law that plans it, is `common.domain_texture_preset`.

`OwnerSchedule` is the ONE statement of which register carries the running figure in every body
bar, and why (each turn's cause), built in the planner before any span exists and read by the
device ISA, which computes none (A005). Owners are spelled by lead role (`soprano` / `bass`,
`FIGURATION_LEAD_ROLES`) until S5 adds inner ranks (RQ4); the causes are
`constants_texture.OWNER_CAUSES`.

The module is `domain_span_texture`, not `domain_texture`: that file name belongs to the W6
episode-texture work, and M006 requires it unique (operator ruling 2026-09-23).
"""
from collections.abc import Sequence
from dataclasses import dataclass

from common.constants_figuration import FIGURATION_LEAD_ROLES
from common.constants_texture import OWNER_CAUSES


@dataclass(frozen=True)
class OwnerTurn:
    """A maximal run of body bars with one owner and one cause."""
    start: int      # first bar (1-based)
    bars: int
    owner: str      # a lead role: the register carrying the running figure
    cause: str      # why (OWNER_CAUSES)


@dataclass(frozen=True)
class OwnerSchedule:
    """The owner of every body bar, as maximal turns that tile the body contiguously.

    Refused: no turn; an empty turn; an owner or cause outside its closed set; a gap or overlap
    between turns (so every bar has exactly one owner); and two adjacent turns with the same
    (owner, cause), which are one turn written twice. Build it per bar with `of_bars`."""
    turns: tuple[OwnerTurn, ...]

    def __post_init__(self) -> None:
        assert self.turns, "an owner schedule has at least one turn; a Form with no body has none"
        for t in self.turns:
            assert t.bars >= 1, f"owner turn {t} has no bars; a turn owns at least one bar"
            assert t.owner in FIGURATION_LEAD_ROLES, (
                f"owner turn {t} names an owner outside the lead roles {sorted(FIGURATION_LEAD_ROLES)}")
            assert t.cause in OWNER_CAUSES, (
                f"owner turn {t} names a cause outside {sorted(OWNER_CAUSES)} (constants_texture)")
        for a, b in zip(self.turns, self.turns[1:]):
            assert a.start + a.bars == b.start, (
                f"owner turns {a} and {b} leave a gap or overlap: the turns must tile the body "
                f"contiguously, one owner per bar")
            assert (a.owner, a.cause) != (b.owner, b.cause), (
                f"owner turns {a} and {b} are one turn written twice: turns are maximal")

    @property
    def first_bar(self) -> int:
        return self.turns[0].start

    @property
    def end_bar(self) -> int:
        """One past the last owned bar."""
        return self.turns[-1].start + self.turns[-1].bars

    def owners(self, *, start: int, bars: int) -> tuple[str, ...]:
        """The owner of each bar of [start, start + bars), which must lie inside the schedule."""
        assert self.first_bar <= start and start + bars <= self.end_bar and bars >= 1, (
            f"bars {start}..{start + bars - 1} are not inside the owner schedule "
            f"{self.first_bar}..{self.end_bar - 1}")
        return tuple(t.owner for t in self.turns for bar in range(t.start, t.start + t.bars)
                     if start <= bar < start + bars)


def of_bars(*, first_bar: int, owners: Sequence[str], causes: Sequence[str]) -> OwnerSchedule:
    """The schedule of per-bar *owners* and *causes* from *first_bar*, compressed to maximal turns."""
    assert owners and len(owners) == len(causes), (
        f"an owner schedule needs one owner and one cause per bar, got {len(owners)} owners and "
        f"{len(causes)} causes")
    turns: list[OwnerTurn] = []
    for i, (owner, cause) in enumerate(zip(owners, causes)):
        if turns and (turns[-1].owner, turns[-1].cause) == (owner, cause):
            last = turns[-1]
            turns[-1] = OwnerTurn(start=last.start, bars=last.bars + 1, owner=owner, cause=cause)
            continue
        turns.append(OwnerTurn(start=first_bar + i, bars=1, owner=owner, cause=cause))
    return OwnerSchedule(turns=tuple(turns))
