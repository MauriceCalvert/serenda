"""tools/blas_caps: the BLAS thread caps' one home (L017), and compose_run's seed pool starting its workers capped.

The 2026-10-01 defect: `tools/compose.py --workers 32` started its pool with no caps, every worker's OpenBLAS sized a
pool to the core count, and all 90 seeds died of memory. Falsifiers first (E007):

  * a SPAWNED worker reports its own environment, so the pool check reads what a real worker inherits, never what
    the parent meant to give it -- and the same probe, in a pool nobody capped, must report the caps ABSENT, or it
    could not see the defect at all;
  * an operator's own value survives the cap (setdefault), in the parent and in the worker;
  * the restatement scan must flag a module that spells a cap variable, and must pass every module but the home.

This module imports compose_run only inside the pool check: a spawned worker imports this module to find its probe,
and must not import the engine (nor anything that might cap) on the way.
"""
from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blas_caps  # noqa: E402

_REPO: Path = Path(__file__).resolve().parent.parent
_HOME: Path = Path(blas_caps.__file__).resolve()
# Every tree of python a session writes: the library, the tools, the tests and the workflow's own tools.
_SCANNED: tuple[str, ...] = ("src", "tools", "tests", "workflow")
_NAMES: tuple[str, ...] = tuple(blas_caps.BLAS_THREAD_CAPS)
_OPERATOR: str = "4"          # a value the operator's shell set for one variable


def _worker_caps(_task: object = None) -> dict[str, str]:
    """Runs IN a worker (and in the parent for the direct checks): the cap variables its environment carries, an
    absent one left out."""
    return {name: os.environ[name] for name in _NAMES if name in os.environ}


def _uncapped(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear every cap variable for this test and restore the shell's own afterwards. The setenv first makes
    monkeypatch record the original (present or absent), so a cap the code under test writes is undone too."""
    for name in _NAMES:
        monkeypatch.setenv(name, "x")
        monkeypatch.delenv(name)


def restatements(paths: list[Path]) -> list[Path]:
    """Every file among *paths*, other than the home, whose text spells a cap variable's name."""
    return [p for p in paths if p.resolve() != _HOME and any(n in p.read_text(encoding="utf-8") for n in _NAMES)]


def check_the_cap_fills_every_unset_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    _uncapped(monkeypatch)
    blas_caps.cap_blas_threads()
    assert _worker_caps() == dict(blas_caps.BLAS_THREAD_CAPS)
    assert set(blas_caps.BLAS_THREAD_CAPS.values()) == {"1"}


def check_the_cap_leaves_the_operators_own_value(monkeypatch: pytest.MonkeyPatch) -> None:
    _uncapped(monkeypatch)
    monkeypatch.setenv(_NAMES[0], _OPERATOR)
    blas_caps.cap_blas_threads()
    assert _worker_caps() == {**blas_caps.BLAS_THREAD_CAPS, _NAMES[0]: _OPERATOR}


def check_a_worker_of_an_uncapped_pool_reports_no_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    """The probe's falsifier: a pool started with no caps in its parent's environment, as compose_run's was before
    2026-10-01, and its worker must say so."""
    _uncapped(monkeypatch)
    with ProcessPoolExecutor(max_workers=1) as pool:
        assert pool.submit(_worker_caps).result() == {}


def check_the_compose_batch_starts_its_workers_capped(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """compose_run._run_batch's own pool, each seed's compose swapped for the probe: every spawned worker carries
    every cap, and the one variable the operator set keeps his value."""
    import compose_run
    _uncapped(monkeypatch)
    monkeypatch.setenv(_NAMES[0], _OPERATOR)
    monkeypatch.setattr(compose_run, "_compose_seed", _worker_caps)
    args = argparse.Namespace(out=tmp_path, tempo=None, bars=None, annotate=False, pdf=False, workers=2)
    reported = compose_run._run_batch(brief_dict={}, seeds=[1, 2], args=args, humanise=None)
    assert reported == [{**blas_caps.BLAS_THREAD_CAPS, _NAMES[0]: _OPERATOR}] * 2


def check_the_scan_refuses_a_restatement(tmp_path: Path) -> None:
    restated: Path = tmp_path / "restated.py"
    restated.write_text(f"import os\nos.environ.setdefault({_NAMES[-1]!r}, '1')\n", encoding="utf-8")
    clean: Path = tmp_path / "clean.py"
    clean.write_text("from blas_caps import cap_blas_threads\n\ncap_blas_threads()\n", encoding="utf-8")
    assert restatements(paths=[restated, clean, _HOME]) == [restated]


def check_no_module_but_the_home_spells_a_cap_variable() -> None:
    scanned: list[Path] = sorted(p for root in _SCANNED for p in (_REPO / root).rglob("*.py"))
    assert _HOME in scanned, f"the scan of {_SCANNED} does not reach the home {_HOME}; it would prove nothing"
    found: list[Path] = restatements(paths=scanned)
    assert found == [], (
        f"{[str(p.relative_to(_REPO)) for p in found]} spell a BLAS cap variable: import BLAS_THREAD_CAPS or "
        f"cap_blas_threads from tools/blas_caps.py instead (L017, one home)")
