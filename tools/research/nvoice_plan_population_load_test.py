"""tools/research/nvoice_plan_population_load: the plan census's population reader, and every fault it must REFUSE.

Falsifiers first (E007): each malformed descriptor below is refused by name. The live descriptor is loaded
through the reader too, so the file and the code cannot drift apart silently. No compose, no corpus. No genre is
named here (M010): the fixture's two genres are the first two files `data/genres/` holds today (the reader asks
only that the file exist), and the live descriptor is compared with its own rows.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_population_load as pop  # noqa: E402
from nvoice_code_state import REPO  # noqa: E402

ROSTER = sorted(path.stem for path in pop.GENRES_DIR.glob("*.yaml"))
assert len(ROSTER) >= 2, f"the fixture needs two genre files in {pop.GENRES_DIR}, found {ROSTER}"
FIRST, SECOND = ROSTER[:2]
GOOD = f"""
schema: nvoice_plan_population
version: 1
plans:
- {{genre: {FIRST}, seeds: {{first: 3, last: 5}}, home_key: null}}
- {{genre: {SECOND}, seeds: {{first: 1000, last: 1000}}, home_key: Am}}
"""
LIVE = REPO / "data" / "mined" / "nvoice" / "plan_census_2v"


def _load(tmp_path: Path, text: str = GOOD) -> tuple:
    (tmp_path / pop.POPULATION_FILE).write_text(text, encoding="utf-8")
    return pop.load_plan_population(tmp_path)


def _refused(tmp_path: Path, old: str, new: str, match: str) -> None:
    assert old in GOOD, f"fixture edit {old!r} does not apply"
    with pytest.raises(AssertionError, match=match):
        _load(tmp_path, GOOD.replace(old, new))


def check_a_population_reads_in_file_order(tmp_path: Path) -> None:
    assert _load(tmp_path) == ((FIRST, 3, None), (FIRST, 4, None), (FIRST, 5, None), (SECOND, 1000, "Am"))


def check_the_live_population_loads_as_its_own_rows_state() -> None:
    """Every row's inclusive range, in file order, at the seed-drawn key (sec 5.5's default keys)."""
    raw = yaml.safe_load((LIVE / pop.POPULATION_FILE).read_text(encoding="utf-8"))["plans"]
    stated = tuple((row["genre"], seed, row["home_key"]) for row in raw
                   for seed in range(row["seeds"]["first"], row["seeds"]["last"] + 1))
    assert pop.load_plan_population(LIVE) == stated and stated
    assert all(key is None for _genre, _seed, key in stated)


def check_a_missing_or_unknown_key_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, ", home_key: null}", "}", r"missing keys \['home_key'\]")
    _refused(tmp_path, "home_key: Am}", "home_key: Am, key: C}", r"unknown keys \['key'\]")
    _refused(tmp_path, "last: 5}", "last: 5, step: 1}", r"unknown keys \['step'\]")
    _refused(tmp_path, "version: 1\n", "version: 1\nextra: 1\n", r"unknown keys \['extra'\]")


def check_an_empty_population_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="`plans` is empty"):
        _load(tmp_path, "schema: nvoice_plan_population\nversion: 1\nplans: []\n")


def check_a_range_whose_first_is_past_its_last_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, "first: 3, last: 5", "first: 6, last: 5", "is past last")


def check_a_bool_or_float_seed_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, "first: 3,", "first: true,", "must be an integer")
    _refused(tmp_path, "last: 5}", "last: 5.0}", "must be an integer")
    _refused(tmp_path, "first: 3,", "first: '3',", "must be an integer")


def check_a_plan_stated_twice_is_refused(tmp_path: Path) -> None:
    """Overlapping ranges of one genre state a plan twice, even under different keys."""
    twice = GOOD + f"- {{genre: {FIRST}, seeds: {{first: 5, last: 6}}, home_key: C}}\n"
    with pytest.raises(AssertionError, match=rf"stated more than once: \['{FIRST} 5'\]"):
        _load(tmp_path, twice)


def check_an_unknown_genre_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, f"genre: {SECOND}", "genre: no_such_genre", "has no genre file")


def check_a_genre_that_is_a_path_is_refused(tmp_path: Path) -> None:
    """`../genres/<genre>` names a file that EXISTS, so only the explicit component check stops it."""
    _refused(tmp_path, f"genre: {SECOND}", f"genre: ../genres/{SECOND}", "not a path")
    _refused(tmp_path, f"genre: {SECOND}", "genre: '..'", "not a path")


def check_an_empty_or_unparseable_home_key_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, "home_key: Am", "home_key: ''", "must be non-empty text")
    _refused(tmp_path, "home_key: Am", "home_key: auto", "Unknown key root")
    _refused(tmp_path, "home_key: Am", "home_key: 3", "must be non-empty text")


def check_a_wrong_schema_or_version_is_refused(tmp_path: Path) -> None:
    _refused(tmp_path, "schema: nvoice_plan_population", "schema: nvoice_population", "this tool implements")
    _refused(tmp_path, "version: 1", "version: 2", "this tool implements")


def check_a_missing_descriptor_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no pre-registration"):
        pop.load_plan_population(tmp_path)
