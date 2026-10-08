"""The SECTIONAL Form's SEQUENCE body layout (docs/Tier3_Design/toccata.md S6q.2): under `body_process: sequence`
the body is ONE home area -- the sequence is the key journey -- of the drawn `adagio_body` row's length, its LINKS the
bars before the approach, and one SEQUENCE span per run of a layout (plain, exchanged). The body's plan is stamped on
each of its spans (`planner.sequence_plan`), and the grid over the link bars is re-slotted as the links' keys say
(`planner.sequence_keys.author_links`) once the grid is planned.
"""
from __future__ import annotations

from common.constants import FIGURE_FAMILY_SEQUENCE
from common.domain import FigurationSpec
from common.domain_sequence import SequenceRow
from composition_model.sectional_body import BodyArea
from planner.body_witnesses import BodyRow
from planner.sequence_path import layout_groups, link_layouts


def home_area(*, row: BodyRow, home: str, start_bar: int) -> tuple[BodyArea, ...]:
    """The sequence body's one area: home, over the drawn row's body bars."""
    return (BodyArea(key=home, start_bar=start_bar, bars=row.body_bars),)


def link_bars(*, start_bar: int, links: int) -> frozenset[int]:
    """The link bars, real: the grid's authored and walked set."""
    return frozenset(range(start_bar, start_bar + links))


def sequence_specs(*, row: SequenceRow, start_bar: int, links: int, roots: tuple[int, ...], home: str,
                   lead: int) -> list[FigurationSpec]:
    """One SEQUENCE span per run of a layout over the links (module docstring)."""
    out: list[FigurationSpec] = []
    bar: int = start_bar
    for _layout, n in layout_groups(link_layouts(row, links=links)):
        out.append(FigurationSpec(start_bar=bar, bars=n, from_key=home, progression=roots[bar - 1:bar - 1 + n],
                                  figure_family=FIGURE_FAMILY_SEQUENCE, lead_part=lead))
        bar += n
    assert bar == start_bar + links, f"the sequence spans take {bar - start_bar} bars, the links {links}"
    return out
