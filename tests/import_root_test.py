"""There is exactly ONE import root, and it is src/.

This CANNOT be asserted in-process. pytest inserts its rootdir at sys.path[0] to
resolve test packages, whatever `pythonpath` says, so inside a test run the repo root
is always importable and a stale `import tools` in production code would pass its test
and fail only at runtime. Every check here therefore runs a FRESH interpreter with
PYTHONPATH=src and a cwd outside the repo, which is the only configuration that
answers the question actually being asked.

Before the root collapse there were seven roots (src/, the repo root, gestures/, rtsf/,
tools/, tools/lab/, tools/callgraph/) held together by ~20 sys.path inserts. What
remains is src/ plus the three flat tool dirs, which are entry points and stay outside.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

_REPO: Path = Path(__file__).resolve().parent.parent
_SRC: Path = _REPO / "src"

# Packages that MUST resolve from src/ alone -- one per tree the collapse absorbed.
_RESOLVE = ("common.domain", "analysis.io.selection", "corpus.pipeline.opening",
            "chromatic.constants", "publisher.naming", "vendor.barok.datalayer.db")
# Names that MUST NOT resolve: the four dissolved roots, and src itself as a package.
# `tools` is the repo-root entry-point dir -- it stays outside src/ on purpose, so from
# src/ alone it must be unreachable (its own tests put it on the path themselves).
_REFUSE = ("src", "src.common.domain", "gestures", "rtsf", "tools", "pipeline", "source")


def _import_in_clean_interpreter(*, module: str, tmp: Path) -> subprocess.CompletedProcess:
    """Import *module* in a fresh interpreter with PYTHONPATH=src, cwd outside the repo."""
    return subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=str(tmp), env={"PYTHONPATH": str(_SRC), "SYSTEMROOT": "C:\\Windows"},
        capture_output=True, text=True,
    )


def check_src_is_not_a_package() -> None:
    """src/__init__.py must not exist: it would make `import src.common.domain` resolve
    to a SECOND module object beside `common.domain`, silently breaking isinstance."""
    assert not (_SRC / "__init__.py").exists(), (
        "src/__init__.py is back; src/ is the import root and must not also be a package")


def check_every_absorbed_tree_resolves_from_src(tmp_path) -> None:
    for module in _RESOLVE:
        result = _import_in_clean_interpreter(module=module, tmp=tmp_path)
        assert result.returncode == 0, (
            f"`import {module}` failed with PYTHONPATH=src alone:\n{result.stderr}")


def check_the_old_roots_no_longer_resolve(tmp_path) -> None:
    # The falsifying half. Without it the test above passes just as well with the repo
    # root still on the path, which is the state this whole refactor exists to end.
    for module in _REFUSE:
        result = _import_in_clean_interpreter(module=module, tmp=tmp_path)
        assert result.returncode != 0, (
            f"`import {module}` SUCCEEDED with PYTHONPATH=src; that name should be "
            "unreachable now, so something still puts the repo root on the path")
