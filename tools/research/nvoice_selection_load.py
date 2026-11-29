"""Read `data/selection/families.yaml`: the bar-role thresholds, the selection families and
their gates, and the named selections a population's recipe may ask for.

Every number that decides whether a movement is one voice per stream, what role a voice plays
in a bar, and whether a population keeps it, is DATA. This module is the only thing that turns
that file into objects; no threshold is spelled in python beyond the NAMES the readers use,
which are here as closed sets so a misspelt gate is refused at load rather than read as absent.

The FAMILY name is not the voice count. `streams` selects at any N (it takes the population's
own `voices`), and `lines` -- the doubling-merged census, written for N=4 -- does too. That is
the whole point of keeping the count on the population: a five-line census is a YAML edit.

WHAT STAYS CODE: the five bar-role tokens (`nvoice_bar_role`), because the readers switch on
them; the three selection TESTS, because each is an algorithm; and the gate names below,
because a gate no reader applies would be a silent no-op.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_data_read as rd

FAMILIES_FILE = rd.SELECTION_DIR / "families.yaml"
SCHEMA = "nvoice_selection_families/1"
FAMILY_STREAMS = "streams"
FAMILY_LINES = "lines"
FAMILY_ACTUATORS = "actuators"   # every sounding actuator, no texture gate (figure memory M1.0); gates {}
FAMILIES = (FAMILY_STREAMS, FAMILY_LINES, FAMILY_ACTUATORS)
# The gates each family's reader applies, by name. A gate here with no value in the file, or a
# value in the file with no gate here, is refused at load.
GATE_NAMES: Mapping[str, frozenset[str]] = {
    FAMILY_STREAMS: frozenset({"live_stream_share", "chord_max", "overlap_max", "overlap_slack",
                               "stray_share_max", "rank_stability_min", "adjacent_median_min", "crossing_max"}),
    FAMILY_LINES: frozenset({"doubling_count_slack", "doubling_onset_match_min", "doubling_interval_match_min",
                             "line_live_notes_min", "line_live_share", "line_chord_max", "line_overlap_max",
                             "line_overlap_slack_divisor", "line_body_tail", "trust_stability_min",
                             "trust_crossing_max", "trust_full_bars_min", "census_slice_grid",
                             "census_runner_fast_min", "census_held_coverage_min",
                             "census_tacet_one_onset_coverage", "census_tacet_coverage"}),
    FAMILY_ACTUATORS: frozenset()}
# The gates a reader uses as a COUNT rather than a share -- semitones, notes, bars, ticks, grid
# steps. They are hydrated as ints, because `last_bar - line_body_tail` must index a bar and
# `1.0` there would silently make every bar number a float.
COUNT_GATES: frozenset[str] = frozenset({"adjacent_median_min", "line_live_notes_min", "line_body_tail",
                                         "line_overlap_slack_divisor", "trust_full_bars_min", "census_slice_grid"})
# Each selection TEST names the parameters it reads; anything else on the row is refused.
TEST_PARAMS: Mapping[str, frozenset[str]] = {
    "accepted": frozenset(),
    "figural": frozenset({"runner", "full_min", "runner_min"}),
    "one_runner": frozenset({"one_runner_min", "exclude_corpus_genres"})}
RUNNER_READINGS = ("r1", "onset16")
# How a family offers a base's verdicts as candidates (see `nvoice_corpus._candidacy`).
CANDIDACY_MATCHING_LIVE_COUNT = "matching_live_count"
CANDIDACY_WHOLE_SCOPE = "whole_scope"
CANDIDACIES = (CANDIDACY_MATCHING_LIVE_COUNT, CANDIDACY_WHOLE_SCOPE)
_ROLE_KEYS = frozenset({"r1_coverage_min", "runner_ioi_max", "onset_runner_slot_share", "onset_runner_unit_share",
                        "held_coverage_min", "held_slots_per_onset", "currency_ioi_max", "min_gate"})
_FAMILY_KEYS = frozenset({"why", "candidacy", "reject_duplicate_sources", "reject_number_sets", "gates"})
_SELECTION_KEYS = frozenset({"family", "test", "why"})
_TOP_KEYS = frozenset({"schema", "roles", "families", "selections"})


@dataclass(frozen=True)
class RoleThresholds:
    """What makes a bar-role. One reading at every N and in both families."""
    r1_coverage_min: float
    runner_ioi_max: float
    onset_runner_slot_share: float
    onset_runner_unit_share: float
    held_coverage_min: float
    held_slots_per_onset: int
    currency_ioi_max: float
    min_gate: float


@dataclass(frozen=True)
class Family:
    """One criterion family: which sources it refuses outright, and its gate values."""
    name: str
    candidacy: str
    reject_duplicate_sources: bool
    reject_number_sets: tuple[str, ...]
    gates: Mapping[str, float | int]

    def gate(self, name: str) -> float | int:
        assert name in self.gates, f"{FAMILIES_FILE}: family {self.name!r} has no gate {name!r}; {sorted(self.gates)}"
        return self.gates[name]


@dataclass(frozen=True)
class Selection:
    """A named selection: the family it reads, the test it applies, and that test's data."""
    name: str
    family: str
    test: str
    params: Mapping[str, object]

    def share(self, name: str) -> float:
        return rd.number(self.params[name], source=f"{FAMILIES_FILE}: selections.{self.name}.{name}")

    def labels(self, name: str) -> tuple[str, ...]:
        return rd.texts(self.params[name], source=f"{FAMILIES_FILE}: selections.{self.name}.{name}")


@dataclass(frozen=True)
class SelectionCriteria:
    roles: RoleThresholds
    families: Mapping[str, Family]
    selections: Mapping[str, Selection]

    def selection(self, name: str) -> Selection:
        assert name in self.selections, (
            f"{FAMILIES_FILE}: no selection {name!r}; declared {sorted(self.selections)}")
        return self.selections[name]


def _roles(raw: object) -> RoleThresholds:
    where = f"{FAMILIES_FILE}: roles"
    block = rd.exact(raw, _ROLE_KEYS, source=where)
    return RoleThresholds(
        r1_coverage_min=rd.number(block["r1_coverage_min"], source=f"{where}.r1_coverage_min"),
        runner_ioi_max=rd.number(block["runner_ioi_max"], source=f"{where}.runner_ioi_max"),
        onset_runner_slot_share=rd.number(block["onset_runner_slot_share"], source=f"{where}.onset_runner_slot_share"),
        onset_runner_unit_share=rd.number(block["onset_runner_unit_share"], source=f"{where}.onset_runner_unit_share"),
        held_coverage_min=rd.number(block["held_coverage_min"], source=f"{where}.held_coverage_min"),
        held_slots_per_onset=rd.counting(block["held_slots_per_onset"], source=f"{where}.held_slots_per_onset"),
        currency_ioi_max=rd.number(block["currency_ioi_max"], source=f"{where}.currency_ioi_max"),
        min_gate=rd.number(block["min_gate"], source=f"{where}.min_gate"))


def _family(name: str, raw: object, *, number_sets: Sequence[str]) -> Family:
    where = f"{FAMILIES_FILE}: families.{name}"
    block = rd.exact(raw, _FAMILY_KEYS, source=where)
    gates = rd.exact(block["gates"], GATE_NAMES[name], source=f"{where}.gates")
    reject = block["reject_duplicate_sources"]
    assert isinstance(reject, bool), f"{where}.reject_duplicate_sources: expected true or false, got {reject!r}"
    named = rd.texts(block["reject_number_sets"], source=f"{where}.reject_number_sets")
    stray = [s for s in named if s not in number_sets]
    assert not stray, f"{where}.reject_number_sets: {stray} are not declared in populations.yaml number_sets"
    read = {k: (rd.counting if k in COUNT_GATES else rd.number) for k in gates}
    return Family(name=name, candidacy=rd.one_of(block["candidacy"], CANDIDACIES, source=f"{where}.candidacy"),
                  reject_duplicate_sources=reject, reject_number_sets=named,
                  gates={k: read[k](v, source=f"{where}.gates.{k}") for k, v in gates.items()})


def _selection(name: str, raw: object) -> Selection:
    where = f"{FAMILIES_FILE}: selections.{name}"
    assert isinstance(raw, dict), f"{where}: expected a mapping, got {type(raw).__name__}"
    test = rd.one_of(raw.get("test"), tuple(TEST_PARAMS), source=f"{where}.test")
    block = rd.exact(raw, _SELECTION_KEYS | TEST_PARAMS[test], source=where)
    family = rd.one_of(block["family"], FAMILIES, source=f"{where}.family")
    params = {k: (rd.one_of(v, RUNNER_READINGS, source=f"{where}.runner") if k == "runner" else v)
              for k, v in block.items() if k in TEST_PARAMS[test]}
    return Selection(name=name, family=family, test=test, params=params)


def load_criteria(*, number_sets: Sequence[str] = ()) -> SelectionCriteria:
    """`data/selection/families.yaml`, validated. `number_sets` are the names populations.yaml
    declares, so a family cannot reject a set that does not exist."""
    data = rd.exact(rd.read_yaml(FAMILIES_FILE, schema=SCHEMA), _TOP_KEYS, source=str(FAMILIES_FILE))
    families = rd.exact(data["families"], frozenset(FAMILIES), source=f"{FAMILIES_FILE}: families")
    raw_selections = data["selections"]
    assert isinstance(raw_selections, dict) and raw_selections, (
        f"{FAMILIES_FILE}: selections must be a non-empty mapping")
    return SelectionCriteria(
        roles=_roles(data["roles"]),
        families={name: _family(name, block, number_sets=number_sets) for name, block in families.items()},
        selections={name: _selection(name, block) for name, block in raw_selections.items()})
