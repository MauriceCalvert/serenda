"""Segment assembly: ProgramFit + home key -> the movement's Segment lists.

`expand_entries` interprets data/grammars/ritornello/program.yaml's ordered entries
under a fit: recipe-name substitution ($field), key-symbol resolution
(ritornello/key_stations.py), the built-in `foreach: rungs` construct, and the
SegmentParams bindings. `build_segments` composes each spec's skeleton and
freezes the Segments -- pure planner code (A005): the only draws here are the
per-segment cell variants from the injected content_rng. The da capo is NOT
assembled -- RitornelloPlan replays the A segments (bwv1054_genre.md S4).
"""

from dataclasses import dataclass
from fractions import Fraction

from grammar.key_resolver import resolve_key
from grammar.plan_types import ProgramFit, Segment, SegmentParams
from grammar.program_loader import load_program
from grammar.program_types import Entry, ProgramTable
from grammar.skeleton_lang import compose, load_skeletons
from rng import RngSource

_CELL_VARIANTS: int = 4


@dataclass(frozen=True)
class SegmentSpec:
    """One expanded entry: everything but the placement and the rng draws."""

    kind: str
    recipe: str
    local_key: str
    params: tuple[tuple[str, int], ...]


def expand_entries(
    *, fit: ProgramFit, home_key: str,
) -> tuple[tuple[SegmentSpec, ...], tuple[SegmentSpec, ...]]:
    """(a_specs, b_specs) in program order under the fit."""
    table: ProgramTable = load_program()
    bound: dict[str, int] = dict(fit.values) | {table.rung_field: fit.rung_step}
    a: tuple[SegmentSpec, ...] = tuple(
        s for e in table.a_entries
        for s in _expand(entry=e, bound=bound, home_key=home_key, table=table)
    )
    b: tuple[SegmentSpec, ...] = tuple(
        s for e in table.b_entries
        for s in _expand(entry=e, bound=bound, home_key=home_key, table=table)
    )
    return a, b


def _expand(*, entry: Entry, bound: dict[str, int], home_key: str,
            table: ProgramTable) -> tuple[SegmentSpec, ...]:
    params: tuple[tuple[str, int], ...] = tuple(
        (k, bound[v[1:]] if isinstance(v, str) else int(v))
        for k, v in entry.params
    )
    if entry.foreach is None:
        recipe: str = _substituted(template=entry.recipe or "", bound=bound)
        key: str = resolve_key(symbol=entry.key_symbol or "",
                               home_key=home_key)
        return (SegmentSpec(kind=entry.kind, recipe=recipe, local_key=key,
                            params=params),)
    return _rung_specs(entry=entry, bound=bound, home_key=home_key,
                       table=table, params=params)


def _rung_specs(*, entry: Entry, bound: dict[str, int], home_key: str,
                table: ProgramTable,
                params: tuple[tuple[str, int], ...]) -> tuple[SegmentSpec, ...]:
    ladders: dict[int, tuple[str, ...]] = dict(table.ladders)
    step: int = bound[table.rung_field]
    assert step in ladders, (
        f"rung step {step} has no ladder; known: {sorted(ladders)} "
        f"(data/grammars/ritornello/program.yaml)"
    )
    named: dict[str, str] = dict(entry.rung_recipes)
    out: list[SegmentSpec] = []
    for i, symbol in enumerate(ladders[step]):
        key: str = resolve_key(symbol=symbol, home_key=home_key)
        slot: str = "launch" if i == 0 else (
            "minor" if key.endswith("m") else "major")
        out.append(SegmentSpec(kind=entry.kind, recipe=named[slot],
                               local_key=key, params=params))
    return tuple(out)


def _substituted(*, template: str, bound: dict[str, int]) -> str:
    head, sep, field = template.partition("$")
    if not sep:
        return template
    assert field in bound, (
        f"recipe template {template!r}: unknown fit field {field!r}; known: "
        f"{sorted(bound)}"
    )
    return f"{head}{bound[field]}"


def spec_bars(*, spec: SegmentSpec) -> int:
    """The spec's bar count, derived from its composed skeleton's span sum.

    `sum == bars * bar_length` (E2), where the bar length is the skeleton file's own -- it
    was `sum.denominator == 1`, which is "whole bars" only in 4/4 and is why the skeleton
    layer could not express a 3/4 sarabande or a 6/8 gigue. Ritornello declares no
    bar_length and gets 1, so the arithmetic and the bytes are unchanged.
    """
    total: Fraction = sum(
        (c.span for c in compose(recipe=spec.recipe, bindings=spec.params)),
        Fraction(0),
    )
    bars: Fraction = total / load_skeletons().bar_length
    assert bars.denominator == 1, (
        f"{spec.kind}/{spec.recipe}: harmony spans {total} whole notes, which is {bars} "
        f"bars at bar_length {load_skeletons().bar_length} -- not whole bars"
    )
    return int(bars)


def build_segments(
    *, fit: ProgramFit, home_key: str, content_rng: RngSource,
    idiom: str | None = None,
) -> tuple[tuple[Segment, ...], tuple[Segment, ...]]:
    """(a_segments, b_segments), consecutively placed from bar 1."""
    a_specs, b_specs = expand_entries(fit=fit, home_key=home_key)
    segments: list[list[Segment]] = [[], []]
    bar: int = 1
    for part, specs in ((0, a_specs), (1, b_specs)):
        for spec in specs:
            drawn = SegmentParams(
                **dict(spec.params),
                cell_variant=content_rng.randrange(_CELL_VARIANTS),
                scalar_bias=idiom == "scalar",
            )
            seg = Segment(
                kind=spec.kind, recipe=spec.recipe, start_bar=bar,
                bars=spec_bars(spec=spec), local_key=spec.local_key,
                harmony=compose(recipe=spec.recipe, bindings=spec.params),
                params=drawn,
            )
            segments[part].append(seg)
            bar += seg.bars
    return tuple(segments[0]), tuple(segments[1])
