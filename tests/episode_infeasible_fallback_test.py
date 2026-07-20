"""#0069: a statement-clean but episode-infeasible subject must NOT abort
the compose. When no transform pair admits a clean JOINT solve against the
pinned leader (even at a full-octave follower window), the renderer falls
back to leader-aware organum (solo follower, hard blocks off) and renders
the full output for diagnosis (D015), signalling the degradation as a
first-class ERROR (operator ruling 2026-07-19, finding 0172: the degrade is
neither silenced nor cleaned -- it surfaces as an explained error) -- it
never asserts on a feasibility fault.

Falsifiable: with the pre-#0069 fatal assert, forcing every joint solve to
fail raises AssertionError and this test fails; and if the degradation drops
back to a silent WARNING (or is not logged) the ERROR assertion below fails."""

import logging
from fractions import Fraction

import pytest

import episode.episode_renderer as er
import episode.render_repetition as rr
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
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


class _ForceOrganumSolver:
    """The soft-cost solver for every SINGLE voice, but the JOINT pair solve
    always infeasible -- reproducing the #0069 'leader fine, follower
    joint-infeasible' pathology THROUGH the injected CounterpointSolver port
    (replacing the old monkeypatch of the module-level solve_episode_pair)."""

    def solve_voice(
        self, *, config: SolverConfig, **kw: object,
    ) -> SolverResult | None:
        return DEFAULT_COUNTERPOINT_SOLVER.solve_voice(config=config, **kw)

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        return None


def check_infeasible_joint_solve_falls_back_to_organum_not_abort(caplog) -> None:
    """Forcing every JOINT solve to fail (the #0069 pathology) must yield a
    rendered episode with both voices carried to the boundary plus a
    first-class ERROR explaining the degradation -- not an AssertionError, and
    not a silent warning (operator ruling 2026-07-19, finding 0172).

    The joint failure is forced by INJECTING a CounterpointSolver whose
    solve_pair always returns None (solve_voice stays the real soft-cost solve).
    Because every episode solve now routes through the injected port, this
    replaces the former monkeypatch of the module-level solve_episode_pair -- and
    it doubles as proof that solve_pair reaches the injected solver."""
    with caplog.at_level(logging.ERROR, logger=rr.logger.name):
        notes: list[Note] = er.render_episode(
            spec=_spec(),
            scoring=keyboard_scoring("harpsichord"),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
            solver=_ForceOrganumSolver(),
        )

    episode_end: Fraction = Fraction(4)
    for voice in (0, 1):
        vnotes: list[Note] = [n for n in notes if n.voice == voice]
        assert vnotes, (
            f"voice {voice} produced no notes -- the organum fallback did "
            f"not render this voice (#0069)"
        )
        last_end: Fraction = max(n.onset + n.duration for n in vnotes)
        assert episode_end - last_end <= Fraction(1, 4), (
            f"voice {voice} falls silent at {last_end}; the organum fallback "
            f"must carry both voices to the boundary (#0069)"
        )

    assert any(
        rec.levelno == logging.ERROR
        and "organum" in rec.message and "#0069" in rec.message
        for rec in caplog.records
    ), (
        "the organum fallback must be a NON-SILENT first-class ERROR that "
        "explains the infeasibility (operator ruling 2026-07-19, finding "
        "0172): no #0069 organum ERROR was logged"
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
