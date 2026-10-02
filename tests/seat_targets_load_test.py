"""A Form's SEAT TARGETS (docs/Tier3_Design/nvoice_parts.md S3.3; the parts core's K4): the two shipped files, the
loader's MUST-REJECT fixtures, the table resolved on the formations (`SeatTargetTable.on`), and the piece-level
readers (`piece_seat_targets`, `planner.texture_preset_load.texture_seat_targets`, the test builder
`a_seat_targets`).

The shipped files' numbers are pinned as written: K4 restated the spun Forms' ear-approved 64 / 52 and the 12 lift
as data, and K11 the periodic gait's 67 / 52 with no lift (`gait_2v`, named by `gait.gait_parts.SEAT_TARGETS`;
S10.6 item 134), each moving no value, so a doctored file is caught here before it moves a note. Every loader
refusal runs on a synthetic file written into pytest's tmp dir, the loader pointed at it by monkeypatching its `_DIR`
anchor and emptying its `_CACHE`; each fixture breaks exactly ONE rule of an otherwise valid file (E007) and is
matched on the refusal's message, so a different assert firing cannot pass the check.
"""
import re
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml

from common import seat_targets_load
from common.constants_texture import OWNER_SELECTORS
from common.domain_seat_targets import SeatTargets, SeatTargetTable
from common.formation_load import load_formation
from common.seat_targets_load import load_seat_target_table, piece_seat_targets
from common.testing.dto_builders import a_scoring, a_seat_targets
from common.testing.scoring_builders import a_keyboard_scoring
from gait.gait_parts import SEAT_TARGETS
from planner import texture_preset_load
from planner.texture_preset_load import load_texture_preset, texture_seat_targets

_SHIPPED: str = "ear_approved_2v"
_NAME: str = "probe_seats"
_KEYS: frozenset[str] = frozenset({"schema", "name", "targets", "principal_lift", "provenance"})
_SELECTORS: list[str] = sorted(OWNER_SELECTORS)
_TEXTURES: list[str] = sorted(p.stem for p in texture_preset_load._TEXTURES_DIR.glob("*.yaml"))


def _file(*, name: str = _NAME) -> dict:
    """A valid seat-target file, its values distinct from the shipped files' so a read of the wrong file fails."""
    return {"schema": "seat_targets", "name": name, "targets": {"first_in_order": 70, "foundation": 45},
            "principal_lift": 7, "provenance": "a synthetic fixture"}


def _write(*, directory: Path, raw: object, stem: str = _NAME) -> Path:
    path: Path = directory / f"{stem}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return path


@pytest.fixture
def seats_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The loader re-anchored on an empty tmp dir, with a fresh cache."""
    directory: Path = tmp_path / "seat_targets"
    directory.mkdir()
    monkeypatch.setattr(seat_targets_load, "_DIR", directory)
    monkeypatch.setattr(seat_targets_load, "_CACHE", {})
    return directory


# ---- the shipped file ---------------------------------------------------------------------------------------

def check_the_shipped_file_states_the_ear_approved_targets_and_lift() -> None:
    table: SeatTargetTable = load_seat_target_table(name=_SHIPPED)
    assert (table.name, dict(table.targets), table.principal_lift) == (
        _SHIPPED, {"first_in_order": 64, "foundation": 52}, 12)
    assert table.provenance


def check_the_gait_s_shipped_file_states_its_dance_targets_and_no_lift() -> None:
    """The file the gait names (`gait.gait_parts.SEAT_TARGETS`): the melody above the bass, no principal lift."""
    table: SeatTargetTable = load_seat_target_table(name=SEAT_TARGETS)
    assert (table.name, dict(table.targets), table.principal_lift) == (
        "gait_2v", {"first_in_order": 67, "foundation": 52}, 0)
    assert table.provenance


# ---- loader: accepts ------------------------------------------------------------------------------------------

def check_the_base_fixture_loads(seats_dir: Path) -> None:
    """The fixture every reject breaks is itself valid, so each reject breaks exactly one rule."""
    _write(directory=seats_dir, raw=_file())
    table: SeatTargetTable = load_seat_target_table(name=_NAME)
    assert (table.targets, table.principal_lift, table.provenance) == (
        (("first_in_order", 70), ("foundation", 45)), 7, "a synthetic fixture")


@pytest.mark.parametrize("target", [0, 127])
def check_a_target_at_either_end_of_midi_loads(seats_dir: Path, target: int) -> None:
    raw: dict = _file()
    raw["targets"]["foundation"] = target
    _write(directory=seats_dir, raw=raw)
    assert dict(load_seat_target_table(name=_NAME).targets)["foundation"] == target


def check_a_zero_lift_and_one_selector_load(seats_dir: Path) -> None:
    """The lift may be zero (a principal seated AT its target) and a file may name one selector alone."""
    raw: dict = _file()
    raw["principal_lift"] = 0
    raw["targets"] = {"foundation": 45}
    _write(directory=seats_dir, raw=raw)
    table: SeatTargetTable = load_seat_target_table(name=_NAME)
    assert (table.targets, table.principal_lift) == ((("foundation", 45),), 0)


def check_a_second_load_returns_the_cached_object(seats_dir: Path) -> None:
    path: Path = _write(directory=seats_dir, raw=_file())
    first: SeatTargetTable = load_seat_target_table(name=_NAME)
    path.unlink()                                   # a re-read would now be refused as a missing file
    assert load_seat_target_table(name=_NAME) is first


# ---- loader: MUST-REJECT, one broken rule each ----------------------------------------------------------------

def _set(key: str, value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw[key] = value
    return mutate


def _drop(key: str) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        del raw[key]
    return mutate


def _target(selector: str, value: object) -> Callable[[dict], None]:
    def mutate(raw: dict) -> None:
        raw["targets"][selector] = value
    return mutate


def _midi(value: object) -> str:
    return f"every target is a MIDI note 0..127, got [('first_in_order', {value!r}), ('foundation', 45)]"


_LIFT: str = "principal_lift is a whole number of semitones >= 0, got "
_MAP: str = "`targets` must map owner selectors to MIDI notes, got "

_REJECTS: list[tuple[str, Callable[[dict], None], str]] = [
    ("missing key", _drop("provenance"), f"keys {sorted(_KEYS - {'provenance'})} != required {sorted(_KEYS)}"),
    ("extra key", _set("formation", "keyboard_2"),
     f"keys {sorted(_KEYS | {'formation'})} != required {sorted(_KEYS)}"),
    ("schema token", _set("schema", "texture_preset"),
     f"schema 'texture_preset' / name {_NAME!r} must be 'seat_targets' / {_NAME!r} (the file's own name)"),
    ("name is not the stem", _set("name", "other_seats"),
     f"schema 'seat_targets' / name 'other_seats' must be 'seat_targets' / {_NAME!r} (the file's own name)"),
    ("a part name for a selector", _set("targets", {"upper": 70, "foundation": 45}),
     f"the targets are keyed by distinct owner selectors {_SELECTORS}, got ['upper', 'foundation']"),
    ("no targets", _set("targets", {}), f"the targets are keyed by distinct owner selectors {_SELECTORS}, got []"),
    ("targets a list", _set("targets", [70, 45]), f"{_MAP}[70, 45]"),
    ("targets null", _set("targets", None), f"{_MAP}None"),
    ("a number for a selector", _set("targets", {0: 70}), f"{_MAP}{{0: 70}}"),
    ("target a bool", _target("first_in_order", True), _midi(True)),
    ("target a float", _target("first_in_order", 70.0), _midi(70.0)),
    ("target a string", _target("first_in_order", "70"), _midi("70")),
    ("target above midi", _target("first_in_order", 128), _midi(128)),
    ("target below midi", _target("first_in_order", -1), _midi(-1)),
    ("lift negative", _set("principal_lift", -1), f"{_LIFT}-1"),
    ("lift a bool", _set("principal_lift", True), f"{_LIFT}True"),
    ("lift a float", _set("principal_lift", 12.0), f"{_LIFT}12.0"),
    ("lift a string", _set("principal_lift", "12"), f"{_LIFT}'12'"),
    ("provenance null", _set("provenance", None), "`provenance` must be text, got None"),
    ("provenance blank", _set("provenance", "   "), "a file names itself and its provenance"),
]


@pytest.mark.parametrize("mutate, message", [(m, msg) for _, m, msg in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_loader_rejects(seats_dir: Path, mutate: Callable[[dict], None], message: str) -> None:
    raw: dict = _file()
    mutate(raw)
    _write(directory=seats_dir, raw=raw)
    with pytest.raises(AssertionError, match=re.escape(message)):
        load_seat_target_table(name=_NAME)


def check_loader_rejects_a_repeated_key(seats_dir: Path) -> None:
    """A repeated key silently overrides the first under plain safe_load; the loader refuses it."""
    path: Path = _write(directory=seats_dir, raw=_file())
    path.write_text(path.read_text(encoding="utf-8") + "principal_lift: 12\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'principal_lift'"):
        load_seat_target_table(name=_NAME)


def check_loader_rejects_a_repeated_selector(seats_dir: Path) -> None:
    """A selector stated twice under `targets` is the repeated key the YAML gate refuses, not the second value."""
    path: Path = _write(directory=seats_dir, raw=_file())
    text: str = path.read_text(encoding="utf-8").replace("  foundation: 45", "  foundation: 45\n  foundation: 52")
    path.write_text(text, encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'foundation'"):
        load_seat_target_table(name=_NAME)


@pytest.mark.parametrize("document, kind", [("", "NoneType"), ("- a\n- b\n", "list")], ids=["empty", "list"])
def check_loader_rejects_a_file_that_is_not_a_mapping(seats_dir: Path, document: str, kind: str) -> None:
    (seats_dir / f"{_NAME}.yaml").write_text(document, encoding="utf-8")
    with pytest.raises(AssertionError, match=re.escape(f"expected a mapping, got {kind}")):
        load_seat_target_table(name=_NAME)


def check_loader_rejects_a_missing_file(seats_dir: Path) -> None:
    _write(directory=seats_dir, raw=_file(name="present_seats"), stem="present_seats")
    with pytest.raises(AssertionError, match=re.escape(
            f"no seat targets 'absent_seats' at {seats_dir / 'absent_seats.yaml'}: a Form's `seat_targets:` must "
            f"name one of ['present_seats']")):
        load_seat_target_table(name="absent_seats")


@pytest.mark.parametrize("name", ["../x", "a/b", "a\\b", ".", "..", ""])
def check_loader_rejects_a_name_that_is_not_one_file_name(seats_dir: Path, name: str) -> None:
    """Refused before any file is read: a VALID file naming itself *name* sits exactly where the path would
    resolve, so without the name gate the load would succeed."""
    _write(directory=seats_dir, raw=_file(name=name), stem=name)
    with pytest.raises(AssertionError, match=re.escape(
            f"seat-target name {name!r} must be ONE file name under {seats_dir}: `/`, a backslash, `.` and `..` "
            f"are refused")):
        load_seat_target_table(name=name)


# ---- the domain refusals the loader cannot reach --------------------------------------------------------------

def check_the_table_rejects_a_selector_stated_twice() -> None:
    """The YAML gate refuses a repeated selector first, so the type's own distinctness rule runs directly."""
    with pytest.raises(AssertionError, match=re.escape(
            f"the targets are keyed by distinct owner selectors {_SELECTORS}, got ['foundation', 'foundation']")):
        SeatTargetTable(name=_NAME, targets=(("foundation", 45), ("foundation", 52)), principal_lift=7,
                        provenance="a synthetic fixture")


def check_the_table_rejects_an_empty_name() -> None:
    """The loader's name gate refuses an empty name first."""
    with pytest.raises(AssertionError, match=re.escape("a file names itself and its provenance")):
        SeatTargetTable(name="", targets=(("foundation", 45),), principal_lift=7, provenance="a synthetic fixture")


# ---- the table resolved on a formation (SeatTargetTable.on) ---------------------------------------------------

@pytest.mark.parametrize("formation, by_part", [
    ("keyboard_2", (64, 52)),
    ("duo_2", (64, 52)),
    ("keyboard_3_rh", (64, None, 52)),
    ("keyboard_4_rh", (64, None, None, 52)),
], ids=["keyboard_2", "duo_2", "keyboard_3_rh", "keyboard_4_rh"])
def check_the_shipped_table_resolves_by_selector_on_each_formation(formation: str,
                                                                   by_part: tuple[int | None, ...]) -> None:
    """One selector-keyed file serves every formation (S10.6 item 45): the first part's target and the
    foundation's, an inner part named by no selector left None."""
    assert load_seat_target_table(name=_SHIPPED).on(load_formation(formation)) == SeatTargets(
        name=_SHIPPED, by_part=by_part, principal_lift=12)


def check_two_selectors_naming_one_part_with_two_targets_are_refused() -> None:
    """solo_1's one part is its first AND its foundation: the shipped file's 64 and 52 cannot both seat it."""
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets {_SHIPPED!r} on formation 'solo_1': two selectors name part 0 with targets 64 and 52")):
        load_seat_target_table(name=_SHIPPED).on(load_formation("solo_1"))


def check_two_selectors_naming_one_part_with_one_target_resolve() -> None:
    """The refusal above is a disagreement, not a double naming: two selectors that agree seat the one part."""
    table = SeatTargetTable(name=_NAME, targets=(("first_in_order", 60), ("foundation", 60)), principal_lift=0,
                            provenance="a synthetic fixture")
    assert table.on(load_formation("solo_1")).by_part == (60,)


def check_a_part_no_selector_of_the_file_names_has_no_target() -> None:
    table = SeatTargetTable(name=_NAME, targets=(("foundation", 45),), principal_lift=0,
                            provenance="a synthetic fixture")
    assert table.on(load_formation("keyboard_2")).by_part == (None, 45)


# ---- the piece-level readers ----------------------------------------------------------------------------------

@pytest.mark.parametrize("voice_count", [2, 3, 4])
def check_a_piece_resolves_the_file_on_its_scorings_formation(voice_count: int) -> None:
    scoring = a_keyboard_scoring(voice_count=voice_count)
    assert piece_seat_targets(name=_SHIPPED, scoring=scoring) == load_seat_target_table(name=_SHIPPED).on(
        scoring.formation)


def check_a_scoring_with_no_formation_is_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"seat targets {_SHIPPED!r} resolve on the piece's formation, but this scoring carries none")):
        piece_seat_targets(name=_SHIPPED, scoring=a_scoring())


@pytest.mark.parametrize("texture", _TEXTURES)
def check_a_texture_resolves_the_seat_targets_its_preset_names(texture: str) -> None:
    scoring = a_keyboard_scoring()
    assert texture_seat_targets(texture=texture, scoring=scoring, frame=None) == piece_seat_targets(
        name=load_texture_preset(name=texture).seat_targets, scoring=scoring)


def check_a_texture_on_a_scoring_with_no_formation_is_refused() -> None:
    with pytest.raises(AssertionError, match="resolve on the piece's formation, but this scoring carries none"):
        texture_seat_targets(texture=_TEXTURES[0], scoring=a_scoring(), frame=None)


@pytest.mark.parametrize("voice_count", [2, 3, 4])
def check_the_test_builder_resolves_as_the_keyboard_formation_does(voice_count: int) -> None:
    """`a_seat_targets` states by hand what a keyboard formation resolves (for a scoring with no formation): the
    two must agree part for part."""
    assert a_seat_targets(voice_count=voice_count) == piece_seat_targets(
        name=_SHIPPED, scoring=a_keyboard_scoring(voice_count=voice_count))


def check_the_test_builder_refuses_one_part() -> None:
    with pytest.raises(AssertionError, match="a_seat_targets seats a first part and a foundation"):
        a_seat_targets(voice_count=1)
