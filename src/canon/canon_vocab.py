# Degree convention: 1-based. Duration convention: whole-note units.

"""The cell vocabulary (spec section 6): every contiguous slice of the subject (and its
countersubjects, where the library supplies them) with at least `min_notes` notes -- the
cells the solver fills the generator's continuation with (design section 8, Fortspinnung
of the head). Deterministic order (line, then start, then length). Pure.

Each cell also carries a FAMILY -- head, tail or cs -- read off the slice's own name, which
`weave_line.sliced` stamps as `<line>[start:stop]`. The span schedule (design section 8) draws a
family per span and the cost prefers a cell of that family, so the continuation changes material
across the body instead of re-choosing one cheapest cell forever.
"""

from canon.canon_rhythm import max_fast_run as _fast_run
from weave.weave_line import WeaveLine, sliced

# A countersubject line is named `CS1` / `CS2` by the engine, a subject line `S`; a slice keeps its
# origin in its own name, so the family is read off the name and never re-derived from the notes.
_CS_PREFIX: str = "CS"
_HEAD_MARK: str = "[0:"


def cell_family(name: str) -> str:
    """The family of a cell, from the slice name `weave_line.sliced` stamps: a countersubject
    slice is `cs`, a slice opening its line is a `head`, anything else a `tail`."""
    if name.startswith(_CS_PREFIX):
        return "cs"
    return "head" if _HEAD_MARK in name else "tail"


def cell_vocabulary(
    *, subject: WeaveLine, extras: tuple[WeaveLine, ...] = (), min_notes: int = 2,
    run_cap: int = 0,
) -> tuple[WeaveLine, ...]:
    """Every contiguous slice of `subject` (then each of `extras`, the CS lines) with at
    least `min_notes` notes, each re-based to open on 0 (`weave_line.sliced`). When `run_cap`
    is set (the breathing non-octave canon, design 11.5) a slice whose OWN fast run exceeds the cap
    is dropped, so no cell can inject an unbroken fast passage; `run_cap` 0 keeps every slice
    (byte-unchanged)."""
    assert min_notes >= 2, f"a cell is at least two notes, got min_notes={min_notes}"
    out: list[WeaveLine] = []
    for line in (subject, *extras):
        n: int = len(line.degrees)
        for start in range(n):
            for stop in range(start + min_notes, n + 1):
                cell = sliced(line, start, stop)
                if run_cap and _fast_run(cell.durations) > run_cap:
                    continue
                out.append(cell)
    return tuple(out)
