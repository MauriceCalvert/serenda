"""E2: the grammar schema generalises, and the fixtures it must REJECT (E007/E008).

Three generalisations, each with both directions pinned, because each is a schema change
whose whole safety argument is "the existing grammar is unaffected" -- and a check that
only proves the no-op proves nothing about the new capability.

  * `bar_length` through the metre asserts. The skeleton layer hard-coded
    `sum.denominator == 1`, which is "whole bars" only in 4/4, so it could not express a
    3/4 sarabande or a 6/8 gigue.
  * N NAMED PARTS + a `performance` block. `ProgramTable` carried a fixed
    `a_entries`/`b_entries` pair -- the ritornello da-capo shape written into the schema.
  * the `grammar:` bridge. A genre YAML may name a deep stack; one dispatch point in
    `composition_model.base.render_body` consults it.

The byte gate that governs all three is `bwv1054` seeds 13 and 3331, run before and after
every step (analysis_harness.md S13). It is not repeated here: it is a compose, not a unit
test, and the repo takes no committed byte-identity test (ruling).
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from grammar.grammar_registry import get_grammar, register_grammar, registered_grammars
from grammar.program_loader import parse_program
from grammar.skeleton_lang import parse_skeletons

# The smallest legal skeleton file: one fragment of one whole-note chord, one recipe.
_FRAGMENTS = {"one_bar": [[1, "maj", "1"]]}
_RECIPES = {"r": {"kind": "ritornello", "parts": ["one_bar"]}}
# The smallest legal program, in the A/B surface form ritornello uses.
_PROGRAM = {
    "ranges": [["n", 1, 2]], "odd_delta": [], "ladders": {2: ["home"]},
    "rung_step": {"field": "step", "choices": [2]},
    "a_segments": [{"kind": "ritornello", "recipe": "r", "key": "home"}],
    "b_segments": [{"kind": "ritornello", "recipe": "r", "key": "home"}],
}
# `parse_program` alone -- NOT `load_program`, which additionally runs the closure checks
# against the real skeletons and bar programs. These fixtures are about the PARSE (the
# schema shape), and running the closure checks would make every one of them a test of
# ritornello's data instead.


def _skeletons(**over) -> object:
    return parse_skeletons(data=dict({"fragments": _FRAGMENTS, "recipes": _RECIPES},
                                     **over), source="fixture")


# --- bar_length ------------------------------------------------------------------------

def check_a_file_stating_no_bar_length_is_four_four() -> None:
    """MUST NOT REJECT, and it is the byte-identity argument in one line: ritornello
    declares nothing, gets 1, and `sum / 1` has the denominator `sum` had."""
    assert _skeletons().bar_length == Fraction(1)


def check_a_three_four_fragment_fills_a_three_four_bar() -> None:
    """The capability the hard-coded assert denied: three quarter-notes are ONE bar of
    3/4, and HEAD refused them because 3/4 is not a whole number of whole notes."""
    parsed = _skeletons(bar_length="3/4",
                        fragments={"sarabande": [[1, "maj", "1/4"], [4, "maj", "1/4"],
                                                 [5, "maj", "1/4"]]},
                        recipes={"r": {"kind": "ritornello", "parts": ["sarabande"]}})
    assert parsed.bar_length == Fraction(3, 4)


def check_a_fragment_that_does_not_fill_the_declared_bar_is_refused() -> None:
    """MUST REJECT: two quarters is 2/3 of a 3/4 bar. The generalisation must not become
    'any span sum is fine' -- the assert still has to bite, against the declared bar."""
    with pytest.raises(AssertionError, match="must fill"):
        _skeletons(bar_length="3/4",
                   fragments={"short": [[1, "maj", "1/4"], [4, "maj", "1/4"]]},
                   recipes={"r": {"kind": "ritornello", "parts": ["short"]}})


def check_a_numeric_bar_length_is_refused() -> None:
    """MUST REJECT a float. YAML reads `0.75` as a float and `Fraction(0.75)` is exact
    only by luck of binary representation -- `1/3` would not be, and a bar that is
    silently 0.3333333333333333 makes every span check fail as a data error."""
    with pytest.raises(AssertionError, match="span STRING"):
        _skeletons(bar_length=0.75)


# --- N named parts + performance --------------------------------------------------------

def check_the_two_part_form_still_parses_and_reads_as_a_and_b() -> None:
    """MUST NOT REJECT: ritornello's own file shape, and the accessors its model reads."""
    table = parse_program(data=_PROGRAM, source="fixture")
    assert [n for n, _e in table.parts] == ["a", "b"]
    assert len(table.a_entries) == 1 and len(table.b_entries) == 1
    assert table.performance == (), "a composed da capo is not a performance repeat"


def check_n_named_parts_parse_in_order() -> None:
    """The capability the A/B pair denied: a rondeau's refrain and its couplets."""
    data = dict(_PROGRAM)
    del data["a_segments"], data["b_segments"]
    entry = {"kind": "ritornello", "recipe": "r", "key": "home"}
    data["parts"] = [{"name": n, "segments": [entry]}
                     for n in ("refrain", "couplet1", "couplet2")]
    table = parse_program(data=data, source="fixture")
    assert [n for n, _e in table.parts] == ["refrain", "couplet1", "couplet2"]
    assert table.entries("couplet2") == table.entries("refrain")


def check_the_two_part_accessors_refuse_a_program_that_is_not_two_parts() -> None:
    """MUST REJECT: `a_entries` on a three-part program would silently answer about the
    first two and hide the third, which is the schema lying about the form."""
    data = dict(_PROGRAM)
    del data["a_segments"], data["b_segments"]
    entry = {"kind": "ritornello", "recipe": "r", "key": "home"}
    data["parts"] = [{"name": n, "segments": [entry]} for n in ("x", "y", "z")]
    table = parse_program(data=data, source="fixture")
    with pytest.raises(AssertionError, match="TWO-PART reading"):
        _ = table.a_entries


def check_naming_the_parts_both_ways_is_refused() -> None:
    """MUST REJECT: two surface forms are a convenience, two ACTIVE ones are a second
    source of truth about what the parts are."""
    data = dict(_PROGRAM)
    data["parts"] = [{"name": "x", "segments": [
        {"kind": "ritornello", "recipe": "r", "key": "home"}]}]
    with pytest.raises(AssertionError, match="both"):
        parse_program(data=data, source="fixture")


def check_naming_the_parts_neither_way_is_refused() -> None:
    """MUST REJECT: a program with no parts composes nothing, and must say so at load."""
    data = dict(_PROGRAM)
    del data["a_segments"], data["b_segments"]
    with pytest.raises(AssertionError, match="neither"):
        parse_program(data=data, source="fixture")


def check_a_performance_block_names_parts_that_repeat() -> None:
    """A004: repeats are PERFORMANCE. The composed notes state each part once; only the
    rendered .mid sounds a listed part twice."""
    table = parse_program(data=dict(_PROGRAM, performance=["a", "b"]), source="fixture")
    assert table.performance == ("a", "b")


def check_a_performance_naming_an_absent_part_is_refused() -> None:
    """MUST REJECT: ignoring the typo would silently drop a repeat the author asked for,
    and a dropped repeat is inaudible in the .note and audible in the .mid."""
    with pytest.raises(AssertionError, match="not parts of this program"):
        parse_program(data=dict(_PROGRAM, performance=["a", "coda"]), source="fixture")


# --- the grammar bridge -----------------------------------------------------------------

def check_an_unregistered_grammar_throws_rather_than_falling_back() -> None:
    """MUST REJECT, and this is the whole point of the gate: a genre YAML naming a grammar
    nobody registered would otherwise compose silently as though the field were absent --
    the fallback sin in a new place. The message must name what IS registered."""
    with pytest.raises(AssertionError, match="unknown grammar"):
        get_grammar("no_such_grammar")


def check_a_registered_grammar_is_returned_and_a_duplicate_is_refused() -> None:
    """MUST NOT REJECT the registration itself; MUST REJECT a second package claiming one
    name, which is a wiring bug and not data."""
    name = "fixture_grammar_e2"
    if name not in registered_grammars():
        register_grammar(name=name, body=lambda **_kw: [])
    assert get_grammar(name)(brief=None) == []
    with pytest.raises(AssertionError, match="already registered"):
        register_grammar(name=name, body=lambda **_kw: [])


def check_a_brief_names_no_grammar_by_default() -> None:
    """MUST NOT REJECT: every genre today names none, which is what makes the bridge
    byte-identical -- `base.render_body` calls straight through to the model."""
    from common.domain_brief import ResolvedBrief
    assert "grammar" in ResolvedBrief.__dataclass_fields__
    assert ResolvedBrief.__dataclass_fields__["grammar"].default is None
