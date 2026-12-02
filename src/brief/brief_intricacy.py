"""Intricacy choices admitted by each subject library frame."""

from common.constants import INTRICACY_LEVELS, INTRICACY_ORDINARY, INTRICACY_SOLO, WEAVE_LINE_COUNT


def intricacy_choices(*, invertible: bool, lines: int = 2) -> tuple[str, ...]:
    """Line frames do not select for counterpoint at the tenth or twelfth. `solo` composes the subject alone, a
    pair of one line, so it cannot seat the `WEAVE_LINE_COUNT` lines a three-part imitative piece needs (the
    exposition wants the subject, CS1 and CS2): it is offered only below that count."""
    levels: tuple[str, ...] = tuple(INTRICACY_LEVELS) if invertible else (INTRICACY_SOLO, INTRICACY_ORDINARY)
    return tuple(level for level in levels if level != INTRICACY_SOLO or lines < WEAVE_LINE_COUNT)


def resolve_invertible(*, merged: dict, intricacy: str) -> bool:
    """The genre's `invertible:` flag (sg_engaging_subjects_solution.md 4.6): whether its countersubject
    is drawn from the invertible library frame or from the LINE frame, whose countersubjects were chosen
    for their line. Defensive: external data, so a non-boolean throws; and `false` admits only the rungs a
    line frame can answer -- `rich` and above query the tenth and twelfth, which it never selects for."""
    invertible: object = merged.get("invertible", True)
    assert isinstance(invertible, bool), (
        f"invertible must be true or false, got {invertible!r}; fix the genre file"
    )
    assert intricacy in intricacy_choices(invertible=invertible), (
        f"invertible: false draws countersubjects chosen for their line, but intricacy {intricacy!r} "
        f"asks for double counterpoint at the tenth and twelfth; draw intricacy ordinary, or set "
        f"invertible: true"
    )
    return invertible
