"""The OWNER SCHEDULE of a spun-path Form: which PART carries the running figure in every body bar, and why
(docs/Tier3_Design/nvoice_parts.md S4.1; prelude_voices.md S4.3-S4.4).

`OwnerSchedule` is the ONE statement of who leads each body bar, built in the planner before any span exists
and read by the device ISA, which computes none (A005). An owner is a PART INDEX in the formation's part order
(the track, never a register rank); each turn carries its cause (`constants_texture.OWNER_CAUSES`), the second
running part of a co-run turn (`co_owner`, S4.6: none before A3b) and the marks of the hand-off INTO it (`mark`,
S4.3: planned from T1, measured and reported at the pre-core genres). `lead_by_bar()` is the one accessor of the
owner per bar.

Split out of `common.domain_span_texture` (M008; the S2 plan's S2.4 move), which keeps the span textures. A
span names its owner as `FigurationSpec.lead_part` (K3), the same part.
"""
from collections.abc import Sequence
from dataclasses import dataclass

from common.constants_texture import CO_RUN_CAUSES, HANDOFF_MARKS, OWNER_CAUSES


@dataclass(frozen=True)
class OwnerTurn:
    """A maximal run of body bars with one owner and one cause."""
    start: int      # first bar (1-based)
    bars: int
    owner: int      # the PART carrying the running figure (formation part index)
    cause: str      # why (OWNER_CAUSES)
    co_owner: int | None = None             # the second running part of a co-run turn (S4.6, A3b): the co-runner
    mark: frozenset[str] = frozenset()      # the marks of the hand-off INTO this turn (S4.3)


@dataclass(frozen=True)
class OwnerSchedule:
    """The owner of every body bar, as maximal turns that tile the body contiguously.

    Refused: no turn; an empty turn; an owner that is not a part index; a cause or mark outside its closed
    set; a co-owner that is its own owner; a mark on a turn that hands nothing over (its owner is the previous
    turn's); a gap or overlap between turns (so every bar has exactly one owner); and two adjacent turns with
    the same (owner, cause), which are one turn written twice. Build it per bar with `of_bars`."""
    turns: tuple[OwnerTurn, ...]

    def __post_init__(self) -> None:
        assert self.turns, "an owner schedule has at least one turn; a Form with no body has none"
        for t in self.turns:
            assert t.bars >= 1, f"owner turn {t} has no bars; a turn owns at least one bar"
            assert isinstance(t.owner, int) and not isinstance(t.owner, bool) and t.owner >= 0, (
                f"owner turn {t} names owner {t.owner!r}: an owner is a part index (formation part order)")
            assert t.cause in OWNER_CAUSES, (
                f"owner turn {t} names a cause outside {sorted(OWNER_CAUSES)} (constants_texture)")
            assert t.co_owner != t.owner and t.mark <= HANDOFF_MARKS, (
                f"owner turn {t}: a co-owner is a second part, and a mark is one of {sorted(HANDOFF_MARKS)}")
            assert (t.co_owner is not None) == (t.cause in CO_RUN_CAUSES), (
                f"owner turn {t}: a turn has a co-owner exactly under a co-run cause {sorted(CO_RUN_CAUSES)}")
        for a, b in zip(self.turns, self.turns[1:]):
            assert a.start + a.bars == b.start, (
                f"owner turns {a} and {b} leave a gap or overlap: the turns must tile the body "
                f"contiguously, one owner per bar")
            assert (a.owner, a.cause) != (b.owner, b.cause), (
                f"owner turns {a} and {b} are one turn written twice: turns are maximal")
            assert not b.mark or b.owner != a.owner, (
                f"owner turn {b} carries marks {sorted(b.mark)} but hands nothing over: its owner is {a}'s")

    @property
    def first_bar(self) -> int:
        return self.turns[0].start

    @property
    def end_bar(self) -> int:
        """One past the last owned bar."""
        return self.turns[-1].start + self.turns[-1].bars

    def turn_at(self, *, bar: int) -> OwnerTurn:
        """The turn owning *bar*, which must lie inside the schedule."""
        assert self.first_bar <= bar < self.end_bar, (
            f"bar {bar} is not inside the owner schedule {self.first_bar}..{self.end_bar - 1}")
        return next(t for t in self.turns if t.start <= bar < t.start + t.bars)

    def owners(self, *, start: int, bars: int) -> tuple[int, ...]:
        """The owner part of each bar of [start, start + bars), which must lie inside the schedule."""
        assert self.first_bar <= start and start + bars <= self.end_bar and bars >= 1, (
            f"bars {start}..{start + bars - 1} are not inside the owner schedule "
            f"{self.first_bar}..{self.end_bar - 1}")
        return tuple(t.owner for t in self.turns for bar in range(t.start, t.start + t.bars)
                     if start <= bar < start + bars)

    def lead_by_bar(self) -> tuple[int, ...]:
        """The owner part of every body bar, first bar first: the one accessor of who leads (S4.1)."""
        return self.owners(start=self.first_bar, bars=self.end_bar - self.first_bar)


def of_bars(*, first_bar: int, owners: Sequence[int], causes: Sequence[str],
            co_owners: Sequence[int | None] | None = None) -> OwnerSchedule:
    """The schedule of per-bar owner *owners* (parts), *causes* and *co_owners* (None: no bar has one) from
    *first_bar*, compressed to maximal turns by (owner, cause, co-owner)."""
    co: Sequence[int | None] = co_owners if co_owners is not None else [None] * len(owners)
    assert owners and len(owners) == len(causes) == len(co), (
        f"an owner schedule needs one owner, one cause and one co-owner per bar, got {len(owners)} owners, "
        f"{len(causes)} causes and {len(co)} co-owners")
    turns: list[OwnerTurn] = []
    for i, (owner, cause, partner) in enumerate(zip(owners, causes, co)):
        if turns and (turns[-1].owner, turns[-1].cause, turns[-1].co_owner) == (owner, cause, partner):
            last = turns[-1]
            turns[-1] = OwnerTurn(start=last.start, bars=last.bars + 1, owner=owner, cause=cause, co_owner=partner)
            continue
        turns.append(OwnerTurn(start=first_bar + i, bars=1, owner=owner, cause=cause, co_owner=partner))
    return OwnerSchedule(turns=tuple(turns))

