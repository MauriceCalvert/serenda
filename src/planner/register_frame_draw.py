"""Draw the per-piece RegisterFrame (register_authority_specs.md S4.2 / S12.2 B).

The frame draws its OWN hull point from register_frame.yaml (the density hull point the spec
names is dark -- S12.0.1): adapt the artefact to a PlannerAxes, blend it through the extended
blend_vectors, then OVERRIDE the four contracted axes (home per rank, apex_h and opening of the top
rank) with band-conditioned inverse-CDF quantile draws (operator ruling Q1) while the rest
reuse the hull point. The artefact's ranks map to the scoring's seated voices in register order (rank i ->
the layout's i-th voice), and a rank's salt is its base + REG_VOICE_SALT_STRIDE x its rank index (S1.0 C9: at
two ranks the rank index IS the voice). A 3-rank artefact's inner frame is drawn from S2. `apex_h` is de-trended: the residual is drawn/blended and the piece's own
log-length trend added back (S11.8). `shape` comes from the max-weight movement (categorical).
`home_shift` is None at S1 (M1 does not yet attest bimodality). Rung 0 (design S4.2): a bounded
conditioned redraw over a sub-seed, then a throw naming the infeasible field.
"""
import math

from axis_draw.axis_artefact import MovementRow, PlannerAxes
from axis_draw.axis_hull import blend_vectors
from axis_draw.axis_streams import axis_rng
from common.constants import (CLOSE_LEAD_IN_BARS, FIGURATION_SUPPORT_CLEARANCE,
                              REG_VOICE_SALT_STRIDE, SEED_AXIS_HULL_SALT, SEED_REG_APEX_SALT,
                              SEED_REG_HOME_SALT, SEED_REG_OPENING_SALT)
from common import voice_layout
from common.domain import Scoring
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from planner.register_frame_axes import marginal, register_axes
from planner.register_frame_load import RegisterArtefact, load_register_frame
from planner.register_frame_quantile import band_nearest_mode, quantile_draw
from common.constants_rank import RANK_BASS, RANK_TOP
from planner.register_rank_rows import RegisterMovement, inner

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
        violations = _feasibility_violations(frame=frame, scoring=scoring, total_bars=total_bars)
        if not violations:
            return frame
    assert False, (
        f"register frame infeasible for {slice_name} seed {seed} after "
        f"{_FRAME_REDRAW_LIMIT} redraws: {violations}")


def _draw(*, artefact: RegisterArtefact, axes: PlannerAxes, scoring: Scoring, total_bars: int,
          seed: int) -> RegisterFrame:
    blended, rows, weights = blend_vectors(
        rng=axis_rng(seed=seed, salt=SEED_AXIS_HULL_SALT), axes=axes)
    dominant = _dominant_movement(artefact=artefact, rows=rows, weights=weights)
    trend = artefact.apex_h_log_slope * math.log(total_bars)
    home, shape, opening, apex_midi, gather = {}, {}, {}, {}, {}
    for index, (voice, rank) in enumerate(_rank_voices(artefact=artefact, scoring=scoring)):
        half_width = max(1, round(blended[axes.column(name=f"home_sd_{rank}")] / 2))
        centre = _home_centre(artefact=artefact, rank=rank, scoring=scoring, voice=voice, index=index,
                              half_width=half_width, seed=seed)
        home[voice] = HomeBand(centre=centre, half_width=half_width)
        shape[voice] = dominant.params[rank].shape
        apex_res = (_quantile_field(artefact=artefact, field="apex_h_res", rank=rank,
                                    salt=SEED_REG_APEX_SALT, index=index, seed=seed)
                    if rank == RANK_TOP else blended[axes.column(name=f"apex_h_res_{rank}")])
        apex_midi[voice] = round(centre + apex_res + trend)
        opening[voice] = round(_quantile_field(artefact=artefact, field="opening", rank=rank,
                                               salt=SEED_REG_OPENING_SALT, index=index, seed=seed)
                               if rank == RANK_TOP else blended[axes.column(name=f"opening_{rank}")])
        gather[voice] = round(centre + blended[axes.column(name=f"gather_{rank}")])
    top: int = voice_layout.from_scoring(scoring=scoring).top
    return RegisterFrame(
        home=home, shape=shape, opening=opening,
        apex=_apex_span(shape_top=shape[top], apex_frac=blended[axes.column(name=f"apex_frac_{RANK_TOP}")],
                        total_bars=total_bars, midi=apex_midi),
        gather=GatherSpec(bars_from_end=CLOSE_LEAD_IN_BARS, target_by_voice=gather),
        home_shift=None)


def _rank_voices(*, artefact: RegisterArtefact, scoring: Scoring) -> tuple[tuple[int, str], ...]:
    """(voice, rank) for every rank, rank i on the scoring layout's i-th seated voice (register order). The outer
    ranks only: an inner rank's frame is S2's (RegisterFrame.inner)."""
    layout = voice_layout.from_scoring(scoring=scoring)
    assert not inner(artefact.ranks) and artefact.ranks == (RANK_TOP, RANK_BASS), (
        f"{artefact.slice_name}: ranks {artefact.ranks} -- the frame draw draws the two outer ranks; a 3-rank "
        f"frame (RegisterFrame.inner) is drawn from S2")
    assert layout.voice_count == len(artefact.ranks), (
        f"{artefact.slice_name}: {len(artefact.ranks)} ranks for a scoring seating {layout.voice_count} voices -- "
        f"a frame frames every seated voice, so a {layout.voice_count}-voice genre points register_slice at a "
        f"{layout.voice_count}-rank artefact")
    return ((layout.top, RANK_TOP), (layout.bass, RANK_BASS))


def _dominant_movement(*, artefact: RegisterArtefact, rows: tuple[MovementRow, ...],
                       weights: tuple[float, ...]) -> RegisterMovement:
    """The max-weight source movement (categorical shape draw, S12.2 B.3)."""
    dominant_id = rows[weights.index(max(weights))].movement_id
    return next(m for m in artefact.movements if m.movement_id == dominant_id)


def _home_centre(*, artefact: RegisterArtefact, rank: str, scoring: Scoring, voice: int, index: int,
                 half_width: int, seed: int) -> float:
    """Band-conditioned quantile: split the home marginal at its valley, keep the mode nearest
    the voice's own-instrument band centre, draw within [band_lo+hw, band_hi-hw]."""
    inst = scoring.assignments[voice]
    band_lo, band_hi = inst.planning_low(), inst.planning_high()
    mode = band_nearest_mode(values=marginal(artefact=artefact, field="home", rank=rank),
                             band_centre=(band_lo + band_hi) / 2)
    rng = axis_rng(seed=seed, salt=SEED_REG_HOME_SALT + REG_VOICE_SALT_STRIDE * index)
    return quantile_draw(rng=rng, values=mode, lo=band_lo + half_width, hi=band_hi - half_width)


def _quantile_field(*, artefact: RegisterArtefact, field: str, rank: str, salt: int,
                    index: int, seed: int) -> float:
    rng = axis_rng(seed=seed, salt=salt + REG_VOICE_SALT_STRIDE * index)
    return quantile_draw(rng=rng, values=marginal(artefact=artefact, field=field, rank=rank))


def _apex_span(*, shape_top: str, apex_frac: float, total_bars: int,
               midi: dict[int, int]) -> ApexSpan:
    """late_singleton -> a tight window at the apex_frac position; every corridor/crest class ->
    the ceiling-corridor 1..total_bars (design S4.1 apex-supremacy inversion)."""
    if shape_top != "late_singleton":
        return ApexSpan(bar_lo=1, bar_hi=total_bars, midi_by_voice=midi)
    centre = round(apex_frac * total_bars)  # lawcheck: L028 apex_frac is a fraction OF the piece; x total_bars is its absolute bar
    return ApexSpan(bar_lo=min(max(centre - 1, 1), total_bars),
                    bar_hi=min(max(centre + 1, 1), total_bars), midi_by_voice=midi)


def _feasibility_violations(*, frame: RegisterFrame, scoring: Scoring,
                            total_bars: int) -> list[str]:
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
    voices = sorted(frame.home)
    if len(voices) >= 2 and (frame.home[voices[0]].centre - frame.home[voices[-1]].centre
                             < FIGURATION_SUPPORT_CLEARANCE):
        out.append("home clearance below FIGURATION_SUPPORT_CLEARANCE")
    return out
