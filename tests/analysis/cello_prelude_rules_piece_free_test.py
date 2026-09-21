"""R10's valve: a RULE may not reach past itself to a named Bach piece.

`docs/Tier3_Design/cello_prelude_rules_layer.md` S2 states the contract -- study is free to be per
piece, rules are not, and composing reads only the rules. The mechanical half is here: no file in
`data/grammars/cello_prelude/` may carry a catalogue number where the composer could read one.

WHERE A PIECE MAY STILL BE NAMED, AND WHY THAT IS NOT A LOOPHOLE. `preludes:` is the population a
number was measured over, `source:` is the mined leaf it was copied from, and a `note:` is prose
for the reader. None of the three is reachable by the generator -- it draws from `value`, and it
cannot read English. What is forbidden is a piece as a mapping KEY or anywhere inside a `value`,
because that is a per-piece table the composer indexes: `line.yaml`'s `tiling: {BWV 1007: ...}` is
exactly the shape R10 retires.

THE LIST BELOW SHRINKS AND NEVER GROWS. Eight files were keyed by named piece when R10 was given,
and S4 and S5 are what clear them. Until then the rule cannot be asserted over the whole directory
without failing on work that has not happened yet, so those eight are named here -- and the test
fails BOTH ways: a new file that names a piece fails because it is not on the list, and a listed
file that has been cleaned fails until it is struck off. A baseline that can only get shorter is a
gate; one that can be extended is a comment.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

_ROOT: Path = Path(__file__).resolve().parents[2]
_GRAMMAR_DIR: Path = _ROOT / "data" / "grammars" / "cello_prelude"
_GRAMMAR_FILES: tuple[str, ...] = tuple(sorted(p.name for p in _GRAMMAR_DIR.glob("*.yaml")))

# A catalogue number of the solo-cello slice, with or without its catalogue, anywhere in the text.
_PIECE: re.Pattern[str] = re.compile(r"(?:bwv\s*)?10(?:0[6-9]|1[0-2])", re.IGNORECASE)
# Keys whose content is provenance or prose -- the population, the mined path, the reader's note.
# A generator draws from `value` and cannot read any of these, so a piece named here decides nothing.
_PROVENANCE_KEYS: frozenset[str] = frozenset(
    {"note", "preludes", "hand_read", "models_built_first", "source", "sources", "source_base",
     "basis"})
# Promoted before R10 and keyed by named piece. S4 (the three scalars) and S5 (the pooled surface)
# clear these; strike a file off the day it comes clean.
_PER_PIECE_STILL: frozenset[str] = frozenset({
    "line.yaml", "line_habits.yaml", "line_seam.yaml", "style.yaml", "style_open_strings.yaml",
    "walk.yaml", "walk_degrees.yaml", "walk_free.yaml"})


def _named_pieces(node: Any, *, trail: str, inside_a_value: bool) -> Iterator[str]:
    """Every place a piece is named where the composer could read it."""
    if isinstance(node, dict):
        for key, child in node.items():
            if isinstance(key, str) and _PIECE.search(key):
                yield f"{trail}: '{key}' is a mapping KEY"
            if not inside_a_value and key in _PROVENANCE_KEYS:
                continue
            yield from _named_pieces(child, trail=f"{trail}.{key}",
                                     inside_a_value=inside_a_value or key == "value")
        return
    if isinstance(node, list):
        for index, child in enumerate(node):
            yield from _named_pieces(child, trail=f"{trail}[{index}]",
                                     inside_a_value=inside_a_value)
        return
    if isinstance(node, str) and _PIECE.search(node):
        yield f"{trail}: '{node[:48]}'"


def _hits(name: str) -> list[str]:
    doc = yaml.safe_load((_GRAMMAR_DIR / name).read_text(encoding="utf-8"))
    return list(_named_pieces(doc, trail=name, inside_a_value=False))


@pytest.mark.parametrize("name", _GRAMMAR_FILES)
def check_a_rule_file_names_no_piece(name: str) -> None:
    """The valve itself, over every file R10 has already reached."""
    if name in _PER_PIECE_STILL:
        pytest.skip(f"{name} is on the pre-R10 per-piece list; S4/S5 clear it")
    hits = _hits(name)
    assert not hits, (
        f"{name} names a Bach piece where the composer can read it: {hits[:6]} -- a rule is drawn "
        f"from the family, and reaching for one piece is what R10 retires. State the population in "
        f"`preludes:` and the origin in `source:` instead")


@pytest.mark.parametrize("name", sorted(_PER_PIECE_STILL))
def check_the_per_piece_list_only_shrinks(name: str) -> None:
    """A file that has come clean must leave the list, or the baseline stops meaning anything."""
    assert name in _GRAMMAR_FILES, f"{name} is on the per-piece list but no longer exists -- strike it"
    assert _hits(name), (
        f"{name} no longer names a piece -- strike it from _PER_PIECE_STILL so the rule is enforced "
        f"on it from now on")


def check_the_form_rules_are_on_the_clean_side(name: str = "form.yaml") -> None:
    """R10's own promotion is the first thing the valve must hold for."""
    promoted = [f for f in _GRAMMAR_FILES if f.startswith("form")]
    assert name in promoted, "S1 promotes the FORM rules; they are missing"
    for form_file in promoted:
        assert form_file not in _PER_PIECE_STILL, f"{form_file} may never be exempted"
        assert not _hits(form_file)


def check_a_per_piece_table_is_caught(tmp_path: Path) -> None:
    """The fixture the rule must reject: a table the composer would index by catalogue number."""
    doctored = {"schema_version": 1, "preludes": ["BWV 1007"],
                "tiling": {"BWV 1007": {"value": 2, "source": ["form.yaml", "x"]}}}
    assert _named_pieces_of(doctored), "a piece as a mapping key must be caught"
    valued = {"schema_version": 1, "preludes": ["BWV 1007"],
              "share": {"value": {"1007": 0.8}, "source": ["form.yaml", "x"]}}
    assert _named_pieces_of(valued), "a piece inside a `value` must be caught"
    clean = {"schema_version": 1, "preludes": ["BWV 1007", "BWV 1009"],
             "note": "1007 takes a half bar and 1009 a beat",
             "span": {"value": [3, 5], "source": ["form.yaml", "bands", "x", "spec"]}}
    assert not _named_pieces_of(clean), (
        "`preludes`, `source` and a prose `note` are provenance, not a rule the composer can read")


def _named_pieces_of(doc: Any) -> list[str]:
    return list(_named_pieces(doc, trail="fixture", inside_a_value=False))
