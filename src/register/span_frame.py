"""Per-span / per-bar register-role frame shared by the VM realizer and the register planner.

The register-role binding (finding #0072) and the per-bar base-position and
imperfect-consonance primitives it depends on. The VM realizer (realize_span), the
device_schedule model (handover_bars; the solo span's roles) and the register planner
(figure_register_trajectory, register_driver_step, register_events, register_script_costs)
resolve their voices through this frame, so voice 0 stays above voice 1 (L004) whichever
line leads.

Split out of figuration_renderer for M008 (module <=80 / function <=30). That module
was excised at T10 (ea2e17f3), so every caller imports from here directly.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_UPPER_TARGET_MIDI,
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

    soprano-leads (the default): figure on the layout's TOP seat, walk on its
    BASS seat. bass-leads: figure at the BASS, walk on TOP. ``fig_is_upper`` is
    the vertical sense the producers and guards read (the figure on top, or the
    walk on top). The role is keyed to ``lead_role``, NEVER hardwired to a
    register -- and the register it resolves to is the layout's, never a
    re-derived ``1 - lead_voice``."""
    fig_voice:     int   # voice index carrying the running figure
    walk_voice:    int   # voice index carrying the slow melodic line
    fig_target:    int   # register target (MIDI) for the figure's base octave
    walk_target:   int   # register target (MIDI) for the walk's base octave
    fig_is_upper:  bool  # True: figure above walk (soprano-leads); False: below


def span_roles(*, spec: FigurationSpec, layout: VoiceLayout) -> SpanRoles:
    """Resolve the span's role binding from ``spec.lead_role`` over *layout*. The
    figure rides the TOP seat when the soprano leads and the BASS seat when the
    bass leads, so the higher-sounding line is always the top voice -- no
    crossing. At three voices the walk stays on the register BASS (it is
    ``layout.bass``, not "the voice that is not the figure"), which is what
    leaves the inner seat free for a held fill."""
    upper_voice: int = layout.top
    lower_voice: int = layout.bass
    if spec.lead_role == "bass":
        return SpanRoles(
            fig_voice=lower_voice, walk_voice=upper_voice,
            fig_target=FIGURATION_LOWER_TARGET_MIDI,
            walk_target=FIGURATION_UPPER_TARGET_MIDI,
            fig_is_upper=False,
        )
    return SpanRoles(
        fig_voice=upper_voice, walk_voice=lower_voice,
        fig_target=FIGURATION_UPPER_TARGET_MIDI,
        walk_target=FIGURATION_LOWER_TARGET_MIDI,
        fig_is_upper=True,
    )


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
        and span_roles(spec=fg, layout=layout).fig_voice
        != span_roles(spec=nxt, layout=layout).fig_voice)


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


def fig_anchor_offset(*, spec: FigurationSpec, bar: int) -> int | None:
    """The PLANNED opening of this ABSOLUTE bar's figure, as a diatonic offset above the bar's
    seated chord root (#0415: `planner.figure_anchor_line`, stamped as ``spec.anchor_offsets``),
    or None where the span carries no plan -- the legacy fixed opening then stands. The sibling of
    ``fig_register_target``: that names the bar's OCTAVE, this names the chord member it opens on,
    and the two are one plan read at one seam (A007)."""
    if not spec.anchor_offsets:
        return None
    assert spec.start_bar <= bar < spec.start_bar + spec.bars, (
        f"bar {bar} is outside the span at bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} "
        f"whose planned openings were asked for -- the span renderer reads only its own bars.")
    return spec.anchor_offsets[bar - spec.start_bar]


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
