"""Isolation tests for the CounterpointSolver port (Phase 4b/4d).

The consumer-level falsifiable tests (render_episode routes its solves through
the injected solver) live in episode_infeasible_fallback_test.py, which owns the
episode fixtures. Here: the fake returns its canned SolverResult and records
calls, and the default carries NO runtime episode import (the lazy-import
cycle-break that keeps counterpoint_solver A009 layer-safe).
"""
import ast
import inspect

from common.testing.service_builders import a_solver_config, a_solver_result
from common.testing.service_fakes import (
    FakeCounterpointSolver,
    RaisingCounterpointSolver,
)
from counterpoint_solver import CounterpointSolver, DEFAULT_COUNTERPOINT_SOLVER


def check_fake_counterpoint_solver_returns_canned_and_records() -> None:
    """FakeCounterpointSolver hands back the caller's canned results and records
    every call, so a consumer test can assert the port was reached."""
    vres = a_solver_result(degrees=(1, 4, 2), pitch_levels=(0, 3, 1))
    p0 = a_solver_result(degrees=(5, 6, 7))
    p1 = a_solver_result(degrees=(1, 2, 3))
    fake: FakeCounterpointSolver = FakeCounterpointSolver(
        voice_result=vres, pair_result=(p0, p1),
    )
    cfg = a_solver_config()

    out = fake.solve_voice(
        config=cfg, rhythm_grid=[], knots=[], existing_voice=None,
        pl_low=0, pl_high=7, opening_degree=1, metre=(4, 4), mode="major",
    )
    assert out is vres and fake.voice_calls == 1

    lr, fr = fake.solve_pair(
        config=cfg, leader=None, follower=None, metre=(4, 4), mode="major",
    )
    assert lr is p0 and fr is p1 and fake.pair_calls == 1


def check_fakes_satisfy_the_protocol() -> None:
    """The fake and the rejecting fake are both structural CounterpointSolvers
    (the fake/real interchangeability contract)."""
    ok: CounterpointSolver = FakeCounterpointSolver()
    bad: CounterpointSolver = RaisingCounterpointSolver()
    assert ok is not None and bad is not None


def check_default_counterpoint_solver_has_no_runtime_episode_import() -> None:
    """The default's methods lazy-import the engine (cycle-break; A009): the
    counterpoint_solver MODULE body must not import episode / subject_generator at
    runtime (only the TYPE_CHECKING block and the in-method lazy imports may), and
    the soft-cost import must live INSIDE the default's methods."""
    import counterpoint_solver

    tree: ast.Module = ast.parse(inspect.getsource(counterpoint_solver))
    # Only module-level ImportFroms; the TYPE_CHECKING imports are nested inside
    # an `if` node and never reached here, so they are correctly excluded.
    top_level_from: list[str] = [
        node.module or ""
        for node in tree.body
        if isinstance(node, ast.ImportFrom)
    ]
    assert not any(
        "episode" in m or "subject_generator" in m for m in top_level_from
    ), (
        "counterpoint_solver must not import episode / subject_generator at "
        "runtime (module level) -- keep the engine import lazy inside the impl "
        "methods (cycle-break; A009 layer-safety)"
    )

    gen_src: str = inspect.getsource(DEFAULT_COUNTERPOINT_SOLVER.solve_voice)
    assert "from episode.episode_solver import solve_episode_voice" in gen_src, (
        "the default solver must lazy-import the soft-cost engine inside "
        "solve_voice"
    )
