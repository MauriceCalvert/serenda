"""The PART HOME draw (docs/Tier3_Design/nvoice_parts.md S3.1; T1c, output/nvoice_parts/t1/design.md S16).

Once per piece, keyed on the brief's seed (never `draw_offset`: the plan walk's later draw re-draws the material, not the
homes), each part whose home is a CENTRE-ONLY drawn kind gets one whole-semitone home:
- `bound`: uniform over the integers of the part's authored compass-POSITION bound, converted on its own compass
  (a `band: own` part: its instrument's sounding range, as the census's `compass_of` reads the actuator's range; a
  `band: body` part: its body's union, `Scoring.voice_compass`), the ends rounded to the nearest semitone;
- `mined` (stage O, output/nvoice_parts/o/design.md S4): the class's per-movement home POSITIONS of the part, read
  from its promoted artefact (`data/mined/nvoice/part_homes/<class>.yaml`, `planner.part_homes_load`), each
  converted on the part's own compass as a bound is and rounded to the semitone (a home is a key: the conversion
  returns Bach's own MIDI homes on the compass the census read them on); the sample is truncated, then the register
  frame's fixed-consumption inverse-CDF (`quantile_draw`) draws from what remains, rounded to the semitone. A
  truncation that leaves no movement of the sample throws, naming the intervals -- never a clamp, never a median;
- `artefact_row` and `band_centre`: nothing drawn (the register frame's draw and the weave's band midpoint).
Every draw is truncated to the part's planning band. A HOME GROUP's members draw in member order, in one pass with
no retry: each after the first is also truncated to within the group's `max_gap` G of the previous member's home,
so no sign is drawn and no order declared; an empty interval throws, naming the group, the pair and the intervals.
G is the group's `bound` semitones, or for a `mined` gap the nearest-rank p90 of the class's per-movement |gaps| of
the pair (S2.2), rounded to the semitone.
Each part draws on its own stream, `SEED_PART_HOME_SALT + REG_VOICE_SALT_STRIDE * part`.

Compose draws once per piece, where the plan is finalised (`formal_planner._finalize_plan`), and every stage reads
`FormalPlan.part_homes` (his R16, 2026-10-05; plan_fidelity_spec.md S27); the seed-blind subject register gate reads both ends of
each drawn part's sample through `bound_end_homes`; the trio census (`tools/research/t1_trio_census.py`) draws it from
`tools/research/nvoice_plan_read.plan_read`'s scoring and seed.
"""
import math

from axis_draw.axis_streams import axis_rng
from common.constants_formation import GAP_MINED, HOME_KINDS_DRAWN, HOME_MINED, PART_BAND_OWN
from common.constants_planner_axes import REG_VOICE_SALT_STRIDE, SEED_PART_HOME_SALT
from common.domain import Scoring
from common.domain_formation import Formation, HomeGroup, PartSpec
from common.domain_part_homes import PartHome, PartHomes
from planner.part_homes_load import load_part_homes
from planner.register_frame_quantile import quantile_draw

# G of a mined gap: "their p90" (nvoice_parts.md S2.2), nearest rank.
_GAP_QUANTILE: float = 0.9

Interval = tuple[int, int]


def _semitone(x: float) -> int:
    """The nearest whole semitone, halves up (a home is a key, never a fraction of one)."""
    return math.floor(x + 0.5)


def _sample(*, scoring: Scoring, part: PartSpec, index: int) -> list[int]:
    """A drawn part's home sample in MIDI on its compass (module docstring): a bound's two ends, or a mined class's
    per-movement homes."""
    inst = scoring.assignments[index]
    lo, hi = (inst.sounding_low, inst.sounding_high) if part.band == PART_BAND_OWN else scoring.voice_compass()[index]
    if part.home.kind == HOME_MINED:
        cls, _, name = part.home.artefact.partition("/")
        positions: tuple[float, ...] = load_part_homes(cls).positions(name)
    else:
        assert part.home.position is not None, f"part {part.name!r}: a bound home carries a position (formation_rules)"
        positions = part.home.position
    return [_semitone(lo + p * (hi - lo)) for p in positions]


def _gap(group: HomeGroup) -> int:
    """G: the group's authored semitones, or the nearest-rank p90 of its mined pair's per-movement gaps."""
    if group.max_gap.kind != GAP_MINED:
        assert group.max_gap.semitones is not None, f"a bound gap states G: {group}"
        return group.max_gap.semitones
    cls, _, pair = group.max_gap.artefact.partition("/")
    gaps = sorted(load_part_homes(cls).gaps(pair))
    return _semitone(gaps[math.ceil(_GAP_QUANTILE * len(gaps)) - 1])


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


def _formation(scoring: Scoring) -> Formation:
    formation = scoring.formation
    assert formation is not None, "the part home draw reads the scoring's formation; this scoring carries none"
    return formation


def bound_end_homes(*, scoring: Scoring, high: bool) -> PartHomes:
    """Every drawn part's home at the LOW (or *high*) end of its sample (a bound's ends, a mined spread's extremes)
    truncated to its planning band: S3.4's two-end rule for a SEED-BLIND reader (the subject register gate, memoised
    per binding), which admits what both ends admit. The group window is not applied: an end is a bound, not a draw."""
    formation = _formation(scoring)
    band = scoring.voice_planning_band()
    homes: list[PartHome] = []
    for part, _group, _previous in sorted(_draw_order(formation), key=lambda row: formation.index(row[0].name)):
        index = formation.index(part.name)
        assert part.home.kind in HOME_KINDS_DRAWN and part.home.half_width is not None, f"{part.name}: {part.home}"
        sample = _sample(scoring=scoring, part=part, index=index)
        lo, hi = max(min(sample), band[index][0]), min(max(sample), band[index][1])
        assert lo <= hi, f"formation {formation.name!r} part {part.name!r}: sample {sample} misses band {band[index]}"
        homes.append(PartHome(part=index, centre=hi if high else lo, half_width=part.home.half_width))
    return PartHomes(homes=tuple(homes))


def draw_part_homes(*, scoring: Scoring, seed: int) -> PartHomes:
    """The piece's drawn part homes (module docstring)."""
    formation = _formation(scoring)
    band = scoring.voice_planning_band()
    homes: dict[int, PartHome] = {}
    for part, group, previous in _draw_order(formation):
        index = formation.index(part.name)
        assert index in scoring.assignments, f"formation part {part.name!r} (index {index}) has no instrument"
        assert part.home.kind in HOME_KINDS_DRAWN and part.home.half_width is not None, (
            f"formation {formation.name!r} part {part.name!r}: a home group couples DRAWN homes only, got a "
            f"{part.home.kind} home")
        sample = _sample(scoring=scoring, part=part, index=index)
        lo, hi = max(min(sample), band[index][0]), min(max(sample), band[index][1])
        near: Interval | None = None
        if previous is not None:
            assert group is not None, f"part {part.name!r} follows {previous!r} outside a home group"
            prev_home, gap = homes[formation.index(previous)].centre, _gap(group)
            near = (prev_home - gap, prev_home + gap)
            lo, hi = max(lo, near[0]), min(hi, near[1])
        kept = [v for v in sample if lo <= v <= hi]
        assert lo <= hi and (kept or part.home.kind != HOME_MINED), (
            f"formation {formation.name!r} part {part.name!r}: no home -- its {part.home.kind} sample "
            f"{(min(sample), max(sample))}, planning band {band[index]} and the home group "
            f"{list(group.members) if group else []} window {near} (within G of {previous!r}) leave no movement of the "
            f"sample; the formation's source or its binding's instruments must change")
        rng = axis_rng(seed=seed, salt=SEED_PART_HOME_SALT + REG_VOICE_SALT_STRIDE * index)
        centre = _semitone(quantile_draw(rng=rng, values=kept)) if part.home.kind == HOME_MINED else rng.randint(lo, hi)
        homes[index] = PartHome(part=index, centre=centre, half_width=part.home.half_width)
    return PartHomes(homes=tuple(homes[i] for i in sorted(homes)))
