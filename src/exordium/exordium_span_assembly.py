"""Final assembly for the exordium span renderer.

assemble_notes takes the per-voice raw notes accumulated by render_exordium,
runs the joint chromatic spelling over ALL voices together (spell_lines), lays
them out as Notes, and ties any counter-subject suspension repeat. Lifted
verbatim out of render_exordium (M008): the ordering, spelling and tie calls
are unchanged.
"""

from fractions import Fraction

from common.domain import HarmonicGrid, Note
from theory.grid_harmony import spell_lines
from theory.harmony import tie_suspensions

from common.domain_line_plan import RawNote as RawNote


def assemble_notes(
    *,
    raw_by_voice: dict[int, list[RawNote]],
    harmonic_grid: HarmonicGrid,
    metre: tuple[int, int],
    entry_starts: frozenset[Fraction],
) -> list[Note]:
    """Spell and lay out the accumulated raw notes into Notes, then tie
    suspensions.

    Chromatic spelling runs over ALL voices together (spell_lines,
    v1_3_plan item 4): the exposition's voices agree on one mode per slot --
    the bar-4 false relation of the v1.2 Am pieces (#0014) cannot recur.

    Tie suspensions (#0037, A007): the exposition's counter-subject may carry a
    re-articulated suspension repeat; merge it through the same shared tie the
    statement realiser (the CS gate) and the entry/episode renderers use, so the
    exposition shows the suspension the gate approved rather than an R015
    re-articulation. Byte-identical off the suspension path (no equal-pitch
    strong-beat repeat to merge). The exposition window holds several of the
    plan's ENTRY spans, so the tie stops at each one's start (*entry_starts*,
    R016): a subject that ends on the countersubject's first pitch re-strikes it
    at the answer's barline instead of holding across it."""
    notes: list[Note] = []
    ordered: list[tuple[int, list[RawNote]]] = (
        sorted(raw_by_voice.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), pitches_v in zip(ordered, spelled_lines):
        for (note_onset, actual, degree, _nat), pitch in zip(items, pitches_v):
            notes.append(Note(
                pitch=pitch, onset=note_onset, duration=actual,
                voice=voice, degree=degree,
            ))
    return tie_suspensions(notes=notes, metre=metre, boundaries=entry_starts)
