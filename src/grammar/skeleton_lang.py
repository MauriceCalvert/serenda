"""Harmonic-skeleton composer: data/grammars/ritornello/skeletons.yaml -> Chord rows.

Fragments are named chord-row lists [degree, quality, span] (+ optional
trailing "raised"); recipes compose fragments per segment kind with the
deliberately dumb part language -- a fragment name or {part, repeat: N |
$param} -- nothing else. Defensive parse: faulty YAML throws naming the file,
the fragment/recipe, and the fix; every fragment must fill whole bars (E007
fixtures in tests/ritornello_tables_test.py).
"""

import re
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path

import yaml

from grammar.plan_types import CHORD_QUALITIES, Chord

_SKELETONS_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "ritornello"
    / "skeletons.yaml"
)
_SPAN_RE: re.Pattern = re.compile(r"^[1-9]\d*(/[1-9]\d*)?$")
_RAISED_MARK: str = "raised"


@dataclass(frozen=True)
class Part:
    fragment: str
    repeat: int | None         # literal repeat (None when param-bound)
    repeat_param: str | None   # SegmentParams field naming the repeat


@dataclass(frozen=True)
class Recipe:
    kind: str
    parts: tuple[Part, ...]


def parse_skeletons(
    *, data: object, source: str,
) -> tuple[dict[str, tuple[Chord, ...]], dict[str, Recipe]]:
    """Parse + validate the whole skeleton file (testable on raw dicts)."""
    assert isinstance(data, dict) and set(data) == {"fragments", "recipes"}, (
        f"{source}: top level must be exactly {{fragments, recipes}}"
    )
    raw_frags, raw_recipes = data["fragments"], data["recipes"]
    assert isinstance(raw_frags, dict) and raw_frags, (
        f"{source}: fragments must be a non-empty mapping"
    )
    assert isinstance(raw_recipes, dict) and raw_recipes, (
        f"{source}: recipes must be a non-empty mapping"
    )
    fragments: dict[str, tuple[Chord, ...]] = {
        str(name): _fragment(name=str(name), raw=raw, source=source)
        for name, raw in raw_frags.items()
    }
    recipes: dict[str, Recipe] = {
        str(name): _recipe(name=str(name), raw=raw, fragments=fragments,
                           source=source)
        for name, raw in raw_recipes.items()
    }
    return fragments, recipes


def _fragment(*, name: str, raw: object, source: str) -> tuple[Chord, ...]:
    assert isinstance(raw, list) and raw, (
        f"{source}: fragment {name!r} must be a non-empty list of chord rows"
    )
    chords: tuple[Chord, ...] = tuple(
        _chord(name=name, row=row, source=source) for row in raw
    )
    total: Fraction = sum((c.span for c in chords), Fraction(0))
    assert total.denominator == 1, (
        f"{source}: fragment {name!r} spans sum to {total} whole notes -- "
        f"fragments must fill whole 4/4 bars; fix the spans"
    )
    return chords


def _chord(*, name: str, row: object, source: str) -> Chord:
    where: str = f"{source}: fragment {name!r}"
    assert isinstance(row, list) and len(row) in (3, 4), (
        f"{where}: chord row {row!r} must be [degree, quality, span] with an "
        f"optional trailing {_RAISED_MARK!r}"
    )
    degree, quality, span = row[0], row[1], row[2]
    assert isinstance(degree, int) and 1 <= degree <= 7, (
        f"{where}: degree {degree!r} outside [1, 7]"
    )
    assert quality in CHORD_QUALITIES, (
        f"{where}: quality {quality!r} not in {sorted(CHORD_QUALITIES)}"
    )
    assert isinstance(span, str) and _SPAN_RE.match(span), (
        f"{where}: span {span!r} must be a whole-note fraction string like "
        f"'1', '1/2', '3/4'"
    )
    assert len(row) == 3 or row[3] == _RAISED_MARK, (
        f"{where}: 4th row element must be {_RAISED_MARK!r}, got {row[3]!r}"
    )
    return Chord(degree=degree, quality=str(quality), span=Fraction(span),
                 raised_root=len(row) == 4)


def _recipe(*, name: str, raw: object, fragments: dict[str, tuple[Chord, ...]],
            source: str) -> Recipe:
    assert isinstance(raw, dict) and set(raw) == {"kind", "parts"}, (
        f"{source}: recipe {name!r} must be exactly {{kind, parts}}"
    )
    assert isinstance(raw["parts"], list) and raw["parts"], (
        f"{source}: recipe {name!r}: parts must be a non-empty list"
    )
    parts: tuple[Part, ...] = tuple(
        _part(recipe=name, raw=p, fragments=fragments, source=source)
        for p in raw["parts"]
    )
    return Recipe(kind=str(raw["kind"]), parts=parts)


def _part(*, recipe: str, raw: object, fragments: dict[str, tuple[Chord, ...]],
          source: str) -> Part:
    where: str = f"{source}: recipe {recipe!r}"
    if isinstance(raw, str):
        assert raw in fragments, (
            f"{where}: unknown fragment {raw!r}; known: {sorted(fragments)}"
        )
        return Part(fragment=raw, repeat=1, repeat_param=None)
    assert isinstance(raw, dict) and set(raw) == {"part", "repeat"}, (
        f"{where}: a part is a fragment name or {{part, repeat}}, got {raw!r}"
    )
    fragment: str = str(raw["part"])
    assert fragment in fragments, (
        f"{where}: unknown fragment {fragment!r}; known: {sorted(fragments)}"
    )
    repeat: object = raw["repeat"]
    if isinstance(repeat, str):
        assert repeat.startswith("$") and len(repeat) > 1, (
            f"{where}: repeat {repeat!r} must be a positive int or a "
            f"$-prefixed SegmentParams field"
        )
        return Part(fragment=fragment, repeat=None, repeat_param=repeat[1:])
    assert isinstance(repeat, int) and repeat >= 1, (
        f"{where}: literal repeat must be >= 1, got {repeat!r}"
    )
    return Part(fragment=fragment, repeat=repeat, repeat_param=None)


@cache
def load_skeletons() -> tuple[dict[str, tuple[Chord, ...]], dict[str, Recipe]]:
    assert _SKELETONS_PATH.exists(), (
        f"ritornello skeletons not found: {_SKELETONS_PATH}"
    )
    with _SKELETONS_PATH.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    return parse_skeletons(data=data, source=_SKELETONS_PATH.name)


@cache
def compose(*, recipe: str,
            bindings: tuple[tuple[str, int], ...]) -> tuple[Chord, ...]:
    """The recipe's full chord row under the given param bindings."""
    fragments, recipes = load_skeletons()
    found: Recipe | None = recipes.get(recipe)
    assert found is not None, (
        f"unknown skeleton recipe {recipe!r}; known: {sorted(recipes)} "
        f"(data/grammars/ritornello/skeletons.yaml)"
    )
    bound: dict[str, int] = dict(bindings)
    out: list[Chord] = []
    for part in found.parts:
        count: int = part.repeat if part.repeat is not None else _repeat_of(
            recipe=recipe, param=part.repeat_param, bound=bound,
        )
        out.extend(fragments[part.fragment] * count)
    return tuple(out)


def _repeat_of(*, recipe: str, param: str | None, bound: dict[str, int]) -> int:
    assert param is not None and param in bound, (
        f"skeleton recipe {recipe!r} needs ${param} but the program entry "
        f"binds only {sorted(bound)}; add it to the entry's params in "
        f"data/grammars/ritornello/program.yaml"
    )
    count: int = bound[param]
    assert count >= 0, f"recipe {recipe!r}: ${param} repeat {count} is negative"
    return count


def recipe_kind(*, recipe: str) -> str | None:
    """The recipe's declared segment kind (None when the recipe is unknown)."""
    _fragments, recipes = load_skeletons()
    found: Recipe | None = recipes.get(recipe)
    return None if found is None else found.kind
