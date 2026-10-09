"""The minor key's raised sixth drawn only where it rises (docs/Tier3_Design/toccata.md S6l.11, planner.raised_sixth):
Bob's BLOCKER on the capriccio's Dm/1002 b22, a sharp-vi-diminished downbeat between two bars of B-flat."""
from __future__ import annotations

from fractions import Fraction

from planner.harmonic_planner_functions import _load_function_table
from planner.harmonic_planner_proto import Proto
from planner.raised_sixth import raised_sixth_forbid


def _proto(key: str, degree: int, *, secondary: str | None = None) -> Proto:
    return Proto(start=Fraction(0), end=Fraction(1, 2), local_key=key, root_degree=degree, force_dominant=False,
                 secondary_target=secondary, numeral_override="V/V" if secondary else None, is_dominant_prep=False)


def check_a_raised_sixth_chord_is_forbidden_before_a_non_dominant() -> None:
    """VI then iv in D minor: the sharp-vi-diminished (B-D-F) is forbidden; VI major (B-flat-D-F) is not."""
    forbid = raised_sixth_forbid(protos=[_proto("Dm", 6), _proto("Dm", 4)], i=0, table=_load_function_table())
    assert "diminished" in forbid and "major" not in forbid


def check_the_dorian_ii_and_melodic_iv_too() -> None:
    """ii's minor (E-G-B) and IV's major (G-B-D) sound the raised sixth B; ii-diminished and iv do not."""
    table = _load_function_table()
    ii = raised_sixth_forbid(protos=[_proto("Dm", 2), _proto("Dm", 1)], i=0, table=table)
    iv = raised_sixth_forbid(protos=[_proto("Dm", 4), _proto("Dm", 1)], i=0, table=table)
    assert "minor" in ii and "diminished" not in ii and "major" in iv and "minor" not in iv


def check_before_a_dominant_or_in_major_nothing_is_forbidden() -> None:
    """The raised sixth rising to the leading tone (the next slot a dominant) is Bach's; major has no raised sixth."""
    table = _load_function_table()
    assert raised_sixth_forbid(protos=[_proto("Dm", 4), _proto("Dm", 5)], i=0, table=table) == frozenset()
    assert raised_sixth_forbid(protos=[_proto("Dm", 4), _proto("Dm", 2, secondary="A")], i=0, table=table) == \
        frozenset()
    assert raised_sixth_forbid(protos=[_proto("D", 6), _proto("D", 4)], i=0, table=table) == frozenset()
