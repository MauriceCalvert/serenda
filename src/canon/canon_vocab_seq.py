# Degree convention: 1-based. Duration convention: whole-note units.

"""SEQUENCED cells -- Fortspinnung as vocabulary (canon_breathing_solution.md Stage C, spec S4.1).

Bob heard the third complaint as *"the idea disappears after bar 7"*, and the cause is not a rut:
the span schedule already stopped the dux repeating itself verbatim. It is that nothing RESTATES a
placed cell TRANSPOSED. Fortspinnung -- a head motif sequenced a step down, two or three times --
is named in the design's section 8 and had no entry in the vocabulary, so the solver could not
choose it however the schedule was drawn.

A sequenced cell is one more candidate, gated exactly like every other (design section 4.4): it
asks the strict pair for nothing, adds no cost term and no veto, and a span that draws the `seq`
family merely orders these cheapest. `step` is the DESCENT per restatement in diatonic steps and is
positive; restatement r sits `step * r` below the head, so the cell falls -- which is the direction
Bach's canonic sequences take (design section 2.3). The name records the shift with its sign, so
`S[0:4]~seq(-1x3)` reads as the music does.
"""

from canon.canon_rhythm import max_fast_run as _fast_run
from weave.weave_line import WeaveLine, sliced

_DEGREES_PER_OCTAVE: int = 7
# The longest HEAD a sequence restates. Bach's sequenced motif is about a beat -- four or five
# notes at the canon's own base value -- and a longer head restated three times would fill the body
# with one gesture rather than spinning it (design section 2.3).
_SEQ_HEAD_MAX: int = 5


def sequenced(*, cell: WeaveLine, step: int, reps: int) -> WeaveLine:
    """`cell` restated `reps` times, each restatement a further `step` diatonic steps DOWN.

    Rhythm (and the breath a note may take, Stage A2) is kept verbatim: a sequence restates the
    motif, it does not re-time it. The degrees follow the shifted pitch levels from the cell's own
    opening degree: the degree rotation a placement's `level` makes (`weave_place.realize_line`) for the
    same shift (the standalone `weave_line.transposed` it used to cite was deleted at the parts core's W)."""
    assert step >= 1, f"a sequence descends by at least one diatonic step, got step={step}"
    assert reps >= 2, f"a sequence is at least two statements, got reps={reps}"
    levels: tuple[int, ...] = tuple(
        pl - step * r for r in range(reps) for pl in cell.pitch_levels)
    held = cell.sounding if cell.sounding is not None else None
    return WeaveLine(
        tuple(((cell.degrees[0] - 1 + pl) % _DEGREES_PER_OCTAVE) + 1 for pl in levels),
        cell.durations * reps, levels, f"{cell.name}~seq({-step:+d}x{reps})",
        None if held is None else held * reps)


def sequenced_cells(
    *, subject: WeaveLine, sequences: tuple[tuple[int, int], ...], min_notes: int, run_cap: int,
) -> tuple[WeaveLine, ...]:
    """Every HEAD slice of `subject` (`[0:k]`, `min_notes <= k <= 5`) spun through every
    `(step, reps)` shape, in deterministic order.

    The run cap is applied to the CONCATENATION, not to the head: three restatements of a fast head
    make one long fast run across their seams, which is precisely the unbroken passage the breathing
    cap exists to refuse (design 11.5). A cap of 0 is off, as everywhere else."""
    out: list[WeaveLine] = []
    hi: int = min(_SEQ_HEAD_MAX, len(subject.degrees))
    for stop in range(min_notes, hi + 1):
        head = sliced(subject, 0, stop)
        for step, reps in sequences:
            line = sequenced(cell=head, step=step, reps=reps)
            if run_cap and _fast_run(line.durations) > run_cap:
                continue
            out.append(line)
    return tuple(out)
