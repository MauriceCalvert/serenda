"""Explicit Composer release audit, run separately from the fast regression suite."""

from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
import faulthandler
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from driver import compose
from driver_scoring import GENRES_DIR

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))

from blas_caps import BLAS_THREAD_CAPS
from composer_inputs import _resolve, compose_brief, genres, read_yaml
from composer_options import consort_options
from composer_variants import variant_names
from subject_generator.subject_import_tune import tune_sources

_SEED = 1000
_TIMEOUT_SECONDS = int(os.environ.get("SERENDA_COMPOSER_AUDIT_TIMEOUT", "300"))
_WORKERS = 12
_WORKER_EXIT_GRACE_SECONDS = 10


@dataclass(frozen=True)
class Case:
    name: str
    selection: dict
    preview_error: str | None = None


def _scorings() -> Iterator[Case]:
    """Enumerate every binding accepted by the same functions used by the menu."""
    for genre in genres():
        for variant in variant_names(genre, GENRES_DIR):
            brief = {"genre": genre, "variant": variant, "seed": _SEED}
            try:  # lawcheck: L001 an invalid genre default is reported as an audit failure
                resolved = _resolve(brief)
            except (AssertionError, ValueError) as error:
                yield Case(f"{genre}-{variant}-default", brief, str(error))
                continue
            preset = read_yaml(GENRES_DIR / f"{resolved.genre}.yaml")
            counts = preset.get("voice_counts", [resolved.voice_count])
            tunes = tune_sources() if resolved.composition_model == "cantus_variation" else (None,)
            for count in counts:
                for consort, layouts in consort_options(brief, count, resolve=_resolve).items():
                    for layout in layouts:
                        for tune in tunes:
                            request = {**brief, "consort": consort, "voice_count": count,
                                       "consort_layout": layout, "tune": tune}
                            name = "-".join(filter(None, (genre, variant, consort, str(count), layout, tune)))
                            yield Case(name, request)


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "case" in metafunc.fixturenames:
        metafunc.parametrize("case", list(_scorings()), ids=lambda case: case.name)


def _compose_worker() -> None:
    faulthandler.dump_traceback_later(_TIMEOUT_SECONDS, exit=True)
    selection = json.loads(sys.argv[1])
    destination = Path(sys.argv[2])
    brief, _ = compose_brief(selection, destination)
    result = compose(brief, output_dir=destination, notation=True, trace=False)
    faulthandler.cancel_dump_traceback_later()
    errors = [(fault.kind, fault.onset, fault.detail) for fault in result.faults if fault.severity == "error"]
    assert not errors, errors
    assert result.mid_path is not None and result.mid_path.is_file()
    assert result.musicxml_path is not None and result.musicxml_path.is_file()


def _run_case(case: Case, folder: Path) -> str:
    if case.preview_error:
        return case.preview_error
    command = [sys.executable, "-c", "from tests.composer_roster_audit import _compose_worker; _compose_worker()",
               json.dumps(case.selection), str(folder)]
    try:  # lawcheck: L001 a hung planner is recorded as a failing case while other audit cases continue
        result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                                env={**os.environ, **BLAS_THREAD_CAPS,
                                     "PYTHONIOENCODING": "utf-8"}, timeout=_TIMEOUT_SECONDS + _WORKER_EXIT_GRACE_SECONDS)
    except subprocess.TimeoutExpired as error:
        diagnostic = error.stderr.decode("utf-8", errors="replace") if isinstance(error.stderr, bytes) else error.stderr or ""
        return f"Composition exceeded {_TIMEOUT_SECONDS} seconds.\n{diagnostic[-8000:]}"
    if any(line.startswith("Timeout (") for line in result.stderr.splitlines()):
        return f"Composition exceeded {_TIMEOUT_SECONDS} seconds.\n{result.stderr[-8000:]}"
    return "" if result.returncode == 0 else result.stderr[-8000:]


@pytest.fixture(scope="session")
def audit_jobs(request: pytest.FixtureRequest,
               tmp_path_factory: pytest.TempPathFactory) -> Iterator[dict[str, Future[str]]]:
    root = tmp_path_factory.mktemp("composer-audit")
    cases = [item.callspec.params["case"] for item in request.session.items
             if item.module.__name__ == __name__ and "case" in item.callspec.params]
    with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
        yield {case.name: pool.submit(_run_case, case, root / case.name) for case in cases}


def check_offered_binding_composes(case: Case, audit_jobs: dict[str, Future[str]]) -> None:
    failure = audit_jobs[case.name].result()
    assert not failure, failure
