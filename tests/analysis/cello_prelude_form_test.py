"""S0's gate: the FORM rules in `form.yaml` are what arc.yaml says, and every law is falsifiable.

`docs/Tier3_Design/cello_prelude_rules_layer.md` S7 gives stage S0 two gates -- *every published
value re-derives from its mined source*, and *the invariants of S3.1 are asserted with their
counts*. Both are here, and so is the third thing a checker owes under CLAUDE.md "Testing": the
fixtures it must REJECT. A law that cannot fail on a doctored corpus is not a law, it is a
restatement, so each invariant is shown breaking on an arc.yaml with one reading moved.

The re-derivation gate is the whole document: `build()` is run again over the two mined inputs and
compared with the file on disk. That catches a hand-edit of `form.yaml`, a re-mine of `arc.yaml`
that moves a number under an unchanged key, and a change to the reduction that was never
regenerated -- the three ways a promoted rule silently stops meaning what it says.
"""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

import tools.mine_cello_prelude_form as _FORM

_ROOT: Path = Path(__file__).resolve().parents[2]
_MINED_DIR: Path = _ROOT / "data" / "mined" / "cello_preludes"
_SPEC_N: int = 3
_FAMILY_N: int = 6


@pytest.fixture(scope="module")
def arc() -> dict[str, Any]:
    return yaml.safe_load((_MINED_DIR / "arc.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def figures() -> dict[str, Any]:
    return yaml.safe_load((_MINED_DIR / "figures.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def form() -> dict[str, Any]:
    return yaml.safe_load((_MINED_DIR / "form.yaml").read_text(encoding="utf-8"))


def _bands(node: Any) -> Iterator[dict[str, Any]]:
    """Every published band in the document -- a mapping carrying both populations and its readings."""
    if isinstance(node, dict):
        if {"spec", "family", "per_part"} <= set(node):
            yield node
        for value in node.values():
            yield from _bands(value)
    elif isinstance(node, list):
        for value in node:
            yield from _bands(value)


# ------------------------------------------------------------------------------------------------
# the re-derivation gate

def check_the_published_file_is_what_the_reduction_builds_today(
        arc: dict, figures: dict, form: dict) -> None:
    """form.yaml is `build()` over the two mined inputs, to the leaf."""
    assert _FORM.build(copy.deepcopy(arc), copy.deepcopy(figures)) == form, (
        "data/mined/cello_preludes/form.yaml disagrees with what its tool builds from arc.yaml and "
        "figures.yaml today -- regenerate it with tools/mine_cello_prelude_form.py, and if the "
        "numbers moved, say so in cello_prelude_rules_layer.md S3 in the same commit")


def check_the_stamp_is_the_stamp_of_both_inputs(arc: dict, figures: dict, form: dict) -> None:
    """A reduction may not outlive the corpus generation it reduced."""
    assert form["meta"]["corpus"] == arc["meta"]["corpus"] == figures["meta"]["corpus"]


def check_the_populations_are_arcs_own_roster(arc: dict, form: dict) -> None:
    """The spec is R1's three and the family is arc.yaml's roster, not a list restated here."""
    populations = form["meta"]["populations"]
    assert populations["family"] == arc["summary"]["family_parts"]
    assert len(populations["spec"]) == _SPEC_N and len(populations["family"]) == _FAMILY_N
    assert set(populations["spec"]) <= set(populations["family"])


# ------------------------------------------------------------------------------------------------
# S3.1 -- the invariants, asserted with their counts

def check_every_law_holds_across_the_whole_spec(form: dict) -> None:
    """A law is a law only if R1's three preludes obey it without exception."""
    for name, law in form["laws"].items():
        assert law["spec_holds"] == law["spec_of"], f"{name} has a counterexample inside the spec"
        assert law["spec_of"] >= 1, f"{name} is silent about every spec prelude"


def check_each_law_accounts_for_every_family_part(form: dict) -> None:
    """Obeying, breaking and being silent must together cover the six parts -- no part unreported."""
    for name, law in form["laws"].items():
        covered = law["family_holds"] + len(law["counterexamples"]) + len(law["not_applicable"])
        assert covered == _FAMILY_N, f"{name} reports on {covered} of {_FAMILY_N} family parts"
        assert law["family_of"] == _FAMILY_N - len(law["not_applicable"]), (
            f"{name}: family_of counts a part the law says it cannot speak about")


def check_the_counted_invariants_are_the_ones_the_design_states(form: dict) -> None:
    """S3.1's seven invariants, each with the count it is published under."""
    laws = form["laws"]
    assert laws["pedal_blocks_per_piece"]["value"] == 3
    assert laws["apex_ceiling"]["value"] == 67
    assert laws["final_sonority"]["value"] == 24
    assert len(laws["apex_ceiling"]["home_keys_agreeing"]) == _SPEC_N, (
        "the apex ceiling is only the instrument's if the three spec preludes are in three keys")
    assert laws["apex_inside_a_home_dominant_block"]["family_holds"] == 5
    assert laws["close_opens_the_last_pedal_block"]["family_holds"] == 4
    assert laws["itinerary_tonic_to_tonic"]["family_holds"] == 5
    assert laws["positional_phase_vocabulary"]["family_holds"] == _FAMILY_N


def check_the_readings_behind_the_laws_are_arc_leaves(arc: dict, form: dict) -> None:
    """Every per-part reading is arc.yaml's own leaf, not a second derivation of it."""
    laws, bands = form["laws"], form["bands"]
    for label, part in ((label, arc["parts"][label]) for label in form["meta"]["populations"]["family"]):
        assert laws["apex_ceiling"]["per_part"][label]["apex_midi"] == part["register"]["apex_midi"]
        assert laws["apex_ceiling"]["per_part"][label]["home_key"] == part["home_key"]
        assert laws["final_sonority"]["per_part"][label]["sonority"] == part["events"]["final_sonority"]
        assert laws["itinerary_tonic_to_tonic"]["per_part"][label]["backbone"] == part["backbone"]
        assert bands["home_share_of_bars"]["per_part"][label] == part["events"]["home_share_of_bars"]
        assert bands["metre"]["per_part"][label] == part["metre"]
        assert bands["phases"]["count"]["per_part"][label] == len(part["phases"])
        assert bands["close_length_bars"]["per_part"][label] == part["phases"][-1]["length_bars"]
        assert bands["first_departure"]["bar"]["per_part"][label] == part["events"]["first_departure"]["bars"][0]
        assert form["refusals"]["total_bars"]["per_part"][label] == part["length_bars"]


# ------------------------------------------------------------------------------------------------
# S3.2 -- the bands

def check_every_band_contains_its_own_observations(form: dict) -> None:
    """A band that excludes an observed value is a rounding, not a measurement."""
    populations = form["meta"]["populations"]
    for band in _bands(form):
        for group in ("spec", "family"):
            lo, hi = band[group]
            assert lo <= hi, f"{band['definition']}: {group} band runs backwards"
            for label in populations[group]:
                value = band["per_part"][label]
                if value is None:
                    continue
                assert lo <= value <= hi, (
                    f"{band['definition']}: {label} reads {value}, outside the {group} band "
                    f"[{lo}, {hi}] -- publish the extremes, never a rounded pair")


def check_the_spec_band_sits_inside_the_family_band(form: dict) -> None:
    """The spec is a subset of the family, so its band cannot reach past the family's."""
    for band in _bands(form):
        assert band["family"][0] <= band["spec"][0] and band["spec"][1] <= band["family"][1], (
            f"{band['definition']}: the spec band escapes the family band")


def check_the_histogram_counts_every_spec_phase(arc: dict, form: dict) -> None:
    """The phase-length histogram is a census of the spec's phases, with nothing dropped."""
    phase_length = form["bands"]["phase_length"]
    histogram, pooled = phase_length["histogram"], phase_length["spec_pooled"]
    phases = sum(len(arc["parts"][label]["phases"]) for label in form["meta"]["populations"]["spec"])
    assert sum(histogram["counts"]) == histogram["n"] == pooled["n"] == phases
    assert len(pooled["values"]) == phases
    assert len(histogram["counts"]) == len(histogram["centres"])
    assert pooled["values"] == sorted(pooled["values"])
    assert histogram["centres"][0] <= pooled["values"][0]
    assert pooled["values"][-1] <= histogram["centres"][-1] + histogram["bin_width"]


def check_every_home_dominant_block_sits_inside_its_own_bands(form: dict) -> None:
    """The dominant-pedal bands are over every spec block, because a piece may carry two."""
    blocks = form["bands"]["home_dominant_pedal"]["blocks"]
    assert len(blocks["observed"]) == blocks["n"]
    for _label, _pitch, _bars, length, at, roots in blocks["observed"]:
        assert blocks["length_bars"][0] <= length <= blocks["length_bars"][1]
        assert blocks["opens_at"][0] <= at <= blocks["opens_at"][1]
        assert blocks["distinct_roots"][0] <= roots <= blocks["distinct_roots"][1]
    assert blocks["distinct_roots"][0] >= 2, (
        "a pedal carrying one root is a drone; the family's thinnest carries two")


def check_the_enumerated_quantities_are_sets_and_not_ranges(form: dict) -> None:
    """Four and six regions are attested and five is not -- an enumeration may not become a range."""
    bands = form["bands"]
    assert bands["key_regions"]["count"]["spec_observed"] == [4, 6]
    assert bands["metre"]["spec_observed"] == ["3/4", "4/4"]
    assert "12/8" in bands["metre"]["family_observed"], (
        "1012's metre is excluded by R1's slice, so it must still be visible in the family")
    window = bands["figure_window"]["with_a_window"]
    assert window["spec_with"] == 2 and window["spec_of"] == _SPEC_N
    assert window["family_with"] == 4 and window["family_of"] == _FAMILY_N


# ------------------------------------------------------------------------------------------------
# S3.3 -- the refusals are published, not silently dropped

def check_the_quantities_that_do_not_band_say_so(form: dict) -> None:
    """A negative result is data: the scatter is published so the next reader cannot average it."""
    refusals = form["refusals"]
    assert set(refusals) == {"apex_position", "total_bars", "phase_type_order", "confidence"}
    for name, refusal in refusals.items():
        assert refusal["verdict"].startswith(("NO ", "NONE")), f"{name} states no refusal"
    assert refusals["apex_position"]["spec_spread"] > 0.3, (
        "the apex fraction is refused because it scatters; a small spread would make it a band")
    assert refusals["confidence"]["spec_n"] == _SPEC_N


# ------------------------------------------------------------------------------------------------
# the fixtures every law must REJECT

def _only_new_counterexample(arc: dict, figures: dict, form: dict, *, law: str, label: str,
                             mutate: Any) -> None:
    """Move one reading of one spec prelude, and the named law must break for THAT part alone.

    The family already has counterexamples to most of these laws -- that is why they are published
    with two counts -- so the falsifiable statement is the DIFFERENCE from the clean build, not the
    mutated part standing alone."""
    doctored = copy.deepcopy(arc)
    mutate(doctored["parts"][label])
    broken = _FORM.build(doctored, copy.deepcopy(figures))["laws"][law]
    clean = form["laws"][law]
    assert broken["spec_holds"] == clean["spec_holds"] - 1, (
        f"{law} survived {label} being moved: it does not test what it claims to")
    assert set(broken["counterexamples"]) - set(clean["counterexamples"]) == {label}
    assert set(clean["counterexamples"]) <= set(broken["counterexamples"]), (
        f"{law} lost an existing counterexample when {label} moved")


def check_a_raised_apex_falsifies_the_ceiling(arc: dict, figures: dict, form: dict) -> None:
    def raise_apex(part: dict) -> None:
        part["register"]["apex_midi"] += 1

    _only_new_counterexample(arc, figures, form, law="apex_ceiling", label="BWV 1007",
                             mutate=raise_apex)


def check_a_shortened_pedal_falsifies_the_block_count(arc: dict, figures: dict,
                                                      form: dict) -> None:
    def shorten_a_block(part: dict) -> None:
        block = next(p for p in part["pedals"] if p["position"] == "bass"
                     and p["harmony"] == "pedal" and p["length_bars"] >= 3)
        block["length_bars"] = 2

    _only_new_counterexample(arc, figures, form, law="pedal_blocks_per_piece", label="BWV 1008",
                             mutate=shorten_a_block)


def check_a_moved_close_falsifies_the_close_law(arc: dict, figures: dict, form: dict) -> None:
    def move_the_close(part: dict) -> None:
        part["phases"][-1]["bars"][0] -= 1

    _only_new_counterexample(arc, figures, form, law="close_opens_the_last_pedal_block",
                             label="BWV 1009", mutate=move_the_close)


def check_an_itinerary_that_ends_away_from_home_is_caught(arc: dict, figures: dict,
                                                          form: dict) -> None:
    def end_on_the_dominant(part: dict) -> None:
        part["backbone"] = part["backbone"].rsplit("->", 1)[0] + "-> V"

    _only_new_counterexample(arc, figures, form, law="itinerary_tonic_to_tonic",
                             label="BWV 1007", mutate=end_on_the_dominant)


def check_a_narrowed_final_chord_is_caught(arc: dict, figures: dict, form: dict) -> None:
    def drop_the_top_octave(part: dict) -> None:
        part["events"]["final_sonority"] = "G2+B2+G3"

    _only_new_counterexample(arc, figures, form, law="final_sonority", label="BWV 1007",
                             mutate=drop_the_top_octave)


def check_an_apex_moved_off_the_pedal_is_caught(arc: dict, figures: dict, form: dict) -> None:
    def move_the_apex_to_bar_one(part: dict) -> None:
        part["register"]["apex_bars"] = [1]

    _only_new_counterexample(arc, figures, form, law="apex_inside_a_home_dominant_block",
                             label="BWV 1009", mutate=move_the_apex_to_bar_one)


def check_an_opening_name_reused_inside_is_caught(arc: dict, figures: dict, form: dict) -> None:
    def reuse_the_opening_name(part: dict) -> None:
        part["phases"][2]["name"] = part["phases"][0]["name"]

    _only_new_counterexample(arc, figures, form, law="positional_phase_vocabulary",
                             label="BWV 1007", mutate=reuse_the_opening_name)


def check_a_phase_outside_the_histogram_is_refused_not_clamped(arc: dict, figures: dict) -> None:
    doctored = copy.deepcopy(arc)
    part = doctored["parts"]["BWV 1007"]
    part["phases"][0]["length_bars"] = part["length_bars"]
    with pytest.raises(AssertionError, match="outside the published histogram"):
        _FORM.build(doctored, copy.deepcopy(figures))


def check_two_corpus_generations_are_refused(arc: dict, figures: dict) -> None:
    other = copy.deepcopy(figures)
    other["meta"]["corpus"]["derivations"] = ["load@1.0.0@2020-01-01T00:00:00"]
    with pytest.raises(AssertionError, match="different corpus generations"):
        _FORM._check_inputs(arc, other)


def check_a_slice_that_lost_a_spec_prelude_is_refused(arc: dict) -> None:
    doctored = copy.deepcopy(arc)
    doctored["summary"]["family_parts"] = [p for p in doctored["summary"]["family_parts"]
                                           if p != "BWV 1008"]
    with pytest.raises(AssertionError, match="no longer carries R1's preludes"):
        _FORM._populations(doctored)
