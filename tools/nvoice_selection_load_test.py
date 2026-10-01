"""The `data/selection/` loaders: what they read, and every malformed file they must REFUSE.

E007: a falsifiable checker ships the input it rejects. Each refusal below is a real failure mode --
a misspelt key that would read as "no narrowing", a threshold with no reader, a parent written after
its child, a movement set that drops a non-member. The committed files are driven through the real
loader, never a fixture copy, so the folder and its readers cannot drift apart.
"""
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nvoice_data_read as rd            # noqa: E402
import nvoice_population_load as pl      # noqa: E402
import nvoice_selection_load as sl       # noqa: E402
from nvoice_movement_key import MovementKey  # noqa: E402


# The COMMITTED paths, captured before any fixture repoints the loaders: a helper that read
# `sl.FAMILIES_FILE` would read the previous fixture's tmp file on the second turn of a loop, and a
# mutation would then be applied to an already-mutated file.
COMMITTED_FAMILIES = sl.FAMILIES_FILE
COMMITTED_POPULATIONS = pl.POPULATIONS_FILE


def _families() -> dict:
    return yaml.safe_load(COMMITTED_FAMILIES.read_text(encoding="utf-8"))


def _populations() -> dict:
    return yaml.safe_load(COMMITTED_POPULATIONS.read_text(encoding="utf-8"))


def _write(tmp_path: Path, families: dict | None = None, populations: dict | None = None) -> None:
    """Point both loaders at a tmp copy of the folder, so a fixture edits one file and keeps the other.

    `sort_keys=False`, because the population ORDER is load-bearing: a parent is derived before its
    children, so it is written before them, and a sorted dump would reorder the file into a refusal.
    """
    dump = dict(sort_keys=False, width=120)
    (tmp_path / "families.yaml").write_text(yaml.safe_dump(families or _families(), **dump), encoding="utf-8")
    (tmp_path / "populations.yaml").write_text(yaml.safe_dump(populations or _populations(), **dump), encoding="utf-8")
    rd.SELECTION_DIR = tmp_path                        # type: ignore[misc]
    sl.FAMILIES_FILE = tmp_path / "families.yaml"      # type: ignore[misc]
    pl.POPULATIONS_FILE = tmp_path / "populations.yaml"  # type: ignore[misc]


@pytest.fixture(autouse=True)
def _restore_paths():
    home, families, populations = rd.SELECTION_DIR, sl.FAMILIES_FILE, pl.POPULATIONS_FILE
    yield
    rd.SELECTION_DIR, sl.FAMILIES_FILE, pl.POPULATIONS_FILE = home, families, populations


# ---- what the committed folder says ----------------------------------------------------------------

def check_the_committed_folder_loads_and_cross_checks() -> None:
    criteria, data = pl.load_selection_data()
    assert set(criteria.families) == set(sl.FAMILIES)
    assert criteria.families[sl.FAMILY_STREAMS].candidacy == sl.CANDIDACY_MATCHING_LIVE_COUNT
    assert criteria.families[sl.FAMILY_LINES].candidacy == sl.CANDIDACY_WHOLE_SCOPE
    assert criteria.families[sl.FAMILY_ACTUATORS].candidacy == sl.CANDIDACY_MATCHING_LIVE_COUNT
    assert set(criteria.selections) >= {"accepted", "r1_figural", "rev2_figural", "trusted", "fig_solo",
                                        "every_actuator"}
    assert {n for p in data.populations.values() for n in p.voice_counts} == {2, 3, 4}
    assert data.population("m1_pilot").voice_counts == (2, 3, 4) and data.population("prel2fig").voices == 2
    assert all(p.family in sl.FAMILIES for p in data.populations.values())


def check_a_family_only_rejects_a_number_set_that_exists() -> None:
    """The one check that needs BOTH files: a family refuses sets the other file declares."""
    for family in sl.FAMILIES:
        for named in pl.load_selection_data()[0].families[family].reject_number_sets:
            assert named in pl.load_selection_data()[1].number_sets


def check_a_rejected_number_set_states_the_words_its_refusal_uses() -> None:
    criteria, data = pl.load_selection_data()
    refused = [n for f in criteria.families.values() for n in f.reject_number_sets]
    assert refused, "at least one family refuses a source set; otherwise this check proves nothing"
    assert all(data.number_sets[n].reject_reason for n in refused)


def check_every_gate_a_reader_applies_has_a_value_and_no_other() -> None:
    criteria = pl.load_selection_data()[0]
    for family, names in sl.GATE_NAMES.items():
        assert set(criteria.families[family].gates) == set(names)
    counts = {n for f in criteria.families.values() for n, v in f.gates.items() if isinstance(v, int)}
    assert counts == sl.COUNT_GATES & counts, "a count gate must hydrate as an int, never a float"


# ---- families.yaml refusals ------------------------------------------------------------------------

def check_families_refuses_an_unknown_or_missing_key(tmp_path: Path) -> None:
    for mutate in (lambda d: d["roles"].pop("min_gate"),
                   lambda d: d["roles"].update(swing=0.5),
                   lambda d: d["families"]["streams"]["gates"].pop("crossing_max"),
                   lambda d: d["families"]["streams"]["gates"].update(loudness=0.5),
                   lambda d: d["families"].pop("lines"),
                   lambda d: d["families"]["streams"].pop("candidacy")):
        raw = _families()
        mutate(raw)
        _write(tmp_path, families=raw)
        with pytest.raises(AssertionError):
            sl.load_criteria(number_sets=tuple(_populations()["number_sets"]))


def check_families_refuses_a_value_of_the_wrong_kind(tmp_path: Path) -> None:
    for mutate in (lambda d: d["roles"].update(r1_coverage_min="half"),
                   lambda d: d["roles"].update(held_slots_per_onset=1.5),
                   lambda d: d["families"]["streams"].update(reject_duplicate_sources="yes"),
                   lambda d: d["families"]["streams"].update(candidacy="whatever"),
                   lambda d: d["selections"]["r1_figural"].update(runner="onset32"),
                   lambda d: d["selections"]["r1_figural"].update(test="hunch")):
        raw = _families()
        mutate(raw)
        _write(tmp_path, families=raw)
        with pytest.raises(AssertionError):
            sl.load_criteria(number_sets=tuple(_populations()["number_sets"]))


def check_a_selection_row_carries_only_its_own_tests_parameters(tmp_path: Path) -> None:
    raw = _families()
    raw["selections"]["accepted"]["one_runner_min"] = 0.35     # a parameter `accepted` never reads
    _write(tmp_path, families=raw)
    with pytest.raises(AssertionError):
        sl.load_criteria(number_sets=tuple(_populations()["number_sets"]))


def check_a_family_refusing_an_undeclared_number_set_is_refused(tmp_path: Path) -> None:
    raw = _families()
    raw["families"]["streams"]["reject_number_sets"] = ["harpsichord_only"]
    _write(tmp_path, families=raw)
    with pytest.raises(AssertionError):
        sl.load_criteria(number_sets=tuple(_populations()["number_sets"]))


def check_the_schema_tag_is_checked(tmp_path: Path) -> None:
    raw = _families()
    raw["schema"] = "nvoice_selection_families/2"
    _write(tmp_path, families=raw)
    with pytest.raises(AssertionError):
        sl.load_criteria()
    with pytest.raises(AssertionError):
        rd.read_yaml(tmp_path / "absent.yaml", schema="anything")


# ---- populations.yaml refusals ---------------------------------------------------------------------

def check_populations_refuses_an_unknown_name_in_a_recipe(tmp_path: Path) -> None:
    for mutate in (lambda d: d["populations"]["prel2fig"]["derive"].update(base="chorales"),
                   lambda d: d["populations"]["prel2fig"]["derive"].update(keep="figural_ish"),
                   lambda d: d["populations"]["prel2fig"]["derive"].update(numbers_not_in="theorbo"),
                   lambda d: d["populations"]["fig13"]["derive"].update(without="bwv847"),
                   lambda d: d["populations"]["accepted_2v_preludes"]["derive"].update(plus="bwv999")):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_parent_written_after_its_child_is_refused(tmp_path: Path) -> None:
    raw = _populations()
    pops = raw["populations"]
    raw["populations"] = {"motion2": pops["motion2"], **{k: v for k, v in pops.items() if k != "motion2"}}
    _write(tmp_path, populations=raw)
    with pytest.raises(AssertionError, match="declared ABOVE"):
        pl.load_selection_data()


def check_a_recipe_names_exactly_one_starting_point(tmp_path: Path) -> None:
    for mutate in (lambda d: d["populations"]["prel2fig"]["derive"].update({"from": "lute"}),
                   lambda d: d["populations"]["prel2fig"]["derive"].pop("base"),
                   lambda d: d["populations"]["fig13"]["derive"].update(plus="own_texture_846")):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_dropping_a_non_member_is_refused(tmp_path: Path) -> None:
    """A `without:` that names music the parent never held would read as a silent no-op."""
    raw = _populations()
    raw["movement_sets"]["own_texture_846"]["members"] = [["BWV", "847", 1]]
    _write(tmp_path, populations=raw)
    with pytest.raises(AssertionError, match="not members"):
        pl.load_selection_data()


def check_a_gate_override_must_be_a_gate_that_family_applies(tmp_path: Path) -> None:
    raw = _populations()
    raw["populations"]["plus850"]["gate_overrides"] = {"trust_crossing_max": 0.5}   # a `lines` gate
    _write(tmp_path, populations=raw)
    with pytest.raises(AssertionError, match="gate_overrides"):
        pl.load_selection_data()


def check_a_malformed_population_row_is_refused(tmp_path: Path) -> None:
    for mutate in (lambda d: d["populations"]["prel2fig"].pop("cite"),
                   lambda d: d["populations"]["prel2fig"].update(voices=0),
                   lambda d: d["populations"]["prel2fig"].update(family="lines"),
                   lambda d: d["populations"]["prel2fig"].update(bar_measure="bars"),
                   lambda d: d["populations"]["prel2fig"].update(design_bars=0),
                   lambda d: d["populations"]["prel2fig"].update(members=[["BWV", "847", 1], ["BWV", "847", 1]]),
                   lambda d: d["populations"]["prel2fig"].update(members=[["BWV", 847]]),
                   lambda d: d["populations"]["fig3"].pop("also_report_reading")):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_voices_list_is_refused_when_malformed(tmp_path: Path) -> None:
    """figure memory M1.0: `voices` may be a LIST of counts. Each of these must be refused at load."""
    for bad in ([], ["2"], [2.0], [True, 3], [3, 2], [2, 2], [1, 2], "2, 3", None):
        raw = _populations()
        raw["populations"]["m1_pilot"]["voices"] = bad
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_voices_list_is_the_actuators_familys_alone(tmp_path: Path) -> None:
    """A streams / lines population reads a movement AT one count, so a list there is refused; so is a
    multi-count population deriving from a base, which is read at one count."""
    for mutate in (lambda d: d["populations"]["prel2fig"].update(voices=[2, 3]),
                   lambda d: d["populations"]["trusted4"].update(voices=[3, 4]),
                   lambda d: d["populations"]["m1_pilot"].update(derive={"base": "preludes", "keep": "every_actuator"})):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_single_count_still_loads_as_written(tmp_path: Path) -> None:
    """The int form is every earlier population's, and it still loads to ONE count; a one-element list on
    an actuators population is the same population."""
    raw = _populations()
    raw["populations"]["m1_pilot"]["voices"] = [2, 3, 4]
    _write(tmp_path, populations=raw)
    data = pl.load_selection_data()[1]
    assert data.population("prel2fig").voice_counts == (2,) and data.population("prel2fig").voices == 2
    assert data.population("m1_pilot").voice_counts == (2, 3, 4)


def check_a_number_set_states_numbers_or_a_staged_slice_never_both(tmp_path: Path) -> None:
    for mutate in (lambda d: d["number_sets"]["lute"].update(staged_slice="preludes", field="numbers"),
                   lambda d: d["number_sets"]["lute"].pop("numbers")):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_base_carries_only_its_own_kinds_keys(tmp_path: Path) -> None:
    for mutate in (lambda d: d["bases"]["preludes"].update(sections=["organ"]),
                   lambda d: d["bases"]["keyboard_lines"].pop("min_sounding_actuators"),
                   lambda d: d["bases"]["preludes"].update(kind="hunch")):
        raw = _populations()
        mutate(raw)
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_movement_triple_is_checked_field_by_field(tmp_path: Path) -> None:
    for members in ([["BWV", "847"]], [["BWV", 847, 1]], [["BWV", "847", "1"]], [["BWV", "847", 0]], []):
        raw = _populations()
        raw["populations"]["prel2fig"]["members"] = members
        _write(tmp_path, populations=raw)
        with pytest.raises(AssertionError):
            pl.load_selection_data()


def check_a_movement_key_refuses_a_zero_or_negative_ordinal() -> None:
    MovementKey("BWV", "847", 1)
    for bad in (0, -1, True, "1"):
        with pytest.raises(AssertionError):
            MovementKey("BWV", "847", bad)   # type: ignore[arg-type]
