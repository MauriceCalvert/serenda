"""L030 (operator ruling 2026-08-21): a statement-clean but episode-infeasible
subject is REJECTED, not rendered in a degraded organum mode. When no transform
pair admits a clean JOINT solve against the pinned leader (even at a full-octave
follower window), the renderer THROWS at source -- the former #0069 leader-aware
organum fallback (solo follower, hard blocks off) is deleted. A degrade-and-
continue is forbidden; the piece fails loudly so the infeasibility is fixed at
source (subject draw / register seat), never papered over in the render.

Falsifiable: if the organum fallback were reinstated, forcing every joint solve
to fail would render a full (degraded) episode and no exception would be raised,
so the pytest.raises below would fail."""

from fractions import Fraction

import pytest

import episode.episode_renderer as er
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    PairedSkeleton,
)
from common.testing.service_fakes import RaisingCounterpointSolver
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER
from driver import keyboard_scoring
from episode.solver_types import SolverConfig, SolverResult

METRE: tuple[int, int] = (4, 4)
BL: Fraction = Fraction(1)


def _grid(end: Fraction) -> HarmonicGrid:
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=end, local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


def _skeleton() -> PairedSkeleton:
    return PairedSkeleton(
        upper_degrees=(5, 4, 3, 2),
        upper_durations=(
            Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4),
        ),
        upper_pitch_levels=(0, -1, -2, -3),
        lower_degrees=(1, 2, 3),
        lower_durations=(Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)),
        lower_pitch_levels=(0, 1, 2),
        total_duration=Fraction(1),
        source="kopfmotiv",
        lower_onset_offset=Fraction(0),
    )


def _spec() -> EpisodeSpec:
    return EpisodeSpec(
        start_bar=1,
        bars=4,
        from_key="C",
        to_key="C",
        lead_voice=0,
        skeleton=_skeleton(),
        transposition_interval=-1,
        repetition_count=2,
        fragmentation_schedule=(4, 4),
        transform_schedule=("original", "original"),
        follower_transform_schedule=("original", "original"),
        register={0: (60, 84), 1: (45, 67)},
        opening_octave={0: 5, 1: 4},
        target_pitch_level=(0, 0),
    )


class _ForceInfeasibleSolver:
    """The soft-cost solver for every SINGLE voice, but the JOINT pair solve
    always infeasible -- reproducing the 'leader fine, follower joint-infeasible'
    pathology THROUGH the injected CounterpointSolver port. Under L030 this must
    now REJECT (throw), where it once fell back to organum."""

    def solve_voice(
        self, *, config: SolverConfig, **kw: object,
    ) -> SolverResult | None:
        return DEFAULT_COUNTERPOINT_SOLVER.solve_voice(config=config, **kw)

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        return None


def check_infeasible_joint_solve_rejects_not_organum() -> None:
    """Forcing every JOINT solve to fail must REJECT the piece with an explained
    throw (L030) -- not render a degraded organum. The joint failure is forced by
    INJECTING a CounterpointSolver whose solve_pair always returns None
    (solve_voice stays the real soft-cost solve). The message names the
    infeasibility and points the fix at source."""
    with pytest.raises(AssertionError, match="REJECTED"):
        er.render_episode(
            spec=_spec(),
            scoring=keyboard_scoring("harpsichord"),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
            solver=_ForceInfeasibleSolver(),
        )


def check_render_episode_routes_solves_through_the_injected_solver() -> None:
    """FALSIFIABLE (Phase 4d): injecting a solver whose solve_voice asserts makes
    render_episode raise on the leader's first solve -- proof the renderer reaches
    the INJECTED CounterpointSolver, not the module-level solve_episode_voice. If
    the port were inert (the renderer still called solve_episode_voice directly),
    the real solver would run and no assert would fire."""
    with pytest.raises(AssertionError, match="wrong solver"):
        er.render_episode(
            spec=_spec(),
            scoring=keyboard_scoring("harpsichord"),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
            solver=RaisingCounterpointSolver(),
        )
