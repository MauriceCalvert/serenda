# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The LIBRARY's spin table: Bach's spin census, loaded and checked (subject_quality_first.md P4; operator
ruling R4, 2026-09-29). The miner is tools/research/mine_subject_openings.py (analysis.device.spin_census); the
committed table is data/mined/_corpus/subject_spin.yaml.

`spin[h]` (h = 3..6, the head's note count) is one table per head length, never pooled: subjects, no_operation,
roles, k, entry, rhythm_kept, hold, hold_role, hold_operation, and one parameter mapping per operation that has one
(analysis.device.spin_census_params). Every leaf is a count.

The loader REFUSES what the design forbids the table to hold, naming the regenerate command: a section named
for a bigram or a transition (the chain is drawn by position role, never by the previous operation); a
list-valued leaf (the table stores no interval, level or operation list); a negative count; an operation of SPIN_OPERATIONS
missing from any h's roles or entry; and a roles/entries INCONSISTENCY -- an operation with role mass and no entry,
or entries and no role mass: the census counts one entry per operation segment and one role per chain place, so
either both are measured or neither is (subject_quality_first.md addendum A9). What the census measures and
the composer never draws stays in the table and out of the draw: `SpinTable.entries` never offers the unison
(an operation enters off the incoming note, R1), `SpinTable.offered` leaves out the two-pitch alternation (osc.form,
D006) and the fresh cell of no authored kind (seq_new.kind other), and `SpinTable.drawable` is false for a
operation with no role mass or no non-unison entry at that h -- a rare operation Bach entered only by the unison (inv and
retro are about 0.5% of occurrences at h = 5 and 6) loads, and is never drawn there.

BANDS: a subject's continuation -- the time after its head -- falls in one band of the half-bar grid of the
4/4 frames the library sweeps, cut at 1/2, 1 and 3/2 whole notes (an operator-ruled frame, recorded as that
bound). The composer reads its frame's spin budget into the same band, time against time (L028).
"""
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import MINED_DIR, SPIN_OPERATIONS
from counterpoint.subject_heads_library import HEAD_LENGTHS

_TABLE: Path = MINED_DIR / "_corpus" / "subject_spin.yaml"
_REGENERATE: str = (
    r"regenerate it: .venv\Scripts\python.exe tools\research\mine_subject_openings.py "
    r"--db <main checkout>\corpus\canonical.db")
_BAND_EDGES: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1), Fraction(3, 2))
SPIN_BANDS: tuple[str, ...] = ("0-1/2", "1/2-1", "1-3/2", "3/2+")
_FIELDS: frozenset[str] = frozenset(
    {"subjects", "no_operation", "roles", "k", "entry", "rhythm_kept", "hold", "hold_role", "hold_operation"})
_FORBIDDEN: tuple[str, ...] = ("bigram", "transition")
_NEVER_OFFERED: dict[tuple[str, str], frozenset[str]] = {
    ("osc", "form"): frozenset({"alternation"}), ("seq_new", "kind"): frozenset({"other"})}


def band_of(duration: Fraction) -> str:
    """The band a continuation of *duration* whole notes falls in."""
    return SPIN_BANDS[sum(1 for edge in _BAND_EDGES if duration >= edge)]


@dataclass(frozen=True)
class SpinTable:
    """One head length's spin census."""
    subjects: int
    no_operation: int
    roles: Mapping[str, Mapping[str, int]]
    k: Mapping[str, Mapping[int, int]]
    entry: Mapping[str, Mapping[int, int]]
    params: Mapping[str, Mapping[str, Mapping[object, int]]]
    rhythm_kept: Mapping[str, Mapping[str, int]]
    hold: Mapping[str, Mapping[str, int]]
    hold_role: Mapping[str, int]
    hold_operation: Mapping[str, int]

    def entries(self, operation: str) -> dict[int, int]:
        """The drawable entry intervals of *operation*: the unison is measured, never offered."""
        return {interval: count for interval, count in self.entry[operation].items() if interval != 0}

    def drawable(self, operation: str) -> bool:
        """Whether the chain may draw *operation* at this head length: it has role mass (Bach placed it in some chain)
        AND a non-unison entry (it can enter off the incoming note). Only a drawable operation is a chain candidate."""
        assert operation in self.roles, f"{operation!r} is not a spin operation {list(SPIN_OPERATIONS)}"
        return any(self.roles[operation].values()) and any(self.entries(operation).values())

    def offered(self, operation: str, section: str) -> dict[object, int]:
        """The drawable counts of *operation*'s parameter *section*: what is measured and never drawn left out."""
        assert section in self.params.get(operation, {}), f"the spin table has no {operation}.{section} section; {_REGENERATE}"
        never: frozenset[str] = _NEVER_OFFERED.get((operation, section), frozenset())
        return {key: count for key, count in self.params[operation][section].items() if key not in never}


def _checked(node: object, where: str) -> None:
    """Every key of *node* is no bigram or transition section, and every leaf a non-negative count."""
    if not isinstance(node, Mapping):
        assert isinstance(node, int) and not isinstance(node, bool) and node >= 0, (
            f"{where} is {node!r}, not a count: the spin table holds counts only (no list, no negative); "
            f"{_REGENERATE}")
        return
    for key, value in node.items():
        assert not any(word in str(key) for word in _FORBIDDEN), (
            f"{where}.{key}: the spin table holds no bigram or transition section -- the chain is drawn by "
            f"position role, never by the previous operation; {_REGENERATE}")
        _checked(value, f"{where}.{key}")


def _table(raw: Mapping, where: str) -> SpinTable:
    """One h's checked table."""
    _checked(raw, where)
    assert _FIELDS <= set(raw) and set(raw) <= _FIELDS | set(SPIN_OPERATIONS), (
        f"{where} holds {sorted(raw)}, not {sorted(_FIELDS)} and per-operation parameter sections; {_REGENERATE}")
    for section in ("roles", "entry"):
        assert set(raw[section]) == set(SPIN_OPERATIONS) and all(
                isinstance(counts, Mapping) for counts in raw[section].values()), (
            f"{where}.{section} names {sorted(raw[section])}, not every spin operation {list(SPIN_OPERATIONS)} each with "
            f"its counts; {_REGENERATE}")
    for operation in SPIN_OPERATIONS:
        roled, entered = any(raw["roles"][operation].values()), any(raw["entry"][operation].values())
        assert roled == entered, (
            f"{where}: {operation} has {'role mass and no entry' if roled else 'entries and no role mass'} -- the "
            f"census counts an entry for every operation segment and a role for every chain place, so the roles and "
            f"entries are inconsistent; {_REGENERATE}")
    return SpinTable(params={operation: raw[operation] for operation in SPIN_OPERATIONS if operation in raw},
                     **{name: raw[name] for name in _FIELDS})


def read_spin(path: Path) -> dict[int, SpinTable]:
    """The checked spin table at *path*, by head length."""
    assert path.is_file(), f"missing {path}; {_REGENERATE}"
    spin = yaml.safe_load(path.read_text(encoding="utf-8")).get("spin")
    assert isinstance(spin, Mapping) and set(spin) == set(HEAD_LENGTHS), (
        f"{path} has no spin table for exactly the head lengths {list(HEAD_LENGTHS)}; {_REGENERATE}")
    return {h: _table(spin[h], f"{path.name}: spin.{h}") for h in HEAD_LENGTHS}


@lru_cache(maxsize=1)
def spin_tables() -> dict[int, SpinTable]:
    """The committed spin table, by head length."""
    return read_spin(_TABLE)
