"""The DEFAULT BINDING: the formation binding a genre that names no consort composes on
(docs/Tier3_Design/nvoice_parts.md S2.1).

`data/formations/_defaults.yaml` names one instrument, a formation and a row per part (its actuator), a complete
binding, so the scoring and the FORMATION line read it exactly as they read a consort's. A consort's own binding is
built from the one consort parse, in `mix.consort_loader` (A007). Read from K1 by `driver_resolve` (the
consort-less branch of `_resolve_scoring`) and the canon's compass.
"""
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants_formation import FORMATION_DEFAULTS_STEM, FORMATIONS_DIR
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation


def load_default_binding(*, voice_count: int, formations_dir: Path = FORMATIONS_DIR) -> FormationBinding:
    """The binding a consort-less genre of *voice_count* voices composes on (S2.1): every row on the one default
    instrument. The genre's fixed count must be the default formation's part count (the voice-count ruling, S2.5):
    the count is present, never absent-and-defaulted."""
    path = formations_dir / f"{FORMATION_DEFAULTS_STEM}.yaml"
    top = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                     keys=frozenset({"schema", "no_consort"}), source=str(path))
    assert top["schema"] == "formation_defaults", f"{path}: `schema: formation_defaults` is required"
    d = exact_keys(raw=top["no_consort"], keys=frozenset({"instrument", "formation", "rows"}), source=str(path))
    assert isinstance(d["rows"], list), f"{path}: `rows` is a list of {{part, actuator}}"
    checked = [exact_keys(raw=r, keys=frozenset({"part", "actuator"}), source=str(path)) for r in d["rows"]]
    formation = load_formation(str(d["formation"]), formations_dir)
    assert voice_count == len(formation.parts), (
        f"a genre that names no consort composes on the default binding ({formation.name}, "
        f"{len(formation.parts)} parts), but this one has {voice_count} voices; name a consort with "
        f"{voice_count} parts")
    return FormationBinding(
        formation=formation,
        rows=tuple(PartBinding(part=str(r["part"]), instrument=str(d["instrument"]), actuators=(str(r["actuator"]),))
                   for r in checked))
