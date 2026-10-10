"""There is exactly ONE import root, it is src/, and it is THIS CHECKOUT's src/.

The root is declared in pyproject.toml and made real by the per-checkout editable
install (setup.cmd / wt.cmd). Nothing in the repo puts it on sys.path any more: no
`pythonpath` in pytest.ini, no `PYTHONPATH=` in a .cmd.

The rule for a tools/ script is NOT "no sys.path.insert" -- an earlier version of this
docstring said that, and it was false of the tree it described (#0216). The rule is **no
bootstrap that re-adds THIS checkout's src/**, because the install already provides it.
Two lab entry points bootstrap a DIFFERENT tree -- the shadow build under output/lab/,
which the install cannot name -- and are load-bearing: `run_compose` invokes them BY PATH
with cwd at the shadow root, so sys.path[0] is the shadow's tools/lab and nothing else
would put the shadow's src/ in front of the real one. Deleting either line silently makes
the lab compose from THIS checkout while reporting on the shadow's patched data
(#0216 "a NINTH file"); tests/shadow_engine_test.py pins that half.
`tools/weave_capture_frames.py` is sanctioned on the same ground outside the lab: it puts the
vendored prototype dir named by `--proto` on sys.path to import its builders by bare name, and
the tools/fortspinnung/ scripts on the same ground: they put a flat tool dir (their own, or tools/)
on it, never src/.
`check_only_the_sanctioned_bootstraps_survive` below pins both directions here.

Three questions are asked here, and the second is the important one.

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

_BOOTSTRAP: str = "sys.path.insert"
# The lab entry points, and ONLY these, may bootstrap: each puts the shadow build's own
# src/ in front of the install (see the module docstring). Repo-relative, posix form.
_SHADOW_ENTRY_POINTS: frozenset[str] = frozenset({
    "tools/lab/shadow_runner.py", "tools/lab/subject_runner.py",
})
# Tools entry points that bootstrap a DIFFERENT tree the install cannot provide, outside the
# lab shadow contract. weave_capture_frames.py puts the vendored prototype dir named by
# --proto on sys.path so it can __import__ exa_build/exb_build/exc_build by bare name.
# The tools/fortspinnung/ scripts put a FLAT TOOL DIR on sys.path, never src/: their own dir,
# so a sibling (bach_episodes, our_episodes, ...) resolves when the module is imported by
# package path (tests/episode_texture_reads_test.py), and tools/ itself for compose /
# compose_run, which the install does not name. Repo-relative, posix form.
_OTHER_TREE_ENTRY_POINTS: frozenset[str] = frozenset({
    "tools/weave_capture_frames.py",
    "tools/fortspinnung/blocks_capture.py", "tools/fortspinnung/blocks_compose.py",
    "tools/fortspinnung/episode_bass.py", "tools/fortspinnung/episode_bass_mine.py",
    "tools/fortspinnung/episode_idiom_mine.py", "tools/fortspinnung/episode_texture_mine.py",
    "tools/fortspinnung/episode_texture_reads.py", "tools/fortspinnung/episode_transforms.py",
    "tools/fortspinnung/our_episodes.py", "tools/fortspinnung/spin_measures.py",
})
# Dead bootstraps not yet deleted (finding #0216). Each merely re-adds this checkout's
# src/. lab_core.py's is blocked on the five L001 in the same file -- one of them wraps
# subprocess.run's TimeoutExpired, which has no non-raising equivalent -- so touching the
# file would stage a lawcheck failure. This set must only ever SHRINK; empty closes #0216.
_KNOWN_DEAD_BOOTSTRAPS: frozenset[str] = frozenset({"tools/lab/lab_core.py"})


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


def _scripts_with_bootstrap(*, root: Path) -> set[str]:
    """Every non-test .py under root/tools carrying a sys.path insert, repo-relative.

    A `tools/**/*_test.py` is excluded on purpose: those reach the FLAT TOOL DIR, which
    stays outside the distribution by design, so their inserts are correct and unrelated.
    """
    out: set[str] = set()
    for path in sorted((root / "tools").rglob("*.py")):
        if path.name.endswith("_test.py"):
            continue
        if _BOOTSTRAP in path.read_text(encoding="utf-8"):
            out.add(path.relative_to(root).as_posix())
    return out


def check_only_the_sanctioned_bootstraps_survive() -> None:
    """Both directions of the real rule, over the live tree.

    Falsified by a deleted shadow bootstrap (the #0216 "ninth file" defect) and by a new
    one re-adding this checkout's src/. Neither assert is one-sided: the first is what
    caught the silent lab regression, the second is what stops the creep back.
    """
    found: set[str] = _scripts_with_bootstrap(root=_REPO)
    missing: set[str] = set(_SHADOW_ENTRY_POINTS) - found
    assert not missing, (
        f"{sorted(missing)} lost the sys.path bootstrap that puts the SHADOW tree in "
        f"front of the install. Without it the lab composes from this checkout and its "
        f"patched data is never read -- restore the line (see the module docstring)."
    )
    stray: set[str] = (found - set(_SHADOW_ENTRY_POINTS) - set(_OTHER_TREE_ENTRY_POINTS)
                       - set(_KNOWN_DEAD_BOOTSTRAPS))
    assert not stray, (
        f"{sorted(stray)} bootstrap sys.path. A tools/ script must not re-add this "
        f"checkout's src/ -- the editable install already provides it; delete the line. "
        f"Only the lab shadow entry points and _OTHER_TREE_ENTRY_POINTS may bootstrap, "
        f"and they name another tree."
    )


def check_the_bootstrap_scan_sees_a_stray_insert(tmp_path) -> None:
    """The reject fixture for the scan above: it must SEE a planted bootstrap, ignore a
    clean script, and exempt a tools/ test. A scan that returns nothing would let
    check_only_the_sanctioned_bootstraps_survive pass over any tree at all."""
    tools: Path = tmp_path / "tools" / "lab"
    tools.mkdir(parents=True)
    (tools / "stray.py").write_text(
        'import sys\nsys.path.insert(0, "src")\n', encoding="utf-8")
    (tools / "clean.py").write_text("import sys\nprint(sys.path)\n", encoding="utf-8")
    (tools / "flat_test.py").write_text(
        'import sys\nsys.path.insert(0, "tools")\n', encoding="utf-8")
    found: set[str] = _scripts_with_bootstrap(root=tmp_path)
    assert found == {"tools/lab/stray.py"}, (
        f"the bootstrap scan reported {sorted(found)}; it must report exactly the "
        f"planted stray, so a real one cannot hide from it"
    )


def check_the_old_roots_no_longer_resolve(tmp_path) -> None:
    # The falsifying half. Without it the test above passes just as well with the repo
    # root still on the path, which is the state this whole refactor exists to end.
    for module in _REFUSE:
        result = _import_in_clean_interpreter(module=module, tmp=tmp_path)
        assert result.returncode != 0, (
            f"`import {module}` SUCCEEDED with no PYTHONPATH; that name should be "
            "unreachable, so something still puts the repo root on the path")
