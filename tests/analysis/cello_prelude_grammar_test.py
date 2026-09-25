"""R7's gate: every number promoted into `data/grammars/cello_prelude/` and the shared harmony slice
`data/grammars/bowed_prelude/` reproduces its mined source.

The harmony (`walk_free.yaml`) moved byte-identical to `bowed_prelude/` (cello_prelude_passage.md S5.3), where
both solo-line preludes read it; it is promoted from the same mined slice, so it stays under this gate.

`docs/Tier3_Design/cello_prelude.md` S8.9 promotes the cello-prelude measurements into a grammar
at build stage S0, and ruling R7 makes the promotion falsifiable: a promoted number is a VERBATIM
leaf of `data/mined/cello_preludes/`, and this test re-opens the mined file named in each entry's
`source:` and asserts the two agree. Three ways a promotion could go silently wrong, each checked
here and each with a fixture it must reject:

- a **path that no longer resolves** -- a re-mine renamed or dropped the key, so the grammar cites
  a measurement that is gone;
- a **value that disagrees** -- a hand-copied number, a rounded share, or a re-mine that moved the
  population underneath an unchanged path;
- a **number with no source at all** -- an authored constant smuggled in beside the measured ones.
  Outside `schema_version`, every number in these files must be the `value` of a sourced entry.

The entry contract (`value`, `source`/`sources`+`combine`, `source_base`, `preludes`, `basis`) is
written out in `data/grammars/cello_prelude/_readme.md`; this module is its executable half.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

_ROOT: Path = Path(__file__).resolve().parents[2]
_GRAMMAR_DIR: Path = _ROOT / "data" / "grammars" / "cello_prelude"
_HARMONY_DIR: Path = _ROOT / "data" / "grammars" / "bowed_prelude"
_HARMONY_FILE: str = "walk_free.yaml"
_MINED_DIR: Path = _ROOT / "data" / "mined" / "cello_preludes"
_CORE_FILES: tuple[str, ...] = ("walk.yaml", "line.yaml", "style.yaml", "form.yaml")
# Each core file may carry M007 companions in the same directory (walk_degrees, line_seam,
# style_open_strings); every one of them is checked, so a split never drops a number from the gate.
# A leading `_` marks the slice's own declaration, not a promoted grammar: `_population.yaml` states the
# population (the piece-free valve reads it, violin_prelude.md S11.7) and promotes nothing.
_PROMOTED: list[Path] = [p for d in (_GRAMMAR_DIR, _HARMONY_DIR) for p in sorted(d.glob("*.yaml"))
                         if not p.name.startswith("_")]
_GRAMMAR_PATHS: dict[str, Path] = {p.name: p for p in _PROMOTED}
assert len(_GRAMMAR_PATHS) == len(_PROMOTED), (
    f"two promoted files share a name across {_GRAMMAR_DIR} and {_HARMONY_DIR}: the gate keys them by name")
_GRAMMAR_FILES: tuple[str, ...] = tuple(sorted(_GRAMMAR_PATHS))

# Keys that carry structure or prose, never a promoted measurement.
_ENTRY_KEYS: frozenset[str] = frozenset({"value", "source", "sources", "combine"})
# `hand_read` is the part of `preludes` a MUSICIAN verified; the rest is machine-read
# (`_READ_ROOTS` in tools/mine_cello_prelude_chains.py, each position flagged firm / open).
_ANNOTATION_KEYS: frozenset[str] = frozenset({"preludes", "hand_read", "basis", "note", "source_base"})
# The one number that is the file's own format, not a measurement.
_UNSOURCED_NUMBER_KEYS: frozenset[str] = frozenset({"schema_version"})
_MINED_SUFFIX: str = ".yaml"
_M007_LINES: int = 200
# The preludes an entry may declare. R1's three are what a piece is COMPOSED from; this is what a
# promoted number may be MEASURED over, and the two stopped being the same list at R10's S9. The
# `sequential` archetype is attested by BWV 1009 and BWV 1010, and 1010 is excluded from R1 for its
# home share and its key itinerary, not for its phase structure -- so citing it is honest evidence
# for a SHAPE while the laws that exclude it still govern what gets written. The gate's purpose is
# that an entry announce its population; restricting that announcement to R1 was incidental.
_ATTESTABLE: tuple[str, ...] = ("BWV 1007", "BWV 1008", "BWV 1009", "BWV 1010", "BWV 1011 intro",
                                "BWV 1012")


def _load_yaml(path: Path) -> Any:
    """Parse one YAML document, refusing an absent or empty file with the path in the message."""
    assert path.is_file(), f"{path}: expected a YAML file here"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc is not None, f"{path}: parsed to nothing"
    return doc


def _mined(name: str, cache: dict[str, Any]) -> Any:
    """The mined document `name`, loaded once per test."""
    assert name.endswith(_MINED_SUFFIX), (
        f"a source must start with a mined file name ending in '{_MINED_SUFFIX}', got '{name}'")
    if name not in cache:
        cache[name] = _load_yaml(_MINED_DIR / name)
    return cache[name]


def _step(node: Any, key: Any, *, where: str, walked: list[Any]) -> Any:
    """One level down a mined path -- a mapping key or a list index."""
    if isinstance(node, list):
        assert isinstance(key, int) and 0 <= key < len(node), (
            f"{where}: source path {walked + [key]} indexes a list of {len(node)} with '{key}'")
        return node[key]
    assert isinstance(node, dict), (
        f"{where}: source path {walked + [key]} descends into a {type(node).__name__}, not a mapping")
    assert key in node, (
        f"{where}: source path {walked + [key]} does not exist; the mined file has "
        f"{sorted(str(k) for k in node)[:12]}")
    return node[key]


def _resolve(path: list[Any], *, where: str, cache: dict[str, Any]) -> Any:
    """Walk a full source path -- mined file name first, then one key or index per level."""
    assert path, f"{where}: an empty source path"
    node = _mined(str(path[0]), cache)
    walked: list[Any] = [path[0]]
    for key in path[1:]:
        node = _step(node, key, where=where, walked=walked)
        walked.append(key)
    return node


def _full_path(source: Any, base: list[Any] | None, *, where: str) -> list[Any]:
    """A source is absolute when it names a mined file; otherwise it hangs off the nearest base."""
    assert isinstance(source, list) and source, f"{where}: `source` must be a non-empty list"
    if str(source[0]).endswith(_MINED_SUFFIX):
        return list(source)
    assert base is not None, (
        f"{where}: source {source} is relative but no `source_base` is in scope above it")
    return list(base) + list(source)


def _mined_value(entry: dict[str, Any], base: list[Any] | None, *, where: str,
                 cache: dict[str, Any]) -> Any:
    """What the mined data says -- one leaf, or the integer sum of the leaves of `sources`."""
    if "source" in entry:
        assert "sources" not in entry, f"{where}: carries both `source` and `sources`"
        return _resolve(_full_path(entry["source"], base, where=where), where=where, cache=cache)
    sources = entry["sources"]
    assert isinstance(sources, list) and len(sources) > 1, (
        f"{where}: `sources` must list two or more paths; one path is a `source`")
    assert entry.get("combine") == "sum", (
        f"{where}: `sources` needs `combine: sum` -- no other combination is defined")
    leaves = [_resolve(_full_path(s, base, where=where), where=where, cache=cache) for s in sources]
    for leaf in leaves:
        assert isinstance(leaf, int) and not isinstance(leaf, bool), (
            f"{where}: `combine: sum` is defined over integers only, got {leaf!r}")
    return sum(leaves)


def _same(promoted: Any, mined: Any) -> bool:
    """Equality at the mined file's own precision: same type, same value, element by element."""
    if isinstance(promoted, bool) or isinstance(mined, bool):
        return promoted is mined
    if isinstance(promoted, (int, float)) and isinstance(mined, (int, float)):
        return type(promoted) is type(mined) and promoted == mined
    if isinstance(promoted, list) and isinstance(mined, list):
        return len(promoted) == len(mined) and all(
            _same(a, b) for a, b in zip(promoted, mined))
    if isinstance(promoted, dict) and isinstance(mined, dict):
        return set(promoted) == set(mined) and all(
            _same(promoted[k], mined[k]) for k in promoted)
    return promoted == mined


def _is_entry(node: Any) -> bool:
    return isinstance(node, dict) and "value" in node


def _entries(node: Any, *, trail: str, base: list[Any] | None, preludes: Any
             ) -> Iterator[tuple[str, dict[str, Any], list[Any] | None, Any]]:
    """Every sourced entry in the document, with the `source_base` and `preludes` it inherits."""
    if isinstance(node, list):
        for index, item in enumerate(node):
            yield from _entries(item, trail=f"{trail}[{index}]", base=base, preludes=preludes)
        return
    if not isinstance(node, dict):
        return
    if _is_entry(node):
        yield trail, node, base, node.get("preludes", preludes)
        return
    here_base = node.get("source_base", base)
    here_preludes = node.get("preludes", preludes)
    for key, child in node.items():
        if key in _ANNOTATION_KEYS:
            continue
        yield from _entries(child, trail=f"{trail}.{key}", base=here_base, preludes=here_preludes)


def verify_document(doc: Any, *, name: str) -> int:
    """Check every promoted number in one grammar document; return how many were checked.

    Raises AssertionError -- naming the entry and the path -- on an unresolvable source, a value
    that disagrees with the mined leaf, or an entry with no source or no preludes.
    """
    assert isinstance(doc, dict), f"{name}: a grammar file is a mapping"
    assert doc.get("schema_version") == 1, f"{name}: expected `schema_version: 1`"
    cache: dict[str, Any] = {}
    checked = 0
    for trail, entry, base, preludes in _entries(doc, trail=name, base=None, preludes=None):
        where = f"{trail}"
        assert "source" in entry or "sources" in entry, (
            f"{where}: a promoted `value` with no `source` -- an authored number has no place here")
        assert preludes, f"{where}: no `preludes` on the entry or any mapping above it"
        mined = _mined_value(entry, base, where=where, cache=cache)
        assert _same(entry["value"], mined), (
            f"{where}: promoted {entry['value']!r} but the mined data says {mined!r}")
        checked += 1
    assert checked, f"{name}: promotes nothing"
    return checked


def _bare_numbers(node: Any, *, trail: str) -> Iterator[str]:
    """Every number in the document that is not the `value` of a sourced entry."""
    if isinstance(node, list):
        for index, item in enumerate(node):
            yield from _bare_numbers(item, trail=f"{trail}[{index}]")
        return
    if isinstance(node, bool):
        return
    if isinstance(node, (int, float)):
        yield trail
        return
    if not isinstance(node, dict):
        return
    if _is_entry(node):
        return
    for key, child in node.items():
        if key in _UNSOURCED_NUMBER_KEYS or key in _ANNOTATION_KEYS or key in _ENTRY_KEYS:
            continue
        yield from _bare_numbers(child, trail=f"{trail}.{key}")


def assert_no_unsourced_number(doc: Any, *, name: str) -> None:
    """Refuse a number that is not a promoted measurement."""
    loose = list(_bare_numbers(doc, trail=name))
    assert not loose, (
        f"{name}: {len(loose)} number(s) outside a sourced entry: {loose[:8]} -- "
        f"every number in a promoted grammar is the `value` of an entry with a `source`")


# --------------------------------------------------------------------- the promoted files


def check_the_grammar_directory_holds_the_three_promoted_files() -> None:
    """S0 promotes the walk, the line and the style; R10's S1 adds the form, beside the readme."""
    assert _GRAMMAR_DIR.is_dir(), f"{_GRAMMAR_DIR}: the promoted grammar directory is missing"
    assert (_GRAMMAR_DIR / "_readme.md").is_file(), "the grammar directory needs its _readme.md"
    for name in _CORE_FILES:
        assert name in _GRAMMAR_FILES, f"{name}: not promoted into {_GRAMMAR_DIR}"
    assert _GRAMMAR_PATHS.get(_HARMONY_FILE) == _HARMONY_DIR / _HARMONY_FILE, (
        f"the shared harmony {_HARMONY_FILE} must be checked here, from {_HARMONY_DIR} (cello_prelude_passage.md "
        f"S5.3): a move that drops it from the gate stops checking the one grammar both preludes walk on")


@pytest.mark.parametrize("name", _GRAMMAR_FILES)
def check_every_promoted_number_reproduces_its_mined_source(name: str) -> None:
    """R7 itself: open the mined file each entry names and assert the promoted value is its leaf.

    A file must promote something. How MUCH is not a count this test can know -- a companion split off
    at M007 may be small (walk_free.yaml carries 11 entries) -- and the failure a count once stood in
    for, an entry whose `value`/`source` keys were mistyped so it silently stopped being checked, is
    caught exactly by `check_no_number_escapes_a_sourced_entry`: its numbers are left bare."""
    checked = verify_document(_load_yaml(_GRAMMAR_PATHS[name]), name=name)
    assert checked >= 1, f"{name}: promotes no entry at all"


def check_no_promoted_file_outgrows_its_navigable_size() -> None:
    """M007: a data file splits into companions past ~200 lines rather than growing without end."""
    for name in _GRAMMAR_FILES:
        lines = len((_GRAMMAR_PATHS[name]).read_text(encoding="utf-8").splitlines())
        assert lines <= _M007_LINES, f"{name}: {lines} lines -- split it (M007, ~200)"


@pytest.mark.parametrize("name", _GRAMMAR_FILES)
def check_no_number_escapes_a_sourced_entry(name: str) -> None:
    """A number that is not promoted from the corpus is an authored constant; refuse it."""
    assert_no_unsourced_number(_load_yaml(_GRAMMAR_PATHS[name]), name=name)


@pytest.mark.parametrize("name", _GRAMMAR_FILES)
def check_every_entry_says_which_preludes_it_came_from(name: str) -> None:
    """R5 builds the major models first, so a pooled number must announce that it carries 1008."""
    doc = _load_yaml(_GRAMMAR_PATHS[name])
    for trail, _entry, _base, preludes in _entries(doc, trail=name, base=None, preludes=None):
        assert isinstance(preludes, list) and preludes, f"{trail}: `preludes` is not a list"
        for work in preludes:
            assert work in _ATTESTABLE, f"{trail}: '{work}' is outside the mined family"


def _cited_mines() -> set[str]:
    """Every mined file the promoted grammar reads."""
    cited: set[str] = set()
    for name in _GRAMMAR_FILES:
        doc = _load_yaml(_GRAMMAR_PATHS[name])
        for trail, entry, base, _preludes in _entries(doc, trail=name, base=None, preludes=None):
            paths = [entry["source"]] if "source" in entry else entry["sources"]
            cited.update(str(_full_path(path, base, where=trail)[0]) for path in paths)
    return cited


def check_the_promoted_sources_only_name_mined_cello_prelude_files() -> None:
    """Promotion reads the mined slice and nothing else -- no engine data, no second corpus."""
    available = {p.name for p in _MINED_DIR.glob("*" + _MINED_SUFFIX)}
    missing = sorted(_cited_mines() - available)
    assert not missing, f"the grammar cites {missing}, not in {_MINED_DIR}"


def check_every_cited_mine_carries_the_promoted_corpus_stamp() -> None:
    """One corpus generation behind the whole grammar -- a mixed promotion is not a measurement."""
    stamp = _load_yaml(_GRAMMAR_DIR / "walk.yaml")["corpus"]["stamp"]["value"]
    for name in sorted(_cited_mines()):
        mined = _load_yaml(_MINED_DIR / name)["meta"]["corpus"]
        assert _same(stamp, mined), (
            f"{name}: mined from {mined}, but the grammar is promoted from {stamp}")


# ------------------------------------------------------- the fixtures the gate must reject

_A_REAL_PATH: list[Any] = ["census.yaml", "family", "hand_spans"]
_A_REAL_VALUE: int = 176


def _fixture(entry: dict[str, Any]) -> dict[str, Any]:
    """A one-entry grammar document shaped exactly like a promoted file."""
    return {"schema_version": 1, "chord_members": {"preludes": ["BWV 1007"], "family": entry}}


def check_a_source_path_that_does_not_exist_is_refused() -> None:
    """The re-mine case: the key the grammar cites is gone, so the citation must fail loudly."""
    doc = _fixture({"value": _A_REAL_VALUE,
                    "source": ["census.yaml", "family", "hand_spans_renamed"]})
    with pytest.raises(AssertionError, match="does not exist"):
        verify_document(doc, name="fixture.yaml")


def check_a_source_naming_a_file_that_does_not_exist_is_refused() -> None:
    """A mined file that is not there is not a miss either."""
    doc = _fixture({"value": _A_REAL_VALUE, "source": ["no_such_mine.yaml", "family"]})
    with pytest.raises(AssertionError, match="expected a YAML file here"):
        verify_document(doc, name="fixture.yaml")


def check_a_value_that_disagrees_with_its_source_is_refused() -> None:
    """The hand-copy case: the path resolves, the number does not match."""
    doc = _fixture({"value": _A_REAL_VALUE - 1, "source": _A_REAL_PATH})
    with pytest.raises(AssertionError, match="the mined data says 176"):
        verify_document(doc, name="fixture.yaml")


def check_a_rounded_value_is_refused() -> None:
    """Rounding is a disagreement: the mined file's own precision is the stated precision."""
    doc = _fixture({"value": 0.86,
                    "source": ["census.yaml", "family", "member_share_weighted", "root"]})
    with pytest.raises(AssertionError, match="the mined data says 0.864"):
        verify_document(doc, name="fixture.yaml")


def check_a_promoted_value_with_no_source_is_refused() -> None:
    """An authored number beside the measured ones is the failure R7 exists to prevent."""
    doc = _fixture({"value": _A_REAL_VALUE})
    with pytest.raises(AssertionError, match="no `source`"):
        verify_document(doc, name="fixture.yaml")


def check_an_entry_with_no_preludes_is_refused() -> None:
    """A number whose population is unstated cannot be read under R5."""
    doc = {"schema_version": 1, "chord_members": {
        "family": {"value": _A_REAL_VALUE, "source": _A_REAL_PATH}}}
    with pytest.raises(AssertionError, match="no `preludes`"):
        verify_document(doc, name="fixture.yaml")


def check_a_sum_that_disagrees_with_its_leaves_is_refused() -> None:
    """`combine: sum` is checked against the leaves, not trusted."""
    top = ["style.yaml", "preludes", "BWV 1007", "open_strings", "by_pitch_class_and_role"]
    doc = _fixture({"value": 99, "combine": "sum",
                    "sources": [top + ["C2", "class_by_role", "top"],
                                top + ["G2", "class_by_role", "top"]]})
    with pytest.raises(AssertionError, match="the mined data says 30"):
        verify_document(doc, name="fixture.yaml")


def check_a_relative_source_with_no_base_is_refused() -> None:
    """A `source_base` typo must not silently read the wrong mined file."""
    doc = _fixture({"value": _A_REAL_VALUE, "source": ["family", "hand_spans"]})
    with pytest.raises(AssertionError, match="no `source_base` is in scope"):
        verify_document(doc, name="fixture.yaml")


def check_a_bare_number_outside_an_entry_is_refused() -> None:
    """The unsourced-number scan: a note or a structural key may not carry a measurement."""
    doc = _fixture({"value": _A_REAL_VALUE, "source": _A_REAL_PATH})
    doc["chord_members"]["spans_i_remember"] = 176
    with pytest.raises(AssertionError, match="outside a sourced entry"):
        assert_no_unsourced_number(doc, name="fixture.yaml")


def check_a_source_base_is_inherited_by_a_relative_entry() -> None:
    """The positive control for the base rule: the same number, cited relatively, passes."""
    doc = {"schema_version": 1, "chord_members": {
        "preludes": ["BWV 1007", "BWV 1008", "BWV 1009"],
        "source_base": ["census.yaml", "family"],
        "hand_spans": {"value": _A_REAL_VALUE, "source": ["hand_spans"]}}}
    assert verify_document(doc, name="fixture.yaml") == 1
