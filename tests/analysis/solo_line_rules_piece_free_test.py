"""R10's valve: a RULE may not reach past itself to a named Bach piece.

`docs/Tier3_Design/cello_prelude_rules_layer.md` S2 states the contract, and it still binds the passage engine that
composes both preludes (`docs/Tier3_Design/cello_prelude_passage.md` S5.1) -- study is free to be per piece, rules
are not, and composing reads only the rules. The mechanical half is here: no rule file of a slice may carry a
catalogue number of that slice's own population where the composer could read one.

WHICH SLICES, AND WHICH NUMBERS. Every grammar slice that declares its population in a `_population.yaml`
(`docs/Tier3_Design/violin_prelude.md` S11.7): each prelude's own rule slice and the harmony both walk
(`bowed_prelude`). The numbers refused are the slice's own `population.catalogue`, so no mapping here is keyed by a
slice's name (M010). And the ROSTER reaches the valve through those declarations: every slice a `solo_line` genre
reads -- the one it plans from (`plan_models:`) and the one its walk follows (`walk_grammar:`) -- must declare one,
so a genre whose rules nobody holds to a population is refused, with the fixture that proves it can be.

WHERE A PIECE MAY STILL BE NAMED, AND WHY THAT IS NOT A LOOPHOLE. `preludes:` and `population:` are the
population a number was measured over, `source:` the mined leaf it was copied from, `witnesses:` the pieces
an authored rule stands on, `rulings:` and `clause:` the operator's rulings quoted, and a `note:` is prose for
the reader. None of these is reachable by the generator -- it draws from `value`, and it cannot read English.
What is forbidden is a piece as a mapping KEY or anywhere inside a `value`, because that is a per-piece table
the composer indexes: a `tiling: {BWV 1007: ...}` is exactly the shape R10 retires.

EVERY FILE IS HELD. The cello's promoted grammars were keyed by named piece when R10 was given, and a list that
could only shrink exempted them while the work cleared them; the last of them left with the weave
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5), the list emptied, and it went with its skip and its shrink check.
A new file that names a piece now fails, with nothing to exempt it.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

_ROOT: Path = Path(__file__).resolve().parents[2]
_GRAMMARS: Path = _ROOT / "data" / "grammars"
_POPULATION = "_population.yaml"
_SLICES: tuple[str, ...] = tuple(sorted(p.parent.name for p in _GRAMMARS.glob(f"*/{_POPULATION}")))
_FILES: tuple[tuple[str, str], ...] = tuple(
    (slice_name, p.name) for slice_name in _SLICES for p in sorted((_GRAMMARS / slice_name).glob("*.yaml")))

# Keys whose content is provenance or prose -- the population, the mined path, the witnesses, the rulings
# quoted, the reader's note. A generator draws from `value` and cannot read any of these.
_PROVENANCE_KEYS: frozenset[str] = frozenset(
    {"note", "preludes", "hand_read", "source", "sources", "source_base",
     "basis", "population", "witnesses", "rulings", "clause"})
# The FORM a slice's line is drawn on (the passage engine's frame, `docs/Tier3_Design/violin_prelude.md` S11.2).
_FRAME = "frame.yaml"


def _pattern(catalogue: list[str]) -> re.Pattern[str]:
    """A catalogue number of `catalogue`, with or without its catalogue, anywhere in the text."""
    numbers = [re.fullmatch(r"BWV (\d+)", entry) for entry in catalogue]
    assert catalogue and all(numbers), f"a population's catalogue lists 'BWV <number>' entries, got {catalogue}"
    return re.compile(r"(?:bwv\s*)?(?:" + "|".join(m.group(1) for m in numbers) + ")", re.IGNORECASE)


def _piece(slice_name: str) -> re.Pattern[str]:
    doc = yaml.safe_load((_GRAMMARS / slice_name / _POPULATION).read_text(encoding="utf-8"))
    return _pattern(doc["population"]["catalogue"])


def _named_pieces(node: Any, *, trail: str, inside_a_value: bool, piece: re.Pattern[str]) -> Iterator[str]:
    """Every place a piece is named where the composer could read it."""
    if isinstance(node, dict):
        for key, child in node.items():
            if isinstance(key, str) and piece.search(key):
                yield f"{trail}: '{key}' is a mapping KEY"
            if not inside_a_value and key in _PROVENANCE_KEYS:
                continue
            yield from _named_pieces(child, trail=f"{trail}.{key}",
                                     inside_a_value=inside_a_value or key == "value", piece=piece)
        return
    if isinstance(node, list):
        for index, child in enumerate(node):
            yield from _named_pieces(child, trail=f"{trail}[{index}]",
                                     inside_a_value=inside_a_value, piece=piece)
        return
    if isinstance(node, str) and piece.search(node):
        yield f"{trail}: '{node[:48]}'"


def _hits(slice_name: str, name: str) -> list[str]:
    doc = yaml.safe_load((_GRAMMARS / slice_name / name).read_text(encoding="utf-8"))
    return list(_named_pieces(doc, trail=f"{slice_name}/{name}", inside_a_value=False, piece=_piece(slice_name)))


# The genre keys that name a grammar slice a solo line reads: its plan's, which every solo line has, and its
# walk's, which only an engine that walks the harmony reads (the passage engine refuses a genre without one; the
# ground-line engine derives its harmony from its own slice and names none).
_SLICE_KEYS: tuple[str, ...] = ("plan_models", "walk_grammar")
_PLAN_KEY = "plan_models"


def _read_slices(genres: list[Any]) -> set[str]:
    """Every grammar slice the roster's `solo_line` genres read. A genre that omits its plan slice reads as 'None',
    which no slice declares; a walk slice counts where a genre names one."""
    return {str(g.get(key)) for g in genres if isinstance(g, dict) and g.get("form") == "solo_line"
            for key in _SLICE_KEYS if key == _PLAN_KEY or key in g}


def _undeclared(genres: list[Any], declared: set[str]) -> list[str]:
    """The slices a solo line reads that declare no population -- the valve cannot reach them."""
    return sorted(_read_slices(genres) - declared)


def check_every_solo_line_genre_declares_its_population() -> None:
    """The roster's solo lines are the slices this valve must reach."""
    genres = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted((_ROOT / "data" / "genres").glob("*.yaml"))]
    assert _read_slices(genres), "no genre on the roster is a solo line: the valve reaches nothing"
    missing = _undeclared(genres, set(_SLICES))
    assert not missing, (
        f"every slice a solo_line genre reads (its {' and '.join(_SLICE_KEYS)}) declares its population in "
        f"{_POPULATION}: {missing} do not, so no rule of theirs is held to a population")


def check_a_genre_reading_an_undeclared_slice_is_caught() -> None:
    """The fixture the roster check must reject: a solo line planning from, or walking on, a slice that declares
    no population. A genre on another Form reads no slice here and is not asked."""
    declared = {"declared_slice"}
    plans = {"form": "solo_line", "plan_models": "undeclared_slice", "walk_grammar": "declared_slice"}
    walks = {"form": "solo_line", "plan_models": "declared_slice", "walk_grammar": "undeclared_slice"}
    assert _undeclared([plans], declared) == ["undeclared_slice"], "an undeclared plan slice must be caught"
    assert _undeclared([walks], declared) == ["undeclared_slice"], "an undeclared walk slice must be caught"
    planless = {"form": "solo_line", "walk_grammar": "declared_slice"}
    assert _undeclared([planless], declared) == ["None"], "a solo line naming no plan slice must be caught"
    walkless = {"form": "solo_line", "plan_models": "declared_slice"}
    assert _undeclared([walkless], declared) == [], "a solo line that walks no harmony names no walk slice"
    other = {"form": "imitative", "plan_models": "undeclared_slice", "walk_grammar": "undeclared_slice"}
    assert _undeclared([other, None], declared) == [], "only a solo line's slices are the valve's"


@pytest.mark.parametrize("slice_name, name", _FILES)
def check_a_rule_file_names_no_piece(slice_name: str, name: str) -> None:
    """The valve itself, over every rule file of every declared slice."""
    hits = _hits(slice_name, name)
    assert not hits, (
        f"{slice_name}/{name} names a Bach piece where the composer can read it: {hits[:6]} -- a rule is drawn "
        f"from the family, and reaching for one piece is what R10 retires. State the population in "
        f"`preludes:` and the origin in `source:` (or the witnesses in `witnesses:`) instead")


def check_the_form_rules_are_on_the_clean_side() -> None:
    """Every slice's FORM rules -- its `frame.yaml`, the plan a piece is drawn on -- are the first thing the valve
    must hold for: a frame that named a piece would lay that piece's plan."""
    frames = [(s, n) for s, n in _FILES if n == _FRAME]
    assert frames, f"no declared slice holds a {_FRAME}: the form rules the valve must hold are missing"
    for slice_name, name in frames:
        assert not _hits(slice_name, name), f"{slice_name}/{name} names a piece: {_hits(slice_name, name)[:6]}"


def check_a_per_piece_table_is_caught(tmp_path: Path) -> None:
    """The fixture the rule must reject: a table the composer would index by catalogue number."""
    doctored = {"schema_version": 1, "preludes": ["BWV 1007"],
                "tiling": {"BWV 1007": {"value": 2, "source": ["census.yaml", "x"]}}}
    assert _named_pieces_of(doctored), "a piece as a mapping key must be caught"
    valued = {"schema_version": 1, "preludes": ["BWV 1007"],
              "share": {"value": {"1007": 0.8}, "source": ["census.yaml", "x"]}}
    assert _named_pieces_of(valued), "a piece inside a `value` must be caught"
    authored = {"schema_version": 1, "lengths": {"value": {"pin_length": "1007/1 32-36"},
                                                 "door": "provisional", "ruled": "Q15"}}
    assert _named_pieces_of(authored), "a witness written into a `value` must be caught"
    clean = {"schema_version": 1, "preludes": ["BWV 1007", "BWV 1009"],
             "note": "1007 takes a half bar and 1009 a beat",
             "span": {"value": [3, 5], "source": ["census.yaml", "bands", "x", "spec"]},
             "pin": {"value": 5, "witnesses": ["BWV 1006/1 bars 13-28"], "door": "provisional", "ruled": "Q15"},
             "rulings": {"Q4": {"date": "2026-09-23", "ruling": "the class 1006/1 and 1009/1 share"}}}
    assert not _named_pieces_of(clean), (
        "`preludes`, `source`, `witnesses`, `rulings` and a prose `note` are provenance, not a rule the "
        "composer can read")


def _named_pieces_of(doc: Any) -> list[str]:
    piece = _pattern([f"BWV {n}" for n in range(1001, 1013)])
    return list(_named_pieces(doc, trail="fixture", inside_a_value=False, piece=piece))
