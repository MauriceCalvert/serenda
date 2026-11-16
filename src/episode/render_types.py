"""Shared frozen dataclasses for the episode renderer phases.

These types are read across the split renderer modules (the rep/free-tail
phase functions, the certified carriers, the emit path) and by the
white-box tests. They live in this leaf module so the phase modules never
need to import one another (the DAG that keeps the split cycle-free).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from checker.pair_scope import PairScope
from common.constants_formation import SIDE_ABOVE
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.domain_formation import Formation
from counterpoint.entry_seam_law import StampOpening
from counterpoint_solver import CounterpointSolver
from episode.rhythm_transform import TransformSpec
from episode.solver_types import SolverConfig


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
    # The dominant-prep ZONE this rep's LOWER line holds as a pedal, or None off that path.
    # A pedal is one held note over the whole build-up (#0465), but it is emitted repetition
    # by repetition because the rhythm grid is drawn per statement span, before the zone is
    # known -- so the emit path merges the zone's notes (`render_seams.hold_pedals`) and needs
    # the zone to know which notes those are.
    lower_pedal_zone: "tuple[Fraction, Fraction] | None" = None


@dataclass(frozen=True)
class StartSeam:
    """Start-side seam contract for an episode's first repetition
    (#0008): the previous span's closing vertical and the leader's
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
    # Each voice's OWN last pitch before the episode / first pitch in the next stamp (the
    # arpeggio carrier's band endpoints, bar23_register); a voice silent there is absent.
    arrival: dict[int, int]
    departure: dict[int, int]
    # Each voice's OPENING in the next stamp (its first two sounded pitches and their key), the
    # arrival side of the entry-seam law (`counterpoint.entry_seam_law`, fingerprints W1 S4.7c);
    # empty when no stamp abuts the episode.
    entry_seam: dict[int, StampOpening]
    # The sounding notes within a bar either side of the episode (`driver_pipeline.seam_neighbours`): what its two
    # seams' struck 2nds are judged with (`episode.render_seam_clash`, plan_execute.md S7.4.1 (B)/(D)).
    neighbours: tuple[Note, ...]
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
    # The episode crossing gates' pair input (`checker.pair_scope.episode_scope`), built once
    # per episode: every same-body pair in its body's declared order (item 126).
    pairs: PairScope
    # The injected counterpoint solver + its (once-loaded) config: every solve in
    # the rep/tail bodies routes through `solver.solve_voice/solve_pair(config=...)`
    # so the engine is swappable and no site lazy-loads solver_config.yaml.
    solver: CounterpointSolver
    config: SolverConfig

    @property
    def formation(self) -> Formation:
        """The scoring's formation (nvoice_parts.md S10.6 items 122, 127), read off `scoring` -- never a
        second field beside it (M001(c)): with the spec's PLANNED pair (`spec.lead_voice`,
        `spec.follower_voice`) the ONE source for which part sits above which (`Formation.partner_side`),
        which is the foundation, and who follows whom -- so no phase re-derives it from an index as
        `1 - v` or `(vc - 1) - lead`."""
        assert self.scoring.formation is not None, (
            f"episode at bar {self.spec.start_bar}: the render orients its planned pair by the scoring's "
            f"FORMATION, and this scoring carries none; score it with driver_scoring.scoring_from_formation "
            f"(a test: tests/formed_scoring.formed)")
        return self.scoring.formation

    def collision_beats(self, leader: int, follower: int) -> int | None:
        """The pair's COLLISION bound where its two parts are two players (the formation's
        `collision_max_beats`), else None: the one body test the pair solve's distinct-pair
        readers key on (stage M4; S64 enforced per PAIR, never scoring-wide)."""
        bodies = self.scoring.voice_bodies()
        return None if bodies[leader] == bodies[follower] else self.formation.collision_max_beats

    def is_above(self, v: int) -> bool:
        """Whether *v*, a member of the planned pair, sits ABOVE the other member (the
        orientation rule: `Formation.partner_side`, a body's declared order within a body,
        part order across bodies)."""
        return self.formation.partner_side(runner=self.pair_other(v), partner=v) == SIDE_ABOVE

    @property
    def bottom_voice(self) -> int:
        """The formation's FOUNDATION: the part the prep pedal holds and the figures' bass."""
        bottom: int = self.formation.foundation()
        return bottom

    def pair_other(self, v: int) -> int:
        """The other member of the planned pair (`EpisodeSpec.pair_other`, which asserts *v*
        is in it): the follower of a repetition *v* leads."""
        other: int = self.spec.pair_other(v)
        return other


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
    # The seated exchange's content signature (degrees/pitch-levels/durations of both
    # lines), or None for a joint-solve rep. The rep loop threads it so the NEXT
    # exchange rep can refuse a seat IDENTICAL to this one -- the cross-rep dedup that
    # breaks a 3x literal_repeat run in a densely-fragmented bar (design S16.1). A
    # joint-solve rep resets it to None, which naturally breaks any run.
    exchange_sig: tuple | None = None


@dataclass(frozen=True)
class EpisodeCascade:
    """An episode realised up to, never through, its finalisation (M3a, output/nvoice_parts/m3/design.md S3.4):
    the context every rep and the free tail read, each rep's result in time order (the free tail last), the
    leader each one resolved to, and the free tail's span [tail onset, episode end), None when the episode
    renders no tail. `episode_renderer.finalise_episode` reads every field but `tail_span`, which the plan-time
    stage (`planner.episode_cascades`) reads."""
    ctx: _EpisodeContext
    results: tuple[RepetitionResult, ...]
    leader_voices: tuple[int, ...]
    tail_span: tuple[Fraction, Fraction] | None

    def __post_init__(self) -> None:
        assert len(self.results) == len(self.leader_voices), (
            f"episode at bar {self.ctx.spec.start_bar}: {len(self.results)} results against "
            f"{len(self.leader_voices)} leaders -- each rep resolves exactly one leader")


@dataclass(frozen=True)
class RawEpisodeNote:
    """One episode note before spelling: the rep it belongs to, its pitch level `pl` in that rep's frame
    (`base_pos = open_oct * 7 + (open_deg - 1)`), the natural-scale degree and MIDI the level realises, its
    onset and its R016-truncated duration. The ONE home of that conversion (`render_raw_lines.episode_raw_lines`)."""
    onset: Fraction
    duration: Fraction
    rep: int
    pl: int
    base_pos: int
    degree: int
    midi: int
