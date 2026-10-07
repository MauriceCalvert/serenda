"""VETO OR COST: the one reading of which faults a generator may never write (operator ruling 2026-10-07, CLAUDE.md
S *Out of the rut*). Generators read this module, never a kind list of their own, so what is hard has one authority
(L017) and moves with the checker's severity table.

- **Faults from `check_piece`** carry the checker's own per-fault verdict (`PieceFault.severity`, assigned by
  `piece_checker_spans.severity_for`): an ERROR kind is "error"; a CADENCE-SCOPED kind (`PIECE_CADENCE_SCOPED_KINDS`)
  is "error" inside a cadence window and "warning" outside it. `hard` and `cost` read that verdict.
- **Faults from a raw pair predicate** (`find_pair_parallels`, `find_pair_beat_octaves`, `find_pair_metric_parallels`)
  keep the dataclass's default severity, which is no verdict. Read those by KIND (`is_hard_kind`): ERROR kinds are
  hard, every other is a cost. A cadence-scoped kind has no kind-level verdict, so it is refused there by name.

Physical playability (a moment one player's hands cannot hold, one key struck for two parts) is hard by the same ruling
although the checker files `hand_reach` as a WARNING: that is a judgement of the PIECE against Bach's p99 span, while a
generator must never write what cannot be played. Generators test it directly (`playability_body_reach.body_can_hold`).
"""
from __future__ import annotations

from collections.abc import Iterable

from checker.piece_checker_faults import PieceFault
from common.constants_piece import PIECE_CADENCE_SCOPED_KINDS, PIECE_ERROR_KINDS

_ERROR: str = "error"


def hard(faults: Iterable[PieceFault]) -> list[PieceFault]:
    """The faults, AS `check_piece` ASSIGNED THEM, a generator may never write: severity "error"."""
    return [f for f in faults if f.severity == _ERROR]


def cost(faults: Iterable[PieceFault]) -> int:
    """The faults, as `check_piece` assigned them, a generator pays for: one unit each that is not an error."""
    return sum(1 for f in faults if f.severity != _ERROR)


def is_hard_kind(kind: str) -> bool:
    """Whether a RAW predicate's fault of *kind* (no checker verdict) may never be written: an ERROR kind."""
    assert kind not in PIECE_CADENCE_SCOPED_KINDS, (
        f"{kind!r} is cadence-scoped: its verdict depends on where it falls, so read check_piece's per-fault severity "
        f"(fault_cost.hard / fault_cost.cost), never the kind alone")
    return kind in PIECE_ERROR_KINDS
