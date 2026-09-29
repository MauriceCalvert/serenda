"""Load a Form's SEAT TARGETS (docs/Tier3_Design/nvoice_parts.md S3.3) from `data/seat_targets/<name>.yaml`,
refusing any defect by name: a missing, extra or repeated key (`common.artefact_gates.exact_keys` /
`unique_yaml`), a schema token or file name that disagrees with what was asked for, a target keyed by anything
but an owner selector or valued outside MIDI, a lift that is not a whole number of semitones. `piece_seat_targets`
resolves a file on the piece's formation (the scoring's)."""
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.domain import Scoring
from common.domain_seat_targets import SeatTargets, SeatTargetTable

_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "seat_targets"
_SCHEMA: str = "seat_targets"
_KEYS = frozenset({"schema", "name", "targets", "principal_lift", "provenance"})
_CACHE: dict[str, SeatTargetTable] = {}


def load_seat_target_table(*, name: str) -> SeatTargetTable:
    """The seat-target file `<name>.yaml`, validated; loaded once per name."""
    if name not in _CACHE:
        _CACHE[name] = _load(name=name)
    return _CACHE[name]


def piece_seat_targets(*, name: str, scoring: Scoring) -> SeatTargets:
    """Seat-target file *name* resolved on the formation *scoring* was built from."""
    assert scoring.formation is not None, (
        f"seat targets {name!r} resolve on the piece's formation, but this scoring carries none; score the piece "
        f"from its formation binding (driver_scoring.scoring_from_formation)")
    return load_seat_target_table(name=name).on(scoring.formation)


def _load(*, name: str) -> SeatTargetTable:
    assert name and "/" not in name and "\\" not in name and name not in (".", ".."), (
        f"seat-target name {name!r} must be ONE file name under {_DIR}: `/`, a backslash, `.` and `..` are refused")
    path: Path = _DIR / f"{name}.yaml"
    assert path.exists(), (
        f"no seat targets {name!r} at {path}: a Form's `seat_targets:` must name one of "
        f"{sorted(p.stem for p in _DIR.glob('*.yaml'))}")
    src: str = str(path)
    raw: dict = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=src), keys=_KEYS, source=src)
    assert raw["schema"] == _SCHEMA and raw["name"] == name, (
        f"{src}: schema {raw['schema']!r} / name {raw['name']!r} must be {_SCHEMA!r} / {name!r} (the file's own name)")
    targets: object = raw["targets"]
    assert isinstance(targets, dict) and all(isinstance(k, str) for k in targets), (
        f"{src}: `targets` must map owner selectors to MIDI notes, got {targets!r}")
    provenance: object = raw["provenance"]
    assert isinstance(provenance, str), f"{src}: `provenance` must be text, got {provenance!r}"
    return SeatTargetTable(name=name, targets=tuple(targets.items()), principal_lift=raw["principal_lift"],
                           provenance=provenance.strip())
