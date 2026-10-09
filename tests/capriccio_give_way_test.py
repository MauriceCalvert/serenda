"""A dead half bar GIVES WAY (planner.chordal_give_way; toccata_implement.md S4k.2): to its kind's next cell where its
role carries one, the bass line kept only where the new cell's is the same; else to the struck chord held. REJECT
half: a role with no alternate is held, never left as it was."""
from __future__ import annotations

from dataclasses import replace

from planner.chordal_give_way import give_way
from planner.idea_plan import Role
from tests.capriccio_chordal_test import _HELD, _RUN, _req


def check_a_role_with_an_alternate_yields_to_it() -> None:
    r = _req(cells=(_RUN, _RUN))
    r = replace(r, roles=(Role(_RUN, "cell", alternates=(_HELD,)),) + r.roles[1:])
    held, yielded = [], []
    out = give_way(r, 0, held=held, yielded=yielded)
    assert (held, yielded) == ([], [0]) and out.roles[0].kind == "yielded" and out.roles[0].cell == _HELD
    assert out.roles[0].alternates == () and out.roles[1] == r.roles[1]


def check_a_yield_keeps_the_bass_line_only_where_the_cells_share_it() -> None:
    r = _req(cells=(_RUN, _RUN))
    same = replace(_HELD, bass=_RUN.bass)
    kept = give_way(replace(r, roles=(Role(_RUN, "cell", alternates=(same,)),) + r.roles[1:]), 0, held=[], yielded=[])
    assert kept.bass_notes == r.bass_notes


def check_a_role_with_no_alternate_is_held() -> None:
    r = _req(cells=(_RUN, _RUN))
    held, yielded = [], []
    out = give_way(r, 1, held=held, yielded=yielded)
    assert (held, yielded) == ([1], []) and out.roles[1].kind == "held"
