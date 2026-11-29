"""Load the BINARY PLAN table (`data/mined/<slice>/binary_plan.yaml`, `tools/research/mine_binary_plan.py`).

The measured key journey inside two repeated halves (scarlatti_genre.md S2.6): every movement's first-half fraction,
and per mode the medials (`V`, `v`, `bIII`, ... or `half` / `home`) with their counts and how often the second half
reopens in the medial key, plus the settle and regain samples a quantile draw reads (`planner.binary_plan`).
Absolutely defensive: external data, every level checked by exact key set, every fraction in [0, 1] and ascending.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import count, exact_keys, number, unique_yaml
from common.constants import MINED_DIR
from common.constants_form import BINARY_MEDIAL_HALF, BINARY_MEDIAL_HOME, DEGREE_NAMES_BY_SEMITONE

BINARY_PLAN_FILE: str = "binary_plan.yaml"
_MODES: frozenset[str] = frozenset({"major", "minor"})
_MEDIALS: frozenset[str] = frozenset(
    {*DEGREE_NAMES_BY_SEMITONE, *(d.lower() for d in DEGREE_NAMES_BY_SEMITONE), BINARY_MEDIAL_HALF, BINARY_MEDIAL_HOME})


@dataclass(frozen=True)
class MedialShare:
    """How many movements closed their first half on this medial, and in how many the second half reopened in it."""
    n: int
    reopens: int


@dataclass(frozen=True)
class BinaryModeTable:
    settle: tuple[float, ...]
    regain: tuple[float, ...]
    medials: Mapping[str, MedialShare]


@dataclass(frozen=True)
class BinaryTable:
    first_half: tuple[float, ...]
    modes: Mapping[str, BinaryModeTable]


def _fractions(*, raw: object, source: str) -> tuple[float, ...]:
    """A non-empty ascending sample of fractions in [0, 1]."""
    assert isinstance(raw, list) and raw, f"{source}: expected a non-empty list of fractions, got {raw!r}"
    values: tuple[float, ...] = tuple(number(raw=v, source=f"{source}[{i}]") for i, v in enumerate(raw))
    assert all(0.0 <= v <= 1.0 for v in values), f"{source}: a fraction outside [0, 1] in {list(values)}"
    assert list(values) == sorted(values), f"{source}: must ascend, got {list(values)}"
    return values


def _medial(*, name: object, raw: object, source: str) -> MedialShare:
    assert name in _MEDIALS, f"{source}: unknown medial {name!r}; expected a degree name or {sorted(_MEDIALS)[:3]}..."
    fields: dict = exact_keys(raw=raw, keys=frozenset({"n", "reopens"}), source=f"{source}.{name}")
    n: int = count(raw=fields["n"], source=f"{source}.{name}.n")
    reopens: int = count(raw=fields["reopens"], source=f"{source}.{name}.reopens")
    assert n >= 1 and reopens <= n, f"{source}.{name}: needs 1 <= n and reopens <= n, got n={n} reopens={reopens}"
    assert reopens == 0 or name not in (BINARY_MEDIAL_HALF, BINARY_MEDIAL_HOME), (
        f"{source}.{name}: a first half that ends at home cannot be reopened AWAY in; got reopens={reopens}")
    return MedialShare(n=n, reopens=reopens)


def _mode(*, raw: object, source: str) -> BinaryModeTable:
    fields: dict = exact_keys(raw=raw, keys=frozenset({"settle", "regain", "medials"}), source=source)
    medials_raw: object = fields["medials"]
    assert isinstance(medials_raw, dict) and medials_raw, f"{source}.medials: expected a non-empty mapping"
    return BinaryModeTable(
        settle=_fractions(raw=fields["settle"], source=f"{source}.settle"),
        regain=_fractions(raw=fields["regain"], source=f"{source}.regain"),
        medials={str(k): _medial(name=k, raw=v, source=f"{source}.medials") for k, v in medials_raw.items()})


def parse_binary_plan(*, raw: object, source: str) -> BinaryTable:
    """The table validated; refuses anything off-schema with a message naming the field."""
    fields: dict = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "population", "first_half", "modes"}),
                              source=source)
    parse_corpus_stamp(raw=fields["corpus_stamp"], source=f"{source}.corpus_stamp")
    first_half: tuple[float, ...] = _fractions(raw=fields["first_half"], source=f"{source}.first_half")
    population: int = count(raw=fields["population"], source=f"{source}.population")
    assert population == len(first_half), (
        f"{source}: population {population} but {len(first_half)} first-half fractions; re-run tools/research/mine_binary_plan.py")
    modes: dict = exact_keys(raw=fields["modes"], keys=_MODES, source=f"{source}.modes")
    return BinaryTable(first_half=first_half,
                       modes={m: _mode(raw=modes[m], source=f"{source}.modes.{m}") for m in sorted(_MODES)})


def load_binary_plan(*, slice_name: str) -> BinaryTable:
    """Load and validate data/mined/<slice_name>/binary_plan.yaml."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"binary_plan must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / BINARY_PLAN_FILE
    assert path.exists(), (
        f"no binary plan at {path}; mine it: .venv\\Scripts\\python.exe tools\\research\\mine_binary_plan.py "
        f"--db <main checkout>\\corpus\\scarlatti.db")
    return parse_binary_plan(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), source=str(path))
