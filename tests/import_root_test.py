"""There is exactly ONE import root, it is src/, and it is THIS CHECKOUT's src/.

The root is declared in pyproject.toml and made real by the per-checkout editable
install (setup.cmd / wt.cmd). Nothing in the repo puts it on sys.path any more: no
`pythonpath` in pytest.ini, no `PYTHONPATH=` in a .cmd, no `sys.path.insert` at the top
of a tools/ script.

Two questions are asked here, and the second is the important one.

1. Do the right names resolve and the wrong ones refuse? This CANNOT be asserted
   in-process: pytest inserts its rootdir at sys.path[0] to resolve test packages, so
   inside a test run the repo root is always importable and a stale `import tools` in
   production code would pass its test and fail only at runtime. Each such check
   therefore runs a FRESH interpreter with PYTHONPATH explicitly REMOVED and a cwd
   outside the repo. The previous version of this file *set* PYTHONPATH itself, which
   proved the env var worked and said nothing about the install; clearing it is what
   makes the check falsifiable now that the install is the mechanism.

2. Does the engine we just imported belong to THIS checkout? An editable install binds
   one interpreter to one source tree. Made globally, or inherited from a sibling
   worktree, it would make this suite exercise the MAIN checkout's engine while
   appearing to test the branch -- silently, which is the worst failure this layout can
   have. `check_engine_resolves_to_this_checkout` is the guard for exactly that.

Before the root collapse there were seven roots (src/, the repo root, gestures/, rtsf/,
tools/, tools/lab/, tools/callgraph/) held together by ~20 sys.path inserts. What
remains is src/ plus the three flat tool dirs, which are entry points and stay outside.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import common.domain

_REPO: Path = Path(__file__).resolve().parent.parent
_SRC: Path = _REPO / "src"

# Names that MUST resolve from the install alone -- one per tree the collapse absorbed,
# plus a loose top-level module (declared as py-modules in pyproject.toml, which the
# package finder does not discover by itself).
_RESOLVE = ("common.domain", "analysis.io.selection", "corpus.pipeline.opening",
            "chromatic.constants", "publisher.naming", "vendor.barok.datalayer.db",
            "driver")
# Names that MUST NOT resolve: the dissolved roots, and src itself as a package.
# `tools` is the repo-root entry-point dir -- it stays outside the distribution on
# purpose, so it must be unreachable (its own suites put it on the path themselves).
_REFUSE = ("src", "src.common.domain", "gestures", "rtsf", "tools", "pipeline", "source")


def _import_in_clean_interpreter(*, module: str, tmp: Path) -> subprocess.CompletedProcess:
    """Import *module* in a fresh interpreter with PYTHONPATH removed, cwd outside the repo.

    Uses the suite's own interpreter, so what is under test is this checkout's editable
    install and nothing else.
    """
    env: dict[str, str] = os.environ.copy()
    env.pop("PYTHONPATH", None)
    return subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=str(tmp), env=env, capture_output=True, text=True,
    )


def check_src_is_not_a_package() -> None:
    """src/__init__.py must not exist: it would make `import src.common.domain` resolve
    to a SECOND module object beside `common.domain`, silently breaking isinstance."""
    assert not (_SRC / "__init__.py").exists(), (
        "src/__init__.py is back; src/ is the import root and must not also be a package")


def check_engine_resolves_to_this_checkout() -> None:
    """The imported engine must live under THIS checkout's src/, not another's.

    Falsified by precisely the accident worth fearing: an editable install made globally
    or in a sibling worktree, which points every checkout at one source tree.
    """
    resolved: Path = Path(common.domain.__file__).resolve()
    assert resolved.is_relative_to(_SRC), (
        f"common.domain resolved to {resolved}, which is NOT under this checkout's {_SRC}. "
        f"The editable install belongs to a different tree -- run setup.cmd here, and "
        f"never 'pip install -e .' into the global interpreter."
    )


def check_every_absorbed_tree_resolves_from_the_install(tmp_path) -> None:
    for module in _RESOLVE:
        result = _import_in_clean_interpreter(module=module, tmp=tmp_path)
        assert result.returncode == 0, (
            f"`import {module}` failed with no PYTHONPATH set:\n{result.stderr}")


def check_the_old_roots_no_longer_resolve(tmp_path) -> None:
    # The falsifying half. Without it the test above passes just as well with the repo
    # root still on the path, which is the state this whole refactor exists to end.
    for module in _REFUSE:
        result = _import_in_clean_interpreter(module=module, tmp=tmp_path)
        assert result.returncode != 0, (
            f"`import {module}` SUCCEEDED with no PYTHONPATH; that name should be "
            "unreachable, so something still puts the repo root on the path")
