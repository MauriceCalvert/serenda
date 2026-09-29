"""Which slots of a proto grid DRAW their quality (S18) -- the slots Q3 governs.

Q3 (`quality_invariants.check_no_repeated_quality`) is the draw's no-repeat preference, so it governs a pair
only where the draw chose at least one of the two qualities. A grid carries no mark of which slots drew; the
resolver's own two predicates decide it, read here once for the whole grid: the forced dominant
(`harmonic_planner_resolve._should_force_dominant`) and the draw's branch (`quality_draw.draws_quality`).
"""
from planner.harmonic_planner_functions import _load_function_table
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import _should_force_dominant
from planner.quality_draw import draws_quality
from theory.harmony import parse_key


def drawn_slots(*, protos: list[Proto]) -> frozenset[int]:
    """The indices of *protos* whose slot DRAWS its quality, as `resolve_protos` resolves them (one slot per
    proto, in order): every other slot's quality is authored -- a forced or secondary dominant, a Picardy tonic."""
    table: dict[str, dict[int, tuple[str, str]]] = _load_function_table()
    return frozenset(
        i for i, p in enumerate(protos)
        if draws_quality(proto=p, force=_should_force_dominant(
            proto=p, protos=protos, i=i, table=table,
            function=table[parse_key(key=p.local_key)[1]][p.root_degree][1])))
