"""The entry grid's distinct-pair VETO (stage M4, `output/nvoice_parts/m4/design.md` revision 2; nvoice_parts.md
S5.3's imitative row, the entry's counter voice): a candidate's fusion and collision hits between two players are the
grid's FIRST rank term (`planner.entry_planner_build._search_anchor_grid`), so a vetoed candidate never wins while a
clean one exists, and a best candidate that still carries one is refused (L030), never ranked through.
"""
from __future__ import annotations

from common.domain_plan import EntrySpec

# The distinct-pair kinds the entry grid vetoes (the checker's `part_fusion` / `part_collision`).
PART_VETO_KINDS: frozenset[str] = frozenset({"part_fusion", "part_collision"})


def vetoed(faults: list) -> int:
    """How many of *faults* are a distinct pair's fusion or collision."""
    return sum(1 for f in faults if f.kind in PART_VETO_KINDS)


def chosen(*, best_spec: EntrySpec | None, best_errors: list | None, best_key: tuple[int, ...] | None,
           where: str) -> tuple[EntrySpec, list]:
    """The grid's best candidate and its errors -- refused (L030) where it still fuses or collides."""
    assert best_spec is not None and best_errors is not None and best_key is not None, f"{where}: an empty grid"
    assert best_key[0] == 0, (
        f"{where}: every candidate of the delay x lead-drop x CS-anchor grid fuses or collides between the two "
        f"players (nvoice_parts.md S5.3, L030) -- the entry's register plan seats them where no anchor keeps them "
        f"apart; never ranked through")
    return best_spec, best_errors
