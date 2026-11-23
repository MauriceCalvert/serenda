"""Counterpoint-solver port -- inject the soft-cost episode solver (or CP-SAT).

The seam where the soft-cost episode solver and the CP-SAT solver swap
(component_map E/G; component_interfaces.md CounterpointSolver). Injected into the
episode renderer as a keyword parameter defaulting to `DEFAULT_COUNTERPOINT_SOLVER`
(the soft-cost `episode.episode_solver`); a test passes a `FakeCounterpointSolver`,
and `CpsatCounterpointSolver` is the retained CP-SAT alternative provider.

Typed on the SKELETON-derived solver inputs (rhythm_grid / knots / PairVoiceInput /
SolverConfig), NOT a GeneratedSubjectPair -- the episode engine is already pair-free
(the pair is consumed at plan time to build EpisodeSpec.skeleton), so the solver is
reusable by any caller. Each impl lazy-imports its engine inside its methods, so this
module carries NO static episode / subject_generator edge (the subject_source.py
cycle-break precedent; A009 layer-safe, unmapped).
"""
from __future__ import annotations

import typing

if typing.TYPE_CHECKING:
    from fractions import Fraction

    from episode.solver_infeasibility import SolveDeath
    from episode.solver_pair import PairBoundary, PairVoiceInput
    from episode.solver_types import (
        EpisodeKnot,
        ExistingVoiceGrid,
        FrozenNeighbour,
        SolverConfig,
        SolverResult,
    )


class CounterpointSolver(typing.Protocol):
    """The episode counterpoint solver behind an injected Protocol. `solve_voice`
    finds one line through a rhythm grid past its knots; `solve_pair` co-optimises
    both episode voices on the merged grid. `config` is REQUIRED and injected (the
    production caller loads `SolverConfig` once and threads it), so no impl reads
    solver_config.yaml on the production path. Inputs are skeleton-derived DTOs,
    never a GeneratedSubjectPair."""

    def solve_voice(
        self,
        *,
        rhythm_grid: list[tuple[Fraction, Fraction]],
        knots: list[EpisodeKnot],
        existing_voice: ExistingVoiceGrid | None,
        pl_low: int,
        pl_high: int,
        opening_degree: int,
        metre: tuple[int, int],
        mode: str,
        config: SolverConfig,
        chord_tones_per_beat: list[frozenset[int]] | None = None,
        leading_tone_per_beat: list[int | None] | None = None,
        figure_targets: list[int | None] | None = None,
        phrase_position_start: float = 0.0,
        phrase_position_end: float = 1.0,
        final_pl: int | None = None,
        contour_apex: int = 4,
        contour_apex_pos: float = 0.65,
        frozen_neighbours: tuple[FrozenNeighbour, ...] | None = None,
        soft_last_window: int = 0,
        soft_last_pull: float = 0.0,
        oriented_intervals: bool = False,
        cadence_strong_consonance: bool = False,
        anti_planing_targets: list[int | None] | None = None,
        comp_pl_low: int | None = None,
        comp_pl_high: int | None = None,
        allowed_pls: frozenset[int] | None = None,
        infeasible_out: list[SolveDeath] | None = None,
        forbid_figure_loops: bool = False,
        history_gate: typing.Callable[[list[int]], bool] | None = None,
        hard_chord_tones: list[bool] | None = None,
        free_repeats: bool = False,
        forbidden_degrees: list[frozenset[int]] | None = None,
        beat_octaves: list[bool] | None = None,
    ) -> SolverResult | None: ...

    def solve_pair(
        self,
        *,
        leader: PairVoiceInput,
        follower: PairVoiceInput,
        metre: tuple[int, int],
        mode: str,
        config: SolverConfig,
        phrase_position_start: float = 0.0,
        phrase_position_end: float = 1.0,
        boundary: PairBoundary | None = None,
        infeasible_out: list[SolveDeath] | None = None,
        enforce_no_cross: bool = True,
        collision_beats: int | None = None,
    ) -> tuple[SolverResult, SolverResult] | None: ...


class _DefaultCounterpointSolver:
    """The production `CounterpointSolver`: the soft-cost episode solver. Each
    method lazy-imports `episode.episode_solver` (cycle-break / A009 layer-safety)
    and keyword-forwards verbatim to `solve_episode_voice` / `solve_episode_pair`,
    so routing a call site through this default changes dispatch, not
    computation."""

    def solve_voice(
        self, *, config: SolverConfig, **kw: object,
    ) -> SolverResult | None:
        from episode.episode_solver import solve_episode_voice
        return solve_episode_voice(config=config, **kw)

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        from episode.episode_solver import solve_episode_pair
        return solve_episode_pair(config=config, **kw)


# The production counterpoint solver the episode renderer defaults to (a stateless
# singleton over the soft-cost engine; the NULL_TRACER / DEFAULT_SUBJECT_SOURCE
# precedent).
DEFAULT_COUNTERPOINT_SOLVER: _DefaultCounterpointSolver = _DefaultCounterpointSolver()


class CpsatCounterpointSolver:
    """The CP-SAT alternative-provider SLOT for the swap seam (retained per the
    operator's Phase-4 ruling; NOT deleted). It is wired to NO production call
    site -- `DEFAULT_COUNTERPOINT_SOLVER` (soft-cost) is the only production
    route.

    Both methods REFUSE with an explicit message rather than fabricate output.
    `subject_generator.solver.solve_pitch_sequence` solves a SUBJECT -- a
    `MelodicSpec` of kopfmotiv / harmonic zones / contour / strong-beat
    classification -- NOT episode counterpoint (a diatonic path past
    `EpisodeKnot`s against an `ExistingVoiceGrid`, honouring chord tones / figure
    targets / anti-planing). The two solvers share ONLY their (degrees,
    pitch_levels) OUTPUT shape; there is no faithful mapping of the episode solve
    INPUTS onto a `SolverContext` -- one would have to discard the knots, the
    partner voice and the chord context, which is exactly the plausible-but-wrong
    path the codebase forbids (fix at source; no quality-blind fabrication). So
    this provider slot refuses until a real episode->SolverContext adapter is
    designed: the seam (a selectable CP-SAT provider) exists; the fabrication does
    not."""

    def solve_voice(
        self, *, config: SolverConfig, **kw: object,
    ) -> SolverResult | None:
        assert False, (
            "CpsatCounterpointSolver.solve_voice: CP-SAT (solve_pitch_sequence) "
            "solves a subject MelodicSpec, not episode counterpoint; no faithful "
            "episode->SolverContext adapter exists. This is the retained swap-seam "
            "provider slot, not a soft-cost drop-in -- use "
            "DEFAULT_COUNTERPOINT_SOLVER in production."
        )

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        assert False, (
            "CpsatCounterpointSolver.solve_pair: CP-SAT does not co-optimise an "
            "episode voice pair on a merged grid; no faithful adapter exists. "
            "Retained swap-seam provider slot only."
        )
