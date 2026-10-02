"""PLAN each figuration span's TEXTURE (prelude_voices.md S4.3-S4.4, S10 S1.0 C5): which voice runs the
figure, which is the principal companion and with what material, why (the owner cause of the turn the span
starts in), and which strike rule the principal's family runs -- stamped on the span as
`FigurationSpec.texture`.

At N=2 the plan RECORDS what the render already does and nothing reads it: the families keep computing
their strike rules against the frozen runner, and S1.1+ move the reads onto the plan. Three reads have
moved already: a pedal span's holder per bar (`holder_by_bar`, S1.0 C6) is drawn HERE, by the render's own pick
(`draw_companion`) at the span's own Locus (`span_locus`, at its phrase index among ALL the spans), and the
render reads it, asserting the index and the start bar are its own; a D.solo span's non-runner is seated
TACET HERE (C7; `(T, rest)` since S1.4 B1) -- a span whose start bar the owner schedule gives to a `solo` turn,
the one statement of which bars are solo (C21; until then a re-walk of the tiling named them a second time) --
and the render renders that span's runner alone (`realizer.realize_spun_delegate`, S1.4 B1; S1.0 C7 to S1.4
rendered the non-runner and dropped it); and the checker reads each span's runner (C18). So the principal's
family is COPIED from the span's final `figure_family` -- after the contract's spin family and the V/V
upgrade (`auto_texture_sequences`) have rewritten it -- never looked up in a preset table: the record is the
family that renders. Its role, material and strike rule are `constants_texture.PRINCIPAL_BY_FAMILY`'s, and a
family with no row there is refused by name (L021).

Deterministic (A005): no stream but one -- the secondary's role at three parts (KB3.6a), a salted planner stream read only through *secondaries* -- and the holder pick is the VM's deterministic Dist walk by Locus index; a
function of the spans, the owner schedule, the scoring and the genre grain. The spans must cover exactly
the owned bars, each span's `lead_part` must be its bars' owner (the same statement, planned once), and every
span's seats must be the scoring's parts -- all asserted, so every owner turn has spans to state (`turn_line`)
and no seated voice goes unplanned. The S4.4 hard rule that a T seat is never the next runner is NOT stated here:
S1.4 B2 built it and the operator withdrew it (2026-09-24) -- it refused a plan the owner schedule produces (the
`preludes` grammar's prelude 1000 in C), so it is owed to the owner schedule itself when it goes N-voice (S2), never
a refusal of its output here.
"""
from collections.abc import Mapping
from dataclasses import replace

from common.constants import FIGURE_FAMILY_PEDAL
from common.constants_texture import (OWNER_CAUSE_SOLO, PRINCIPAL_BY_FAMILY, SEAT_CLASS_PRINCIPAL,
                                      SEAT_CLASS_SECONDARY)
from common.domain import FigurationSpec, Scoring
from common.domain_corun import CoRunMaterial
from common.domain_span_texture import SpanTexture, seated_texture
from common.domain_formation import Formation
from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain_seat_targets import SeatTargets
from register.span_frame import seat_target
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from realizer.realize_companion_draw import planned_holders
from realizer.realize_plan import phrase_indices, span_locus
from common.domain_texture_preset import HandoffPolicy
from planner.texture_yield import seat_handoffs
from planner.texture_secondary import SECONDARY_FROM, SecondaryDraw, secondary_coins, secondary_seats



def plan_texture(
    *, figurations: list[FigurationSpec], owners: OwnerSchedule, scoring: Scoring, base_subdivision: int,
    seat_targets: SeatTargets, corun: Mapping[int, CoRunMaterial] | None = None,
    secondaries: SecondaryDraw | None = None, handoffs: HandoffPolicy | None = None,
) -> list[FigurationSpec]:
    """Every span of a spun-path Form with its planned texture stamped. A span whose START bar the owner
    schedule gives to a `solo` turn has its non-runner seated tacet, `(T, rest)` (S1.0 C7, C21; S1.4 B1); a co-run
    span (A3b, re-stamped by `planner.texture_corun`) carries its material from *corun*, by start bar. At three parts
    each span seats a SECONDARY too (KB3.6a, `planner.texture_secondary`), its role drawn on *secondaries*' stream --
    which a two-part piece never passes and never draws. Where the preset's *handoffs* guarantee `yield` (KB3.3), the
    outgoing part of every hand-off the texture can hold is seated held through the incoming first bar
    (`planner.texture_yield.seat_handoffs`) -- the texture pass's last word."""
    covered: list[int] = sorted(b for f in figurations for b in range(f.start_bar, f.start_bar + f.bars))
    owned: list[int] = list(range(owners.first_bar, owners.end_bar))
    assert covered == owned, (
        f"the figuration spans must cover the owned bars {owners.first_bar}..{owners.end_bar - 1} exactly "
        f"once; not so at bars {sorted(b for b in set(owned) | set(covered) if covered.count(b) != (b in owned))}")
    parts: tuple[int, ...] = tuple(sorted(scoring.assignments))
    indices: dict[int, int] = phrase_indices(figurations=figurations)
    assert scoring.formation is not None, (
        "a spun Form's texture seats the formation's parts, but this scoring carries none; score the piece from its "
        "formation binding (driver_scoring.scoring_from_formation)")
    coins: dict[int, float] = ({} if len(scoring.formation.parts) < SECONDARY_FROM else
                               secondary_coins(draw=_draw_of(secondaries), figurations=figurations))
    stamped: list[FigurationSpec] = [replace(spec, texture=span_texture(
        spec=spec, owners=owners, phrase_index=indices[spec.start_bar], base_subdivision=base_subdivision,
        formation=scoring.formation, seat_targets=seat_targets, corun=(corun or {}).get(spec.start_bar),
        secondary_coin=coins.get(spec.start_bar),
        device=None if not coins else _draw_of(secondaries).devices[spec.start_bar]))
        for spec in figurations]
    unseated: list[int] = [f.start_bar for f in stamped
                           if tuple(sorted(s.part for s in f.texture.seats)) != parts]
    assert not unseated, (
        f"the spans at bars {unseated} seat voices other than the scoring's parts {parts}: a texture seats "
        f"every voice (a runner, a principal and, from S2, the secondaries), so none passes unplanned")
    return stamped if handoffs is None else seat_handoffs(figurations=stamped, owners=owners, policy=handoffs)


def _draw_of(secondaries: SecondaryDraw | None) -> SecondaryDraw:
    assert secondaries is not None, (
        "a three-part spun texture seats a secondary per span, drawn on the piece's secondary stream: the Form must "
        "pass plan_texture its SecondaryDraw (the seed and each span's device)")
    return secondaries


def span_texture(
    *, spec: FigurationSpec, owners: OwnerSchedule, phrase_index: int, base_subdivision: int, formation: Formation,
    seat_targets: SeatTargets, corun: CoRunMaterial | None = None, secondary_coin: float | None = None,
    device: str | None = None,
) -> SpanTexture:
    """One span's texture over the formation's parts (nvoice_parts.md S26): the runner is the span's owner part and
    the principal the formation's principal beside it (`Formation.principal_of`, S4.5); a pedal span
    also its holder per bar, drawn by the render's own pick at the span's phrase index (C6); a span starting
    in a `solo` owner turn its principal seated tacet, `(T, rest)` (C7, C21; S1.4 B1)."""
    assert spec.figure_family is not None, (
        f"the span at bar {spec.start_bar} carries no figure family: every span of a spun-path Form is stamped "
        f"with one (device_isa, prelude_arch) before its texture is planned")
    family: str = spec.figure_family
    assert family in PRINCIPAL_BY_FAMILY, (
        f"the span at bar {spec.start_bar} runs figure family {family!r}, which has no principal row "
        f"({sorted(PRINCIPAL_BY_FAMILY)}); add it to constants_texture.PRINCIPAL_BY_FAMILY with its strike rule")
    owned: tuple[int, ...] = owners.owners(start=spec.start_bar, bars=spec.bars)
    assert owned == (spec.lead_part,) * spec.bars, (
        f"the span at bar {spec.start_bar} is led by part {spec.lead_part}, but the owner schedule says parts "
        f"{owned}: the span and the schedule must be one statement")
    runner: int = owned[0]
    principal: int = formation.principal_of(runner)
    side: str = formation.partner_side(runner, principal)
    targets = (seat_target(seats=seat_targets, part=runner, above_runner=False),
               seat_target(seats=seat_targets, part=principal, above_runner=side == SIDE_ABOVE))
    pedal: bool = family == FIGURE_FAMILY_PEDAL
    cause: str = owners.turn_at(bar=spec.start_bar).cause
    holders: tuple[str, ...] = planned_holders(locus=span_locus(spec=spec, phrase_index=phrase_index,
                                                                base_subdivision=base_subdivision),
                                               bars=spec.bars) if pedal else ()
    return seated_texture(
        runner=runner, principal=principal, family=family, runner_target=targets[0], principal_target=targets[1],
        runner_above=side == SIDE_BELOW,
        cause=cause, principal_tacet=cause == OWNER_CAUSE_SOLO,
        holder_by_bar=holders,
        phrase_index=phrase_index if pedal else None, drawn_at_bar=spec.start_bar if pedal else None, corun=corun,
        secondaries=secondary_seats(
            runner=runner, principal=principal, principal_role=PRINCIPAL_BY_FAMILY[family][0], holders=holders,
            cause=cause, formation=formation, seat_targets=seat_targets, coin=secondary_coin, device=device))


def turn_line(*, turn: OwnerTurn, spans: list[FigurationSpec]) -> str:
    """The trace's one line for an owner turn (D003: the planned texture is stated). The runner is the turn's;
    the principal is stated span by span over the turn's bars, because one turn can hold several families
    (a develop turn crossing a sequence's shadow into a V/V suspension; the arch's last SPIN turn running into
    its pedals): `turn b20-27  runner v0 (develop) | v1 held b20-23, shadow b24, suspension b25-27 principal`,
    adjacent spans of one material stated once, and `turn b9-10  runner v1 (swap_turn) | v0 peer principal`
    when one material holds throughout. The marks of the hand-off INTO the turn follow its cause, sorted
    (figure_memory.md S5, S7.5): `turn b8-10  runner v1 (phase) mark echo | v0 peer principal`; an unmarked
    turn states none. A co-run turn names its co-owner (A3b): `turn b20-22  runner v0 (swell) co v1 | v1 corun
    principal`."""
    end: int = turn.start + turn.bars
    parts: list[tuple[int, int, str]] = []
    runner: int = -1
    principal: int = -1
    second: dict[int, list[tuple[int, int, str]]] = {}      # a secondary part -> its material runs (KB3.6a)
    for spec in sorted(spans, key=lambda f: f.start_bar):
        lo, hi = max(spec.start_bar, turn.start), min(spec.start_bar + spec.bars, end)
        if lo >= hi:
            continue
        texture: SpanTexture | None = spec.texture
        assert texture is not None, f"the span at bar {spec.start_bar} carries no planned texture to trace"
        runner, principal = texture.runner, texture.principal
        _extend(parts, lo, hi, next(s.material for s in texture.seats if s.klass == SEAT_CLASS_PRINCIPAL))
        for seat in (s for s in texture.seats if s.klass == SEAT_CLASS_SECONDARY):
            _extend(second.setdefault(seat.part, []), lo, hi, seat.material)
    assert parts and [bar for a, b, _m in parts for bar in range(a, b + 1)] == list(range(turn.start, end)), (
        f"the owner turn b{turn.start}-{end - 1} is not covered by the spans it states")
    marks: str = f" mark {' '.join(sorted(turn.mark))}" if turn.mark else ""
    co: str = "" if turn.co_owner is None else f" co v{turn.co_owner}"
    seconds: str = "".join(f" | v{part} {_spelled(runs)} secondary" for part, runs in sorted(second.items()))
    return (f"turn b{turn.start}-{end - 1}  runner v{runner} ({turn.cause}){marks}{co} | v{principal} "
            f"{_spelled(parts)} principal{seconds}")


def _extend(runs: list[tuple[int, int, str]], lo: int, hi: int, material: str) -> None:
    """Add bars lo..hi-1 of *material* to *runs*; adjacent spans of one material are one run."""
    if runs and runs[-1][2] == material and runs[-1][1] == lo - 1:
        runs[-1] = (runs[-1][0], hi - 1, material)
        return
    runs.append((lo, hi - 1, material))


def _spelled(runs: list[tuple[int, int, str]]) -> str:
    """One material alone, or each run as `material bA-B`."""
    return runs[0][2] if len(runs) == 1 else ", ".join(f"{m} b{a}" + (f"-{b}" if b > a else "") for a, b, m in runs)
