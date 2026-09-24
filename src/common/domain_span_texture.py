"""The planned TEXTURE of a spun-path Form (prelude_voices.md S4.3): who owns the figure, bar by bar. The
genre's texture PRESET, which names the law that plans it, is `common.domain_texture_preset`.

`SpanTexture` is one figuration span's planned texture: each seat's role, class, material and cause, the
principal's family and the id of its strike rule (S4.3, S4.6). At N=2 it is recorded, not read -- the
families keep computing their rules at render (S1.0 C5), and S1.1+ read the plan -- save three reads: a
pedal span's holder per bar (S1.0 C6), a D.solo span's TACET voices (C7; since S1.4 B1 the render renders
such a span's runner alone and never renders a tacet voice) and the runner the checker reads (C18). A T
seat rests -- role T iff material `rest` -- and a T principal is a D.solo's, beside no sounding seat but its
runner and never a pedal span's (prelude_voices.md S4.4, hard); `runner_alone` is the one test of such a
span. `seated_texture` is its one construction.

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

from common.constants_figuration import FIGURATION_LEAD_ROLES, FIGURE_FAMILY_PEDAL
from common.constants_texture import (
    OWNER_CAUSE_SOLO,
    OWNER_CAUSES,
    PRINCIPAL_BY_FAMILY,
    SEAT_CLASS_PRINCIPAL,
    SEAT_CLASS_RUNNER,
    SEAT_CLASSES,
    SEAT_MATERIALS,
    SEAT_MATERIAL_FIGURE,
    SEAT_MATERIAL_REST,
    SEAT_ROLE_RUNNER,
    SEAT_ROLE_TACET,
    SEAT_ROLES,
)


@dataclass(frozen=True)
class SeatRole:
    """One voice's part in a span: role, class, material (constants_texture) and the owner cause of the
    turn the span starts in."""
    voice: int
    role: str
    klass: str
    material: str
    cause: str

    def __post_init__(self) -> None:
        assert self.role in SEAT_ROLES, f"seat {self}: role outside {sorted(SEAT_ROLES)}"
        assert self.klass in SEAT_CLASSES, f"seat {self}: class outside {sorted(SEAT_CLASSES)}"
        assert self.material in SEAT_MATERIALS, f"seat {self}: material outside {sorted(SEAT_MATERIALS)}"
        assert self.cause in OWNER_CAUSES, f"seat {self}: cause outside {sorted(OWNER_CAUSES)}"
        assert (self.role == SEAT_ROLE_TACET) == (self.material == SEAT_MATERIAL_REST), (
            f"seat {self}: a tacet seat rests and only a tacet seat does -- role {SEAT_ROLE_TACET!r} iff material "
            f"{SEAT_MATERIAL_REST!r} (S1.4: a T seat is not rendered since B1 and not scripted since B3, so it has "
            f"no other material)")


@dataclass(frozen=True)
class SpanTexture:
    """A span's seats in voice order -- exactly one runner and one principal, secondaries from S2 -- with
    the principal's family and the id of the strike rule that family runs (`PRINCIPAL_BY_FAMILY`)."""
    seats: tuple[SeatRole, ...]
    principal_family: str
    strike_rule: str
    # A PEDAL span's principal holder class per bar ("drone" / "walk"), drawn by the planner with the
    # render's own pick, and the Locus it was drawn at -- the phrase index and the span's start bar, the two
    # coordinates the pick's stream index reads -- which the render asserts are its own, so a span list that
    # drifted between plan and render (re-indexed or moved) is a refusal, never a silent re-pick (S1.0 C6).
    # Empty / None on every other span.
    holder_by_bar: tuple[str, ...] = ()
    phrase_index: int | None = None
    drawn_at_bar: int | None = None

    def __post_init__(self) -> None:
        assert (self.principal_family == FIGURE_FAMILY_PEDAL) == bool(self.holder_by_bar) == (
            self.phrase_index is not None) == (self.drawn_at_bar is not None), (
            f"a PEDAL span texture carries its holder per bar and the phrase index and start bar they were "
            f"drawn at, and no other does: family {self.principal_family!r}, holder_by_bar {self.holder_by_bar}, "
            f"phrase_index {self.phrase_index}, drawn_at_bar {self.drawn_at_bar}")
        voices: list[int] = [s.voice for s in self.seats]
        assert voices == sorted(set(voices)), f"span texture seats {voices} are not distinct voices in order"
        classes: list[str] = [s.klass for s in self.seats]
        assert classes.count(SEAT_CLASS_RUNNER) == 1 and classes.count(SEAT_CLASS_PRINCIPAL) == 1, (
            f"a span texture seats exactly one runner and one principal, got {classes}")
        runner: SeatRole = next(s for s in self.seats if s.klass == SEAT_CLASS_RUNNER)
        assert (runner.role, runner.material) == (SEAT_ROLE_RUNNER, SEAT_MATERIAL_FIGURE), (
            f"the runner seat {runner} must run the figure: role {SEAT_ROLE_RUNNER!r}, material "
            f"{SEAT_MATERIAL_FIGURE!r}")
        assert self.principal_family in PRINCIPAL_BY_FAMILY, (
            f"span texture family {self.principal_family!r} has no principal row in {sorted(PRINCIPAL_BY_FAMILY)}")
        principal_seat: SeatRole = next(s for s in self.seats if s.klass == SEAT_CLASS_PRINCIPAL)
        assert principal_seat.role != SEAT_ROLE_TACET or (
            principal_seat.cause == OWNER_CAUSE_SOLO and self.principal_family != FIGURE_FAMILY_PEDAL and all(
                s.role == SEAT_ROLE_TACET for s in self.seats if s.klass != SEAT_CLASS_RUNNER)), (
            f"a T principal is a D.solo's, and a D.solo span keeps its runner ALONE (prelude_voices.md S4.4, hard, "
            f"at every N): " + (
                f"principal {principal_seat} rests under cause {principal_seat.cause!r}, which is no solo"
                if principal_seat.cause != OWNER_CAUSE_SOLO else
                f"a {FIGURE_FAMILY_PEDAL} span's principal holds its pedal bar by bar (holder_by_bar), so a solo never "
                f"rests it -- and the runner alone is the spun path's render (realizer.realize_spun_delegate)"
                if self.principal_family == FIGURE_FAMILY_PEDAL else
                f"a non-runner sounds beside the T principal v{principal_seat.voice}: seats "
                f"{[(s.voice, s.role) for s in self.seats]} with runner v{runner.voice}"))
        assert self.strike_rule == PRINCIPAL_BY_FAMILY[self.principal_family][2], (
            f"span texture family {self.principal_family!r} runs strike rule "
            f"{PRINCIPAL_BY_FAMILY[self.principal_family][2]!r}, not {self.strike_rule!r}")

    @property
    def runner(self) -> int:
        return next(s.voice for s in self.seats if s.klass == SEAT_CLASS_RUNNER)

    @property
    def principal(self) -> int:
        return next(s.voice for s in self.seats if s.klass == SEAT_CLASS_PRINCIPAL)

    @property
    def tacet_voices(self) -> frozenset[int]:
        """The voices the span seats T (a D.solo span's non-runners, S1.0 C7): none is rendered -- the solo
        renders its runner alone (`realizer.realize_spun_delegate`, S1.4 B1) -- and, since S1.4 B3, none is
        scripted (`planner.register_script_costs.tacet_nodes`)."""
        return frozenset(s.voice for s in self.seats if s.role == SEAT_ROLE_TACET)

    @property
    def runner_alone(self) -> bool:
        """Whether the span sounds its runner ALONE: its principal is T, which only a D.solo seats, every other
        non-runner T beside it (S4.4, asserted above). The one test of a solo span -- the render reads it to
        render the runner alone (`realizer.realize_spun_delegate`, S1.4 B1), the register plan's walk span
        builder to script the walk as tacet nodes (`planner.register_script_costs._figuration_bars`, S1.4 B3),
        and the solo trace line and the census read it too. A T SECONDARY beside a sounding principal, a
        structural rest, is no solo: the type admits one and no planner seats it yet."""
        return self.principal in self.tacet_voices


def seated_texture(
    *, runner_voice: int, principal_voice: int, family: str, cause: str, principal_tacet: bool,
    holder_by_bar: tuple[str, ...] = (), phrase_index: int | None = None, drawn_at_bar: int | None = None,
) -> SpanTexture:
    """A span's texture from its two seats: the runner runs the figure, the principal takes *family*'s row
    (`PRINCIPAL_BY_FAMILY`: role, material, strike rule), both under the owner *cause* of the turn the span
    starts in. A *principal_tacet* principal (a D.solo span's, S1.0 C7) rests: role T, material `rest`, not
    rendered (S1.4 B1); its family and strike rule are kept, RECORDED and not run. The one construction the
    texture planner and the chromatic probe's one-span plan share."""
    assert family in PRINCIPAL_BY_FAMILY, (
        f"figure family {family!r} has no principal row ({sorted(PRINCIPAL_BY_FAMILY)}); add it to "
        f"constants_texture.PRINCIPAL_BY_FAMILY with its strike rule")
    role, material, strike = PRINCIPAL_BY_FAMILY[family]
    seats: tuple[SeatRole, ...] = (
        SeatRole(voice=runner_voice, role=SEAT_ROLE_RUNNER, klass=SEAT_CLASS_RUNNER,
                 material=SEAT_MATERIAL_FIGURE, cause=cause),
        SeatRole(voice=principal_voice, role=SEAT_ROLE_TACET if principal_tacet else role,
                 klass=SEAT_CLASS_PRINCIPAL, material=SEAT_MATERIAL_REST if principal_tacet else material,
                 cause=cause))
    return SpanTexture(seats=tuple(sorted(seats, key=lambda seat: seat.voice)), principal_family=family,
                       strike_rule=strike, holder_by_bar=holder_by_bar, phrase_index=phrase_index,
                       drawn_at_bar=drawn_at_bar)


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

    def turn_at(self, *, bar: int) -> OwnerTurn:
        """The turn owning *bar*, which must lie inside the schedule."""
        assert self.first_bar <= bar < self.end_bar, (
            f"bar {bar} is not inside the owner schedule {self.first_bar}..{self.end_bar - 1}")
        return next(t for t in self.turns if t.start <= bar < t.start + t.bars)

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
