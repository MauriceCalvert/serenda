"""The per-metre fold of the grip facts into the `grip_plan.yaml` table the grip planner's loader reads
(docs/Tier3_Design/scarlatti_grips/design.md S6.3; scarlatti_genre.md S2.8). Split from `analysis.keyboard_grips`
(M008); the chain and the rows are `analysis.keyboard_grips_chain`'s.

Per hand, over a metre's movements -- every count pooled over all of them; only the ROWS are filtered by R3:

- `rows` and `rows_excluded` (`keyboard_grips_chain.row`), the rows sorted and anonymous (R10: no K number).
- `subsets`: per eligible-onset SIGNATURE (`common.grip_eligibility.table_key`), how many observable grip bars
  chorded each set of positions in it; every signature of a bar with an eligible onset is listed, `{}` when never
  chorded, so every figure-plan cell has an entry (the loader's coverage) and an empty one keeps its bars off the chain.
- upper `restate`: grip bars whose next notated bar is a chain bar restating them (`analysis.keyboard_texture`'s
  classify), and how many of those kept the gripped positions; `class_kept`: grips whose class is their passage's;
  `interval_by_role`: the dyad grips by the line's role and the interval below it.
- lower `class_kept`: pairs of consecutive eligible grips, and how many kept the class; `shape_by_band`: the grips by
  the bass's band (`edges`) and their shape. Appended by G3d.2 (design_g3d2.md S2.2, S3.4, S4.2; after
  `shape_by_band`, so no earlier line moves): `shape_by_role_band`, the same grips by the bass's role in the expert
  label too (summed over roles it is `shape_by_band`); `class_keep`, per class the consecutive built-shape grip pairs
  from it (`n`), how many kept it (`kept`) and the pairs into it (`into`); `rows_longest` and `rows_restrike`, aligned
  with `rows`, each row's longest passage and its [bars striking >= 2 grips, those on one bass]
  (`keyboard_grips_chain.longest`, `restrikes`).
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from analysis.keyboard_grips import GripBar, HandGrips
from analysis.keyboard_grips_chain import PASSAGE_CLASSES, chain, longest, passage_class, passages, restrikes, row
from common.grip_classes import BAND_EDGES, BANDS, LOWER_SHAPES, OTHER, ROLES, UPPER_INTERVALS, lower_class
from analysis.keyboard_texture import RESTATED, classify
from common.grip_eligibility import cell_signature, table_key

_EXCLUSIONS: dict[bool, tuple[str, ...]] = {True: ("near_chordless", "unobserved_stay", "no_built_class"),
                                            False: ("near_chordless", "unobserved_stay")}


def _subsets(hands: list[HandGrips]) -> dict[tuple[Fraction, ...], Counter[tuple[int, ...]]]:
    out: dict[tuple[Fraction, ...], Counter[tuple[int, ...]]] = {}
    for b in (b for hand in hands for b in hand.bars):
        out.setdefault(b.signature, Counter())[b.gripped] += bool(b.observable and b.gripped)
    return {s: +c for s, c in out.items()}


def _restated(hand: HandGrips, chorded: set[tuple[Fraction, ...]]) -> list[tuple[GripBar, GripBar]]:
    """(grip bar, the chain bar after it) where the second restates the first."""
    on: dict[int, GripBar] = {b.bar: b for b in chain(hand, chorded)}
    return [(on[b.bar - 1], b) for b in on.values()
            if b.bar - 1 in on and on[b.bar - 1].gripped and len(b.line) > 1 and len(on[b.bar - 1].line) > 1
            and classify(prev=on[b.bar - 1].line, cur=b.line) in RESTATED]


def _upper(hands: list[HandGrips], chorded: set[tuple[Fraction, ...]]) -> dict[str, object]:
    pairs: list[tuple[GripBar, GripBar]] = [p for hand in hands for p in _restated(hand, chorded)]
    votes: list[bool] = [(c if c in PASSAGE_CLASSES else OTHER) == passage_class(run)
                         for hand in hands for run in passages(chain(hand, chorded)) for b in run for c in b.classes]
    roles: Counter[tuple[str, str]] = Counter(c for hand in hands for c in hand.contexts)
    return {"restate": {"n": len(pairs), "kept": sum(a.gripped == b.gripped for a, b in pairs)},
            "class_kept": {"n": len(votes), "kept": sum(votes)},
            "interval_by_role": {r: {i: roles[(r, i)] for i in UPPER_INTERVALS} for r in ROLES}}


def _lower(hands: list[HandGrips]) -> dict[str, object]:
    pairs: list[bool] = [k for hand in hands for k in hand.class_pairs]
    shapes: Counter[tuple[str, str]] = Counter(c for hand in hands for c in hand.contexts)
    by_role: Counter[tuple[str, str, str]] = Counter((r, *c) for hand in hands for r, c in zip(hand.roles,
                                                                                                hand.contexts))
    built: list[tuple[str, str]] = [p for hand in hands for p in hand.built_pairs]
    return {"class_kept": {"n": len(pairs), "kept": sum(pairs)},
            "shape_by_band": {"edges": list(BAND_EDGES),
                              **{b: {s: shapes[(b, s)] for s in LOWER_SHAPES} for b in BANDS}},
            "shape_by_role_band": {r: {b: {s: by_role[(r, b, s)] for s in LOWER_SHAPES} for b in BANDS}
                                   for r in ROLES},
            "class_keep": {c: {"n": sum(a == c for a, _b in built), "kept": sum(a == b == c for a, b in built),
                               "into": sum(b == c for _a, b in built)}
                           for c in dict.fromkeys(lower_class(s) for s in LOWER_SHAPES)}}


def _lower_rows(rows: list[tuple[list[int], HandGrips]], chorded: set[tuple[Fraction, ...]]) -> dict[str, object]:
    """Each kept row's longest passage and re-strikes, in the order of the sorted `rows` (rows are distinct)."""
    assert len({tuple(r) for r, _h in rows}) == len(rows), "two movements share a row: the alignment would be ambiguous"
    ordered: list[HandGrips] = [h for _r, h in sorted(rows, key=lambda rh: rh[0])]
    return {"rows_longest": [longest(h, chorded) for h in ordered],
            "rows_restrike": [list(restrikes(h, chorded)) for h in ordered]}


def _hand(hands: list[HandGrips], *, upper: bool) -> dict[str, object]:
    subsets: dict[tuple[Fraction, ...], Counter[tuple[int, ...]]] = _subsets(hands)
    chorded: set[tuple[Fraction, ...]] = {s for s, c in subsets.items() if c}
    found: list[tuple[list[int] | None, str]] = [row(h, chorded, upper=upper) for h in hands]
    kept: list[tuple[list[int], HandGrips]] = [(r, h) for (r, _why), h in zip(found, hands) if r is not None]
    return {"rows": sorted(r for r, _h in kept),
            "rows_excluded": {k: sum(why == k for _r, why in found) for k in _EXCLUSIONS[upper]},
            "subsets": {table_key(s): {table_key(g): n for g, n in sorted(c.items())}
                        for s, c in sorted(subsets.items())},
            **(_upper(hands, chorded) if upper else {**_lower(hands), **_lower_rows(kept, chorded)})}


def grip_table(movements: list[tuple[HandGrips, HandGrips]], *, grid: Fraction, shortest: Fraction,
               ) -> dict[str, object]:
    """One metre's grip table: its movement count, the eligibility it was mined with, and each hand's facts."""
    assert movements, "no movement in this metre: nothing to mine"
    return {"movements": len(movements), "eligible": {"grid": str(grid), "shortest": str(shortest)},
            "upper": _hand([u for u, _l in movements], upper=True),
            "lower": _hand([lo for _u, lo in movements], upper=False)}


def assert_covers(grips: dict, figures: dict, *, metre: str) -> None:
    """Every cell of *metre*'s figure table (`cells`, `lower_part.cells`) with an eligible onset has its `subsets`
    entry in *metre*'s grip table: the coverage the grip planner's loader asserts, held at the mine."""
    grid, shortest = (Fraction(grips["eligible"][k]) for k in ("grid", "shortest"))
    for hand, cells in (("upper", figures["cells"]), ("lower", figures["lower_part"]["cells"])):
        keys: set[str] = {table_key(cell_signature(tuple(Fraction(d) for d in c["cell"]), grid=grid,
                                                   shortest=shortest)) for c in cells}
        missing: set[str] = keys - set(grips[hand]["subsets"]) - {table_key(())}
        assert not missing, f"{metre} {hand}: figure-plan signatures {sorted(missing)} have no grip subsets entry"
