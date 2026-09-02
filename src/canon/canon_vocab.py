# Degree convention: 1-based. Duration convention: whole-note units.

"""The cell vocabulary (spec section 6): every contiguous slice of the subject (and its
countersubjects, where the library supplies them) with at least `min_notes` notes -- the
cells the solver fills the generator's continuation with (design section 8, Fortspinnung
of the head). Deterministic order (line, then start, then length). Pure.
"""

from weave.weave_line import WeaveLine, sliced


def cell_vocabulary(
    *, subject: WeaveLine, extras: tuple[WeaveLine, ...] = (), min_notes: int = 2,
) -> tuple[WeaveLine, ...]:
    """Every contiguous slice of `subject` (then each of `extras`, the CS lines) with at
    least `min_notes` notes, each re-based to open on 0 (`weave_line.sliced`)."""
    assert min_notes >= 2, f"a cell is at least two notes, got min_notes={min_notes}"
    out: list[WeaveLine] = []
    for line in (subject, *extras):
        n: int = len(line.degrees)
        for start in range(n):
            for stop in range(start + min_notes, n + 1):
                out.append(sliced(line, start, stop))
    return tuple(out)
