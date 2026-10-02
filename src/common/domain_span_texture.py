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

The owner schedule the spans are cut from (which PART carries the figure in every body bar, and why) is
`common.domain_owner_schedule`, split from this module (M008; the S2 plan's S2.4 move).

The module is `domain_span_texture`, not `domain_texture`: that file name belongs to the W6
episode-texture work, and M006 requires it unique (operator ruling 2026-09-23).
"""
from dataclasses import dataclass

from common.constants_figuration import FIGURE_FAMILY_CORUN, FIGURE_FAMILY_PEDAL
from common.constants_texture import (
    OWNER_CAUSE_SOLO,
    OWNER_CAUSE_SWELL,
    OWNER_CAUSES,
    PRINCIPAL_BY_FAMILY,
    SEAT_CLASS_PRINCIPAL,
    SEAT_CLASS_RUNNER,
    SEAT_CLASS_SECONDARY,
    SEAT_CLASSES,
    SEAT_MATERIALS,
    SEAT_MATERIAL_FIGURE,
    SEAT_MATERIAL_REST,
    SEAT_ROLE_RUNNER,
    SEAT_ROLE_TACET,
    SEAT_ROLES,
)
from common.domain_corun import CoRunMaterial

_MIDI_TOP: int = 127


@dataclass(frozen=True)
class SeatRole:
    """One PART's seat in a span (the part index is its voice, nvoice_parts.md S27): role, class, material
    (constants_texture), the owner cause of the turn the span starts in, and the part's root-anchor SEAT target in
    this span (concert MIDI, `register.span_frame.seat_target`: the Form's target, lifted for a principal above
    its runner; S3.3, the parts core's K4)."""
    part: int
    role: str
    klass: str
    material: str
    cause: str
    target: int
    # The YIELD seat fact (KB3.3, `planner.texture_yield`): this part, the outgoing lead of the hand-off into the turn
    # this span opens, holds through the span's FIRST bar (<= 1 onset; fill 2 / fill 3 realise it, KB3.8).
    first_bar_hold: bool = False

    def __post_init__(self) -> None:
        assert type(self.first_bar_hold) is bool and not (self.first_bar_hold and self.role in (
            SEAT_ROLE_RUNNER, SEAT_ROLE_TACET)), (
            f"seat {self}: a first-bar hold is a sounding non-runner's (the outgoing lead held, S4.3 yield)")
        assert self.role in SEAT_ROLES, f"seat {self}: role outside {sorted(SEAT_ROLES)}"
        assert self.klass in SEAT_CLASSES, f"seat {self}: class outside {sorted(SEAT_CLASSES)}"
        assert self.material in SEAT_MATERIALS, f"seat {self}: material outside {sorted(SEAT_MATERIALS)}"
        assert self.cause in OWNER_CAUSES, f"seat {self}: cause outside {sorted(OWNER_CAUSES)}"
        assert type(self.target) is int and 0 <= self.target <= _MIDI_TOP, (
            f"seat {self}: the seat target is a MIDI note 0..{_MIDI_TOP}")
        assert (self.role == SEAT_ROLE_TACET) == (self.material == SEAT_MATERIAL_REST), (
            f"seat {self}: a tacet seat rests and only a tacet seat does -- role {SEAT_ROLE_TACET!r} iff material "
            f"{SEAT_MATERIAL_REST!r} (S1.4: a T seat is not rendered since B1 and not scripted since B3, so it has "
            f"no other material)")


@dataclass(frozen=True)
class SpanTexture:
    """A span's seats in part order -- exactly one runner and one principal, secondaries from S2 -- with
    the principal's family and the id of the strike rule that family runs (`PRINCIPAL_BY_FAMILY`)."""
    seats: tuple[SeatRole, ...]
    principal_family: str
    strike_rule: str
    # Whether the runner sits ABOVE its principal (`Formation.partner_side`, stamped where the texture is planned,
    # S4.5; the parts core's K5): the side every family, the seat clearance and the principal lift read.
    runner_above: bool
    # A PEDAL span's principal holder class per bar ("drone" / "walk"), drawn by the planner with the
    # render's own pick, and the Locus it was drawn at -- the phrase index and the span's start bar, the two
    # coordinates the pick's stream index reads -- which the render asserts are its own, so a span list that
    # drifted between plan and render (re-indexed or moved) is a refusal, never a silent re-pick (S1.0 C6).
    # Empty / None on every other span.
    holder_by_bar: tuple[str, ...] = ()
    phrase_index: int | None = None
    drawn_at_bar: int | None = None
    # A CO-RUN span's material (A3b, `common.domain_corun.CoRunMaterial`: the member, the pace, the direction, the
    # member's second shape), stamped by `planner.texture_corun`; None on every other span.
    corun: CoRunMaterial | None = None

    def __post_init__(self) -> None:
        assert (self.principal_family == FIGURE_FAMILY_PEDAL) == bool(self.holder_by_bar) == (
            self.phrase_index is not None) == (self.drawn_at_bar is not None), (
            f"a PEDAL span texture carries its holder per bar and the phrase index and start bar they were "
            f"drawn at, and no other does: family {self.principal_family!r}, holder_by_bar {self.holder_by_bar}, "
            f"phrase_index {self.phrase_index}, drawn_at_bar {self.drawn_at_bar}")
        parts: list[int] = [s.part for s in self.seats]
        assert parts == sorted(set(parts)), f"span texture seats {parts} are not distinct parts in order"
        assert type(self.runner_above) is bool, f"span texture runner_above {self.runner_above!r} is not a bool"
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
                f"a non-runner sounds beside the T principal v{principal_seat.part}: seats "
                f"{[(s.part, s.role) for s in self.seats]} with runner v{runner.part}"))
        assert (self.principal_family == FIGURE_FAMILY_CORUN) == (self.corun is not None) == (
            principal_seat.cause == OWNER_CAUSE_SWELL) == (principal_seat.role == SEAT_ROLE_RUNNER), (
            f"a co-run span (family {FIGURE_FAMILY_CORUN!r}) carries its material, runs under the swell cause and seats "
            f"a RUNNER principal, and no other span does: family {self.principal_family!r}, material "
            f"{self.corun is not None}, cause {principal_seat.cause!r}, principal role {principal_seat.role!r} (A3b)")
        assert self.strike_rule == PRINCIPAL_BY_FAMILY[self.principal_family][2], (
            f"span texture family {self.principal_family!r} runs strike rule "
            f"{PRINCIPAL_BY_FAMILY[self.principal_family][2]!r}, not {self.strike_rule!r}")

    @property
    def runner(self) -> int:
        return next(s.part for s in self.seats if s.klass == SEAT_CLASS_RUNNER)

    @property
    def principal(self) -> int:
        return next(s.part for s in self.seats if s.klass == SEAT_CLASS_PRINCIPAL)

    @property
    def runner_target(self) -> int:
        """The runner's seat target: the figure's root-anchor octave (S3.3)."""
        return next(s.target for s in self.seats if s.klass == SEAT_CLASS_RUNNER)

    @property
    def principal_target(self) -> int:
        """The principal's seat target, its lift above a runner below it included (S3.3)."""
        return next(s.target for s in self.seats if s.klass == SEAT_CLASS_PRINCIPAL)

    @property
    def tacet_parts(self) -> frozenset[int]:
        """The parts the span seats T (a D.solo span's non-runners, S1.0 C7): none is rendered -- the solo
        renders its runner alone (`realizer.realize_spun_delegate`, S1.4 B1) -- and, since S1.4 B3, none is
        scripted (`planner.register_script_costs_spans.tacet_nodes`)."""
        return frozenset(s.part for s in self.seats if s.role == SEAT_ROLE_TACET)

    @property
    def sounding_secondaries(self) -> frozenset[int]:
        """The SECONDARY parts the span seats sounding (not T): planned from KB3.6a, voiced by no render before fill 3 (KB3.8),
        which is why the render refuses a span that seats one (`realizer.span_render_loop`, the harvested S2.14)."""
        return frozenset(s.part for s in self.seats if s.klass == SEAT_CLASS_SECONDARY and s.role != SEAT_ROLE_TACET)

    @property
    def runner_alone(self) -> bool:
        """Whether the span sounds its runner ALONE: its principal is T, which only a D.solo seats, every other
        non-runner T beside it (S4.4, asserted above). The one test of a solo span -- the render reads it to
        render the runner alone (`realizer.realize_spun_delegate`, S1.4 B1), the register plan's walk span
        builder to script the walk as tacet nodes (`planner.register_script_costs_spans.figuration_bars`, S1.4 B3),
        and the solo trace line and the census read it too. A T SECONDARY beside a sounding principal, a
        structural rest, is no solo: the type admits one and no planner seats it yet."""
        return self.principal in self.tacet_parts


def seated_texture(
    *, runner: int, principal: int, family: str, cause: str, principal_tacet: bool, runner_target: int,
    principal_target: int, runner_above: bool, holder_by_bar: tuple[str, ...] = (), phrase_index: int | None = None,
    drawn_at_bar: int | None = None, corun: CoRunMaterial | None = None, secondaries: tuple[SeatRole, ...] = (),
) -> SpanTexture:
    """A span's texture from its two seats: the runner runs the figure, the principal takes *family*'s row
    (`PRINCIPAL_BY_FAMILY`: role, material, strike rule), both under the owner *cause* of the turn the span
    starts in. A *principal_tacet* principal (a D.solo span's, S1.0 C7) rests: role T, material `rest`, not
    rendered (S1.4 B1); its family and strike rule are kept, RECORDED and not run. Each seat carries its seat
    target (*runner_target*, *principal_target*: `register.span_frame.seat_target`). The one construction the
    texture planner and the chromatic probe's one-span plan share."""
    assert family in PRINCIPAL_BY_FAMILY, (
        f"figure family {family!r} has no principal row ({sorted(PRINCIPAL_BY_FAMILY)}); add it to "
        f"constants_texture.PRINCIPAL_BY_FAMILY with its strike rule")
    role, material, strike = PRINCIPAL_BY_FAMILY[family]
    seats: tuple[SeatRole, ...] = (
        SeatRole(part=runner, role=SEAT_ROLE_RUNNER, klass=SEAT_CLASS_RUNNER,
                 material=SEAT_MATERIAL_FIGURE, cause=cause, target=runner_target),
        SeatRole(part=principal, role=SEAT_ROLE_TACET if principal_tacet else role,
                 klass=SEAT_CLASS_PRINCIPAL, material=SEAT_MATERIAL_REST if principal_tacet else material,
                 cause=cause, target=principal_target)) + secondaries
    assert all(s.klass == SEAT_CLASS_SECONDARY for s in secondaries), (
        f"seated_texture: the secondaries {secondaries} must each be seated as class {SEAT_CLASS_SECONDARY!r}")
    return SpanTexture(seats=tuple(sorted(seats, key=lambda seat: seat.part)), principal_family=family,
                       strike_rule=strike, runner_above=runner_above, holder_by_bar=holder_by_bar, phrase_index=phrase_index,
                       drawn_at_bar=drawn_at_bar, corun=corun)
