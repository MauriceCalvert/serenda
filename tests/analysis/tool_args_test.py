"""Falsifiable checks for the mining tools' shared argv reader (`analysis.io.tool_args`).

Four tools hand-rolled this and none of them tested it. The rejects are the point: a mine
that answers a MISSING `--slice` with a default reads a different population than the
command asked for and says nothing, and a `--db` at the end of the line with no value after
it is a typo, not a request for whatever comes first.
"""
from __future__ import annotations

import pytest

from analysis.io import tool_args

_USAGE: str = "python tools/mine_x.py --db <canonical.db> --slice <name>"


def check_required_flag_reads_the_value_after_the_flag() -> None:
    argv = ["--db", "corpus/canonical.db", "--slice", "inventions"]
    assert tool_args.required_flag(argv, "--db", usage=_USAGE) == "corpus/canonical.db"
    assert tool_args.required_flag(argv, "--slice", usage=_USAGE) == "inventions"


def check_required_flag_refuses_a_missing_flag_and_names_the_usage() -> None:
    with pytest.raises(AssertionError) as caught:
        tool_args.required_flag(["--slice", "inventions"], "--db", usage=_USAGE)
    assert "--db" in str(caught.value) and _USAGE in str(caught.value)


def check_required_flag_refuses_a_flag_with_nothing_after_it() -> None:
    with pytest.raises(AssertionError) as caught:
        tool_args.required_flag(["--slice", "inventions", "--db"], "--db", usage=_USAGE)
    assert "needs a value" in str(caught.value)


def check_optional_flag_returns_the_default_only_when_the_flag_is_absent() -> None:
    assert tool_args.optional_flag([], "--population", default="exact",
                                   usage=_USAGE) == "exact"
    assert tool_args.optional_flag(["--population", "all"], "--population", default="exact",
                                   usage=_USAGE) == "all"


def check_optional_flag_refuses_a_present_flag_with_no_value() -> None:
    """A trailing `--population` is a typo. Answering it with the default would hide it."""
    with pytest.raises(AssertionError):
        tool_args.optional_flag(["--slice", "x", "--population"], "--population",
                                default="exact", usage=_USAGE)


def check_flag_present_is_true_only_for_a_switch_on_the_line() -> None:
    assert tool_args.flag_present(["--write"], "--write")
    assert not tool_args.flag_present(["--slice", "x"], "--write")
