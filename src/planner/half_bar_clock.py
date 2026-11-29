"""The HALF-BAR HARMONIC CLOCK: its mined move tables and the per-piece context that draws from
them (prelude_break_plan.md S5.3 B3).

A `half_bar` piece moves its harmony inside the bar: the bar's planned root sounds on the first
half and a SECOND chord, drawn here, on the second (`harmonic_planner_clock` places it). The draw
reads two tables measured by `tools/research/mine_half_bar_clock.py` over the preludes slice
(`data/mined/_corpus/half_bar_clock.yaml`, beside `chord_quality.yaml`, the same population):
the within-bar move X->Y of a bar that changes chord at its half, and the move Y->Z from that
second chord into the next downbeat. Both are read at the `all`-contracts population -- the
root-motion grammar is genre-invariant at this level (harmonic_grammar_campaign.md row A6) -- and
POOLED to a motion class with its direction: the finest signed-fold grain leaves an empty cell at
144 bars, and an empty cell would forbid a move the corpus merely did not happen to sample.

The piece's context is built once per compose from the brief's `harmonic_rhythm`: None on a `bar`
piece, so the grid builder never sees a clock and every bar-clock piece is byte-identical.
Determinism (A005): the draw's stream is seeded from the piece's seed and its own salt, and one ticket
is spent per candidate bar whatever the context admits (`drawn_admitted`).
"""
from __future__ import annotations
from common.constants import MINED_DIR

import random
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants_planner_axes import SEED_AXIS_HALF_BAR_CLOCK_SALT

HALF_BAR_CLOCK_PATH: Path = (
    MINED_DIR / "_corpus" / "half_bar_clock.yaml")
# The two harmonic rhythms the device-schedule body can realise (definitions.md, Harmonic Rhythm).
# `beat` is a legal brief value that no device-schedule genre declares; refusing it here keeps a
# preset from silently composing a bar clock under a label that says otherwise.
HALF_BAR: str = "half_bar"
_BAR: str = "bar"
_POPULATION: str = "all"
_TABLES: tuple[str, ...] = ("within_bar", "landing")
# The signed fold's range (`harmonic_grammar_sampler._fold`): +5 is the root rising a fourth,
# i.e. FALLING a fifth, and the tritone folds to +6.
_FOLD_LOW: int = -5
_FOLD_HIGH: int = 6
_SIZE_BY_ABS: tuple[str, ...] = ("same", "step", "step", "third", "third", "fourth", "tritone")
_CACHE: dict[str, "ClockTable"] = {}


def move_class(*, fold: int) -> str:
    """A signed root move's class and direction: `step_up`, `third_down`, `fourth_up` (the root
    falling a fifth), `tritone`, `same`. The size vocabulary is the harmonic grammar's; the
    direction is the fold's sign, so `fourth_up` and `fourth_down` stay the two moves they are."""
    assert _FOLD_LOW <= fold <= _FOLD_HIGH, f"fold {fold} is outside [{_FOLD_LOW}, {_FOLD_HIGH}]"
    size: str = _SIZE_BY_ABS[abs(fold)]
    if size in ("same", "tritone"):
        return size
    return f"{size}_{'up' if fold > 0 else 'down'}"


@dataclass(frozen=True)
class ClockTable:
    """The mined move counts, pooled by `move_class`: X->Y inside the bar, Y->Z into the next."""
    within: dict[str, int]
    landing: dict[str, int]


@dataclass(frozen=True)
class ClockContext:
    """What a half-bar piece's grid needs to draw its second chords: the table and its stream."""
    table: ClockTable
    rng: random.Random


def _pooled(*, block: dict, name: str, path: Path) -> dict[str, int]:
    counts = block.get(name)
    assert isinstance(counts, dict) and counts, (
        f"{path}: `{_POPULATION}.{name}` must be a non-empty mapping of signed fold -> count; "
        f"re-run tools/research/mine_half_bar_clock.py")
    out: dict[str, int] = {}
    for fold, count in counts.items():
        assert isinstance(fold, int) and isinstance(count, int) and count >= 0, (
            f"{path}: `{_POPULATION}.{name}` entry {fold!r}: {count!r} is not an int fold with a "
            f"non-negative int count")
        out[move_class(fold=fold)] = out.get(move_class(fold=fold), 0) + count
    assert sum(out.values()) > 0, f"{path}: `{_POPULATION}.{name}` counts no move at all"
    return out


def load_clock_table(*, path: Path = HALF_BAR_CLOCK_PATH) -> ClockTable:
    """The mined tables, validated (external data) and pooled."""
    assert path.is_file(), (
        f"{path} not found: a half_bar piece draws its second chords from it. Mine it with "
        f"python tools/research/mine_half_bar_clock.py --db <canonical.db> --slice preludes")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and isinstance(raw.get(_POPULATION), dict), (
        f"{path}: no `{_POPULATION}` population block")
    block: dict = raw[_POPULATION]
    within, landing = (_pooled(block=block, name=name, path=path) for name in _TABLES)
    return ClockTable(within=within, landing=landing)


def half_bar_clock(
    *, harmonic_rhythm: str, seed: int, path: Path = HALF_BAR_CLOCK_PATH,
) -> "ClockContext | None":
    """The piece's clock context, or None on a bar-clock piece (the grid is then untouched)."""
    assert harmonic_rhythm in (_BAR, HALF_BAR), (
        f"a device-schedule body realises harmonic_rhythm {_BAR!r} or {HALF_BAR!r}, not "
        f"{harmonic_rhythm!r}; fix the genre preset")
    if harmonic_rhythm != HALF_BAR:
        return None
    key: str = str(path)
    if key not in _CACHE:
        _CACHE[key] = load_clock_table(path=path)
    return ClockContext(table=_CACHE[key], rng=random.Random(seed + SEED_AXIS_HALF_BAR_CLOCK_SALT))


def drawn_admitted(
    *, options: list[tuple[int, int]], admitted: frozenset[int], ticket: float,
) -> "int | None":
    """The option *ticket* draws among the ADMITTED ones (weighted `(option, weight)` pairs), None where
    none is admitted (prelude_break_plan.md S5.3 B3 refit (g)). The ticket lies in [0, every option's
    mass). Where it lands on an admitted option that option stands, so a draw the context does not touch
    stays exactly where it fell; where it lands on an excluded option, its place inside the excluded mass
    is mapped proportionally onto the admitted mass. A uniform ticket then draws each admitted option in
    proportion to its own weight -- the filtered distribution -- without spending the stream again, so no
    later bar's draw moves."""
    kept: list[tuple[int, int]] = [(o, w) for o, w in options if o in admitted]
    kept_mass: int = sum(w for _o, w in kept)
    if kept_mass == 0:
        return None
    seen: float = 0.0
    excluded_before: float = 0.0
    for option, weight in options:
        if ticket < seen + weight:
            if option in admitted:
                return option
            excluded_before += ticket - seen
            break
        excluded_before += 0 if option in admitted else weight
        seen += weight
    remapped: float = excluded_before / (sum(w for _o, w in options) - kept_mass) * kept_mass
    seen = 0.0
    for option, weight in kept:
        seen += weight
        if remapped < seen:
            return option
    return kept[-1][0]
