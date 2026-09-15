"""Falsifiable tests for tools/compose.py --render (tools/compose_flac.py).

The refusals are checked on the runs they must REJECT (--render beside --publish, beside
--mechanical, for an assembly); the dynamics-guard decision on the data's own render targets
(a cc-mode target must keep the guard); the batch walk on the rows it must never hand to
REAPER (a failed seed is skipped, a produced seed binding no consort is refused before any
render). Nothing here invokes REAPER.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_flac import (  # noqa: E402
    assert_render_request, flat_dynamics_allowed, render_batch,
)
from compose_run import _SeedResult  # noqa: E402
from humanisation.target import load_target  # noqa: E402

_TARGETS_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "humanisation" / "targets"


def _request(**conflicts: bool) -> dict[str, bool]:
    """A --render request on a plain compose, with any conflicting mode switched on."""
    return {"render": True, "publish": False, "mechanical": False, "assembly": False,
            **conflicts}


def _row(*, ok: bool, consort: str | None, tmp: Path) -> _SeedResult:
    return _SeedResult(
        seed=1000, ok=ok, bars=16 if ok else 0, notes=200 if ok else 0, errors=0, warnings=0,
        row="1000 row", note_path=tmp / "x.note" if ok else None,
        human_mid_path=tmp / "x.human.mid" if ok else None, consort=consort,
    )


def check_render_on_a_plain_compose_is_admitted() -> None:
    assert_render_request(**_request())


def check_no_render_is_never_refused() -> None:
    """Without --render the check is inert, whatever else the run sets."""
    assert_render_request(render=False, publish=True, mechanical=True, assembly=True)


@pytest.mark.parametrize("conflict", ["publish", "mechanical", "assembly"])
def check_render_refuses_a_conflicting_run(conflict: str) -> None:
    """FALSIFIABLE: each run --render cannot honour is refused, naming the flag."""
    with pytest.raises(AssertionError, match="--render"):
        assert_render_request(**_request(**{conflict: True}))


def check_no_target_allows_flat_dynamics() -> None:
    """No --target: the .human.mid carries velocity only, which the cc guard would refuse."""
    assert flat_dynamics_allowed(None)


def check_a_cc_target_keeps_the_dynamics_guard() -> None:
    """FALSIFIABLE: every cc-mode target in the data keeps the guard ON and every
    velocity-mode one lifts it -- and the data must hold a cc target, or the guard-kept
    branch is never exercised."""
    modes: dict[str, str] = {p.stem: load_target(p.stem).dynamic_mode
                             for p in sorted(_TARGETS_DIR.glob("*.yaml"))}
    assert "cc" in modes.values(), f"no cc-mode render target under {_TARGETS_DIR}"
    for name, mode in modes.items():
        assert flat_dynamics_allowed(name) == (mode == "velocity"), (name, mode)


def check_a_failed_seed_is_never_rendered(tmp_path: Path) -> None:
    """A seed whose compose raised has no piece: the walk skips it (a row with no .note
    handed to the render would trip its own assert)."""
    render_batch(results=[_row(ok=False, consort=None, tmp=tmp_path)], reverb=True,
                 target=None)


def check_a_consortless_seed_is_refused_before_the_render(tmp_path: Path) -> None:
    """FALSIFIABLE: a produced piece binding no consort is refused by name, before REAPER."""
    with pytest.raises(AssertionError, match="binds no consort"):
        render_batch(results=[_row(ok=True, consort=None, tmp=tmp_path)], reverb=True,
                     target=None)
