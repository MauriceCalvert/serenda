"""The DEFAULT BINDING: the formation binding a genre that names no consort composes on
(docs/Tier3_Design/nvoice_parts.md S2.1).

`data/formations/_defaults.yaml` names one instrument, a formation and a row per part (its actuator and its humanise
`profile:`), a complete binding, so the scoring and the FORMATION line read it exactly as they read a consort's, and
the performance humanises each part through its row's profile exactly as a consort's does (the parts core's K9b,
S9.3). A consort's own binding is built from the one consort parse, in `mix.consort_loader` (A007). Read from K1 by
`driver_resolve` (the consort-less branch of `_resolve_scoring`) and the canon's compass; the profiles from K9b by
the same branch, the tools' `--humanise` default and the chromatic probe.

The planner half (`load_default_binding`) and the render half (`load_default_profiles`) are read apart, as a
consort's are (A005: no render field reaches the planner).
"""
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import HUMANISATION_DEFAULT_STYLE, HUMANISATION_PROFILES_DIR
from common.constants_formation import FORMATION_DEFAULTS_STEM, FORMATIONS_DIR
from common.domain_formation import Formation
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation

_ROW_KEYS: frozenset[str] = frozenset({"part", "actuator", "profile"})


def _no_consort(formations_dir: Path) -> tuple[str, dict, list[dict]]:
    """The `no_consort` block of `_defaults.yaml`, every mapping exact-keyed: (its source, the block, its rows)."""
    path = formations_dir / f"{FORMATION_DEFAULTS_STEM}.yaml"
    top = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                     keys=frozenset({"schema", "no_consort"}), source=str(path))
    assert top["schema"] == "formation_defaults", f"{path}: `schema: formation_defaults` is required"
    d = exact_keys(raw=top["no_consort"], keys=frozenset({"instrument", "formation", "rows"}), source=str(path))
    assert isinstance(d["rows"], list), f"{path}: `rows` is a list of {{part, actuator, profile}}"
    return str(path), d, [exact_keys(raw=r, keys=_ROW_KEYS, source=str(path)) for r in d["rows"]]


def load_default_formation(*, formations_dir: Path = FORMATIONS_DIR) -> Formation:
    """The default binding's formation, for a reader with no genre to count voices by (the standalone humaniser)."""
    return load_formation(str(_no_consort(formations_dir)[1]["formation"]), formations_dir)


def load_default_binding(*, voice_count: int, formations_dir: Path = FORMATIONS_DIR) -> FormationBinding:
    """The binding a consort-less genre of *voice_count* voices composes on (S2.1): every row on the one default
    instrument. The genre's fixed count must be the default formation's part count (the voice-count ruling, S2.5):
    the count is present, never absent-and-defaulted."""
    _, d, rows = _no_consort(formations_dir)
    formation = load_formation(str(d["formation"]), formations_dir)
    assert voice_count == len(formation.parts), (
        f"a genre that names no consort composes on the default binding ({formation.name}, "
        f"{len(formation.parts)} parts), but this one has {voice_count} voices; name a consort with "
        f"{voice_count} parts")
    return FormationBinding(
        formation=formation,
        rows=tuple(PartBinding(part=str(r["part"]), instrument=str(d["instrument"]), actuators=(str(r["actuator"]),))
                   for r in rows))


def default_instrument(*, formations_dir: Path = FORMATIONS_DIR) -> str:
    """The default binding's one instrument stem (`no_consort.instrument`, a `data/instruments/` file)."""
    return str(_no_consort(formations_dir)[1]["instrument"])


def load_default_profiles(*, formations_dir: Path = FORMATIONS_DIR) -> tuple[str, ...]:
    """Each default-binding row's humanise `profile:`, in part order: the binding's render half, a
    `data/humanisation/instruments/` stem per row, refused unless it names a file there -- a consort row's check
    (`mix.consort_loader.validate_consort_libraries`)."""
    source, _, rows = _no_consort(formations_dir)
    profiles = tuple(r["profile"] for r in rows)
    missing = [p for p in profiles
               if not (isinstance(p, str) and p and (HUMANISATION_PROFILES_DIR / f"{p}.yaml").is_file())]
    assert not missing, (
        f"{source}: row profile(s) {missing} name no humanise profile; each row's `profile:` is the stem of a "
        f"{HUMANISATION_PROFILES_DIR} file, as a consort row's is -- fix the row or add the profile")
    return profiles


def default_humanise_profile(*, style: str = HUMANISATION_DEFAULT_STYLE, formations_dir: Path = FORMATIONS_DIR) -> str:
    """The default binding's profile under *style*, as the one "instrument/style" spec the `--humanise` flag takes:
    the value a tool offers as its default, and the chromatic probe's (it composes on the default binding)."""
    profiles = load_default_profiles(formations_dir=formations_dir)
    assert len(set(profiles)) == 1, (
        f"the default binding's rows name the profiles {list(profiles)}; one \"instrument/style\" spec names one "
        f"instrument, so give every row of data/formations/{FORMATION_DEFAULTS_STEM}.yaml the same `profile:`")
    return f"{profiles[0]}/{style}"
