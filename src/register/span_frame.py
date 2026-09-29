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

from common.constants import (
    FIGURATION_RANK_BASS,
    FIGURATION_RANK_TARGET_MIDI,
    FIGURATION_RANK_TOP,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from common import voice_layout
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
    layout's seat, never a re-derived ``1 - lead_voice``."""
    fig_voice:     int   # voice index carrying the running figure
    walk_voice:    int   # voice index carrying the slow melodic line
    fig_target:    int   # register target (MIDI) for the figure's base octave
    walk_target:   int   # register target (MIDI) for the walk's base octave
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
    seat: dict[str, int] = {FIGURATION_RANK_TOP: layout.top, FIGURATION_RANK_BASS: layout.bass}
    fig_rank: str = FIGURATION_RANK_TOP if part == layout.top else FIGURATION_RANK_BASS
    walk_rank: str = FIGURATION_RANK_BASS if fig_rank == FIGURATION_RANK_TOP else FIGURATION_RANK_TOP
    return SpanRoles(
        fig_voice=seat[fig_rank], walk_voice=seat[walk_rank],
        fig_target=FIGURATION_RANK_TARGET_MIDI[fig_rank],
        walk_target=FIGURATION_RANK_TARGET_MIDI[walk_rank],
        fig_is_upper=fig_rank == FIGURATION_RANK_TOP,
    )


def texture_roles(*, spec: FigurationSpec) -> SpanRoles:
    """The span's role binding read off its PLANNED texture (nvoice_parts.md S03, S79; the harvested S2.14): the
    figure on the texture's runner, the walk on its principal, the runner on the TOP rank when it sits above the
    principal (the lower part index, L004) and on the BASS rank otherwise. The render and the planner steps after
    `planner.texture_plan` read this; the ones before it (the hand-over bars, the figure register trajectory, the
    cell seats) read `span_roles` off the lead part, the same part."""
    texture = spec.texture
    assert texture is not None, (
        f"the span at bar {spec.start_bar} carries no planned texture: every span of a spun-path Form is stamped by "
        f"planner.texture_plan before the register plan and the render read it (L021)")
    fig_rank: str = FIGURATION_RANK_TOP if texture.runner < texture.principal else FIGURATION_RANK_BASS
    walk_rank: str = FIGURATION_RANK_BASS if fig_rank == FIGURATION_RANK_TOP else FIGURATION_RANK_TOP
    roles = SpanRoles(
        fig_voice=texture.runner, walk_voice=texture.principal, fig_target=FIGURATION_RANK_TARGET_MIDI[fig_rank],
        walk_target=FIGURATION_RANK_TARGET_MIDI[walk_rank], fig_is_upper=fig_rank == FIGURATION_RANK_TOP)
    return roles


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


def fig_register_target(*, spec: FigurationSpec, roles: SpanRoles, bar: int) -> int:
    """The FIGURE's register target (MIDI) for this ABSOLUTE bar. With no seed-drawn
    contour (no gait_variant carrier, or its register_targets empty) this is the
    family's fixed ``roles.fig_target`` -- byte-identical to the pre-variety engine.
    With a contour drawn (seed_must_vary_everything), it is the per-bar target the
    planner laid down on the span's gait_variant (A007: reusing GaitVariant.
    register_targets rather than a new spec field), so the figure's height traces the
    seed's global shape. The planner MUST size register_targets to the whole piece
    (one entry per bar, 1-based), so an out-of-range bar is a planner bug, not a
    render fallback."""
    targets: tuple[int, ...] = (
        spec.gait_variant.register_targets if spec.gait_variant is not None else ()
    )
    if not targets:
        return roles.fig_target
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
    fig_target: int | None = None,
    summit_headroom: int = 0,
) -> tuple[HarmonicSlot, int, int]:
    """The bar's slot and the FIGURE / WALK diatonic base positions
    (octave * 7 + root degree - 1), each voice's octave chosen near its register
    target. The figure carries the whole arpeggio span (``max_offset``); the walk
    is a single line (offset 0). Shared by both figure families; the register
    role (which line is higher) is owned by *roles* (finding #0072). *fig_target*
    overrides the figure's fixed register target with a per-bar contour target
    (seed_must_vary_everything); None (the default) keeps ``roles.fig_target`` so
    every non-opted-in caller is byte-identical.

    *summit_headroom* (semitones, default 0) LOWERS the figure's compass ceiling so the seat
    reserves headroom for a chromatically raised summit tone the diatonic ``max_offset`` does not
    see (#0207: the gather's raised #4). 0 keeps every non-opted-in caller byte-identical."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    return (
        slot,
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=roles.fig_target if fig_target is None else fig_target,
            max_offset=max_offset,
            inst_low=scoring.assignments[roles.fig_voice].sounding_low,
            inst_high=scoring.assignments[roles.fig_voice].sounding_high - summit_headroom,
        ),
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=roles.walk_target, max_offset=0,
            inst_low=scoring.assignments[roles.walk_voice].sounding_low,
            inst_high=scoring.assignments[roles.walk_voice].sounding_high,
        ),
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth -- not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES
