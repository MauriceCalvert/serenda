"""A consort's FORMATION BINDING, and the default binding of a genre that names no consort
(docs/Tier3_Design/nvoice_parts.md S2.1).

A consort file names its `formation:` and, on each voice row, the `part:` that row plays; row i binds part i,
in the formation's part order, so a voice index stays a track and a part (never a rank). At K0 this reads the
parts only; the keyboard rows' actuators land at K1 with the scoring that reads them (S2.3). The default binding
(`data/formations/_defaults.yaml`) is what a consort-less genre composes on: an instrument, a formation and a
row per part. Dark at K0: nothing in the engine calls these yet.
"""
from pathlib import Path

import yaml

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import CONSORTS_DIR
from common.constants_formation import FORMATION_DEFAULTS_STEM, FORMATIONS_DIR
from common.domain_formation import Formation
from common.formation_load import assert_stem, load_formation


def load_consort_formation(consort: str, consorts_dir: Path = CONSORTS_DIR,
                           formations_dir: Path = FORMATIONS_DIR) -> Formation:
    """The formation `data/consorts/<consort>.yaml` binds, its rows checked against the formation's parts."""
    assert_stem(name=consort, what="consort")
    path = consorts_dir / f"{consort}.yaml"
    assert path.is_file(), f"consort {consort!r} not found at {path}"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("formation"), str), (
        f"{path}: a consort names its `formation:` (nvoice_parts.md S2.1); add it")
    formation = load_formation(data["formation"], formations_dir)
    assert isinstance(data.get("voices"), list) and all(isinstance(v, dict) for v in data["voices"]), (
        f"{path}: `voices` is a list of rows")
    rows = sorted(data["voices"], key=lambda v: v["index"])
    bound = [str(v.get("part", "")) for v in rows]
    assert bound == [p.name for p in formation.parts], (
        f"{path}: its rows must bind the parts of formation {formation.name!r} in part order, row i = part i: "
        f"expected {[p.name for p in formation.parts]}, got {bound}")
    return formation


def load_default_binding(formations_dir: Path = FORMATIONS_DIR) -> tuple[str, Formation, tuple[tuple[str, str], ...]]:
    """(instrument, formation, (part, actuator) per row) a consort-less genre composes on (S2.1)."""
    path = formations_dir / f"{FORMATION_DEFAULTS_STEM}.yaml"
    top = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                     keys=frozenset({"schema", "no_consort"}), source=str(path))
    assert top["schema"] == "formation_defaults", f"{path}: `schema: formation_defaults` is required"
    d = exact_keys(raw=top["no_consort"], keys=frozenset({"instrument", "formation", "rows"}), source=str(path))
    formation = load_formation(str(d["formation"]), formations_dir)
    assert isinstance(d["rows"], list), f"{path}: `rows` is a list of {{part, actuator}}"
    checked = [exact_keys(raw=r, keys=frozenset({"part", "actuator"}), source=str(path)) for r in d["rows"]]
    rows = tuple((str(r["part"]), str(r["actuator"])) for r in checked)
    assert [part for part, _ in rows] == [p.name for p in formation.parts], (
        f"{path}: the default rows must bind every part of {formation.name!r} in part order, got {rows}")
    return str(d["instrument"]), formation, rows
