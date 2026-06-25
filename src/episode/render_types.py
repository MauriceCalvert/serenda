"""Shared frozen dataclasses for the episode renderer phases.

These types are read across the split renderer modules (the rep/free-tail
phase functions, the middle-voice layering, the emit path) and by the
white-box tests. They live in this leaf module so the phase modules never
need to import one another (the DAG that keeps the split cycle-free).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Scoring,
)
from episode.rhythm_transform import TransformSpec

if TYPE_CHECKING:
    from planner.function_schedule import ScheduledFunctions


@dataclass(frozen=True)
class RepetitionResult:
    """Solver output for both voices of one repetition."""
    upper_degrees: tuple[int, ...]
    upper_pitch_levels: tuple[int, ...]
    lower_degrees: tuple[int, ...]
    lower_pitch_levels: tuple[int, ...]
    upper_grid: tuple[tuple[Fraction, Fraction], ...]
    lower_grid: tuple[tuple[Fraction, Fraction], ...]
    onset_offset: Fraction
    total_cost: float
    upper_opening_degree: int     # degree used for pl_range computation
    upper_opening_octave: int     # octave used for pl_range computation
    lower_opening_degree: int
    lower_opening_octave: int
    # Interior (middle) voice layered against the frozen outer pair
    # (three_voice_texture.md T1b sub-step 3). None for two-voice genres and
    # for repetitions where the middle solve was infeasible (the voice simply
    # rests there). Its grid is its own (it carries no skeleton line).
    middle_voice: int | None = None
    middle_degrees: tuple[int, ...] | None = None
    middle_pitch_levels: tuple[int, ...] | None = None
    middle_grid: tuple[tuple[Fraction, Fraction], ...] | None = None
    middle_opening_degree: int | None = None
    middle_opening_octave: int | None = None


@dataclass(frozen=True)
class StartSeam:
    """Start-side seam contract for an episode's first repetition
    (#0008): the previous section's closing vertical and the leader's
    first sounded pitch, in natural-scale MIDI. The #0017 follower
    re-derivation excludes first-knot candidates that would complete
    a D013 parallel across the seam. Naturals are compared - grid
    spelling can later shift a pitch one semitone; the piece checker
    remains the authority."""
    prev_leader_midi:   int
    prev_follower_midi: int
    leader_first_midi:  int
    follower_base_pos:  int  # follower anchor: octave * 7 + (opening_degree - 1)


@dataclass(frozen=True)
class _EpisodeContext:
    """The episode-invariant inputs `render_episode` computes once and the
    per-repetition / free-tail renderers all read (M002: the rep body would
    otherwise carry >10 unrelated parameters). Every field is fixed for the
    whole episode; nothing here is mutated across repetitions, so threading it
    as one frozen object keeps the rep/tail extractions pure (the only
    accumulators -- `cumulative_offset`, `leader_voices`, `results`,
    `figure_history` -- are threaded separately by explicit argument/return)."""
    spec: EpisodeSpec
    scoring: Scoring
    bar_length: Fraction
    metre: tuple[int, int]
    harmonic_grid: HarmonicGrid
    prev_seam: dict[int, int] | None
    next_seam: dict[int, int] | None
    key: str
    root_pc: int
    mode: str
    scale: tuple[int, ...]
    transforms: list[TransformSpec]
    cadence_onset: float
    statement_span: Fraction
    exchange_at: int
    episode_onset: Fraction
    episode_end: Fraction
    top_voice: int
    bottom_voice: int
    middle_voices: list[int]
    # The contrapuntal-function schedule resolver (F4b), or None for the
    # keyboard / duet path (which never reaches the joint solve). When present
    # (a consort), the rep's joint-3 solve reads its function row + tessitura.
    function_plan: "ScheduledFunctions | None" = None

    def pair_other(self, v: int) -> int:
        """The opposite member of the structural (outer) pair. For {0, 1}
        this is 1 - v; for a three-voice consort's {0, 2} it maps 0<->2."""
        return self.top_voice + self.bottom_voice - v


@dataclass(frozen=True)
class _RepetitionOutput:
    """One repetition's contribution to `render_episode`'s accumulators,
    returned by explicit value so the loop appends rather than the rep body
    mutating loop-scope state (the pure-core ruling): the realised
    `RepetitionResult`, the `leader_voice` this rep resolved to (its lead may
    swap for a dominant-prep pedal rep), and how far the cumulative offset
    advances (one statement span, doubled under augmentation)."""
    result: RepetitionResult
    leader_voice: int
    advance: Fraction


@dataclass(frozen=True)
class InteriorOuter:
    """One prior (frozen) outer voice as a rendered line, for
    `layer_interior_voice`. `pitch_levels` are diatonic offsets from `base_pos`
    (`base_pos + pl` is the realised diatonic position the renderer sounds);
    `degrees` are 1-based diatonic degrees (the anchor-independent pitch-class
    facts). One entry per attack on `grid_positions`."""
    voice: int
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    grid_positions: tuple[tuple[Fraction, Fraction], ...]
    opening_degree: int
    base_pos: int
