"""The measured half of `tools/analysis/analysis_engine.py`: run the engine under coverage, report every 0% file.

The operator's question was "which modules does the engine not exercise, and why?", and the agreed
way to answer it was MEASUREMENT rather than judgement (2026-07-30). So this runs the real phases
-- not a sample, not an import sweep -- with coverage.py over `src/analysis/`, and prints every
file it never entered.

Each 0% file is then matched against the driver's declared `FLAGS`. The output has two sections and
the second one is the one that matters:

  * FLAGGED -- unexercised, with a stated reason. Expected, and re-stated every run so a reason
    that stops being true is visible rather than remembered.
  * UNDECLARED -- unexercised and unexplained. A non-empty list here is the finding: it means the
    engine has a leg nobody knows about, which is the state the whole exercise exists to end.

Exit code is non-zero when the UNDECLARED list is non-empty, so the report cannot be green while
the question is unanswered.
"""
from __future__ import annotations

import logging
import os
from typing import Callable

logger = logging.getLogger("analyse")

_MEASURED = "src/analysis"


def run_measured(slice_, db_path: str, out_dir: str, *, repo: str,
                 flags: tuple[tuple[str, str], ...]) -> int:
    """Run the engine under coverage; print the phase reports, then the flag list."""
    import coverage

    from analysis_engine import run_engine

    source = os.path.join(repo, *_MEASURED.split("/"))
    cov = coverage.Coverage(source=[source], data_file=None, branch=False)
    cov.start()
    results = run_engine(slice_, db_path, out_dir)
    cov.stop()
    for phase, report, seconds in results:
        logger.info(f"phase {phase.number} {phase.name:10s} {seconds:7.1f}s  {report}")
    logger.info("")
    return _report(cov, repo=repo, flags=flags)


def _report(cov, *, repo: str, flags: tuple[tuple[str, str], ...]) -> int:
    measured = _zero_coverage(cov, repo=repo)
    flagged, undeclared = _partition(measured, flags)
    entered = len(cov.get_data().measured_files())
    logger.info(f"=== coverage over {_MEASURED} ===")
    logger.info(f"python files on disk: {len(_source_files(repo))}; imported by the run: "
                f"{entered}; at 0%: {len(measured)}")
    logger.info("")
    logger.info("--- FLAGGED (unexercised, with a stated reason) ---")
    on_disk = set(_source_files(repo))
    for prefix, reason in flags:
        hit = sorted(f for f in measured if f.startswith(prefix))
        # Three states, and only the third is a stale declaration: files still unexercised; a
        # prefix holding no PYTHON at all (workflows/ is JavaScript, discovery/ is JSON), which
        # is why it can never appear in a Python coverage run; or a prefix whose files now RUN,
        # which means the reason has expired and the flag should go.
        if hit:
            marker = f"{len(hit)} file(s)"
        elif not any(f.startswith(prefix) for f in on_disk):
            marker = "no Python files under this path"
        else:
            marker = "0 files -- EXERCISED NOW, so this reason has expired"
        logger.info(f"  {prefix}  [{marker}]")
        logger.info(f"      {reason}")
        for name in hit:
            logger.info(f"      - {name}")
    logger.info("")
    logger.info("--- UNDECLARED (unexercised and unexplained) ---")
    if not undeclared:
        logger.info("  none: every unexercised module is declared in tools/analysis/analysis_engine.py FLAGS")
        return 0
    for name in undeclared:
        logger.info(f"  {name}")
    logger.info("")
    logger.info(f"*** {len(undeclared)} unexercised module(s) carry no reason. Either the "
                f"engine should exercise them, or FLAGS must say why it does not -- an "
                f"undeclared gap is how a whole layer sat inert for two months. ***")
    return 1


def _source_files(repo: str) -> list[str]:
    """Every .py file under the measured tree, from the FILESYSTEM.

    Coverage's own `measured_files()` lists only what the run IMPORTED, so a module nothing
    imports is absent from it entirely -- and would therefore escape a 0% list built from
    coverage alone. That is the exact failure this whole exercise exists to end (a module nobody
    calls, that nobody notices nobody calls), so the roster comes from disk and coverage only
    says which of them ran.
    """
    root = os.path.join(repo, *_MEASURED.split("/"))
    out: list[str] = []
    for directory, _subdirs, names in os.walk(root):
        if "__pycache__" in directory:
            continue
        out += [os.path.relpath(os.path.join(directory, n), repo).replace(os.sep, "/")
                for n in names if n.endswith(".py")]
    return sorted(out)


def _zero_coverage(cov, *, repo: str) -> list[str]:
    """Repo-relative posix paths of every source file the run never executed a line of.

    Two ways to be at 0%, and both count: imported but never entered beyond its module body, or
    never imported at all. A file with no statements (an empty `__init__.py`) is excluded -- it
    cannot be executed, so listing it would pad the report and train the reader to skim it.
    """
    entered = {os.path.relpath(p, repo).replace(os.sep, "/"): p
               for p in cov.get_data().measured_files()}
    out: list[str] = []
    for name in _source_files(repo):
        path = entered.get(name)
        if path is None:
            if _has_statements(os.path.join(repo, name)):
                out.append(name)                      # never imported: the invisible gap
            continue
        analysis = cov.analysis2(path)
        statements, missing = set(analysis[1]), set(analysis[3])
        if statements and not (statements - missing):
            out.append(name)
    return sorted(out)


def _has_statements(path: str) -> bool:
    """Does this file hold anything executable? An empty or docstring-only module does not."""
    import ast

    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read(), filename=path)
    return any(not isinstance(node, ast.Expr) for node in tree.body)


def _partition(measured: list[str],
               flags: tuple[tuple[str, str], ...]) -> tuple[list[str], list[str]]:
    matches: Callable[[str], bool] = lambda name: any(
        name.startswith(prefix) for prefix, _ in flags)
    return ([f for f in measured if matches(f)],
            [f for f in measured if not matches(f)])
