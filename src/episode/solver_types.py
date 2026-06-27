"""Shared foundation for the episode solver: domain constants, the solver
data types, the YAML config loader, and the grid/degree helpers every solver
path builds on.

This module holds no mutable module-level state. It is imported by every other
`solver_*` module and by the `episode_solver` facade, which re-exports the
public names so external importers resolve unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from subject_generator.metre import bar_length

# The tritone pair sets are owned by the leaf `voice_leading` module (their
# canonical low-level home, #0090). They are re-exported here -- and onward by
# the `episode_solver` facade -- so every importer of
# `episode.solver_types.TRITONE_PAIRS_*` (and `episode.episode_solver`) resolves
# unchanged.
from episode.voice_leading import (
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
)

# ---------------------------------------------------------------------------
# Domain constants (section 1.4, 1.5)
# ---------------------------------------------------------------------------

PERFECT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 4})

INF: float = float("inf")

# ---------------------------------------------------------------------------
# Data types (section 2)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EpisodeKnot:
    """A structural tone the solver must pass through."""
    onset: Fraction
    degree: int
    pitch_level: int


@dataclass(frozen=True)
class ExistingVoiceGrid:
    """The other voice's degrees and pitch levels at each grid position.

    pitch_levels carry the leader's value SOUNDING AT each grid onset
    (sustain-aware resample). pre_pitch_levels, when supplied, carry the
    leader's value at its latest ATTACK strictly BEFORE each grid onset —
    the leader's vertical at the common offset immediately preceding this
    voice's attack. The parallel-perfect check reads pre_pitch_levels so
    it sees a leader move that lands between this voice's attacks (a
    figure or neighbour during a sustain); the attack-sampled
    pitch_levels alone miss it (the #0023 realised-parallel leak). None =
    fall back to the attack-sampled previous value (no behaviour change)."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    opening_degree: int
    is_above: bool
    pre_pitch_levels: tuple[int, ...] | None = None


@dataclass(frozen=True)
class FrozenNeighbour:
    """One frozen neighbour voice in a multi-voice solve context
    (three_voice_texture.md T1b sub-step 2). The single-voice solver
    optimises one line against ONE fixed `ExistingVoiceGrid`; the middle
    voice of a three-voice texture must be solved against the frozen OUTER
    PAIR, so `_find_path` folds every pairwise cost term (spacing, crossing,
    dissonance, parallel-perfect) over an ordered tuple of these.

    Carries the same data as `ExistingVoiceGrid` plus `reg_off`, the diatonic
    offset that brings this neighbour's pitch levels into the SOLVED voice's
    realisation frame (#0059): `neighbour.base_pos - solved.base_pos`. Register
    facts (spacing, voice-crossing) are measured on the realised positions, so
    the neighbour's pl is compared as `pl + reg_off`. Pitch-class facts
    (dissonance, parallels) go through `_pl_to_degree` and are anchor-
    independent, so they ignore `reg_off`. When the two voices share an anchor
    (`reg_off == 0`) every comparison reduces to the raw-pl one — so a context
    of one `reg_off == 0` neighbour is byte-identical to the old single
    `ExistingVoiceGrid` path (the two-voice invariant)."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    opening_degree: int
    is_above: bool
    pre_pitch_levels: tuple[int, ...] | None = None
    reg_off: int = 0


def _neighbour_from_existing(ev: ExistingVoiceGrid) -> FrozenNeighbour:
    """Lift the single-voice `ExistingVoiceGrid` to a one-element frozen
    context with `reg_off == 0` (shared anchor, the two-voice convention)."""
    return FrozenNeighbour(
        degrees=ev.degrees,
        pitch_levels=ev.pitch_levels,
        opening_degree=ev.opening_degree,
        is_above=ev.is_above,
        pre_pitch_levels=ev.pre_pitch_levels,
        reg_off=0,
    )


@dataclass(frozen=True)
class GridPosition:
    onset: Fraction
    duration: Fraction
    beat_strength: str
    is_knot: bool
    knot_pl: int | None
    chord_tones: frozenset[int] | None
    # Findings #0046/#0047: the diatonic degree (in the solve frame) that
    # is the leading tone of a functioning dominant sounding here, or
    # None where no dominant warrants one. Rewarded by leading_tone_bonus.
    leading_tone_degree: int | None = None


@dataclass(frozen=True)
class SolverResult:
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    total_cost: float
    cost_breakdown: tuple[dict[str, float], ...]
    # The voice's REALISED attack grid (onset, duration cells), when it differs
    # from the grid the caller passed in -- a contrapuntal-function foundation
    # voice (walking / filler) computes its own heterogeneous grid (FD-10,
    # contrapuntal_function_model.md section 3.5), so degrees / pitch_levels are
    # sampled at THIS grid, not the input one. `None` everywhere else (the pair
    # and per-voice solves, and the joint solve's homogeneous lead path where the
    # realised grid IS the input grid), so the caller falls back to the grid it
    # already holds and the corpus is byte-identical.
    grid: tuple[tuple[Fraction, Fraction], ...] | None = None


@dataclass(frozen=True)
class SolverConfig:
    """All tuneable parameters for the solver. Loaded from YAML (A003)."""
    step_costs: tuple[float, ...]
    step_beyond_octave_base: float
    step_beyond_octave_per: float

    contrary_bonus: float
    oblique_bonus: float
    similar_penalty: float
    direct_perfect_cost: float

    leap_no_recovery: float
    zigzag_cost: float
    pitch_return_cost: float
    run_penalty_per_step: float
    run_penalty_threshold: int

    passing_tone_cost: float
    half_resolved_cost: float
    unresolved_dissonance_cost: float
    suspension_reward: float
    suspension_zone_onset: float
    suspension_chain_reward: float
    accented_passing_cost: float
    unprepared_strong_dissonance: float
    moderate_beat_multiplier: float
    tritone_surcharge: float
    melodic_tritone_penalty: float

    spacing_critical: int
    spacing_tight: int
    ideal_spacing_low: int
    ideal_spacing_high: int
    spacing_wide: int
    cost_spacing_critical: float
    cost_spacing_tight: float
    cost_spacing_wide: float
    cost_spacing_extreme: float

    perfect_on_strong_cost: float
    non_chord_tone_cost: float
    leading_tone_bonus: float

    voice_crossing_base: float
    voice_crossing_per_step: float

    cadence_bonus: float
    cadence_onset: float

    contour_cost_per_step: float
    figure_target_cost: float
    anti_planing_pull: float

    beam_width: int
    max_run: int
    max_stasis: int
    max_spacing: int


# ---------------------------------------------------------------------------
# Config loader (section 6.2)
# ---------------------------------------------------------------------------

_DEFAULT_CONFIG_PATH: Path = (
    Path(__file__).resolve().parent.parent.parent / "data" / "episode" / "solver_config.yaml"
)


def load_solver_config(path: Path | None = None) -> SolverConfig:
    """Load solver config from YAML. Default: data/episode/solver_config.yaml."""
    p: Path = path if path is not None else _DEFAULT_CONFIG_PATH
    assert p.exists(), f"Solver config not found: {p}"
    with open(p, encoding="utf-8") as f:
        raw: dict = yaml.safe_load(f)
    return SolverConfig(
        step_costs=tuple(float(x) for x in raw["step_costs"]),
        step_beyond_octave_base=float(raw["step_beyond_octave_base"]),
        step_beyond_octave_per=float(raw["step_beyond_octave_per"]),
        contrary_bonus=float(raw["contrary_bonus"]),
        oblique_bonus=float(raw["oblique_bonus"]),
        similar_penalty=float(raw["similar_penalty"]),
        direct_perfect_cost=float(raw["direct_perfect_cost"]),
        leap_no_recovery=float(raw["leap_no_recovery"]),
        zigzag_cost=float(raw["zigzag_cost"]),
        pitch_return_cost=float(raw["pitch_return_cost"]),
        run_penalty_per_step=float(raw["run_penalty_per_step"]),
        run_penalty_threshold=int(raw["run_penalty_threshold"]),
        passing_tone_cost=float(raw["passing_tone_cost"]),
        half_resolved_cost=float(raw["half_resolved_cost"]),
        unresolved_dissonance_cost=float(raw["unresolved_dissonance_cost"]),
        suspension_reward=float(raw["suspension_reward"]),
        suspension_zone_onset=float(raw["suspension_zone_onset"]),
        suspension_chain_reward=float(raw["suspension_chain_reward"]),
        accented_passing_cost=float(raw["accented_passing_cost"]),
        unprepared_strong_dissonance=float(raw["unprepared_strong_dissonance"]),
        moderate_beat_multiplier=float(raw["moderate_beat_multiplier"]),
        tritone_surcharge=float(raw["tritone_surcharge"]),
        melodic_tritone_penalty=float(raw["melodic_tritone_penalty"]),
        spacing_critical=int(raw["spacing_critical"]),
        spacing_tight=int(raw["spacing_tight"]),
        ideal_spacing_low=int(raw["ideal_spacing_low"]),
        ideal_spacing_high=int(raw["ideal_spacing_high"]),
        spacing_wide=int(raw["spacing_wide"]),
        cost_spacing_critical=float(raw["cost_spacing_critical"]),
        cost_spacing_tight=float(raw["cost_spacing_tight"]),
        cost_spacing_wide=float(raw["cost_spacing_wide"]),
        cost_spacing_extreme=float(raw["cost_spacing_extreme"]),
        perfect_on_strong_cost=float(raw["perfect_on_strong_cost"]),
        non_chord_tone_cost=float(raw["non_chord_tone_cost"]),
        leading_tone_bonus=float(raw["leading_tone_bonus"]),
        voice_crossing_base=float(raw["voice_crossing_base"]),
        voice_crossing_per_step=float(raw["voice_crossing_per_step"]),
        cadence_bonus=float(raw["cadence_bonus"]),
        cadence_onset=float(raw["cadence_onset"]),
        contour_cost_per_step=float(raw["contour_cost_per_step"]),
        figure_target_cost=float(raw["figure_target_cost"]),
        anti_planing_pull=float(raw["anti_planing_pull"]),
        beam_width=int(raw["beam_width"]),
        max_run=int(raw["max_run"]),
        max_stasis=int(raw["max_stasis"]),
        max_spacing=int(raw["max_spacing"]),
    )


# ---------------------------------------------------------------------------
# Pitch level / degree helpers (section 1)
# ---------------------------------------------------------------------------

def _pl_to_degree(pl: int, opening_degree: int) -> int:
    """Convert a pitch level to a 1-based diatonic degree."""
    return ((opening_degree - 1 + pl) % 7) + 1


# ---------------------------------------------------------------------------
# Capability bound (#0111 Stage 2.1/2.2): the per-voice instrument compass /
# playable-pitch set, expressed in the solver's own base_pos pitch-level frame
# (render_grids.capability_pl_bounds). The solver enumerates legal pls WITHIN
# this bound, so an out-of-capability pl is never produced (D010 prevent) -- the
# per-note analogue of the subject's #0098 span clamp. comp_low is None when no
# capability was threaded (a direct-solver fixture or a pre-#0111 caller), making
# every helper below inert so those callers stay byte-identical.
# ---------------------------------------------------------------------------


def cap_filter_pls(
    pls: "list[int] | range",
    comp_low: int | None,
    comp_high: int | None,
    allowed_pls: frozenset[int] | None,
) -> list[int]:
    """Keep only the pls inside the voice's capability: the compass band
    [comp_low, comp_high] (the contiguous range case -- every chromatic body and
    the keyboard) and, for a natural brass, the gapped `allowed_pls` set (#0111
    Phase 2). One call shape for range and set (the trumpet seam). Iterates the
    given order (a sorted range), so the result is deterministic (A005)."""
    if comp_low is None:
        return list(pls)
    assert comp_high is not None
    if allowed_pls is None:
        return [pl for pl in pls if comp_low <= pl <= comp_high]
    return [pl for pl in pls if comp_low <= pl <= comp_high and pl in allowed_pls]


# ---------------------------------------------------------------------------
# Beat classification (section 4.3)
# ---------------------------------------------------------------------------

def classify_beat(onset: Fraction, metre: tuple[int, int]) -> str:
    bl: Fraction = bar_length(metre=metre)
    bar_offset: Fraction = onset % bl
    if bar_offset == Fraction(0) or bar_offset == bl / 2:
        return "strong"
    beat_unit: Fraction = Fraction(1, metre[1])
    if bar_offset % beat_unit == Fraction(0):
        return "moderate"
    return "weak"


# ---------------------------------------------------------------------------
# Grid construction (section 7)
# ---------------------------------------------------------------------------

def _build_grid(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    metre: tuple[int, int],
    chord_tones_per_beat: list[frozenset[int]] | None,
    leading_tone_per_beat: list[int | None] | None = None,
) -> list[GridPosition]:
    assert knots[0].onset == rhythm_grid[0][0], (
        f"First knot onset {knots[0].onset} != first grid onset {rhythm_grid[0][0]}"
    )
    assert knots[-1].onset == rhythm_grid[-1][0], (
        f"Last knot onset {knots[-1].onset} != last grid onset {rhythm_grid[-1][0]}"
    )

    knot_map: dict[Fraction, EpisodeKnot] = {k.onset: k for k in knots}
    positions: list[GridPosition] = []

    for idx, (onset, duration) in enumerate(rhythm_grid):
        bs: str = classify_beat(onset=onset, metre=metre)
        knot: EpisodeKnot | None = knot_map.get(onset)
        ct: frozenset[int] | None = (
            chord_tones_per_beat[idx] if chord_tones_per_beat is not None else None
        )
        lt: int | None = (
            leading_tone_per_beat[idx] if leading_tone_per_beat is not None else None
        )
        positions.append(GridPosition(
            onset=onset,
            duration=duration,
            beat_strength=bs,
            is_knot=knot is not None,
            knot_pl=knot.pitch_level if knot is not None else None,
            chord_tones=ct,
            leading_tone_degree=lt,
        ))

    return positions


def _compute_contour_targets(
    grid: list[GridPosition],
    pl_low: int,
    pl_high: int,
    contour_apex: int,
    contour_apex_pos: float,
) -> list[int]:
    midpoint: float = (pl_low + pl_high) / 2.0
    n: int = len(grid)
    targets: list[int] = []

    for i in range(n):
        frac: float = i / max(n - 1, 1)
        if frac <= contour_apex_pos:
            t: float = frac / contour_apex_pos if contour_apex_pos > 0 else 0.0
            val: float = midpoint + contour_apex * t
        else:
            t = (frac - contour_apex_pos) / (1.0 - contour_apex_pos) if contour_apex_pos < 1.0 else 0.0
            val = midpoint + contour_apex * (1.0 - t)

        clamped: int = max(pl_low, min(pl_high, round(val)))
        targets.append(clamped)

    return targets


# State: (prev_pl, curr_pl)
# Run tracking is approximated from trajectory during the forward pass
# to keep state count manageable for beam search performance.
State = tuple[int, int]
