"""Read `data/selection/populations.yaml` into `nvoice_population` objects.

Absolutely defensive: every level is checked by exact key-set equality and every value by type,
so a missing or unknown key throws naming the file and the key, and nothing is imputed. The
cross-checks are what a per-key reader cannot see, and each is a real failure mode:

  * a derivation may only name a base, a selection, a number set or a movement set that is
    DECLARED -- a typo must not read as "no narrowing";
  * a `from:` parent must be declared EARLIER in the file, so the re-derivation can run in file
    order and a cycle is impossible;
  * every member of a movement set must be a member of the population that names it, because
    dropping a non-member is silent;
  * a `gate_overrides` key must be a gate its family actually applies;
  * `voices:` is one count, or a LIST only for the `actuators` family (figure memory M1.0), and a list
    never derives from a base, which is read at one count.

The last check needs the criteria, so `load_populations` takes them; `load_selection_data`
loads both halves in the order that lets each check the other.
"""
from __future__ import annotations

from typing import Sequence

import nvoice_data_read as rd
import nvoice_selection_load as sl
from nvoice_movement_key import keys_from_triples
from nvoice_population import FROM_MEMBERS, Population, PopulationData, Recipe
from nvoice_selection_sets import read_base, read_duplicate, read_movement_set, read_number_set

POPULATIONS_FILE = rd.SELECTION_DIR / "populations.yaml"
SCHEMA = "nvoice_populations/1"
_TOP_KEYS = frozenset({"schema", "number_sets", "movement_sets", "duplicate_sources", "bases", "populations"})
_DERIVE_KEYS = frozenset({"keep"})
_DERIVE_TEXT = frozenset({"base", "from", "candidates", "plus", "numbers_in", "numbers_not_in", "without"})
_DERIVE_OPTIONAL = _DERIVE_TEXT | frozenset({"union"})
_POPULATION_KEYS = frozenset({"voices", "family", "selection", "bar_measure", "design_bars", "cite",
                              "derive", "members"})
_POPULATION_OPTIONAL = frozenset({"gate_overrides", "also_report_under", "also_report_reading"})


def _derivation(raw: object, *, where: str) -> Recipe:
    block = rd.exact(raw, _DERIVE_KEYS, source=where, optional=_DERIVE_OPTIONAL)
    named = {k: rd.text(block[k], source=f"{where}.{k}") if k in block else "" for k in _DERIVE_TEXT}
    union = rd.texts(block["union"], source=f"{where}.union") if "union" in block else ()
    return Recipe(base=named["base"], parent=named["from"], union=union, plus=named["plus"],
                  candidates=named["candidates"], numbers_in=named["numbers_in"],
                  numbers_not_in=named["numbers_not_in"], without=named["without"],
                  keep=rd.text(block["keep"], source=f"{where}.keep"))


def _voice_counts(raw: object, *, where: str) -> tuple[int, ...]:
    """`voices:` is one count (every population before M1.0 writes one) or a LIST of counts, which only the
    `actuators` family reads (`_check_derivation`). Each count is checked; the Population checks the rest."""
    if not isinstance(raw, list):
        return (rd.counting(raw, source=where),)
    assert raw, f"{where}: a list of voice counts names at least one count, got []"
    return tuple(rd.counting(n, source=f"{where}[{i}]") for i, n in enumerate(raw))


def _population(name: str, raw: object) -> Population:
    where = f"{POPULATIONS_FILE}: populations.{name}"
    block = rd.exact(raw, _POPULATION_KEYS, source=where, optional=_POPULATION_OPTIONAL)
    bars = block["design_bars"]
    assert bars is None or (isinstance(bars, int) and not isinstance(bars, bool) and bars > 0), (
        f"{where}.design_bars: a positive bar count, or null when sec 3 states none; got {bars!r}")
    overrides = rd.exact(block.get("gate_overrides", {}), frozenset(), source=f"{where}.gate_overrides",
                         optional=frozenset(block.get("gate_overrides", {})))
    return Population(
        name=name, voice_counts=_voice_counts(block["voices"], where=f"{where}.voices"),
        family=rd.one_of(block["family"], sl.FAMILIES, source=f"{where}.family"),
        selection=rd.text(block["selection"], source=f"{where}.selection"),
        bar_measure=rd.text(block["bar_measure"], source=f"{where}.bar_measure"), design_bars=bars,
        cite=rd.text(block["cite"], source=f"{where}.cite"),
        also_report_under=rd.text(block["also_report_under"], source=f"{where}.also_report_under") if "also_report_under" in block else "",
        also_report_reading=rd.text(block["also_report_reading"], source=f"{where}.also_report_reading") if "also_report_reading" in block else "",
        derive=_derivation(block["derive"], where=f"{where}.derive"),
        gate_overrides={k: rd.number(v, source=f"{where}.gate_overrides.{k}") for k, v in overrides.items()},
        members=keys_from_triples(block["members"], source=f"{where}.members"))


def _check_derivation(pop: Population, data: PopulationData, criteria: sl.SelectionCriteria,
                      *, declared: Sequence[str]) -> None:
    """Every name a recipe uses must exist, and a parent must come first."""
    where = f"{POPULATIONS_FILE}: populations.{pop.name}.derive"
    d = pop.derive
    many = len(pop.voice_counts) > 1
    assert not many or pop.family == sl.FAMILY_ACTUATORS, (
        f"{POPULATIONS_FILE}: populations.{pop.name}.voices: {list(pop.voice_counts)} is a list, and the "
        f"{pop.family} family reads a movement AT one count -- name one, or judge it as {sl.FAMILY_ACTUATORS}")
    assert not many or not d.base, (
        f"{where}.base: a base is read at ONE voice count; a multi-count population derives from its members, "
        f"a parent or a union")
    assert not d.base or d.base in data.bases, f"{where}.base: no base {d.base!r}; declared {sorted(data.bases)}"
    parents = [d.parent] if d.parent and d.parent != FROM_MEMBERS else list(d.union)
    early = [n for n in parents if n not in declared]
    assert not early, (
        f"{where}: {early} are not declared ABOVE this population ({list(declared)}); a parent is derived "
        f"first, so it is written first")
    assert not d.plus or d.plus in data.movement_sets, (
        f"{where}.plus: no movement set {d.plus!r}; declared {sorted(data.movement_sets)}")
    for field, named in (("keep", d.keep), ("candidates", d.candidates), ("also_report_under", pop.also_report_under)):
        read = criteria.selection(named).family if named else pop.family
        assert read == pop.family, (
            f"{where}.{field}: selection {named!r} reads the {read!r} family, but {pop.name} is {pop.family!r}")
    strays = [n for n in (d.numbers_in, d.numbers_not_in) if n and n not in data.number_sets]
    assert not strays, f"{where}: number set(s) {strays} are not declared; {sorted(data.number_sets)}"
    assert not d.without or d.without in data.movement_sets, (
        f"{where}.without: no movement set {d.without!r}; declared {sorted(data.movement_sets)}")
    dropped = data.movement_sets[d.without].members if d.without else ()
    parent = tuple(k for n in parents for k in data.populations[n].members)
    stray_drops = [k.label for k in dropped if parent and k not in parent]
    assert not stray_drops, (
        f"{where}.without: {stray_drops} are not members of {d.parent}, so dropping them would be silent")
    bad_gates = [g for g in pop.gate_overrides if g not in sl.GATE_NAMES[pop.family]]
    assert not bad_gates, (
        f"{POPULATIONS_FILE}: populations.{pop.name}.gate_overrides: {bad_gates} are not {pop.family} gates")


def load_populations(criteria: sl.SelectionCriteria) -> PopulationData:
    """`data/selection/populations.yaml`, validated against itself and against the criteria."""
    raw = rd.exact(rd.read_yaml(POPULATIONS_FILE, schema=SCHEMA), _TOP_KEYS, source=str(POPULATIONS_FILE))
    duplicates = raw["duplicate_sources"]
    assert isinstance(duplicates, list), f"{POPULATIONS_FILE}: duplicate_sources must be a list"
    data = PopulationData(
        number_sets={n: read_number_set(n, b, source=str(POPULATIONS_FILE)) for n, b in raw["number_sets"].items()},
        movement_sets={n: read_movement_set(n, b, source=str(POPULATIONS_FILE)) for n, b in raw["movement_sets"].items()},
        duplicate_sources=tuple(read_duplicate(i, d, source=str(POPULATIONS_FILE)) for i, d in enumerate(duplicates)),
        bases={n: read_base(n, b, source=str(POPULATIONS_FILE)) for n, b in raw["bases"].items()},
        populations={n: _population(n, b) for n, b in raw["populations"].items()})
    declared: list[str] = []
    for name, pop in data.populations.items():
        _check_derivation(pop, data, criteria, declared=tuple(declared))
        declared.append(name)
    return data


def load_selection_data() -> tuple[sl.SelectionCriteria, PopulationData]:
    """Both halves of `data/selection/`, each checked against the other."""
    names = rd.read_yaml(POPULATIONS_FILE, schema=SCHEMA)["number_sets"]
    assert isinstance(names, dict) and names, f"{POPULATIONS_FILE}: number_sets must be a non-empty mapping"
    criteria = sl.load_criteria(number_sets=tuple(names))
    return criteria, load_populations(criteria)
