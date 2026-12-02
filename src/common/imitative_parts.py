"""The imitative Form's PART RULES (docs/Tier3_Design/nvoice_parts.md S10.6 item 122; the parts core's K10).

Which parts the imitative lead cycles through, which part an entry seats beside its lead (the COMPANION), which
part leads an episode and which follows it (the episode's follower is its lead's companion), and the top-to-bottom
order of a set of parts before T1's home windows. Read by the imitative model and the entry planner (the lead
schedule, the companions, the entry registers), the episode planner (executor layer: the episode's lead and its
planned follower, `EpisodeSpec.follower_voice`, which the register events and the render then read) and the
compass-overlap guard, so it lives in `common/` (A009: the executor and the checker may not import `planner/`;
`common/close_order.py` is the precedent).

`entry_parts` reads a planned entry instead: its lead and the companion the plan SEATED there (the one other
`EntrySpec.octaves` key), the one statement the entry renderer, its stretto record and the checker's attests
share (the parts core's WS2, item 164).

The other rules read only the formation's topology -- `Formation.first_in_order()`, `foundation()`, `eligible`,
`index()` and `partner_side()` -- never `principal_of` (trio_3 led by its middle part and obbligato_1 led by its
foundation name another part) and never an index literal. On every shipped formation the rules equal the old
dense-layout reads (the loader keeps the foundation the LAST part, item 62).

The rules run over the THEMATIC parts, the formation's `eligible` (docs/Tier3_Design/trio_continuo.md S3): where the
foundation is not eligible the part the first part pairs with is the last eligible part, and a part outside `eligible`
is refused as a lead. Every shipped formation makes every part eligible (the trio continuo's accompanied parts were
deleted with its stage, 2026-10-07, and `formation_rules` refuses a part outside `eligible`), so there the thematic
foundation IS the foundation and nothing moves.
"""
from collections.abc import Iterable

from common.constants_formation import SIDE_ABOVE
from common.domain_formation import Formation
from common.domain_plan import EntrySpec


def _assert_imitative(formation: Formation | None) -> Formation:
    """*formation*, narrowed and checked: a scoring's formation is stated (a scoring built without one reaches the
    part rules as None and is refused by name, never by an AttributeError downstream), an imitative formation has
    two or more parts, and its foundation is not its first part."""
    assert formation is not None, (
        "the imitative part rules read the parts from the scoring's formation, and this scoring carries no "
        "formation; score the piece from its formation binding (driver_scoring.scoring_from_formation)")
    assert len(formation.parts) >= 2, (
        f"formation {formation.name!r} has {len(formation.parts)} part(s); the imitative Form's part rules need "
        f"two or more (a lead and a companion): score the piece on a formation of two or more parts")
    assert formation.foundation() != formation.first_in_order(), (
        f"formation {formation.name!r}: its foundation is its first part; the imitative part rules pair the first "
        f"part with the foundation, which the loader keeps the LAST part (nvoice_parts.md S10.6 item 62)")
    first: str = formation.parts[formation.first_in_order()].name
    assert first in formation.eligible and len(formation.eligible) >= 2, (
        f"formation {formation.name!r}: eligible {list(formation.eligible)}; the imitative part rules pair the "
        f"first part {first!r} with a second thematic part, so both must be eligible (trio_continuo.md S3)")
    return formation


def _assert_part(formation: Formation, part: int, what: str) -> None:
    assert 0 <= part < len(formation.parts), (
        f"formation {formation.name!r} has parts 0..{len(formation.parts) - 1}; {what} {part} is none of them")


def _assert_thematic(formation: Formation, part: int, what: str) -> None:
    """*part* is a part of *formation* and one of its THEMATIC parts (`eligible`): only those lead, take a companion
    or follow an episode -- a part outside `eligible` (trio_continuo.md S3) does none of them."""
    _assert_part(formation, part, what)
    assert formation.parts[part].name in formation.eligible, (
        f"formation {formation.name!r}: {what} {part} ({formation.parts[part].name!r}) is not eligible and never "
        f"leads; only the parts {list(formation.eligible)} take part in the imitative rules")


def _thematic_foundation(formation: Formation) -> int:
    """The bass of the THEMATIC texture: the formation's foundation where it is eligible (every shipped formation),
    else the last eligible part in part order -- the lowest line that carries the subject when the foundation is not
    thematic (trio_continuo.md S3, its walking bass; the stage was deleted 2026-10-07)."""
    foundation: int = formation.foundation()
    if formation.parts[foundation].name in formation.eligible:
        return foundation
    return max(lead_cycle(formation))


def lead_cycle(formation: Formation | None) -> tuple[int, ...]:
    """The parts the imitative lead cycles through (the input of `LeadSchedule`): the formation's `eligible`
    parts, in part order. The exposition takes its first pass."""
    formation = _assert_imitative(formation)
    return tuple(sorted(formation.index(name) for name in formation.eligible))


def companion(formation: Formation | None, lead: int) -> int:
    """The part an entry led by *lead* seats beside it, and an episode led by *lead* is followed by: the thematic
    foundation (`_thematic_foundation`: the foundation, or the last eligible part where the foundation only
    accompanies) when *lead* is the formation's first part, else the first part. (Whether an entry seats one is its
    caller's: the first exposition entry seats none.)"""
    formation = _assert_imitative(formation)
    _assert_thematic(formation, lead, "lead")
    first: int = formation.first_in_order()
    seated: int = _thematic_foundation(formation) if lead == first else first
    assert seated != lead, f"formation {formation.name!r}: lead {lead} cannot be its own companion"
    return seated


def entry_parts(spec: EntrySpec) -> tuple[int, int | None]:
    """The parts a PLANNED entry is seated on: its lead (`lead_voice`), then the one companion the plan seated
    beside it -- the one `spec.octaves` key that is not the lead (the planner writes the lead's key first, from
    `companion` above, which the `.trace` prints) -- or None where it seats none (the first exposition entry).
    One statement of the rule, read by the entry renderer (the parts it sounds), its stretto record
    (`entry_renderer.rendered_strettos`, nvoice_parts.md S10.6 item 164) and the checker's attests (the part a
    delayed copy is owed in)."""
    seated_besides: list[int] = [v for v in spec.octaves if v != spec.lead_voice]
    assert len(seated_besides) <= 1, (
        f"the entry plan seats at most one companion part beside the lead; entry at bar {spec.bar} seats "
        f"{seated_besides} beside lead {spec.lead_voice}; fix the entry planner, which seats the lead and its one "
        f"companion (planner.entry_planner_lines._fit_and_assign, common.imitative_parts.companion)")
    return spec.lead_voice, (seated_besides[0] if seated_besides else None)


def episode_lead(formation: Formation | None, previous_lead: int | None) -> int:
    """The part that leads an episode -- the one that did not lead the entry before it: the thematic foundation
    (`_thematic_foundation`), unless the previous entry was led by it, then the first part; the thematic foundation
    with no previous entry. An INPUT to T1's owner turns (item 122), never read back from them."""
    formation = _assert_imitative(formation)
    bass: int = _thematic_foundation(formation)
    if previous_lead is None:
        return bass
    _assert_thematic(formation, previous_lead, "previous lead")
    return formation.first_in_order() if previous_lead == bass else bass


def vertical_order(formation: Formation | None, parts: Iterable[int]) -> tuple[int, ...]:
    """*parts* top to bottom before T1's home windows: the formation's `register_order` where it declares one, else
    part order, which every pair of them must agree with under
    `Formation.partner_side`'s interim (a body's declared order within a body, part order across bodies). A
    formation whose body order contradicts its part order has no such interim order and is refused, naming T1."""
    formation = _assert_imitative(formation)
    chosen: tuple[int, ...] = tuple(sorted(parts))
    for part in chosen:
        _assert_part(formation, part, "part")
    assert len(set(chosen)) == len(chosen), f"formation {formation.name!r}: parts {list(chosen)} repeat a part"
    rank: dict[str, int] = {n: i for i, n in enumerate(formation.register_order or [p.name for p in formation.parts])}
    ordered: tuple[int, ...] = tuple(sorted(chosen, key=lambda part: rank[formation.parts[part].name]))
    for i, upper in enumerate(ordered):
        for lower in ordered[i + 1:]:
            assert formation.partner_side(runner=lower, partner=upper) == SIDE_ABOVE, (
                f"formation {formation.name!r}: part {upper} precedes part {lower} in part order but its body's "
                f"declared order seats it below; the vertical order of parts whose body order contradicts their "
                f"part order is T1's (the home windows decide it, nvoice_parts.md S10.6 item 121)")
    return ordered
