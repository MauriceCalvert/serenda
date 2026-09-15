"""Frozen solver domain data types: the structural knot, the existing/frozen
voice grids, a single grid position, and the solver result.

Split out of `episode.solver_types` for M008; that module re-exports every name
here, so external importers of `episode.solver_types.<name>` resolve unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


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
    leader's value at its latest ATTACK strictly BEFORE each grid onset --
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
    PAIR, so `_find_path` folds every pitch-class cost term (dissonance,
    parallel-perfect) over an ordered tuple of these.

    Carries the same data as `ExistingVoiceGrid` plus `reg_off`, the diatonic
    offset that brings this neighbour's pitch levels into the SOLVED voice's
    realisation frame (#0059): `neighbour.base_pos - solved.base_pos`. Register
    facts (the spacing cost, the spacing ceiling, voice-crossing) are measured on
    the realised positions, so the neighbour's pl is compared as `pl + reg_off`
    -- and only against the ADJACENT neighbours, the nearest one on each side at
    that grid position (`solver_adjacency.adjacent_neighbours`), because a voice with
    another voice between it and this one bounds neither this one's spacing nor
    its register. Pitch-class facts (dissonance, parallels) go through
    `_pl_to_degree` and are anchor-independent, so they ignore `reg_off` and are
    charged by every neighbour. When the two voices share an anchor
    (`reg_off == 0`) every comparison reduces to the raw-pl one -- so a context
    of one `reg_off == 0` neighbour is byte-identical to the old single
    `ExistingVoiceGrid` path (the two-voice invariant), one neighbour being
    trivially adjacent."""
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
    # contrapuntal_function_model.md section 3.5 -- that doc was retired at 6d27e2b8
    # and the function model excised at 86f059ca), so degrees / pitch_levels are
    # sampled at THIS grid, not the input one. `None` everywhere else (the pair
    # and per-voice solves, and the joint solve's homogeneous lead path where the
    # realised grid IS the input grid), so the caller falls back to the grid it
    # already holds and the corpus is byte-identical.
    grid: tuple[tuple[Fraction, Fraction], ...] | None = None
