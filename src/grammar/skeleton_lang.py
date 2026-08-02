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
# Whole notes per bar, for a skeleton file that states none. ONE is 4/4, which every
# fragment in `data/grammars/ritornello/` fills and which the assert below used to hard-code
# as `denominator == 1` (E2: thread bar_length through the metre asserts). Defaulted rather
# than required so an existing grammar is byte-identical: `sum / 1` has the same denominator
# as `sum`. A 3/4 sarabande declares `bar_length: 3/4` and a 6/8 gigue `3/4` likewise, and
# the same fragments then have to fill THAT bar instead.
_DEFAULT_BAR_LENGTH: Fraction = Fraction(1)


@dataclass(frozen=True)
class Part:
    fragment: str
    repeat: int | None         # literal repeat (None when param-bound)
    repeat_param: str | None   # SegmentParams field naming the repeat


@dataclass(frozen=True)
class Recipe:
    kind: str
    parts: tuple[Part, ...]


@dataclass(frozen=True)
class Skeletons:
    """A parsed skeleton file: its fragments, its recipes, and the BAR it fills.

    `bar_length` is carried rather than assumed because the span checks are the only place
    the schema knows what a bar is (E2). It is a field on the parse and not a parameter
    threaded through every caller for the reason the corpus keeps `metre_authority` on the
    row: the value belongs to the data, and a caller that had to supply it could supply a
    different one than the file was written against.
    """
    fragments: dict[str, tuple[Chord, ...]]
    recipes: dict[str, Recipe]
    bar_length: Fraction


def parse_skeletons(*, data: object, source: str) -> Skeletons:
    """Parse + validate the whole skeleton file (testable on raw dicts)."""
    assert isinstance(data, dict) and {"fragments", "recipes"} <= set(data) <= {
        "fragments", "recipes", "bar_length"}, (
        f"{source}: top level must hold {{fragments, recipes}} and may hold bar_length; "
        f"got {sorted(data) if isinstance(data, dict) else type(data).__name__}"
    )
    bar_length: Fraction = _bar_length(raw=data.get("bar_length"), source=source)
    raw_frags, raw_recipes = data["fragments"], data["recipes"]
    assert isinstance(raw_frags, dict) and raw_frags, (
        f"{source}: fragments must be a non-empty mapping"
    )
    assert isinstance(raw_recipes, dict) and raw_recipes, (
        f"{source}: recipes must be a non-empty mapping"
    )
    fragments: dict[str, tuple[Chord, ...]] = {
        str(name): _fragment(name=str(name), raw=raw, source=source,
                             bar_length=bar_length)
        for name, raw in raw_frags.items()
    }
    recipes: dict[str, Recipe] = {
        str(name): _recipe(name=str(name), raw=raw, fragments=fragments,
                           source=source)
        for name, raw in raw_recipes.items()
    }
    return Skeletons(fragments=fragments, recipes=recipes, bar_length=bar_length)


def _bar_length(*, raw: object, source: str) -> Fraction:
    """Whole notes per bar, as a span string ("1", "3/4", "3/8"), or the 4/4 default.

    A NUMBER is refused as firmly as a malformed string: YAML would read `0.75` as a float
    and Fraction(0.75) is exact only by luck of binary representation -- `1/3` would not be,
    and a metre that is silently 0.3333333333333333 of a bar makes every span check fail in
    a way that reads as a data error rather than a type one.
    """
    if raw is None:
        return _DEFAULT_BAR_LENGTH
    assert isinstance(raw, str) and _SPAN_RE.match(raw), (
        f"{source}: bar_length must be a span STRING like '1' (4/4), '3/4' (3/4) or "
        f"'3/8' (6/8 felt in two), got {raw!r}"
    )
    return Fraction(raw)


def _fragment(*, name: str, raw: object, source: str,
              bar_length: Fraction) -> tuple[Chord, ...]:
    assert isinstance(raw, list) and raw, (
        f"{source}: fragment {name!r} must be a non-empty list of chord rows"
    )
    chords: tuple[Chord, ...] = tuple(
        _chord(name=name, row=row, source=source) for row in raw
    )
    total: Fraction = sum((c.span for c in chords), Fraction(0))
    assert (total / bar_length).denominator == 1, (
        f"{source}: fragment {name!r} spans sum to {total} whole notes, which is "
        f"{total / bar_length} bars at bar_length {bar_length} -- a fragment must fill "
        f"WHOLE bars; fix the spans or the file's bar_length"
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
def load_skeletons() -> Skeletons:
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
    skeletons: Skeletons = load_skeletons()
    fragments, recipes = skeletons.fragments, skeletons.recipes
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
    recipes = load_skeletons().recipes
    found: Recipe | None = recipes.get(recipe)
    return None if found is None else found.kind
