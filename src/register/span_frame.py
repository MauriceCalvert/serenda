"""Per-span / per-bar register frame shared by the VM realizer and the register planner.

The span's planned-texture read (`texture_of`: its runner, its principal and the side between them -- the one
read of the render and of every planner step after `planner.texture_plan`; nvoice_parts.md S03, the parts core's
K5), the one carrier comparison (`carrier_changes`, over the spans' lead parts, which `handover_bars` and
`planner.register_events` read), a part's seat target (`seat_target`), the figure's per-bar register target and the
per-bar base-position and imperfect-consonance primitives. The rank role binding it once held (`SpanRoles`,
finding #0072) was retired at K5: every reader reads the planned texture or the lead part.

Split out of figuration_renderer for M008 (module <=80 / function <=30). That module
was excised at T10 (ea2e17f3), so every caller imports from here directly.
"""

from fractions import Fraction

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from common.domain_seat_targets import SeatTargets
from common.domain_span_texture import SpanTexture
from register.seat_window import ceiling_for_slot
from register.skeleton import voice_base_pos
from theory.grid_harmony import slot_at


def seat_target(*, seats: SeatTargets, part: int, above_runner: bool) -> int:
    """*part*'s root-anchor SEAT target (concert MIDI) (nvoice_parts.md S3.3; the parts core's K4): the Form's
    target for the part, plus the principal lift when the part sits ABOVE its runner (*above_runner*, the side
    `Formation.partner_side` gives; False for the runner itself). A part the Form names no target for (an inner
    part) is refused: its target is its drawn HOME, which `planner.texture_preset_load.texture_seat_targets` seats every
    part at where the Form's table names an inner part none (KB3.6a)."""
    assert 0 <= part < len(seats.by_part), (
        f"seat targets {seats.name!r} cover parts 0..{len(seats.by_part) - 1}, not part {part}")
    target: int | None = seats.by_part[part]
    assert target is not None, (
        f"seat targets {seats.name!r} name no target for part {part} (no owner selector names it -- an inner "
        f"part): its seat target is its drawn home -- seat the piece through "
        f"texture_preset_load.texture_seat_targets with the register frame (KB3.6a)")
    return target + (seats.principal_lift if above_runner else 0)


def texture_of(*, spec: FigurationSpec) -> SpanTexture:
    """The span's PLANNED texture (nvoice_parts.md S03, S26-S27): its runner, principal, their side and seat
    targets, stamped by `planner.texture_plan` (or the chromatic probe's authored plan) -- the one read of it by
    the render and the planner steps after the texture plan, refused on a span that carries none (L021)."""
    assert spec.texture is not None, (
        f"the span at bar {spec.start_bar} carries no planned texture: every span of a spun-path Form is stamped by "
        f"planner.texture_plan before the register plan and the render read it (L021)")
    return spec.texture


def handover_bars(*, figurations: list[FigurationSpec]) -> frozenset[int]:
    """1-based bars whose NEXT bar is a SAME-voice figure ENTRY after a carrier swap: the LAST bar
    of a spun span immediately followed by a spun span whose figure rides the OTHER part. The peer
    of that last bar BECOMES the entry's figure, so it leads its close INTO it (#0333 Part 2). Only
    ADJACENT spun spans count -- a swap across a non-spun gap (a cadence) is not a seam bar; the
    gap breaks the approach and ``fig_register_target``'s forward-fill would hand a stale target
    across it. Pure function of the specs (A005)."""
    spun: dict[int, FigurationSpec] = {
        fg.start_bar: fg for fg in figurations if fg.spun_cell is not None}
    return frozenset(
        fg.start_bar + fg.bars - 1
        for fg in spun.values()
        if (nxt := spun.get(fg.start_bar + fg.bars)) is not None
        and carrier_changes(prev=fg, nxt=nxt))


def carrier_changes(*, prev: FigurationSpec, nxt: FigurationSpec) -> bool:
    """Whether the running figure rides another part in *nxt* than in *prev* -- the carrier changes hands between
    the two spans: their lead parts (the owner parts, `FigurationSpec.lead_part`) differ. The ONE comparison
    (A007) that `handover_bars` (the spun->spun seam gesture, #0333) and `planner.register_events._carrier_changes`
    (the entry seam, every adjacent pair) both read; which pairs count is each caller's. A span with no lead part
    (a Form that plans no owner schedule) has no carrier to hand over: refused."""
    assert prev.lead_part is not None and nxt.lead_part is not None, (
        f"the spans at bars {prev.start_bar} and {nxt.start_bar} lead parts {prev.lead_part} and {nxt.lead_part}: a "
        f"carrier change compares two spans' owner parts, so both must name one (a Form with an owner schedule)")
    return prev.lead_part != nxt.lead_part


def fig_register_target(*, spec: FigurationSpec, bar: int) -> int:
    """The FIGURE's register target (MIDI) for this ABSOLUTE bar: the per-bar target the planner laid down on the
    span's gait_variant (`planner.figure_register_trajectory.stamp_figure_register`, which stamps every span of a
    spun Form; A007: reusing GaitVariant.register_targets rather than a new spec field), so the figure's height
    traces the seed's global shape. A span with no trajectory is refused -- the seat-target fallback it once took
    was never reached on a compose, and a figure seated off the plan would be a render fallback (the parts core's
    K4). The planner MUST size register_targets to the whole piece (one entry per bar, 1-based), so an
    out-of-range bar is a planner bug too."""
    targets: tuple[int, ...] = (
        spec.gait_variant.register_targets if spec.gait_variant is not None else ()
    )
    assert targets, (
        f"the span at bar {spec.start_bar} carries no figure register trajectory: every span of a spun Form is "
        f"stamped by planner.figure_register_trajectory.stamp_figure_register before it is seated")
    assert 1 <= bar <= len(targets), (
        f"bar {bar} has no figure register target: the span's gait_variant carries "
        f"{len(targets)} register targets (must span the whole piece, absolute-bar "
        f"indexed). Fix the planner's draw_figuration_variety call, not the renderer."
    )
    return targets[bar - 1]


def _bar_base_positions(
    bar: int,
    fig_voice: int,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
    fig_target: int,
    summit_headroom: int = 0,
    floor_lift: int = 0,
) -> tuple[HarmonicSlot, int]:
    """The bar's slot and the FIGURE's diatonic base position (octave * 7 + root degree - 1), its octave chosen
    near *fig_target* (the span's runner seat target, S3.3). The figure carries the whole arpeggio span
    (``max_offset``); the voice is *fig_voice*, the span's runner (its planned texture's, the parts core's K5). The
    walk's position it once returned beside had no reader and went at the parts core's K4.

    *summit_headroom* (semitones, default 0) lowers the figure's ceiling in slots that can raise its top key. It
    reserves room for the chromatically raised summit tone that diatonic ``max_offset`` does not
    see (#0207: the gather's raised #4). *floor_lift* is the sounding first rung's rise above the
    conceptual root. A root-excluded ladder can place its silent root below the instrument."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    inst = scoring.assignments[fig_voice]
    return (
        slot,
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=fig_target,
            max_offset=max_offset,
            inst_low=inst.sounding_low - floor_lift,
            inst_high=ceiling_for_slot(slot=slot, high=inst.sounding_high, headroom=summit_headroom),
        ),
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth -- not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES
