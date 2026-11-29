"""Bach's toccata fugue ideas the capriccio's subject composer draws: data/mined/manualiter_toccata/fugue_ideas.yaml,
loaded and checked. Each mined slice's ideas file names its own slice (`paired_ideas.paired_slices`).

The file is MINED (`tools/research/mine_toccata_ideas.py`, from canonical.db through the toccata study tools); nothing in it is
typed by hand, and the composer reads only this, never a Bach piece (R10). Every section is checked on load and a
fault names the regenerate command: external data is assumed faulty (CLAUDE.md, Coding).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.yaml_cache import read_yaml

MINED_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "mined"
RULES_FILE: str = "fugue_ideas.yaml"        # a slice's mined ideas, in its own folder under data/mined/
# Bach's manualiter toccatas' ideas: the composer's and the demo's default.
RULES_PATH: Path = MINED_DIR / "manualiter_toccata" / RULES_FILE
_REGENERATE: str = r"regenerate it: .venv\Scripts\python.exe tools\research\mine_toccata_ideas.py"
_DEGREES: range = range(1, 8)


@dataclass(frozen=True)
class Head:
    """One fugue's subject head: its metre, start in the bar, degrees, inter-onset values and diatonic intervals."""
    metre: tuple[int, int]
    start_in_bar: Fraction
    first_degree: int
    last_degree: int
    values: tuple[Fraction, ...]
    intervals: tuple[int, ...]


@dataclass(frozen=True)
class Cell:
    """A sequenced idea's cell: values and intervals of one statement, how often and by what steps it is restated,
    and the run that follows the statements (empty when none) with the degree it ends on."""
    values: tuple[Fraction, ...]
    intervals: tuple[int, ...]
    statements: int
    steps: tuple[int, ...]
    tail_values: tuple[Fraction, ...]
    tail_last_degree: int


@dataclass(frozen=True)
class Variation:
    """Restatement counts as (hits, of): steps kept, leaps changed, the first value changed, a restatement kept WHOLE
    (IDENTICAL among every window that resembles its idea, toccata_fragments.md S6.4); and the unsigned class ->
    class changes (R S 3 5 W)."""
    steps_kept: tuple[int, int]
    leaps_changed: tuple[int, int]
    first_value_changed: tuple[int, int]
    changes: dict[tuple[str, str], int]
    kept_whole: tuple[int, int]


@dataclass(frozen=True)
class PairedRules:
    heads: tuple[Head, ...]
    cells: tuple[Cell, ...]
    sizes: dict[str, dict[int, int]]       # class R S 3 5 W -> unsigned diatonic size -> count
    variation: Variation
    # (fugues whose countersubject is LOCKED against the middle entries, of all), the rest NOT KEPT
    # (tools/research/toccata_countersubject.py; toccata_implement.md S4c item 3)
    countersubject_locked: tuple[int, int]
    # (middle entries followed at once by an entry in the same key, middle entries) (tools/research/toccata_entry_pairs.py; S4c
    # item 7)
    entry_pairs: tuple[int, int]
    # (key changes coming out of an episode, key changes) (tools/research/toccata_keys.py episode_changes; S4c item 4)
    key_changes_from_episode: tuple[int, int]


def _values(raw: list, where: str) -> tuple[Fraction, ...]:
    values: tuple[Fraction, ...] = tuple(Fraction(str(v)) for v in raw)
    assert all(v > 0 for v in values), f"{where}: a non-positive value in {raw}; {_REGENERATE}"
    return values


def _head(name: str, row: dict) -> Head:
    num, den = (int(x) for x in str(row["metre"]).split("/"))
    head = Head(metre=(num, den), start_in_bar=Fraction(str(row["start_in_bar"])),
                first_degree=int(row["first_degree"]), last_degree=int(row["last_degree"]),
                values=_values(row["values"], f"head {name}"), intervals=tuple(int(i) for i in row["intervals"]))
    assert len(head.values) == len(head.intervals) >= 2, f"head {name}: values and intervals disagree; {_REGENERATE}"
    assert {head.first_degree, head.last_degree} <= set(_DEGREES), f"head {name}: a degree outside 1-7; {_REGENERATE}"
    return head


def _cell(name: str, row: dict) -> Cell:
    tail: dict = row["tail"]
    cell = Cell(values=_values(row["values"], f"cell {name}"), intervals=tuple(int(i) for i in row["intervals"]),
                statements=int(row["statements"]), steps=tuple(int(s) for s in row["steps"]),
                tail_values=_values(tail["values"], f"cell {name} tail"), tail_last_degree=int(tail["last_degree"]))
    assert len(cell.intervals) == len(cell.values) - 1, f"cell {name}: intervals must be one fewer than values"
    assert cell.statements >= 2 and len(cell.steps) == cell.statements - 1, f"cell {name}: statements and steps disagree"
    assert cell.tail_last_degree in _DEGREES, f"cell {name}: tail degree outside 1-7; {_REGENERATE}"
    return cell


def _counts(raw: dict, where: str) -> dict[int, int]:
    counts: dict[int, int] = {int(k): int(v) for k, v in raw.items()}
    assert counts and all(v > 0 for v in counts.values()), f"{where}: empty or non-positive counts; {_REGENERATE}"
    return counts


def _pair(raw: list, where: str) -> tuple[int, int]:
    hits, of = (int(x) for x in raw)
    assert 0 <= hits <= of and of > 0, f"{where}: {raw} is not (hits, of) with 0 <= hits <= of; {_REGENERATE}"
    return hits, of


def _variation(raw: dict) -> Variation:
    changes: dict[tuple[str, str], int] = {tuple(k.split(">")): int(v) for k, v in raw["changes"].items()}
    assert all(len(k) == 2 and v > 0 for k, v in changes.items()), f"variation changes malformed; {_REGENERATE}"
    windows: dict[str, int] = {str(k): int(v) for k, v in raw["windows"].items()}
    return Variation(steps_kept=_pair(raw["steps_kept"], "steps_kept"),
                     leaps_changed=_pair(raw["leaps_changed"], "leaps_changed"),
                     first_value_changed=_pair(raw["first_value_changed"], "first_value_changed"), changes=changes,
                     kept_whole=_pair([windows["IDENTICAL"], sum(windows.values())], "windows"))


def load_rules(path: Path = RULES_PATH) -> PairedRules:
    """The mined rules, every section checked; a missing or malformed section is refused with the fix named."""
    assert path.is_file(), f"{path} not found; {_REGENERATE}"
    doc: dict = read_yaml(path)
    assert doc.get("schema") == "toccata_fugue_ideas", f"{path}: not a toccata_fugue_ideas file; {_REGENERATE}"
    assert {"countersubject", "entry_pairs", "key_changes"} <= set(doc), (
        f"{path}: a countersubject, entry_pairs or key_changes section is missing (mined since 2026-10-08); "
        f"{_REGENERATE}")
    rules = PairedRules(heads=tuple(_head(k, v) for k, v in doc["heads"].items()),
                         cells=tuple(_cell(k, v) for k, v in doc["cells"].items()),
                         sizes={k: _counts(v, f"sizes {k}") for k, v in doc["sizes"].items()},
                         variation=_variation(doc["variation"]),
                         countersubject_locked=_pair(doc["countersubject"]["locked"], "countersubject locked"),
                         entry_pairs=_pair(doc["entry_pairs"]["paired"], "entry_pairs paired"),
                         key_changes_from_episode=_pair(doc["key_changes"]["from_episode"], "key_changes"))
    assert rules.heads and rules.cells, f"{path}: no heads or no cells; {_REGENERATE}"
    return rules
