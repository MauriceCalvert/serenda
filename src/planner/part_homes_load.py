"""Loader for a class's PROMOTED part homes, `data/mined/nvoice/part_homes/<class>.yaml` (docs/Tier3_Design/
nvoice_parts.md S3.1; stage O, output/nvoice_parts/o/design.md S3-S4), written by `tools/research/promote_part_homes.py`.

Per movement of the class's strict scope: each part's home and compass POSITION, every pair's |home gap| (`a~b`, in
the class's part order), the lengths of its tenure turns, its hand-off count and each palette mark's incidence. Read
by `planner.part_home_draw` for a `mined` home (the positions of one part) and a `mined` max_gap (the gaps of one
pair). Exact keys at every level (`common.artefact_gates`), the corpus stamp's shape, the mining floor, positions in
[0, 1], every movement naming the class's parts and pairs exactly: a faulty file throws naming the fix.
"""
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import assert_population_floor, count, exact_keys, number, unique_yaml
from common.constants import MINED_DIR
from common.constants_texture import HANDOFF_MARKS

SCHEMA: str = "part_homes/1"
PAIR_JOIN: str = "~"
PART_HOMES_DIR: Path = MINED_DIR / "nvoice" / "part_homes"
_TOP = frozenset({"schema", "class", "composer", "corpus_stamp", "excluded", "tenure_bars", "parts", "movements"})
_MOVEMENT = frozenset({"movement", "bars", "homes", "gaps", "tenures", "handoffs", "marks"})
_NOT_NAMES = frozenset({"", ".", ".."})


@dataclass(frozen=True)
class MovementHomes:
    movement: str
    positions: dict[str, float]     # part -> compass position of its home, in [0, 1]
    gaps: dict[str, float]          # `a~b` -> |home a - home b|, semitones
    tenures: tuple[int, ...]
    handoffs: int
    marks: dict[str, int]           # palette mark -> its incidence over the hand-offs


@dataclass(frozen=True)
class PartHomesArtefact:
    cls: str
    corpus: CorpusStampFields
    parts: tuple[str, ...]          # the class's part order
    movements: tuple[MovementHomes, ...]

    def positions(self, part: str) -> tuple[float, ...]:
        """Every movement's home position of *part* (the `mined` home's sample)."""
        assert part in self.parts, f"part homes {self.cls!r}: no part {part!r} (have {list(self.parts)})"
        return tuple(m.positions[part] for m in self.movements)

    def gaps(self, pair: str) -> tuple[float, ...]:
        """Every movement's |home gap| of *pair*, `a~b` in the class's part order (the `mined` max_gap's sample)."""
        assert pair in self.movements[0].gaps, (
            f"part homes {self.cls!r}: no pair {pair!r} (have {sorted(self.movements[0].gaps)})")
        return tuple(m.gaps[pair] for m in self.movements)


def pair_names(parts: tuple[str, ...]) -> tuple[str, ...]:
    """Every pair of *parts* as `a~b`, in part order."""
    return tuple(f"{a}{PAIR_JOIN}{b}" for a, b in combinations(parts, 2))


def _movement(raw: object, parts: tuple[str, ...], tenure_bars: int, source: str) -> MovementHomes:
    d = exact_keys(raw=raw, keys=_MOVEMENT, source=source)
    homes = exact_keys(raw=d["homes"], keys=frozenset(parts), source=f"{source} homes")
    positions = {p: number(raw=exact_keys(raw=homes[p], keys=frozenset({"home", "position"}),
                                          source=f"{source} homes {p}")["position"], source=f"{source} {p}")
                 for p in parts}
    assert all(0.0 <= v <= 1.0 for v in positions.values()), f"{source}: a position outside [0, 1]: {positions}"
    gaps = {k: number(raw=v, source=f"{source} gap {k}")
            for k, v in exact_keys(raw=d["gaps"], keys=frozenset(pair_names(parts)), source=f"{source} gaps").items()}
    assert all(v >= 0 for v in gaps.values()), f"{source}: a home gap is a distance, got {gaps}"
    assert isinstance(d["tenures"], list), f"{source}: tenures must be a list of bar counts"
    tenures = tuple(count(raw=t, source=f"{source} tenure") for t in d["tenures"])
    assert all(t >= tenure_bars for t in tenures), f"{source}: a tenure under {tenure_bars} bars: {tenures}"
    handoffs = count(raw=d["handoffs"], source=f"{source} handoffs")
    marks = {k: count(raw=v, source=f"{source} mark {k}")
             for k, v in exact_keys(raw=d["marks"], keys=HANDOFF_MARKS, source=f"{source} marks").items()}
    assert all(v <= handoffs for v in marks.values()), f"{source}: a mark counted on more than {handoffs} hand-offs"
    return MovementHomes(str(d["movement"]), positions, gaps, tenures, handoffs, marks)


def parse_part_homes(*, text: str, cls: str, source: str) -> PartHomesArtefact:
    """The artefact of *cls* parsed from *text* (module docstring)."""
    d = exact_keys(raw=unique_yaml(text=text, source=source), keys=_TOP, source=source)
    assert d["schema"] == SCHEMA, f"{source}: schema {d['schema']!r}, expected {SCHEMA!r}; re-run the promote tool"
    assert d["class"] == cls, f"{source}: holds class {d['class']!r}, read as {cls!r}"
    assert isinstance(d["parts"], dict) and len(d["parts"]) >= 2, f"{source}: parts must name two or more parts"
    parts = tuple(str(p) for p in d["parts"])
    tenure_bars = count(raw=d["tenure_bars"], source=f"{source} tenure_bars")
    assert isinstance(d["movements"], list), f"{source}: movements must be a list"
    assert_population_floor(population=len(d["movements"]), floor_exception=None, source=source)
    movements = tuple(_movement(m, parts, tenure_bars, f"{source} movements[{i}]") for i, m in enumerate(d["movements"]))
    return PartHomesArtefact(cls, parse_corpus_stamp(raw=d["corpus_stamp"], source=source), parts, movements)


@cache
def load_part_homes(cls: str) -> PartHomesArtefact:
    """`data/mined/nvoice/part_homes/<cls>.yaml`, once per class (a pure read of a committed file)."""
    assert cls not in _NOT_NAMES and "/" not in cls and "\\" not in cls, f"part homes: {cls!r} is not a class name"
    path = PART_HOMES_DIR / f"{cls}.yaml"
    assert path.is_file(), (
        f"no promoted part homes for class {cls!r} at {path}: run tools/research/promote_part_homes.py {cls} (S3.1)")
    return parse_part_homes(text=path.read_text(encoding="utf-8"), cls=cls, source=str(path))
