"""Load the GRIP table (`data/mined/<slice>/grip_plan.yaml`, `tools/research/mine_keyboard_texture.py`; G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S6.3).

Per metre and hand: one anonymous ROW per chord-using sonata (its chain bars and its stay / enter trials; the right
hand's passage classes third / sixth / octave), the excluded rows COUNTED by reason, the gripped SUBSETS per
eligible-onset signature, and the style tables the grip search prices by (`interval_by_role`, `shape_by_band`, the
`class_kept` shares, the right hand's `restate`). Absolutely defensive (external data): every level checked by exact
key set, every count a count, every row consistent; and COVERAGE, no fallback -- every figure-plan cell (both hands)
with an eligible onset must have its `subsets` entry (an empty one keeps its bars off the chain).
The lower hand's G3d.2 keys (`LOWER_TEXTURE_KEYS`) are named in its exact key set and not read here.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants import MINED_DIR
from common.grip_classes import BAND_EDGES, BANDS, LOWER_SHAPES, ROLES, UPPER_INTERVALS
from common.grip_eligibility import cell_signature, table_key
from planner.figure_plan_load import Share, load_figure_plan

GRIP_PLAN_FILE: str = "grip_plan.yaml"
_ROW_WIDTH: dict[bool, int] = {True: 8, False: 5}     # [chain_bars, stay_n, stay_hits, enter_n, enter_hits] + classes
_EXCLUDED: dict[bool, frozenset[str]] = {True: frozenset({"near_chordless", "unobserved_stay", "no_built_class"}),
                                         False: frozenset({"near_chordless", "unobserved_stay"})}
# The lower hand's G3d.2 keys (design_g3d2.md S7), appended by the miner after `shape_by_band`: named in this loader's
# exact key set so the file loads, and parsed by the lower-texture loader, not here.
LOWER_TEXTURE_KEYS: frozenset[str] = frozenset({"shape_by_role_band", "class_keep", "rows_longest", "rows_restrike"})


@dataclass(frozen=True)
class GripRow:
    """One measured sonata's habit in one hand: its chain length, stay and enter trials, (upper) passage classes."""
    chain_bars: int
    stay: Share
    enter: Share
    classes: tuple[int, ...]          # third, sixth, octave passages (upper); () for the lower hand


@dataclass(frozen=True)
class HandGrips:
    """One hand's table: its rows, the gripped position sets per signature with their counts, its class keeping."""
    rows: tuple[GripRow, ...]
    subsets: Mapping[tuple[Fraction, ...], tuple[tuple[tuple[int, ...], int], ...]]
    class_kept: Share


@dataclass(frozen=True)
class MetreGrips:
    """One metre's grip table."""
    grid: Fraction
    shortest: Fraction
    upper: HandGrips
    lower: HandGrips
    restate: Share
    interval_by_role: Mapping[str, Mapping[str, int]]
    shape_by_band: Mapping[str, Mapping[str, int]]


def _row(*, raw: object, upper: bool, source: str) -> GripRow:
    assert isinstance(raw, list) and len(raw) == _ROW_WIDTH[upper], (
        f"{source}: a row is {_ROW_WIDTH[upper]} counts and nothing else (no movement identifier, R10), got {raw!r}")
    v: list[int] = [count(raw=x, source=source) for x in raw]
    assert v[0] >= 1 and 1 <= v[1] and v[2] <= v[1] and 1 <= v[3] and v[4] <= v[3] and v[1] + v[3] == v[0], (
        f"{source}: row {v} needs chain bars >= 1, stay and enter trials >= 1 with hits <= trials, one trial per chain bar "
        f"(stay + enter == chain bars); re-run tools/research/mine_keyboard_texture.py")
    assert not upper or sum(v[5:]) >= 1, f"{source}: an upper row with no built passage class {v} is excluded, not kept"
    return GripRow(chain_bars=v[0], stay=Share(n=v[1], hits=v[2]), enter=Share(n=v[3], hits=v[4]),
                   classes=tuple(v[5:]))


def _subset(*, signature: tuple[Fraction, ...], raw: object, source: str) -> tuple[tuple[tuple[int, ...], int], ...]:
    assert isinstance(raw, dict) and all(isinstance(k, str) for k in raw), f"{source}: expected a mapping, got {raw!r}"
    out: list[tuple[tuple[int, ...], int]] = [(tuple(int(p) for p in k.split(",")), count(raw=n, source=f"{source}.{k}"))
                                              for k, n in raw.items()]
    assert all(g and set(g) <= set(range(len(signature))) and n >= 1 for g, n in out), (
        f"{source}: every gripped set must be positions in the signature {signature} with a positive count, got {raw}")
    return tuple(out)


def _counts(*, raw: object, rows: tuple[str, ...], cols: tuple[str, ...], source: str) -> dict[str, dict[str, int]]:
    table: dict = exact_keys(raw=raw, keys=frozenset(rows), source=source)
    return {r: {c: count(raw=v, source=f"{source}.{r}.{c}")
                for c, v in exact_keys(raw=table[r], keys=frozenset(cols), source=f"{source}.{r}").items()}
            for r in rows}


def _hand(*, raw: object, upper: bool, source: str) -> HandGrips:
    keys: set[str] = {"rows", "rows_excluded", "subsets", "class_kept"} | (
        {"restate", "interval_by_role"} if upper else {"shape_by_band", *LOWER_TEXTURE_KEYS})
    fields: dict = exact_keys(raw=raw, keys=frozenset(keys), source=source)
    for k, v in exact_keys(raw=fields["rows_excluded"], keys=_EXCLUDED[upper], source=f"{source}.rows_excluded").items():
        count(raw=v, source=f"{source}.rows_excluded.{k}")
    rows: object = fields["rows"]
    assert isinstance(rows, list) and rows, f"{source}.rows: expected a non-empty list of rows"
    subsets: object = fields["subsets"]
    assert isinstance(subsets, dict) and all(isinstance(k, str) for k in subsets), f"{source}.subsets: a mapping"
    parsed = {tuple(Fraction(o) for o in k.split(",")): v for k, v in subsets.items()}
    return HandGrips(rows=tuple(_row(raw=r, upper=upper, source=f"{source}.rows[{i}]") for i, r in enumerate(rows)),
                     subsets={s: _subset(signature=s, raw=v, source=f"{source}.subsets") for s, v in parsed.items()},
                     class_kept=_kept(raw=fields["class_kept"], source=f"{source}.class_kept"))


def _kept(*, raw: object, source: str, min_trials: int = 1) -> Share:
    fields: dict = exact_keys(raw=raw, keys=frozenset({"n", "kept"}), source=source)
    n, kept = count(raw=fields["n"], source=f"{source}.n"), count(raw=fields["kept"], source=f"{source}.kept")
    assert min_trials <= n and kept <= n, f"{source}: needs {min_trials} <= n and kept <= n, got {n} and {kept}"
    return Share(n=n, hits=kept)


def _covers(*, hand: HandGrips, cells: tuple[tuple[tuple[Fraction, ...], int], ...], grid: Fraction,
            shortest: Fraction, source: str) -> None:
    signatures: set[tuple[Fraction, ...]] = {cell_signature(c, grid=grid, shortest=shortest) for c, _n in cells}
    missing: list[str] = sorted(table_key(s) for s in signatures - set(hand.subsets) if s)
    assert not missing, (
        f"{source}: figure-plan signatures {missing} have no grip subsets entry -- the two tables were mined apart; "
        f"re-run tools/research/mine_keyboard_texture.py (one run writes both)")


def parse_grip_plan(*, raw: object, metre: tuple[int, int], source: str) -> MetreGrips:
    """The grip table's entry for *metre*, validated (its figure-plan coverage is `load_grip_plan`'s)."""
    top: dict = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "metres"}), source=source)
    parse_corpus_stamp(raw=top["corpus_stamp"], source=f"{source}.corpus_stamp")
    key: str = f"{metre[0]}/{metre[1]}"
    assert isinstance(top["metres"], dict) and key in top["metres"], (
        f"{source}: no grip table for metre {key}; grips are measured only in the mined metres -- compose in one")
    src: str = f"{source}.metres.{key}"
    fields: dict = exact_keys(raw=top["metres"][key], keys=frozenset({"movements", "eligible", "upper", "lower"}),
                              source=src)
    count(raw=fields["movements"], source=f"{src}.movements")
    elig: dict = exact_keys(raw=fields["eligible"], keys=frozenset({"grid", "shortest"}), source=f"{src}.eligible")
    grid, shortest = Fraction(str(elig["grid"])), Fraction(str(elig["shortest"]))
    assert grid > 0 and shortest > 0, f"{src}.eligible: grid and shortest must be positive, got {elig}"
    up: dict = fields["upper"]
    low: dict = fields["lower"]
    band_raw: dict = exact_keys(raw=low.get("shape_by_band") if isinstance(low, dict) else None,
                                keys=frozenset({"edges", *BANDS}), source=f"{src}.lower.shape_by_band")
    assert band_raw["edges"] == list(BAND_EDGES), (
        f"{src}.lower.shape_by_band.edges {band_raw['edges']} are not the class definition's {list(BAND_EDGES)} "
        f"(common.grip_classes): re-mine")
    return MetreGrips(
        grid=grid, shortest=shortest, upper=_hand(raw=up, upper=True, source=f"{src}.upper"),
        lower=_hand(raw=low, upper=False, source=f"{src}.lower"),
        restate=_kept(raw=up["restate"], source=f"{src}.upper.restate", min_trials=0),
        interval_by_role=_counts(raw=up["interval_by_role"], rows=ROLES, cols=UPPER_INTERVALS,
                                 source=f"{src}.upper.interval_by_role"),
        shape_by_band=_counts(raw={b: band_raw[b] for b in BANDS}, rows=BANDS, cols=LOWER_SHAPES,
                              source=f"{src}.lower.shape_by_band"))


def load_grip_plan(*, slice_name: str, metre: tuple[int, int]) -> MetreGrips:
    """Load and validate data/mined/<slice_name>/grip_plan.yaml for *metre*, covering its figure plan's cells."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"grip_plan must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / GRIP_PLAN_FILE
    assert path.exists(), (
        f"no grip plan at {path}; mine it: .venv\\Scripts\\python.exe tools\\research\\mine_keyboard_texture.py "
        f"--db <main checkout>\\corpus\\scarlatti.db")
    table: MetreGrips = parse_grip_plan(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                                        metre=metre, source=str(path))
    figures = load_figure_plan(slice_name=slice_name, metre=metre)
    _covers(hand=table.upper, cells=figures.cells, grid=table.grid, shortest=table.shortest, source=f"{path} upper")
    _covers(hand=table.lower, cells=figures.lower_cells, grid=table.grid, shortest=table.shortest,
            source=f"{path} lower")
    return table
