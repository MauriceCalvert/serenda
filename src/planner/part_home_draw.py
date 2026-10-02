"""The PART HOME draw (docs/Tier3_Design/nvoice_parts.md S3.1; T1c, output/nvoice_parts/t1/design.md S16).

Once per piece, keyed on the brief's seed (never `draw_offset`: a weave substitute re-draws the material, not the
homes), each part whose home is a CENTRE-ONLY drawn kind gets one whole-semitone home:
- `bound`: uniform over the integers of the part's authored compass-POSITION bound, converted on its own compass
  (a `band: own` part: its instrument's sounding range, as the census's `compass_of` reads the actuator's range; a
  `band: body` part: its body's union, `Scoring.voice_compass`), the ends rounded to the nearest semitone;
- `mined`: REFUSED by name until its promoted artefact (`data/mined/nvoice/part_homes/<class>.yaml`) exists -- it
  lands with its first formation, never a stand-in;
- `artefact_row` and `band_centre`: nothing drawn (the register frame's draw and the weave's band midpoint).
Every draw is truncated to the part's planning band. A HOME GROUP's members draw in member order, in one pass with
no retry: each after the first is also truncated to within the group's `max_gap` G of the previous member's home,
so no sign is drawn and no order declared; an empty interval throws, naming the group, the pair and the intervals.
Each part draws on its own stream, `SEED_PART_HOME_SALT + REG_VOICE_SALT_STRIDE * part`.

No shipped consort binds a formation with a drawn home, and compose does not call the draw before its reader (the
weave window, T1d) lands: the trio census (`tools/t1_trio_census.py`) draws
it from `tools/nvoice_plan_read.plan_read`'s scoring and seed.
"""
import math

from axis_draw.axis_streams import axis_rng
from common.constants_formation import GAP_MINED, HOME_BOUND, HOME_KINDS_DRAWN, HOME_MINED, PART_BAND_OWN
from common.constants_planner_axes import REG_VOICE_SALT_STRIDE, SEED_PART_HOME_SALT
from common.domain import Scoring
from common.domain_formation import Formation, HomeGroup, PartSpec
from common.domain_part_homes import PartHome, PartHomes

Interval = tuple[int, int]


def _semitone(x: float) -> int:
    """The nearest whole semitone, halves up (a home is a key, never a fraction of one)."""
    return math.floor(x + 0.5)


def _bound_interval(*, scoring: Scoring, part: PartSpec, index: int) -> Interval:
    """The part's position bound as MIDI on its own compass (module docstring)."""
    inst = scoring.assignments[index]
    lo, hi = (inst.sounding_low, inst.sounding_high) if part.band == PART_BAND_OWN else scoring.voice_compass()[index]
    assert part.home.position is not None, f"part {part.name!r}: a bound home carries a position (formation_rules)"
    p0, p1 = part.home.position
    return _semitone(lo + p0 * (hi - lo)), _semitone(lo + p1 * (hi - lo))


def _draw_order(formation: Formation) -> list[tuple[PartSpec, HomeGroup | None, str | None]]:
    """(part, its group, the previous member) for every drawn part: a group's members in member order where its
    first member falls in part order, every ungrouped part in part order."""
    group_of = {m: g for g in formation.home_groups for m in g.members}
    order: list[tuple[PartSpec, HomeGroup | None, str | None]] = []
    seen: set[str] = set()
    for part in formation.parts:
        if part.name in seen or part.home.kind not in HOME_KINDS_DRAWN:
            continue
        group = group_of.get(part.name)
        members = group.members if group is not None else (part.name,)
        for previous, member in zip((None, *members), members):
            order.append((formation.parts[formation.index(member)], group, previous))
            seen.add(member)
    return order


def _drawable(scoring: Scoring) -> Formation:
    """The scoring's formation, refused when it carries none or draws a home no draw exists for yet."""
    formation = scoring.formation
    assert formation is not None, "the part home draw reads the scoring's formation; this scoring carries none"
    mined = [p.name for p in formation.parts if p.home.kind == HOME_MINED]
    mined += [str(list(g.members)) for g in formation.home_groups if g.max_gap.kind == GAP_MINED]
    assert not mined, (
        f"formation {formation.name!r}: {mined} draw a MINED home or gap, whose promoted artefact "
        f"(data/mined/nvoice/part_homes/<class>.yaml, nvoice_parts.md S3.1) does not exist yet; promote it first")
    return formation


def bound_end_homes(*, scoring: Scoring, high: bool) -> PartHomes:
    """Every drawn part's home at the LOW (or *high*) end of its bound truncated to its planning band: S3.4's
    two-end rule for a SEED-BLIND reader (the subject register gate, memoised per binding), which admits what both
    ends admit. The group window is not applied: an end is a bound, not a draw."""
    formation = _drawable(scoring)
    band = scoring.voice_planning_band()
    homes: list[PartHome] = []
    for part, _group, _previous in sorted(_draw_order(formation), key=lambda row: formation.index(row[0].name)):
        index = formation.index(part.name)
        assert part.home.kind == HOME_BOUND and part.home.half_width is not None, f"{part.name}: {part.home}"
        bound = _bound_interval(scoring=scoring, part=part, index=index)
        lo, hi = max(bound[0], band[index][0]), min(bound[1], band[index][1])
        assert lo <= hi, f"formation {formation.name!r} part {part.name!r}: bound {bound} misses band {band[index]}"
        homes.append(PartHome(part=index, centre=hi if high else lo, half_width=part.home.half_width))
    return PartHomes(homes=tuple(homes))


def draw_part_homes(*, scoring: Scoring, seed: int) -> PartHomes:
    """The piece's drawn part homes (module docstring)."""
    formation = _drawable(scoring)
    band = scoring.voice_planning_band()
    homes: dict[int, PartHome] = {}
    for part, group, previous in _draw_order(formation):
        index = formation.index(part.name)
        assert index in scoring.assignments, f"formation part {part.name!r} (index {index}) has no instrument"
        assert part.home.kind == HOME_BOUND and part.home.half_width is not None, (
            f"formation {formation.name!r} part {part.name!r}: a home group couples DRAWN homes only, got a "
            f"{part.home.kind} home")
        bound = _bound_interval(scoring=scoring, part=part, index=index)
        lo, hi = max(bound[0], band[index][0]), min(bound[1], band[index][1])
        near: Interval | None = None
        if previous is not None:
            assert group is not None and group.max_gap.semitones is not None, f"a bound gap states G: {group}"
            prev_home = homes[formation.index(previous)].centre
            near = (prev_home - group.max_gap.semitones, prev_home + group.max_gap.semitones)
            lo, hi = max(lo, near[0]), min(hi, near[1])
        assert lo <= hi, (
            f"formation {formation.name!r} part {part.name!r}: no home -- its bound {bound}, planning band "
            f"{band[index]} and the home group {list(group.members) if group else []} window {near} (within G of "
            f"{previous!r}) do not meet; the formation's bound or its binding's instruments must change")
        rng = axis_rng(seed=seed, salt=SEED_PART_HOME_SALT + REG_VOICE_SALT_STRIDE * index)
        homes[index] = PartHome(part=index, centre=rng.randint(lo, hi), half_width=part.home.half_width)
    return PartHomes(homes=tuple(homes[i] for i in sorted(homes)))
