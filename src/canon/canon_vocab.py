# Degree convention: 1-based. Duration convention: whole-note units.

"""The cell vocabulary (spec section 6): every contiguous slice of the subject (and its
countersubjects, where the library supplies them) with at least `min_notes` notes -- the
cells the solver fills the generator's continuation with (design section 8, Fortspinnung
of the head). Deterministic order (line, then start, then length). Pure.

Each cell also carries a FAMILY -- head, tail, cs or seq -- read off the slice's own name, which
`weave_line.sliced` stamps as `<line>[start:stop]` and `canon_vocab_seq.sequenced` extends with
`~seq(...)`. The span schedule (design section 8) draws a family per span and the cost prefers a
cell of that family, so the continuation changes material across the body instead of re-choosing
one cheapest cell forever.

The SEQUENCED cells are the Fortspinnung entry (design Stage C): a head restated a fixed diatonic
step down, two or three times. Without them nothing in the vocabulary restates a placed cell
TRANSPOSED, so however the schedule is drawn the idea can only recur at pitch or not at all.
"""

from canon.canon_rhythm import max_fast_run as _fast_run
from canon.canon_vocab_seq import sequenced_cells
from weave.weave_line import WeaveLine, sliced

# A countersubject line is named `CS1` / `CS2` by the engine, a subject line `S`; a slice keeps its
# origin in its own name, so the family is read off the name and never re-derived from the notes.
_CS_PREFIX: str = "CS"
_HEAD_MARK: str = "[0:"
# The mark `canon_vocab_seq.sequenced` stamps. Tested FIRST: a sequenced head carries `[0:` too
# (it is built from one), and what it IS is a sequence.
_SEQ_MARK: str = "~seq("


def cell_family(name: str) -> str:
    """The family of a cell, from the slice name `weave_line.sliced` stamps: a SEQUENCED cell is
    `seq`, a countersubject slice is `cs`, a slice opening its line is a `head`, anything else a
    `tail`."""
    if _SEQ_MARK in name:
        return "seq"
    if name.startswith(_CS_PREFIX):
        return "cs"
    return "head" if _HEAD_MARK in name else "tail"


def cell_vocabulary(
    *, subject: WeaveLine, extras: tuple[WeaveLine, ...] = (), min_notes: int = 2,
    run_cap: int = 0, sequences: tuple[tuple[int, int], ...] = (),
    reshape_rhythm: bool = False,
) -> tuple[WeaveLine, ...]:
    """Every contiguous slice of `subject` (then each of `extras`, the CS lines) with at
    least `min_notes` notes, each re-based to open on 0 (`weave_line.sliced`), followed by the
    SEQUENCED head cells for each `(step, reps)` of `sequences` (empty = none, byte-unchanged).
    When `run_cap` is set (the breathing non-octave canon, design 11.5) a slice whose OWN fast run
    exceeds the cap is dropped, so no cell can inject an unbroken fast passage; `run_cap` 0 keeps
    every slice (byte-unchanged)."""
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
                if not reshape_rhythm or cell.sounding is not None:
                    continue
                rhythm = cell.durations[::-1]
                if rhythm != cell.durations and (not run_cap or _fast_run(rhythm) <= run_cap):
                    out.append(WeaveLine(cell.degrees, rhythm, cell.pitch_levels, f"{cell.name}~rhythm"))
    out.extend(sequenced_cells(subject=subject, sequences=sequences, min_notes=min_notes,
                               run_cap=run_cap))
    return tuple(out)
