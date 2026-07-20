"""Per-span / per-bar register-role frame shared by the figuration renderers.

The register-role binding (finding #0072) and the per-bar base-position and
imperfect-consonance primitives it depends on. Both figuration-family span
renderers -- the arpeggio and chromatic families in figuration_renderer's
siblings -- resolve their voices through this frame, so voice 0 stays above
voice 1 (L004) whichever line leads.

Split out of figuration_renderer for M008 (module <=80 / function <=30). The
definitions moved here verbatim; the original module re-imports them so external
callers resolve unchanged.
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
from figuration._skeleton import voice_base_pos
from theory.grid_harmony import slot_at


@dataclass(frozen=True)
class _LineRoles:
    """The per-span register-role binding (finding #0072). The FIGURE rides one
    register and the WALK the complementary one; which voice INDEX each maps to
    is fixed here so voice 0 stays above voice 1 (L004) whichever leads.

    soprano-leads (the default, byte-identical): figure in the HIGH register =
    voice 0; walk in the LOW register = voice 1. bass-leads: figure in the LOW
    register = voice 1; walk in the HIGH register = voice 0. ``fig_is_upper`` is
    the vertical sense the producers and guards read (the figure on top, or the
    walk on top)."""
    fig_voice:     int   # voice index carrying the running figure
    walk_voice:    int   # voice index carrying the slow melodic line
    fig_target:    int   # register target (MIDI) for the figure's base octave
    walk_target:   int   # register target (MIDI) for the walk's base octave
    fig_is_upper:  bool  # True: figure above walk (soprano-leads); False: below


def _line_roles(spec: FigurationSpec) -> _LineRoles:
    """Resolve the span's register-role binding from ``spec.lead_role``. Voice
    ``spec.lead_voice`` is the historical figuring voice (always the HIGH-register
    voice in the keyboard scoring); ``1 - lead_voice`` is its pair. The figure
    rides the HIGH-register voice when the soprano leads and the LOW-register
    voice when the bass leads, so the higher-sounding line is always
    ``lead_voice`` (voice 0) -- no crossing."""
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    if spec.lead_role == "bass":
        return _LineRoles(
            fig_voice=lower_voice, walk_voice=upper_voice,
            fig_target=FIGURATION_LOWER_TARGET_MIDI,
            walk_target=FIGURATION_UPPER_TARGET_MIDI,
            fig_is_upper=False,
        )
    return _LineRoles(
        fig_voice=upper_voice, walk_voice=lower_voice,
        fig_target=FIGURATION_UPPER_TARGET_MIDI,
        walk_target=FIGURATION_LOWER_TARGET_MIDI,
        fig_is_upper=True,
    )


def fig_register_target(*, spec: FigurationSpec, roles: _LineRoles, bar: int) -> int:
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
    roles: _LineRoles,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
    fig_target: int | None = None,
) -> tuple[HarmonicSlot, int, int]:
    """The bar's slot and the FIGURE / WALK diatonic base positions
    (octave * 7 + root degree - 1), each voice's octave chosen near its register
    target. The figure carries the whole arpeggio span (``max_offset``); the walk
    is a single line (offset 0). Shared by both figure families; the register
    role (which line is higher) is owned by *roles* (finding #0072). *fig_target*
    overrides the figure's fixed register target with a per-bar contour target
    (seed_must_vary_everything); None (the default) keeps ``roles.fig_target`` so
    every non-opted-in caller is byte-identical."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    return (
        slot,
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=roles.fig_target if fig_target is None else fig_target,
            max_offset=max_offset,
            inst_low=scoring.assignments[roles.fig_voice].sounding_low,
            inst_high=scoring.assignments[roles.fig_voice].sounding_high,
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
