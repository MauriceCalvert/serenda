"""Per-span / per-bar register-role frame shared by the VM realizer and the register planner.

The register-role binding (finding #0072) and the per-bar base-position and
imperfect-consonance primitives it depends on. The VM realizer (realize_span), the
device_schedule model (handover_bars; the solo span's roles) and the register planner
(figure_register_trajectory, register_driver_step, register_events -- which reads the one carrier
comparison, carrier_changes, with handover_bars -- register_script_costs),
the texture planner and the mix's carrier timeline resolve their voices through this frame,
so a lower voice index stays above a higher one (L004) whichever line leads.

Split out of figuration_renderer for M008 (module <=80 / function <=30). That module
was excised at T10 (ea2e17f3), so every caller imports from here directly.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from common import voice_layout
from common.domain_seat_targets import SeatTargets
from common.voice_layout import VoiceLayout
from register.skeleton import voice_base_pos
from theory.grid_harmony import slot_at


@dataclass(frozen=True)
class SpanRoles:
    """LAYER 2 -- the per-span ROLE binding (finding #0072, canonicalised by
    #0156). The FIGURE rides one register and the WALK the complementary one;
    which voice INDEX each maps to is resolved from a ``VoiceLayout`` so voice 0
    stays above the bass (L004) whichever line leads.

    The span's lead PART names a RANK by the seat it occupies: the part on the layout's
    TOP seat puts the figure there and the walk on the BASS seat; the part on the BASS
    seat puts the figure at the bass and the walk on TOP. ``fig_is_upper`` is the vertical
    sense the producers and guards read (the figure on top, or the walk on top). The rank
    is keyed to ``lead_part``, NEVER hardwired to a register -- and it resolves to the
    layout's seat, never a re-derived ``1 - lead_voice``. The seat TARGETS left it at the parts core's K4: a
    part's target is the Form's (`seat_target`), carried on the planned texture's seats."""
    fig_voice:     int   # voice index carrying the running figure
    walk_voice:    int   # voice index carrying the slow melodic line
    fig_is_upper:  bool  # True: figure above walk (soprano-leads); False: below


def span_roles(*, spec: FigurationSpec, layout: VoiceLayout) -> SpanRoles:
    """Resolve the span's role binding from ``spec.lead_part`` over *layout*, by RANK
    (prelude_voices.md S4.2, RQ10; nvoice_parts.md K3). A part index IS its voice (the scoring's
    voices are the formation's parts in order), so the lead part names the rank the FIGURE rides
    by the seat it occupies, the layout's TOP or its register BASS -- a span with no lead part (a
    Form that plans no owner schedule) runs its figure on the TOP seat -- and the WALK takes the
    other OUTER rank: at N=2 those are the only two voices; at N=3 the inner seat between them is
    left free for a held fill, whichever line leads. The higher-sounding line is therefore always
    the lower voice index -- no crossing (L004). A part on an inner seat names no rank: refused."""
    part: int = layout.top if spec.lead_part is None else spec.lead_part
    assert part in (layout.top, layout.bass), (
        f"span at bar {spec.start_bar} is led by part {part}, which sits on neither outer seat of "
        f"{layout.present!r} (top {layout.top}, bass {layout.bass}); the rank roles seat a figure on an "
        f"outer seat only")
    fig_is_upper: bool = part == layout.top
    return SpanRoles(fig_voice=part, walk_voice=layout.bass if fig_is_upper else layout.top, fig_is_upper=fig_is_upper)


def texture_roles(*, spec: FigurationSpec) -> SpanRoles:
    """The span's role binding read off its PLANNED texture (nvoice_parts.md S03, S79; the harvested S2.14): the
    figure on the texture's runner, the walk on its principal, the figure the upper line when the runner sits above
    the principal (the lower part index, L004); the seat targets are the seats' own. The render and the planner steps after
    `planner.texture_plan` read this; the ones before it (the hand-over bars, the figure register trajectory, the
    cell seats) read `span_roles` off the lead part, the same part."""
    texture = spec.texture
    assert texture is not None, (
        f"the span at bar {spec.start_bar} carries no planned texture: every span of a spun-path Form is stamped by "
        f"planner.texture_plan before the register plan and the render read it (L021)")
    return SpanRoles(fig_voice=texture.runner, walk_voice=texture.principal,
                     fig_is_upper=texture.runner < texture.principal)


def seat_target(*, seats: SeatTargets, part: int, runner: int) -> int:
    """*part*'s root-anchor SEAT target (concert MIDI) in a span *runner* runs (nvoice_parts.md S3.3; the parts
    core's K4): the Form's target for the part, plus the principal lift when the part sits ABOVE the runner (the
    lower part index, L004 -- the side the rank frame reads; a distinct-body side waits for `partner_side`, K5/K7).
    A part the Form names no target for (an inner part) is refused: its target derives from its drawn home, which
    lands with the home windows (K7/T1)."""
    assert 0 <= part < len(seats.by_part) and 0 <= runner < len(seats.by_part), (
        f"seat targets {seats.name!r} cover parts 0..{len(seats.by_part) - 1}, not part {part} / runner {runner}")
    target: int | None = seats.by_part[part]
    assert target is not None, (
        f"seat targets {seats.name!r} name no target for part {part} (no owner selector names it -- an inner "
        f"part): its seat target derives from its drawn home, which lands with the home windows (K7/T1)")
    return target + (seats.principal_lift if part < runner else 0)


def handover_bars(*, figurations: list[FigurationSpec], scoring: Scoring) -> frozenset[int]:
    """1-based bars whose NEXT bar is a SAME-voice figure ENTRY after a carrier swap: the LAST bar
    of a spun span immediately followed by a spun span whose figure rides the OTHER voice. The peer
    of that last bar BECOMES the entry's figure, so it leads its close INTO it (#0333 Part 2). Only
    ADJACENT spun spans count -- a swap across a non-spun gap (a cadence) is not a seam bar; the
    gap breaks the approach and ``fig_register_target``'s forward-fill would hand a stale target
    across it. Pure function of the specs and the scoring (A005)."""
    layout: VoiceLayout = voice_layout.from_scoring(scoring=scoring)
    spun: dict[int, FigurationSpec] = {
        fg.start_bar: fg for fg in figurations if fg.spun_cell is not None}
    return frozenset(
        fg.start_bar + fg.bars - 1
        for fg in spun.values()
        if (nxt := spun.get(fg.start_bar + fg.bars)) is not None
        and carrier_changes(prev=fg, nxt=nxt, layout=layout))


def carrier_changes(*, prev: FigurationSpec, nxt: FigurationSpec, layout: VoiceLayout) -> bool:
    """Whether the running figure rides another voice in *nxt* than in *prev* -- the carrier changes hands between
    the two spans. The ONE comparison (A007) that `handover_bars` (the spun->spun seam gesture, #0333) and
    `planner.register_events._carrier_changes` (the entry seam, every adjacent pair) both read; which pairs count is
    each caller's."""
    return span_roles(spec=prev, layout=layout).fig_voice != span_roles(spec=nxt, layout=layout).fig_voice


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
    roles: SpanRoles,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
    fig_target: int,
    summit_headroom: int = 0,
) -> tuple[HarmonicSlot, int]:
    """The bar's slot and the FIGURE's diatonic base position (octave * 7 + root degree - 1), its octave chosen
    near *fig_target* (the span's runner seat target, S3.3). The figure carries the whole arpeggio span
    (``max_offset``); the voice is *roles*' figure voice (finding #0072). The walk's position it once returned
    beside had no reader and went at the parts core's K4.

    *summit_headroom* (semitones, default 0) LOWERS the figure's compass ceiling so the seat
    reserves headroom for a chromatically raised summit tone the diatonic ``max_offset`` does not
    see (#0207: the gather's raised #4). 0 keeps every non-opted-in caller byte-identical."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    return (
        slot,
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=fig_target,
            max_offset=max_offset,
            inst_low=scoring.assignments[roles.fig_voice].sounding_low,
            inst_high=scoring.assignments[roles.fig_voice].sounding_high - summit_headroom,
        ),
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth -- not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES
