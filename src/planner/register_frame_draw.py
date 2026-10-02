"""Draw the per-piece RegisterFrame (register_authority_specs.md S4.2 / S12.2 B), by PART (nvoice_parts.md S3.1,
the parts core's K7).

The frame draws its OWN hull point from register_frame.yaml (the density hull point the spec
names is dark -- S12.0.1): adapt the artefact to a PlannerAxes, blend it through the extended
blend_vectors, then OVERRIDE the four contracted axes (home per row, apex_h and opening of the artefact's FIRST
row) with band-conditioned inverse-CDF quantile draws (operator ruling Q1) while the rest reuse the hull point.
The draw loops the scoring formation's parts in part order, each on the artefact row its home declares (`home:
{kind: artefact_row, row}`: the row is named by DATA, never "rank i on seat i"), and a part's salt is its base +
REG_VOICE_SALT_STRIDE x its PART index (the rank index it replaced: part 0 read the top rank, so the draw is the
same). The apex span and the quantile-drawn apex_h/opening belong to the part whose row is the artefact's first
(`RegisterArtefact.apex_row`). A 3-row artefact (preludes_3v) draws its middle row the same way (KB3.5). `apex_h` is
de-trended: the residual is drawn/blended and the piece's own log-length trend added back (S11.8). `shape` comes
from the max-weight movement (categorical). `home_shift` is None at S1 (M1 does not yet attest bimodality). Rung 0 (design S4.2): a
bounded conditioned redraw over a sub-seed, then a throw naming the infeasible field; the home clearance binds
each `Formation.order_pairs()` pair (adjacent parts of one body), never two players (S10.6 item 72), at the pair's
own floor (`register_frame_floors.pair_clearance`: the house clearance, or Bach's tightest home gap where tighter).
A 3-row artefact's companion geometry (KB3.8a.1) is projected onto the parts as the frame is built
(`register_companion_floors.companion_geometry`: the pair floors, A2, each part's member band re-centred on its drawn
home, the POPULATION's band since KB3.8a.3); a 2-row artefact states none, so the frame carries none.
"""
import math

from axis_draw.axis_artefact import MovementRow, PlannerAxes
from axis_draw.axis_hull import blend_vectors
from axis_draw.axis_streams import axis_rng
from common.constants import (CLOSE_LEAD_IN_BARS,
                              REG_VOICE_SALT_STRIDE, SEED_AXIS_HULL_SALT, SEED_REG_APEX_SALT,
                              SEED_REG_HOME_SALT, SEED_REG_OPENING_SALT)
from common.constants_formation import HOME_ARTEFACT_ROW
from common.domain import Scoring
from common.domain_formation import Formation
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from planner.register_companion_floors import companion_geometry, population_bands
from planner.register_frame_axes import marginal, register_axes
from planner.register_frame_floors import pair_clearance
from planner.register_frame_load import RegisterArtefact, load_register_frame
from planner.register_frame_quantile import band_nearest_mode, quantile_draw
from planner.register_rank_rows import RegisterMovement

_FRAME_REDRAW_LIMIT: int = 8      # rung-0 bounded redraw budget (design S4.2)
_REDRAW_STRIDE: int = 10_000      # sub-seed offset per redraw attempt


def draw_frame(*, scoring: Scoring, slice_name: str, total_bars: int, seed: int) -> RegisterFrame:
    """The piece's RegisterFrame, redrawn on a sub-seed until rung-0 feasible or throwing."""
    artefact = load_register_frame(slice_name=slice_name)
    axes = register_axes(artefact=artefact)
    violations: list[str] = []
    for attempt in range(_FRAME_REDRAW_LIMIT):
        frame = _draw(artefact=artefact, axes=axes, scoring=scoring, total_bars=total_bars,
                      seed=seed + attempt * _REDRAW_STRIDE)
        violations = _feasibility_violations(frame=frame, scoring=scoring, total_bars=total_bars, artefact=artefact)
        if not violations:
            return frame
    assert False, (
        f"register frame infeasible for {slice_name} seed {seed} after "
        f"{_FRAME_REDRAW_LIMIT} redraws: {violations}")


def _draw(*, artefact: RegisterArtefact, axes: PlannerAxes, scoring: Scoring, total_bars: int,
          seed: int) -> RegisterFrame:
    blended, sources, weights = blend_vectors(
        rng=axis_rng(seed=seed, salt=SEED_AXIS_HULL_SALT), axes=axes)
    dominant = _dominant_movement(artefact=artefact, axes=axes, sources=sources, weights=weights)
    trend = artefact.apex_h_log_slope * math.log(total_bars)
    apex_row = artefact.apex_row
    home, shape, opening, apex_midi, gather = {}, {}, {}, {}, {}
    part_rows = _part_rows(artefact=artefact, scoring=scoring)
    for part, row in part_rows:
        half_width = max(1, round(blended[axes.column(name=f"home_sd_{row}")] / 2))
        centre = _home_centre(artefact=artefact, row=row, scoring=scoring, part=part, half_width=half_width, seed=seed)
        home[part] = HomeBand(centre=centre, half_width=half_width)
        shape[part] = dominant.params[row].shape
        apex_res = (_quantile_field(artefact=artefact, field="apex_h_res", row=row, salt=SEED_REG_APEX_SALT,
                                    part=part, seed=seed)
                    if row == apex_row else blended[axes.column(name=f"apex_h_res_{row}")])
        apex_midi[part] = round(centre + apex_res + trend)
        opening[part] = round(_quantile_field(artefact=artefact, field="opening", row=row,
                                              salt=SEED_REG_OPENING_SALT, part=part, seed=seed)
                              if row == apex_row else blended[axes.column(name=f"opening_{row}")])
        gather[part] = round(centre + blended[axes.column(name=f"gather_{row}")])
    apex_part = next(part for part, row in part_rows if row == apex_row)
    geometry = companion_geometry(floors=artefact.companion_floors, formation=_formation_of(scoring=scoring),
                                  part_rows=part_rows, home=home,
                                  bands=population_bands(movements=artefact.movements, rows=artefact.rows))
    return RegisterFrame(
        home=home, shape=shape, opening=opening,
        apex=_apex_span(apex_shape=shape[apex_part], apex_frac=blended[axes.column(name=f"apex_frac_{apex_row}")],
                        total_bars=total_bars, midi=apex_midi),
        gather=GatherSpec(bars_from_end=CLOSE_LEAD_IN_BARS, target_by_voice=gather),
        home_shift=None, pair_floors=geometry.pair_floors, companion_floor=geometry.companion_floor,
        member_band=geometry.member_band)


def _formation_of(*, scoring: Scoring) -> Formation:
    assert scoring.formation is not None, (
        "the register frame is drawn by PART (nvoice_parts.md S3.1), but this scoring carries no formation, so no "
        "part names its artefact row and no pair its order; score the piece from its formation "
        "(driver_scoring.scoring_from_formation)")
    return scoring.formation


def _part_rows(*, artefact: RegisterArtefact, scoring: Scoring) -> tuple[tuple[int, str], ...]:
    """(part, row) for every part of the scoring's formation, in part order: the artefact row the part's home
    declares. The parts claim the artefact's rows one to one, so a frame frames every part and every row."""
    formation = _formation_of(scoring=scoring)
    where = f"{artefact.slice_name}: formation {formation.name!r}"
    for p in formation.parts:
        assert p.home.kind == HOME_ARTEFACT_ROW, (
            f"{where} part {p.name!r} has a {p.home.kind} home -- a frame-drawing genre's parts take artefact_row "
            f"homes; {p.home.kind} homes are drawn from T1 (nvoice_parts.md S3.1)")
        assert p.home.row in artefact.rows, (
            f"{where} part {p.name!r} reads artefact row {p.home.row!r}, which the artefact does not carry; its "
            f"rows are {list(artefact.rows)}")
    rows = tuple(p.home.row for p in formation.parts)
    assert sorted(rows) == sorted(artefact.rows) and sorted(scoring.assignments) == list(range(len(rows))), (
        f"{where} reads rows {list(rows)} on a scoring seating {sorted(scoring.assignments)}; the artefact carries "
        f"{list(artefact.rows)} -- a frame frames every part and every row, one row per seated part, so a "
        f"{len(rows)}-part genre points register_slice at a {len(rows)}-row artefact")
    return tuple(enumerate(rows))


def _dominant_movement(*, artefact: RegisterArtefact, axes: PlannerAxes, sources: tuple[MovementRow, ...],
                       weights: tuple[float, ...]) -> RegisterMovement:
    """The max-weight source movement (categorical shape draw, S12.2 B.3), mapped back by its POSITION among the
    axes' rows, which `register_axes` builds one per artefact movement in artefact order -- a triple-keyed artefact's
    rows carry no id (#0484), and for an id-keyed one the position names the same movement as its unique id."""
    dominant = sources[weights.index(max(weights))]
    positions = [i for i, row in enumerate(axes.movements) if row is dominant]
    assert len(positions) == 1 and len(axes.movements) == len(artefact.movements), (
        f"{artefact.slice_name}: the hull's dominant source is not one of the axes' rows (found at {positions}), or "
        f"the axes hold {len(axes.movements)} rows for {len(artefact.movements)} movements -- the axes must be "
        f"register_axes(artefact) itself")
    return artefact.movements[positions[0]]


def _home_centre(*, artefact: RegisterArtefact, row: str, scoring: Scoring, part: int, half_width: int,
                 seed: int) -> float:
    """Band-conditioned quantile: split the row's home marginal at its valley, keep the mode nearest
    the part's own-instrument band centre, draw within [band_lo+hw, band_hi-hw]."""
    inst = scoring.assignments[part]
    band_lo, band_hi = inst.planning_low(), inst.planning_high()
    mode = band_nearest_mode(values=marginal(artefact=artefact, field="home", row=row),
                             band_centre=(band_lo + band_hi) / 2)
    rng = axis_rng(seed=seed, salt=SEED_REG_HOME_SALT + REG_VOICE_SALT_STRIDE * part)
    return quantile_draw(rng=rng, values=mode, lo=band_lo + half_width, hi=band_hi - half_width)


def _quantile_field(*, artefact: RegisterArtefact, field: str, row: str, salt: int,
                    part: int, seed: int) -> float:
    rng = axis_rng(seed=seed, salt=salt + REG_VOICE_SALT_STRIDE * part)
    return quantile_draw(rng=rng, values=marginal(artefact=artefact, field=field, row=row))


def _apex_span(*, apex_shape: str, apex_frac: float, total_bars: int,
               midi: dict[int, int]) -> ApexSpan:
    """late_singleton -> a tight window at the apex_frac position; every corridor/crest class ->
    the ceiling-corridor 1..total_bars (design S4.1 apex-supremacy inversion)."""
    if apex_shape != "late_singleton":
        return ApexSpan(bar_lo=1, bar_hi=total_bars, midi_by_voice=midi)
    centre = round(apex_frac * total_bars)  # lawcheck: L028 apex_frac is a fraction OF the piece; x total_bars is its absolute bar
    return ApexSpan(bar_lo=min(max(centre - 1, 1), total_bars),
                    bar_hi=min(max(centre + 1, 1), total_bars), midi_by_voice=midi)


def _feasibility_violations(*, frame: RegisterFrame, scoring: Scoring,
                            total_bars: int, artefact: RegisterArtefact) -> list[str]:
    compass = scoring.voice_compass()
    out: list[str] = []
    for voice, band in frame.home.items():
        inst = scoring.assignments[voice]
        if not inst.planning_low() <= band.centre - band.half_width or \
                not band.centre + band.half_width <= inst.planning_high():
            out.append(f"home v{voice} {band.centre:.1f}+/-{band.half_width} escapes band")
        if frame.apex.midi_by_voice[voice] > compass[voice][1]:
            out.append(f"apex v{voice} {frame.apex.midi_by_voice[voice]} over ceiling")
    if not (1 <= frame.apex.bar_lo and frame.apex.bar_hi <= total_bars):
        out.append(f"apex bars {frame.apex.bar_lo}..{frame.apex.bar_hi} escape 1..{total_bars}")
    # The home clearance binds one body's adjacent parts (Formation.order_pairs(), upper first), never two
    # players: a distinct-body pair may share a band (nvoice_parts.md S3.1 "Feasibility", S10.6 item 72), each pair
    # at its own floor (`register_frame_floors.pair_clearance`, KB3.5).
    formation = _formation_of(scoring=scoring)
    for upper, lower in formation.order_pairs():
        floor = pair_clearance(artefact=artefact, upper_row=formation.parts[upper].home.row,
                               lower_row=formation.parts[lower].home.row)
        if frame.home[upper].centre - frame.home[lower].centre < floor:
            out.append(f"home clearance v{upper}-v{lower} below its pair floor {floor:.2f}")
    return out
