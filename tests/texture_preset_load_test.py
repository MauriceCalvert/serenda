"""Texture presets: the shipped files, the loader's MUST-REJECT fixtures, and the Form's tenure-law gate
(planner/texture_preset_load.py; prelude_voices.md S4.3, S10 S1.0 C4).

The shipped-preset checks read the real `data/grammars/device_schedule/textures/` and state each file's
values literally. Every loader refusal runs on a synthetic preset written into pytest's tmp dir, the
loader pointed at it by monkeypatching its `_TEXTURES_DIR` anchor and emptying its module-global
`_CACHE`. Each fixture breaks exactly ONE rule of an otherwise valid preset (E007) and is matched on the
refusal's message, so a different assert firing cannot pass the check. No preset name here is a genre
(M010): a genre names its preset in `data/genres/`, and that resolution is brief_resolver_texture's.
"""
import re
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml

from common.constants import HULL_MIN_POPULATION
from common.constants_texture import (
    FIGURE_CARRIES,
    FIGURE_ENTRIES,
    LAW_POPULATION_REFERENCE,
    OWNER_SELECTORS,
    PRE_CADENCE_GATHERS,
    TENURE_LAWS,
)
from common.constants_two_voice_contract import CONTRACTS, CONTRACTS_BUILT
from common.domain_texture_preset import HandoffPolicy, OwnerSelectors, TextureClock, TexturePreset
from planner import texture_preset_load
from common.seat_targets_load import load_seat_target_table
from planner.texture_preset_load import assert_tenure_law, load_texture_preset

_NAME: str = "probe_2v"
_FORM: str = "probe"
_RULING: str = "operator ruling: under-floor rows accepted for this texture"
_TOP_KEYS: frozenset[str] = frozenset(
    {"schema", "name", "voice_count", "contract", "clock", "devices", "holders", "owners", "pre_cadence_gather",
     "figure_entry", "figure_carry", "seat_targets", "provenance", "handoffs"})
_OWNER_KEYS: frozenset[str] = frozenset({"rotation", "pedal", "develop", "spin", "migration"})
_REAL_DIR: Path = texture_preset_load._TEXTURES_DIR
_SEATS: str = "ear_approved_2v"     # the spun presets' seat-target file (data/seat_targets/), read from disk


def _owners() -> dict:
    """The owner selectors every shipped N=2 preset states (nvoice_parts.md S4.1, K2): the first part leads
    first, the foundation second; every device seats the first part but the migration, the foundation."""
    return {"rotation": ["first_in_order", "foundation"], "pedal": "first_in_order", "develop": "first_in_order",
            "spin": "first_in_order", "migration": "foundation"}


def _preset(*, name: str = _NAME) -> dict:
    """A valid N=2 preset referencing its population's home (the shape every shipped preset has)."""
    return {
        "schema": "texture_preset",
        "name": name,
        "voice_count": 2,
        "contract": "swap_dialogue",
        "clock": {"law": "period_pair", "population": {"reference": "device_vocabulary"}},
        "devices": "base_recipes",
        "holders": "realize_companion_draw",
        "owners": _owners(),
        "pre_cadence_gather": "held_foundation",
        "figure_entry": "rotation",
        "figure_carry": "line",
        "seat_targets": _SEATS,
        "provenance": "a synthetic fixture",
        "handoffs": {"palette": ["echo"], "marks": {"modes": {"echo": "report"}, "formations": ["keyboard_2"],
                                                    "provenance": "a synthetic report"}},
    }


# The hand-off policy as the domain type holds it, for the checks that build a TexturePreset directly (its parser's
# own refusals are texture_preset_handoffs_test's).
_HANDOFFS = HandoffPolicy(palette=("echo",), modes=(("echo", "report"),), formations=("keyboard_2",),
                          provenance="a synthetic report")


def _selectors() -> OwnerSelectors:
    """The fixture's owner selectors as the domain type, for the checks that build a TexturePreset directly."""
    return OwnerSelectors(rotation=("first_in_order", "foundation"), pedal="first_in_order",
                          develop="first_in_order", spin="first_in_order", migration="foundation", source="probe")


def _rows(count: int) -> list[float]:
    return [float(i) for i in range(count)]


def _write(*, directory: Path, raw: object, stem: str = _NAME) -> Path:
    path: Path = directory / f"{stem}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return path


@pytest.fixture
def textures(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The loader re-anchored on an empty tmp textures dir, with a fresh cache."""
    directory: Path = tmp_path / "textures"
    directory.mkdir()
    monkeypatch.setattr(texture_preset_load, "_TEXTURES_DIR", directory)
    monkeypatch.setattr(texture_preset_load, "_CACHE", {})
    return directory


# ---- the shipped presets: their STRUCTURE, never their values (the YAML is the one home, L017) ------

_SHIPPED: list[Path] = sorted(_REAL_DIR.glob("*.yaml"))


@pytest.mark.parametrize("path", _SHIPPED, ids=lambda p: p.stem)
def check_every_shipped_preset_references_its_laws_home(path: Path) -> None:
    """Every preset on disk loads under its own name, and an N=2 preset (the only kind shipped before S2)
    references the population home its law reads and lists no rows (RQ2)."""
    preset: TexturePreset = load_texture_preset(name=path.stem)
    assert preset.name == path.stem and preset.provenance
    assert preset.clock.population_reference == LAW_POPULATION_REFERENCE[preset.clock.law]
    assert preset.clock.population_rows == () and preset.clock.floor_exception is None
    owners: OwnerSelectors = preset.owners
    assert {*owners.rotation, owners.pedal, owners.develop, owners.spin, owners.migration} <= OWNER_SELECTORS
    assert len(owners.rotation) >= 2 and preset.pre_cadence_gather in PRE_CADENCE_GATHERS, preset
    assert preset.figure_entry in FIGURE_ENTRIES, preset
    assert preset.handoffs.palette and preset.handoffs.formations and preset.handoffs.provenance, preset
    assert load_seat_target_table(name=preset.seat_targets).name == preset.seat_targets, preset


@pytest.mark.parametrize("path", _SHIPPED, ids=lambda p: p.stem)
def check_tenure_law_accepts_a_presets_own_law_and_refuses_every_set_without_it(path: Path) -> None:
    own: str = load_texture_preset(name=path.stem).clock.law
    assert assert_tenure_law(texture=path.stem, laws=frozenset({own}), form=_FORM) == own
    assert assert_tenure_law(texture=path.stem, laws=TENURE_LAWS, form=_FORM) == own
    others = frozenset(TENURE_LAWS - {own})
    with pytest.raises(AssertionError, match=re.escape(
            f"texture preset {path.stem!r} names tenure law {own!r}, but the {_FORM} Form runs {sorted(others)}")):
        assert_tenure_law(texture=path.stem, laws=others, form=_FORM)


# ---- loader: accepts -------------------------------------------------------------------------------

def check_the_base_fixture_loads(textures: Path) -> None:
    """The fixture every reject breaks is itself valid, so each reject breaks exactly one rule."""
    _write(directory=textures, raw=_preset())
    preset: TexturePreset = load_texture_preset(name=_NAME)
    assert (preset.voice_count, preset.clock.law, preset.clock.population_reference) == (
        2, "period_pair", "device_vocabulary")
    assert (preset.owners.rotation, preset.owners.pedal, preset.owners.develop, preset.owners.spin,
            preset.owners.migration) == (("first_in_order", "foundation"), "first_in_order", "first_in_order",
                                         "first_in_order", "foundation"), preset.owners
    assert preset.pre_cadence_gather == "held_foundation"
    assert preset.figure_entry == "rotation"
    assert preset.figure_carry == "line"
    assert preset.seat_targets == _SEATS
    assert preset.handoffs == _HANDOFFS


def check_a_voice_led_figure_entry_loads(textures: Path) -> None:
    """`voice_led` is the other figure entry: the planner chooses each bar's opening (praeludium_figure_entry.md)."""
    raw: dict = _preset()
    raw["figure_entry"] = "voice_led"
    _write(directory=textures, raw=raw)
    assert load_texture_preset(name=_NAME).figure_entry == "voice_led"


def check_a_preset_that_gathers_nothing_loads(textures: Path) -> None:
    """`none` is the other pre-cadence gather: a texture that never closes on the held foundation."""
    raw: dict = _preset()
    raw["pre_cadence_gather"] = "none"
    _write(directory=textures, raw=raw)
    assert load_texture_preset(name=_NAME).pre_cadence_gather == "none"


def check_a_rotation_led_by_the_foundation_loads(textures: Path) -> None:
    """The rotation's order is the preset's: the foundation may lead first, and the selectors keep that order."""
    raw: dict = _preset()
    raw["owners"]["rotation"] = ["foundation", "first_in_order"]
    _write(directory=textures, raw=raw)
    assert load_texture_preset(name=_NAME).owners.rotation == ("foundation", "first_in_order")


def check_rows_at_the_floor_load_without_a_ruling(textures: Path) -> None:
    raw: dict = _preset()
    raw["clock"]["population"] = {"rows": _rows(HULL_MIN_POPULATION)}
    _write(directory=textures, raw=raw)
    clock: TextureClock = load_texture_preset(name=_NAME).clock
    assert clock.population_rows == tuple(_rows(HULL_MIN_POPULATION))
    assert clock.population_reference == ""
    assert clock.floor_exception is None


def check_rows_under_the_floor_load_with_a_floor_exception(textures: Path) -> None:
    raw: dict = _preset()
    raw["clock"]["population"] = {"rows": _rows(HULL_MIN_POPULATION - 1), "floor_exception": _RULING}
    _write(directory=textures, raw=raw)
    clock: TextureClock = load_texture_preset(name=_NAME).clock
    assert clock.population_rows == tuple(_rows(HULL_MIN_POPULATION - 1))
    assert clock.floor_exception == _RULING


def check_a_second_load_returns_the_cached_object(textures: Path) -> None:
    path: Path = _write(directory=textures, raw=_preset())
    first: TexturePreset = load_texture_preset(name=_NAME)
    path.unlink()                                   # a re-read would now be refused as a missing file
    assert load_texture_preset(name=_NAME) is first


# ---- loader: MUST-REJECT, one broken rule each -----------------------------------------------------

def _drop_top(raw: dict) -> None:
    del raw["provenance"]


def _extra_top(raw: dict) -> None:
    raw["inner_seat"] = "alto"


def _population(value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw["clock"]["population"] = value
    return mutate


def _set(key: str, value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw[key] = value
    return mutate


def _set_clock(key: str, value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw["clock"][key] = value
    return mutate


def _drop_clock(key: str) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        del raw["clock"][key]
    return mutate


def _drop(key: str) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        del raw[key]
    return mutate


def _set_owner(key: str, value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw["owners"][key] = value
    return mutate


def _drop_owner(key: str) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        del raw["owners"][key]
    return mutate


def _law_with_reference(law: str, reference: str) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw["clock"] = {"law": law, "population": {"reference": reference}}
    return mutate


_EITHER: str = "population must be a mapping with EITHER `reference:` (the home it reads) OR `rows:`"
_NEITHER: str = "never both and never neither (an empty population is refused)"
_FLOOR: str = (f"clock: population {HULL_MIN_POPULATION - 1} < HULL_MIN_POPULATION {HULL_MIN_POPULATION} and no "
               f"floor_exception ruling stamped")
_NOT_NUMBERS: str = "population rows must be a list of finite numbers"

_REJECTS: list[tuple[str, Callable[[dict], None], str]] = [
    ("missing top key", _drop_top,
     f"keys {sorted(_TOP_KEYS - {'provenance'})} != required {sorted(_TOP_KEYS)}"),
    ("extra top key", _extra_top,
     f"keys {sorted(_TOP_KEYS | {'inner_seat'})} != required {sorted(_TOP_KEYS)}"),
    ("schema token", _set("schema", "register_frame"),
     f"schema 'register_frame' / name {_NAME!r} must be 'texture_preset' / {_NAME!r} (the file's own name)"),
    ("name is not the stem", _set("name", "other_2v"),
     f"schema 'texture_preset' / name 'other_2v' must be 'texture_preset' / {_NAME!r} (the file's own name)"),
    ("voice_count a string", _set("voice_count", "2"), "voice_count '2' is not an integer"),
    ("voice_count a float", _set("voice_count", 2.0), "voice_count 2.0 is not an integer"),
    ("voice_count a bool", _set("voice_count", True), "voice_count True is not an integer"),
    ("voice_count 1", _set("voice_count", 1), "voice_count 1 is under the two a texture needs"),
    ("unknown contract", _set("contract", "no_such_contract"),
     "contract 'no_such_contract' is not one of the built contracts"),
    ("unknown device table", _set("devices", "no_such_table"), "device table 'no_such_table' names no home in"),
    ("unknown holder", _set("holders", "no_such_holder"), "holder weights 'no_such_holder' name no home in"),
    ("empty provenance", _set("provenance", "   "), "a preset names itself, its seat targets and its provenance"),
    ("clock not a mapping", _set("clock", "period_pair"), "clock: expected a mapping, got str"),
    ("clock missing population", _drop_clock("population"), "clock: keys ['law'] != required ['law', 'population']"),
    ("clock extra key", _set_clock("period", 4),
     "clock: keys ['law', 'period', 'population'] != required ['law', 'population']"),
    ("unknown tenure law", _set_clock("law", "round_robin"), "tenure law 'round_robin' is not one of"),
    ("population both", _population({"reference": "device_vocabulary", "rows": _rows(HULL_MIN_POPULATION)}),
     _EITHER),
    ("population neither", _population({}), _EITHER),
    ("population only a ruling", _population({"floor_exception": _RULING}), _EITHER),
    ("population a bare string", _population("device_vocabulary"), _EITHER),
    ("population a bare list", _population(_rows(HULL_MIN_POPULATION)), _EITHER),
    ("population rows empty", _population({"rows": []}), _NEITHER),
    ("population reference empty", _population({"reference": ""}), _NEITHER),
    ("rows under the floor", _population({"rows": _rows(HULL_MIN_POPULATION - 1)}), _FLOOR),
    ("floor_exception beside a reference", _population({"reference": "device_vocabulary", "floor_exception": _RULING}),
     "clock population: keys ['floor_exception', 'reference'] != required ['reference']"),
    ("extra key beside rows", _population({"rows": _rows(HULL_MIN_POPULATION), "weights": [1.0]}),
     "clock population: keys ['rows', 'weights'] != required ['rows'] (optional ['floor_exception'])"),
    ("rows not numbers", _population({"rows": ["a"] * HULL_MIN_POPULATION}), _NOT_NUMBERS),
    ("rows holding a bool", _population({"rows": _rows(HULL_MIN_POPULATION - 1) + [True]}), _NOT_NUMBERS),
    ("rows a string", _population({"rows": "1 2 3"}), _NOT_NUMBERS),
    ("period_pair reading the phase bank", _law_with_reference("period_pair", "phase_bank"),
     "law 'period_pair' reads its population from 'device_vocabulary', not 'phase_bank'"),
    ("even_split reading the device vocabulary", _law_with_reference("even_split", "device_vocabulary"),
     "law 'even_split' reads its population from 'phase_bank', not 'device_vocabulary'"),
    ("reference to no home", _law_with_reference("period_pair", "corpus_median"),
     "law 'period_pair' reads its population from 'device_vocabulary', not 'corpus_median'"),
    # YAML reads an empty value as None and a bare token as a number or a bool; stringifying either would
    # forge a valid-looking value ('None', '0', 'True'), so each is refused as not text.
    ("provenance null", _set("provenance", None), "`provenance` must be text, got None"),
    ("contract a number", _set("contract", 7), "`contract` must be text, got 7"),
    ("devices null", _set("devices", None), "`devices` must be text, got None"),
    ("holders a bool", _set("holders", True), "`holders` must be text, got True"),
    ("law a number", _set_clock("law", 5), "`law` must be text, got 5"),
    ("reference a number", _population({"reference": 3}), "`reference` must be text, got 3"),
    ("floor_exception a number", _population({"rows": _rows(HULL_MIN_POPULATION - 1), "floor_exception": 0}),
     "`floor_exception` must be text, got 0"),
    ("floor_exception a bool", _population({"rows": _rows(HULL_MIN_POPULATION - 1), "floor_exception": True}),
     "`floor_exception` must be text, got True"),
    ("rows holding NaN", _population({"rows": _rows(HULL_MIN_POPULATION - 1) + [float("nan")]}), _NOT_NUMBERS),
    ("rows holding infinity", _population({"rows": _rows(HULL_MIN_POPULATION - 1) + [float("inf")]}), _NOT_NUMBERS),
    # The owner selectors (nvoice_parts.md S4.1, K2): a closed key set, each value a selector over the formation's
    # data, the rotation two or more distinct selectors.
    ("missing owners", _drop("owners"),
     f"keys {sorted(_TOP_KEYS - {'owners'})} != required {sorted(_TOP_KEYS)}"),
    ("owners not a mapping", _set("owners", "first_in_order"), "owners: expected a mapping, got str"),
    ("owners missing a device", _drop_owner("migration"),
     f"owners: keys {sorted(_OWNER_KEYS - {'migration'})} != required {sorted(_OWNER_KEYS)}"),
    ("owners extra key", _set_owner("gather", "foundation"),
     f"owners: keys {sorted(_OWNER_KEYS | {'gather'})} != required {sorted(_OWNER_KEYS)}"),
    ("unknown selector in the rotation", _set_owner("rotation", ["first_in_order", "upper"]),
     f"owner selectors ['upper'] are not in {sorted(OWNER_SELECTORS)}"),
    ("unknown selector for a device", _set_owner("pedal", "soprano"),
     f"owner selectors ['soprano'] are not in {sorted(OWNER_SELECTORS)}"),
    ("rotation of one entry", _set_owner("rotation", ["first_in_order"]),
     "a rotation names two or more distinct selectors, got ['first_in_order']"),
    ("rotation repeating a selector", _set_owner("rotation", ["foundation", "foundation"]),
     "a rotation names two or more distinct selectors, got ['foundation', 'foundation']"),
    ("rotation a bare string", _set_owner("rotation", "first_in_order"),
     "`rotation` must be a list of owner selectors, got 'first_in_order'"),
    ("rotation holding a number", _set_owner("rotation", ["first_in_order", 1]),
     "`rotation` must be a list of owner selectors, got ['first_in_order', 1]"),
    ("selector a number", _set_owner("spin", 0), "`spin` must be text, got 0"),
    # Whether the texture closes on the held-foundation gather: a closed set, and text.
    ("missing pre_cadence_gather", _drop("pre_cadence_gather"),
     f"keys {sorted(_TOP_KEYS - {'pre_cadence_gather'})} != required {sorted(_TOP_KEYS)}"),
    ("unknown pre_cadence_gather", _set("pre_cadence_gather", "held_dominant"),
     f"pre_cadence_gather 'held_dominant' is not one of {sorted(PRE_CADENCE_GATHERS)}"),
    ("pre_cadence_gather a bool", _set("pre_cadence_gather", False), "`pre_cadence_gather` must be text, got False"),
    # How the running figure enters each bar: a closed set, and text.
    ("missing figure_entry", _drop("figure_entry"),
     f"keys {sorted(_TOP_KEYS - {'figure_entry'})} != required {sorted(_TOP_KEYS)}"),
    ("unknown figure_entry", _set("figure_entry", "voice-led"),
     f"figure_entry 'voice-led' is not one of {sorted(FIGURE_ENTRIES)}"),
    ("figure_entry a bool", _set("figure_entry", True), "`figure_entry` must be text, got True"),
    # How fill 1 carries its statements (M1c): a closed set, and text, REQUIRED (L031).
    ("missing figure_carry", _drop("figure_carry"),
     f"keys {sorted(_TOP_KEYS - {'figure_carry'})} != required {sorted(_TOP_KEYS)}"),
    ("unknown figure_carry", _set("figure_carry", "voice_led"),
     f"figure_carry 'voice_led' is not one of {sorted(FIGURE_CARRIES)}"),
    ("figure_carry a bool", _set("figure_carry", True), "`figure_carry` must be text, got True"),
    # The carry's per-role rows are not a preset key in M1c (the row is the opening rule's, or the voice-led entry's):
    # a preset naming them is refused as an unknown key, never read.
    ("the carry's opening_members", _set("opening_members", {"upper": ["third"], "foundation": ["root"]}),
     f"keys {sorted(_TOP_KEYS | {'opening_members'})} != required {sorted(_TOP_KEYS)}"),
    # The hand-off key (figure_memory.md S5): REQUIRED, no default (L031); its values are refused by
    # planner.texture_preset_handoffs (texture_preset_handoffs_test), reached here only through the loader's wiring --
    # the voice count selects the policy, and the refusal names the preset's file.
    ("missing handoffs", _drop("handoffs"),
     f"keys {sorted(_TOP_KEYS - {'handoffs'})} != required {sorted(_TOP_KEYS)}"),
    ("a hard policy at N=2", _set("handoffs", {"palette": ["echo"], "marks": {
        "modes": {"echo": "hard"}, "formations": ["keyboard_2"], "provenance": "a synthetic report"}}),
     "handoffs: mark 'echo' mode 'hard' must be 'report' at N=2"),
    # The Form's seat targets (nvoice_parts.md S3.3, K4): a required key naming ONE seat-target file on disk,
    # as text; the file itself is refused by its own loader (seat_targets_load_test).
    ("missing seat_targets", _drop("seat_targets"),
     f"keys {sorted(_TOP_KEYS - {'seat_targets'})} != required {sorted(_TOP_KEYS)}"),
    ("seat_targets naming no file", _set("seat_targets", "no_such_targets"),
     "no seat targets 'no_such_targets' at "),
    ("seat_targets a path", _set("seat_targets", "../ear_approved_2v"),
     "seat-target name '../ear_approved_2v' must be ONE file name under "),
    ("seat_targets empty", _set("seat_targets", ""), "seat-target name '' must be ONE file name under "),
    ("seat_targets a number", _set("seat_targets", 64), "`seat_targets` must be text, got 64"),
    ("seat_targets a mapping", _set("seat_targets", {"first_in_order": 64}),
     "`seat_targets` must be text, got {'first_in_order': 64}"),
]


@pytest.mark.parametrize("mutate, message", [(m, msg) for _, m, msg in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_loader_rejects(textures: Path, mutate: Callable[[dict], None], message: str) -> None:
    raw: dict = _preset()
    mutate(raw)
    _write(directory=textures, raw=raw)
    with pytest.raises(AssertionError, match=re.escape(message)):
        load_texture_preset(name=_NAME)


def check_loader_rejects_a_repeated_key(textures: Path) -> None:
    """S1.0 C22: a repeated key silently overrides the first under plain safe_load; the loader refuses it."""
    path: Path = _write(directory=textures, raw=_preset())
    path.write_text(path.read_text(encoding="utf-8") + "devices: phase_bank\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'devices'"):
        load_texture_preset(name=_NAME)


@pytest.mark.parametrize("document, kind", [("", "NoneType"), ("- a\n- b\n", "list")], ids=["empty", "list"])
def check_loader_rejects_a_file_that_is_not_a_mapping(textures: Path, document: str, kind: str) -> None:
    (textures / f"{_NAME}.yaml").write_text(document, encoding="utf-8")
    with pytest.raises(AssertionError, match=re.escape(f"expected a mapping, got {kind}")):
        load_texture_preset(name=_NAME)


def check_loader_rejects_a_missing_file(textures: Path) -> None:
    _write(directory=textures, raw=_preset(name="present_2v"), stem="present_2v")
    with pytest.raises(AssertionError, match=re.escape(
            f"no texture preset 'absent_2v' at {textures / 'absent_2v.yaml'}: the genre's `texture:` must name "
            f"one of ['present_2v']")):
        load_texture_preset(name="absent_2v")


@pytest.mark.parametrize("name", ["../x", "a/b", "a\\b", ".", "..", ""])
def check_loader_rejects_a_name_that_is_not_one_file_name(textures: Path, name: str) -> None:
    """Refused before any file is read: a VALID preset naming itself *name* sits exactly where the
    path would resolve, so without the name gate the load would succeed."""
    _write(directory=textures, raw=_preset(name=name), stem=name)
    with pytest.raises(AssertionError, match=re.escape(
            f"texture preset name {name!r} must be ONE file name under {textures}: `/`, a backslash, `.` and "
            f"`..` are refused")):
        load_texture_preset(name=name)


# ---- the two domain refusals the loader cannot reach -----------------------------------------------

def check_clock_rejects_a_floor_exception_beside_a_reference() -> None:
    """The loader's exact-key gate on a referenced population fires first (see the reject table), so the
    domain type's own refusal is exercised directly."""
    with pytest.raises(AssertionError, match=re.escape(
            "probe: a floor_exception rules on measured rows; a referenced population has none")):
        TextureClock(law="period_pair", population_reference="device_vocabulary", population_rows=(),
                     floor_exception=_RULING, source="probe")


def check_clock_rejects_a_reference_beside_rows() -> None:
    """The loader's either/or gate refuses both first, so the type's own `!=` is exercised directly: a
    clock with BOTH a reference and rows (at the floor, so no other gate fires)."""
    with pytest.raises(AssertionError, match=re.escape("never both and never neither")):
        TextureClock(law="period_pair", population_reference="device_vocabulary",
                     population_rows=tuple(_rows(HULL_MIN_POPULATION)), floor_exception=None, source="probe")


@pytest.mark.parametrize("contract", sorted(CONTRACTS - CONTRACTS_BUILT))
def check_preset_rejects_a_contract_in_the_alphabet_but_not_built(contract: str) -> None:
    """The gate is the BUILT set, not the whole alphabet: a named but unbuilt contract is refused."""
    clock: TextureClock = TextureClock(law="period_pair", population_reference="device_vocabulary",
                                       population_rows=(), floor_exception=None, source="probe")
    with pytest.raises(AssertionError, match=re.escape(f"contract {contract!r} is not one of the built contracts")):
        TexturePreset(name="probe_2v", voice_count=2, contract=contract, clock=clock, devices="base_recipes",
                      holders="realize_companion_draw", owners=_selectors(), pre_cadence_gather="held_foundation",
                      figure_entry="rotation", figure_carry="line", seat_targets=_SEATS, provenance="a synthetic fixture",
                      handoffs=_HANDOFFS)


def check_preset_rejects_an_empty_name() -> None:
    """The loader's name gate refuses an empty name first, so the domain type's refusal is exercised directly."""
    clock: TextureClock = TextureClock(law="period_pair", population_reference="device_vocabulary",
                                       population_rows=(), floor_exception=None, source="probe")
    with pytest.raises(AssertionError, match=re.escape("a preset names itself, its seat targets and its provenance")):
        TexturePreset(name="", voice_count=2, contract="swap_dialogue", clock=clock, devices="base_recipes",
                      holders="realize_companion_draw", owners=_selectors(), pre_cadence_gather="held_foundation",
                      figure_entry="rotation", figure_carry="line", seat_targets=_SEATS, provenance="a synthetic fixture",
                      handoffs=_HANDOFFS)


def check_preset_rejects_an_empty_seat_target_name() -> None:
    """The loader refuses an empty `seat_targets:` by the seat-target loader's name gate first, so the domain
    type's own refusal is exercised directly (S3.3: a preset names the file its seat targets live in)."""
    clock: TextureClock = TextureClock(law="period_pair", population_reference="device_vocabulary",
                                       population_rows=(), floor_exception=None, source="probe")
    with pytest.raises(AssertionError, match=re.escape("a preset names itself, its seat targets and its provenance")):
        TexturePreset(name="probe_2v", voice_count=2, contract="swap_dialogue", clock=clock, devices="base_recipes",
                      holders="realize_companion_draw", owners=_selectors(), pre_cadence_gather="held_foundation",
                      figure_entry="rotation", figure_carry="line", seat_targets="", provenance="a synthetic fixture",
                      handoffs=_HANDOFFS)
