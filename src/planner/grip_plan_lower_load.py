"""Load the left hand's G3d.2 TEXTURE keys of the grip table (`data/mined/<slice>/grip_plan.yaml`,
`docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S7): `shape_by_role_band`, `class_keep`, `rows_longest`,
`rows_restrike` -- the four keys `planner.grip_plan_load` names in its exact key set (`LOWER_TEXTURE_KEYS`) and leaves
to this loader, split from it by M008.

Absolutely defensive (external data). `shape_by_role_band` has exact keys `ROLES` x `BANDS` x `LOWER_SHAPES` and sums
over roles to `shape_by_band` cell by cell; `class_keep` has exact keys the lower classes,
`kept <= min(n, into)` and `sum(n) == sum(into)` (each pair counted once from, once into), and is read as each class's
chance-corrected persistence k_c = (kept / n - p_c) / (1 - p_c), p_c its share of the pairs into; the two row lists are
aligned with `rows` (pairwise distinct, so the alignment is unambiguous): a row's longest passage lies between its grip
bars over its passages (each passage opens with an enter hit) and its grip bars, and its re-strike count
[bars, re-struck] has re-struck <= bars <= grip bars, `[0, 0]` read as NONE MEASURED (ruling G-2), never a default.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import ceil

from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants import MINED_DIR
from common.grip_classes import BANDS, LOWER_SHAPES, ROLES, lower_class
from planner.figure_plan_load import Share
from planner.grip_plan_load import GRIP_PLAN_FILE, LOWER_TEXTURE_KEYS

_KEEP_KEYS: frozenset[str] = frozenset({"n", "kept", "into"})


@dataclass(frozen=True)
class LowerTexture:
    """The left hand's texture facts: P(shape | bass role, band) counts, k_c per class, and per row (aligned with the
    grip table's `lower.rows`) its longest passage and its re-strikes (None: none measured)."""
    shape_by_role_band: Mapping[str, Mapping[str, Mapping[str, int]]]
    class_keep: Mapping[str, float]
    rows_longest: tuple[int, ...]
    rows_restrike: tuple[Share | None, ...]


def _role_table(*, raw: object, by_band: object, source: str) -> dict[str, dict[str, dict[str, int]]]:
    table: dict = exact_keys(raw=raw, keys=frozenset(ROLES), source=source)
    out: dict[str, dict[str, dict[str, int]]] = {
        r: {b: {s: count(raw=n, source=f"{source}.{r}.{b}.{s}")
                for s, n in exact_keys(raw=cell, keys=frozenset(LOWER_SHAPES), source=f"{source}.{r}.{b}").items()}
            for b, cell in exact_keys(raw=table[r], keys=frozenset(BANDS), source=f"{source}.{r}").items()}
        for r in ROLES}
    assert isinstance(by_band, dict) and all(
        sum(out[r][b][s] for r in ROLES) == by_band.get(b, {}).get(s) for b in BANDS for s in LOWER_SHAPES), (
        f"{source}: summed over roles it is not shape_by_band cell by cell -- the two were mined apart; re-mine")
    return out


def _keep(*, raw: object, source: str) -> dict[str, float]:
    classes: frozenset[str] = frozenset(lower_class(s) for s in LOWER_SHAPES)
    rows: dict[str, dict[str, int]] = {
        c: {k: count(raw=v, source=f"{source}.{c}.{k}")
            for k, v in exact_keys(raw=cell, keys=_KEEP_KEYS, source=f"{source}.{c}").items()}
        for c, cell in exact_keys(raw=raw, keys=classes, source=source).items()}
    assert all(f["kept"] <= min(f["n"], f["into"]) for f in rows.values()), (
        f"{source}: every class needs kept <= n and kept <= into, got {rows}")
    pairs: int = sum(f["into"] for f in rows.values())
    assert sum(f["n"] for f in rows.values()) == pairs, f"{source}: pairs from ({rows}) != pairs into: re-mine"
    # No conditional observations, or no alternative class, gives no measurable persistence term.
    return {c: (f["kept"] / f["n"] - f["into"] / pairs) / (1 - f["into"] / pairs)
            if f["n"] and f["into"] < pairs else 0.0 for c, f in rows.items()}


def _per_row(*, raw: dict, source: str) -> tuple[tuple[int, ...], tuple[Share | None, ...]]:
    rows: object = raw["rows"]
    assert isinstance(rows, list) and all(isinstance(r, list) and len(r) == 5 for r in rows), f"{source}.rows: 5-lists"
    assert len({tuple(r) for r in rows}) == len(rows), f"{source}.rows: two equal rows make the alignment ambiguous"
    longest, restrike = raw["rows_longest"], raw["rows_restrike"]
    assert isinstance(longest, list) and isinstance(restrike, list) and len(longest) == len(restrike) == len(rows), (
        f"{source}: rows_longest and rows_restrike must each hold exactly one entry per row ({len(rows)})")
    out_l: list[int] = []
    out_r: list[Share | None] = []
    for i, (r, top, hit) in enumerate(zip(rows, longest, restrike)):
        bars: int = r[2] + r[4]
        n_long: int = count(raw=top, source=f"{source}.rows_longest[{i}]")
        assert r[4] >= 1 and ceil(bars / r[4]) <= n_long <= bars, (
            f"{source}.rows_longest[{i}]: {n_long} for row {r} -- it lies between its grip bars over its passages "
            f"({bars} / {r[4]}) and its grip bars ({bars})")
        assert isinstance(hit, list) and len(hit) == 2, f"{source}.rows_restrike[{i}]: [bars, re-struck], got {hit!r}"
        n, k = (count(raw=x, source=f"{source}.rows_restrike[{i}]") for x in hit)
        assert k <= n <= bars, f"{source}.rows_restrike[{i}]: {hit} needs re-struck <= bars <= grip bars ({bars})"
        out_l.append(n_long)
        out_r.append(Share(n=n, hits=k) if n else None)
    return tuple(out_l), tuple(out_r)


def parse_lower_texture(*, raw: object, metre: tuple[int, int], source: str) -> LowerTexture:
    """The left hand's texture keys of *metre*'s grip table, validated (the rest of the file is `grip_plan_load`'s)."""
    key: str = f"{metre[0]}/{metre[1]}"
    lower: object = raw.get("metres", {}).get(key, {}).get("lower") if isinstance(raw, dict) else None
    src: str = f"{source}.metres.{key}.lower"
    assert isinstance(lower, dict) and LOWER_TEXTURE_KEYS | {"rows", "shape_by_band"} <= set(lower), (
        f"{src}: needs {sorted(LOWER_TEXTURE_KEYS)} beside rows and shape_by_band; re-run tools/research/mine_keyboard_texture.py")
    longest, restrike = _per_row(raw=lower, source=src)
    return LowerTexture(
        shape_by_role_band=_role_table(raw=lower["shape_by_role_band"], by_band=lower["shape_by_band"],
                                       source=f"{src}.shape_by_role_band"),
        class_keep=_keep(raw=lower["class_keep"], source=f"{src}.class_keep"),
        rows_longest=longest, rows_restrike=restrike)


def load_lower_texture(*, slice_name: str, metre: tuple[int, int]) -> LowerTexture:
    """Load data/mined/<slice_name>/grip_plan.yaml's left-hand texture keys for *metre* (`load_grip_plan` first, which
    checks the slice name, the file's existence and every other key)."""
    path = MINED_DIR / slice_name / GRIP_PLAN_FILE
    return parse_lower_texture(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), metre=metre,
                               source=str(path))
