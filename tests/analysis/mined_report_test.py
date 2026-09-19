"""Falsifiable checks for the mined artefacts' shared head and scalar spelling.

The rejects here are the two ways a hand-rolled emitter silently produces a file nobody can
read back: an ABSOLUTE path in the head (the committed artefacts carry
`D:/projects/Barok/...`, a directory that exists on no machine here, because three emitters
embedded the writing checkout's own path), and a value whose spelling re-parses as something
else. This emitter escapes nothing by design, so a string carrying a quote, a backslash or a
newline is REFUSED rather than mangled.
"""
from __future__ import annotations

from fractions import Fraction

import pytest
import yaml

from analysis.io.corpus_provenance import CorpusStamp
from analysis.io.mined_report import (render_flow, render_head, render_mapping, render_rows,
                                      render_scalar)

_STAMP = CorpusStamp(schema="canonical", db_label="canonical.db",
                     derivations=("load@2.0.0@2026-09-17T15:23:02",))


def check_a_fraction_is_written_as_a_quoted_ratio_that_reads_back() -> None:
    assert render_scalar(Fraction(3, 4)) == '"3/4"'
    assert Fraction(yaml.safe_load(render_scalar(Fraction(3, 4)))) == Fraction(3, 4)


def check_a_bool_is_not_written_as_an_integer() -> None:
    """`bool` is a subclass of `int`; the int branch must not catch it first."""
    assert render_scalar(True) == "true"
    assert render_scalar(False) == "false"
    assert render_scalar(1) == "1"


def check_a_string_that_would_reparse_is_quoted() -> None:
    assert render_scalar("inventions") == "inventions"
    assert render_scalar("a: b") == '"a: b"'
    assert render_scalar("8+") == '"8+"'
    assert render_scalar("") == '""'


def check_render_scalar_refuses_a_container() -> None:
    with pytest.raises(AssertionError) as caught:
        render_scalar([1, 2])
    assert "render_flow" in str(caught.value)


def check_render_scalar_refuses_a_string_it_cannot_escape() -> None:
    for bad in ['say "no"', "back\\slash", "two\nlines"]:
        with pytest.raises(AssertionError):
            render_scalar(bad)


def check_render_scalar_refuses_a_type_it_cannot_spell() -> None:
    with pytest.raises(AssertionError) as caught:
        render_scalar(object())
    assert "add the type here" in str(caught.value)


def check_flow_nests_and_reads_back_as_yaml() -> None:
    text = "row: " + render_flow({"a": [1, Fraction(1, 2)], "b": {"c": None}})
    assert yaml.safe_load(text) == {"row": {"a": [1, "1/2"], "b": {"c": None}}}


def check_mapping_and_rows_indent_and_read_back() -> None:
    document = "\n".join(["top:", *render_mapping({"n": 15, "slice": "duetti"}, indent=2),
                          "rows:", *render_rows([[1, "IAC", 4, "i"]], indent=2)])
    assert yaml.safe_load(document) == {"top": {"n": 15, "slice": "duetti"},
                                        "rows": [[1, "IAC", 4, "i"]]}


def check_head_refuses_an_absolute_path() -> None:
    """The bug this whole module exists to end."""
    for bad in ["D:/projects/Barok/data/mined/x/y.yaml", "/data/mined/x/y.yaml"]:
        with pytest.raises(AssertionError) as caught:
            render_head(rel_path=bad, purpose=["p"], regenerate="cmd", stamp=_STAMP,
                        population={"slice": "x"}, caveats=[])
        assert "REPO-RELATIVE" in str(caught.value)


def check_head_refuses_an_artefact_with_no_purpose_or_no_population() -> None:
    for kwargs in ({"purpose": []}, {"population": {}}, {"regenerate": ""}):
        args = {"rel_path": "data/mined/x/y.yaml", "purpose": ["p"], "regenerate": "cmd",
                "stamp": _STAMP, "population": {"slice": "x"}, "caveats": []}
        args.update(kwargs)
        with pytest.raises(AssertionError):
            render_head(**args)


def check_head_reads_back_as_yaml_with_its_three_blocks() -> None:
    lines = render_head(rel_path="data/mined/x/y.yaml", purpose=["what it is"],
                        regenerate="python tools/mine_x.py --slice x", stamp=_STAMP,
                        population={"slice": "x", "works_in_slice": 15},
                        caveats=["a caveat: with a colon"])
    doc = yaml.safe_load("\n".join(lines))
    assert doc["corpus"]["db_label"] == "canonical.db"
    assert doc["population"] == {"slice": "x", "works_in_slice": 15}
    assert doc["caveats"] == ["a caveat: with a colon"]


def check_head_with_no_caveats_writes_an_empty_list_not_a_dangling_key() -> None:
    lines = render_head(rel_path="data/mined/x/y.yaml", purpose=["p"], regenerate="cmd",
                        stamp=_STAMP, population={"slice": "x"}, caveats=[])
    assert yaml.safe_load("\n".join(lines))["caveats"] == []
