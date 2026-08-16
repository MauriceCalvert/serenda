"""`--affect` overrides the genre's `default_affect` for one run.

The affect is a per-RUN rhetorical choice, not a genre property. Before this flag the only
way to compose the prelude in Stolz was a genre FILE pairing the two (`prelude_fortspinnung`),
which is the roster growth M010 ruled against -- and `f7c46621` had already found the five
`prelude_*` files differed in `default_affect` and nothing else.

The falsifiable counter-fixture is the old behaviour: with no `--affect`, the brief dict
carries no `affect` key at all and the genre's own default stands. The reject fixture is an
unknown affect, which must name the available ones rather than surfacing the resolver's bare
`FileNotFoundError(<path>)`.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose import _build_parser  # noqa: E402
from compose_brief_args import brief_dict_from_args  # noqa: E402


def _brief(argv: list[str]) -> dict:
    return brief_dict_from_args(_build_parser().parse_args(argv))


def check_affect_flag_lands_on_the_brief() -> None:
    brief = _brief(["--genre", "prelude", "--home-key", "C", "--affect", "Stolz"])
    assert brief["affect"] == "Stolz", brief


def check_affect_is_case_insensitive() -> None:
    """The loader lowercases the name to find the file, so the guard must not reject a
    spelling the resolver would have accepted."""
    brief = _brief(["--genre", "prelude", "--affect", "stolz"])
    assert brief["affect"] == "stolz", brief


def check_no_affect_flag_leaves_the_genre_default_alone() -> None:
    """The counter-fixture: absent the flag the key must be ABSENT, not defaulted here --
    `brief_resolver` reads `brief.get("affect", merged["default_affect"])`, so writing a
    value would silently outrank every genre file."""
    brief = _brief(["--genre", "prelude", "--home-key", "C"])
    assert "affect" not in brief, brief


def check_unknown_affect_is_refused_and_names_the_real_ones() -> None:
    """The reject fixture. A bare FileNotFoundError would satisfy 'it throws' while telling
    the operator nothing, so assert the message carries the roster."""
    with pytest.raises(AssertionError) as excinfo:
        _brief(["--genre", "prelude", "--affect", "Nonsense"])
    message = str(excinfo.value)
    assert "Nonsense" in message, message
    assert "stolz" in message and "klage" in message, message


def _brief_file(tmp_path) -> Path:
    path = tmp_path / "b.yaml"
    path.write_text("genre: prelude\naffect: Freude\n", encoding="utf-8")
    return path


def check_a_brief_shaping_flag_beside_a_brief_file_is_refused(tmp_path) -> None:
    """Operator ruling 2026-08-16: refuse invalid combinations.

    These flags were previously dropped in SILENCE -- the operator would pass
    `--affect Stolz` with a brief file, get Freude, and have nothing tell them why. An input
    that looks accepted and does nothing is the same disease as an inert axis, which is what
    this ruling closes. The counter-fixture is the old behaviour: it RETURNED Freude."""
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(_brief_file(tmp_path)), "--affect", "Stolz"])
    assert "--affect" in str(excinfo.value), excinfo.value


@pytest.mark.parametrize(
    "flag,value",
    [("--form", "device_schedule"), ("--idiom", "broken_chord"), ("--home-key", "C"),
     ("--affect", "Stolz"), ("--realizer", "vm"), ("--borrow-mine", "preludes")],
)
def check_every_inline_only_flag_is_refused_beside_a_file(tmp_path, flag, value) -> None:
    """All six, not just `--affect`. `--form` and `--idiom` were silently dropped too: the
    source assert only ever tested `genre`/`occasion`, so they fell through the gap."""
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(_brief_file(tmp_path)), flag, value])
    assert flag in str(excinfo.value), excinfo.value


def check_the_refusal_names_every_offender_at_once(tmp_path) -> None:
    """An operator who passed three flags gets one correction, not three runs."""
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(_brief_file(tmp_path)), "--affect", "Stolz",
                "--home-key", "C", "--idiom", "broken_chord"])
    message = str(excinfo.value)
    for flag in ("--affect", "--home-key", "--idiom"):
        assert flag in message, message


def check_run_parameters_are_still_legal_beside_a_brief_file(tmp_path) -> None:
    """The refusal must not overreach. `--seed`/`--tempo`/`--bars` are RUN parameters that
    `compose_run` injects per seed, never brief fields, so a brief file plus a seed sweep
    stays legal -- that is the normal way to run one."""
    brief = _brief([str(_brief_file(tmp_path)), "--seed", "7", "--tempo", "90"])
    assert brief["affect"] == "Freude", brief
