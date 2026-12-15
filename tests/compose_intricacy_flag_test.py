"""`--intricacy` overrides the genre's `intricacy:` for one run (compose.py), inline only.

Beside a brief FILE the flag used to be dropped in silence: `brief_dict_from_args` returns the
loaded YAML before its per-run pass-through loop, so the rung never reached the brief -- the
"accepted but does nothing" input L021 forbids. It now follows the contract of its loop-mates
(--realizer, --subject, --title, --consort): refused beside a file, whose YAML is the complete
statement of its piece (INLINE_ONLY_FLAGS).

The help listed three rungs while the parser accepted five; the help is checked against the
rung tuple itself, so a sixth rung without a help entry fails here too.

The flag's handling does not depend on which genre carries it, so the genre is whatever the
roster offers (M010: a test never names a genre).
"""

import argparse
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from common.constants import INTRICACY_LEVELS  # noqa: E402
from compose import _build_parser  # noqa: E402
from compose_brief_args import brief_dict_from_args  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402


def _roster_genre() -> str:
    """Any genre the roster offers (M010): the first preset stem under data/genres."""
    stems: list[str] = sorted(p.stem for p in GENRES_DIR.glob("*.yaml"))
    assert stems, f"no genre presets under {GENRES_DIR}; the roster cannot be empty"
    return stems[0]


def _brief(argv: list[str]) -> dict:
    return brief_dict_from_args(_build_parser().parse_args(argv))


def _intricacy_action() -> argparse.Action:
    parser: argparse.ArgumentParser = _build_parser()
    matches: list[argparse.Action] = [
        a for a in parser._actions if "--intricacy" in a.option_strings
    ]
    assert len(matches) == 1, matches
    return matches[0]


def check_every_rung_lands_on_an_inline_brief() -> None:
    genre: str = _roster_genre()
    for rung in INTRICACY_LEVELS:
        brief: dict = _brief(["--genre", genre, "--home-key", "C", "--intricacy", rung])
        assert brief["intricacy"] == rung, brief


def check_help_names_every_accepted_rung() -> None:
    """Must reject the old help: it named ordinary/rich/tour_de_force and omitted solo and grail."""
    action: argparse.Action = _intricacy_action()
    assert tuple(action.choices) == INTRICACY_LEVELS, action.choices
    missing: list[str] = [r for r in INTRICACY_LEVELS if f"'{r}'" not in action.help]
    assert not missing, f"--intricacy help omits rung(s) {missing}: {action.help}"


def check_no_intricacy_flag_leaves_the_genre_default_alone() -> None:
    """Counter-fixture: absent the flag the key is ABSENT, so the genre's own `intricacy:` stands."""
    brief: dict = _brief(["--genre", _roster_genre(), "--home-key", "C"])
    assert "intricacy" not in brief, brief


def check_intricacy_beside_a_brief_file_is_refused(tmp_path: Path) -> None:
    """The must-reject: the old code returned the YAML unchanged and the rung did nothing."""
    brief_path: Path = tmp_path / "b.yaml"
    brief_path.write_text(f"genre: {_roster_genre()}\n", encoding="utf-8")
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(brief_path), "--intricacy", "rich"])
    assert "--intricacy" in str(excinfo.value), excinfo.value


def check_the_refusal_names_the_brief_key_not_the_flag_attribute(tmp_path: Path) -> None:
    """--subject's brief key is `subject_stem`: the refusal once told the operator to set `subject`, a key no reader
    reads, which the brief then refused in turn (2026-12-15)."""
    brief_path: Path = tmp_path / "b.yaml"
    brief_path.write_text(f"genre: {_roster_genre()}\n", encoding="utf-8")
    with pytest.raises(AssertionError) as excinfo:
        _brief([str(brief_path), "--subject", "CD25WB6L"])
    assert "(subject_stem)" in str(excinfo.value), excinfo.value


def check_brief_file_without_the_flag_still_loads(tmp_path: Path) -> None:
    """The hold: the refusal is scoped to the flag, not to brief files that set `intricacy:`."""
    genre: str = _roster_genre()
    brief_path: Path = tmp_path / "b.yaml"
    brief_path.write_text(f"genre: {genre}\nintricacy: rich\n", encoding="utf-8")
    assert _brief([str(brief_path)]) == {"genre": genre, "intricacy": "rich"}
