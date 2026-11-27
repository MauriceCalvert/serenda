"""Run plans and progress records for the resumable offline subject sweep."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import mkdtemp

import yaml

from common.constants import SUBJECT_SWEEP_NOTE_COUNTS

SWEEP_RECORD: str = "sweep.yaml"
CANDIDATE_DIR: str = "candidates"
LIBRARY_EXPORT: str = "subjects.yaml"
_PLAN: str = "run.json"
_VERSION: int = 1


@dataclass(frozen=True)
class SweepPlan:
    configs: list[dict]
    seeds: int
    seed_base: int
    skeletons: bool
    max_units: int
    tempo: int
    min_notes: int = SUBJECT_SWEEP_NOTE_COUNTS.start
    develop_phrasing: bool = True


def open_sweep(*, root: Path, plan: SweepPlan) -> Path:
    """Allocate the run directory atomically and record its reproducible inputs."""
    root.mkdir(parents=True, exist_ok=True)
    run = Path(mkdtemp(prefix="run-", dir=root))
    _atomic_text(run / _PLAN, json.dumps({"version": _VERSION, **asdict(plan)}, indent=2) + "\n")
    return run


def resume_sweep(run: Path) -> SweepPlan:
    data = json.loads((run / _PLAN).read_text(encoding="utf-8"))
    assert data.pop("version") == _VERSION, f"unsupported subject sweep plan in {run}"
    data.setdefault("develop_phrasing", False)
    return SweepPlan(**data)


def _atomic_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix + ".pending")
    pending.write_text(content, encoding="utf-8")
    pending.replace(path)


def record_progress(*, path: Path, frame: dict, source: dict[str, str | int], count: int,
                    complete: list[tuple[str, int, int]], failed: list[tuple[str, int, int]]) -> None:
    data = {"frame": frame, "subject_source": source, "pairs_collected": count,
            "searched_units": [list(unit) for unit in sorted(complete)],
            "failed_units": [list(unit) for unit in sorted(failed)]}
    _atomic_text(path, yaml.safe_dump(data, sort_keys=False))


def write_export(path: Path, data: dict) -> None:
    _atomic_text(path, yaml.safe_dump(data, sort_keys=False))
