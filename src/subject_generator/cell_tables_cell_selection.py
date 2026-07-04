"""Diverse cell subset selection for episode cell tables (O(n^2) cap)."""

from fractions import Fraction

from subject_generator.cells import Cell


def select_diverse_cells(
    cells: list[Cell],
    cap: int,
) -> list[Cell]:
    """Select a diverse subset of cells, preserving source and duration variety."""
    by_source: dict[str, list[Cell]] = {}
    for c in cells:
        by_source.setdefault(c.source, []).append(c)
    for src in by_source:
        seen_durs: set[tuple[Fraction, ...]] = set()
        unique: list[Cell] = []
        rest: list[Cell] = []
        for c in by_source[src]:
            if c.durations not in seen_durs:
                seen_durs.add(c.durations)
                unique.append(c)
            else:
                rest.append(c)
        by_source[src] = unique + rest
    selected: list[Cell] = []
    sources: list[str] = sorted(by_source.keys())
    idx: dict[str, int] = {s: 0 for s in sources}
    while len(selected) < cap:
        added: bool = False
        for src in sources:
            if idx[src] < len(by_source[src]) and len(selected) < cap:
                selected.append(by_source[src][idx[src]])
                idx[src] += 1
                added = True
        if not added:
            break
    return selected
