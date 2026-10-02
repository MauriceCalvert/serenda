"""The leaping-bass artefact, loaded and validated (design_c3.md S6.1): `data/mined/_corpus/leapbass_bar_rhythm.yaml`,
mined by `tools/mine_leapbass_bar_rhythm.py`.

Absolutely defensive (it is external data): every level is checked by exact key-set equality, a duplicate key is
refused (`unique_yaml`), the corpus stamp's shape is checked (`parse_corpus_stamp`), every model is named
`<GROUP>:<BWV>.<ordinal>` with its group as the prefix, and every unit's onsets ascend, distinct, inside the unit's
own metre. `floor_exceptions` maps a metre to an operator ruling admitting it under the hull floor (S6.2 Q1); the
draw (`planner.leapbass_rhythm`) reads it. Split from the draw for M008. BUILT, NOT ENABLED with the draw (stage M1w:
Bob refused the drawn bass; no compose stamps it).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import exact_keys, unique_yaml
from common.constants_root import MINED_DIR
from common.domain_leapbass import BassOnset, model_work

LEAPBASS_RHYTHM_PATH: Path = MINED_DIR / "_corpus" / "leapbass_bar_rhythm.yaml"
_SLOTS_PER_WHOLE: int = 16          # the mine's grid: 16ths
_TOP_KEYS: frozenset[str] = frozenset({"meta", "floor_exceptions", "models"})
_META_KEYS: frozenset[str] = frozenset({"corpus", "groups", "census"})
_MODEL_KEYS: frozenset[str] = frozenset({"group", "metre", "units"})
_CACHE: dict[Path, "LeapBassTable"] = {}

Unit = tuple[BassOnset, ...]


@dataclass(frozen=True)
class LeapBassTable:
    """The validated artefact: (model name, its units per metre key), sorted by name, and the floor rulings."""

    models: tuple[tuple[str, dict[str, tuple[Unit, ...]]], ...]
    floor_exceptions: dict[str, str]


def bar_slots(metre: tuple[int, int]) -> int:
    """The 16ths in one bar of *metre*; a metre off the 16th grid has no mined unit and is refused."""
    num, den = metre
    assert num > 0 and den > 0 and (num * _SLOTS_PER_WHOLE) % den == 0, f"metre {num}/{den} is off the 16th grid"
    return num * _SLOTS_PER_WHOLE // den


def _checked_unit(*, raw: object, slots: int, source: str) -> Unit:
    assert isinstance(raw, list), f"{source}: a unit is a list of [slot, detached, move] onsets, got {raw!r}"
    for onset in raw:
        assert isinstance(onset, list) and len(onset) == 3, f"{source}: an onset is [slot, detached, move], got {onset!r}"
    unit = tuple(BassOnset(slot=s, detached=d, move=m) for s, d, m in raw)
    got = [o.slot for o in unit]
    assert got == sorted(set(got)) and all(s < slots for s in got), (
        f"{source}: a unit's slots ascend, distinct, under {slots}; got {got}. Re-mine the artefact")
    return unit


def _checked_model(*, name: str, raw: object, source: str) -> dict[str, tuple[Unit, ...]]:
    model_work(name)
    d = exact_keys(raw=raw, keys=_MODEL_KEYS, source=f"{source} {name}")
    assert d["group"] == name.partition(":")[0] and isinstance(d["metre"], list) and len(d["metre"]) == 2, (
        f"{source} {name}: `group` must be the name's prefix and `metre` [num, den], got {d['group']!r} {d['metre']!r}")
    units = d["units"]
    assert isinstance(units, dict) and units, f"{source} {name}: `units` is a non-empty mapping of metre -> units"
    out: dict[str, tuple[Unit, ...]] = {}
    for key, rows in units.items():
        num, sep, den = str(key).partition("/")
        assert sep and num.isdigit() and den.isdigit(), f"{source} {name}: unit metre {key!r} is not <num>/<den>"
        assert isinstance(rows, list) and rows, f"{source} {name} {key}: units must be a non-empty list"
        slots = bar_slots((int(num), int(den)))
        out[key] = tuple(_checked_unit(raw=r, slots=slots, source=f"{source} {name} {key}") for r in rows)
    return out


def load_leapbass_table(*, path: Path) -> LeapBassTable:
    """Read and fully validate the artefact; throws on anything it cannot trust (it is external data)."""
    assert path.is_file(), (
        f"leaping-bass artefact not found: {path}. Mine it with `python tools/mine_leapbass_bar_rhythm.py --db "
        f"<canonical.db>`; there is no built-in bass to fall back to")
    source = str(path)
    d = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=source), keys=_TOP_KEYS,
                   source=source)
    parse_corpus_stamp(raw=exact_keys(raw=d["meta"], keys=_META_KEYS, source=f"{source} meta")["corpus"],
                       source=source)
    rulings, models = d["floor_exceptions"], d["models"]
    assert isinstance(rulings, dict) and all(isinstance(v, str) and v for v in rulings.values()), (
        f"{source}: floor_exceptions maps a metre to its operator ruling (a non-empty string), got {rulings!r}")
    assert isinstance(models, dict) and models, f"{source}: `models` must be a non-empty mapping"
    return LeapBassTable(
        models=tuple((n, _checked_model(name=n, raw=models[n], source=source)) for n in sorted(models)),
        floor_exceptions={str(k): v for k, v in rulings.items()})


def leapbass_table(*, path: Path = LEAPBASS_RHYTHM_PATH) -> LeapBassTable:
    """The artefact, parsed and validated once per process."""
    if path not in _CACHE:
        _CACHE[path] = load_leapbass_table(path=path)
    return _CACHE[path]
