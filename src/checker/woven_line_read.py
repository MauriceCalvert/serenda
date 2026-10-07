# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""One planned LINE read on one part of the final notes, for the entry and line fidelity checks
(docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S5, S6: E1-E5, E16).

``statement_at`` (the shared pitch matcher) says which of the line's owed notes are kept, missing, late, short or off
their label; this read adds what those checks need beside it: the note at each owed onset, each such note's reference
(its diatonic position less the line's pitch level, from PITCH), the line's reference as the MOST COMMON one (so one
wrong note is named as ``bent`` instead of hiding the whole line), and, per note, the edit that explains its deletion
or its shortening -- the edit whose result is exactly what sounds, never merely one at the same place.
"""
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate

from checker.subject_statement_scan import Statement, diatonic_position, statement_at
from checker.woven_fidelity_types import FidelityInput
from common.domain import Note
from common.domain_realisation import NoteEdit

_STEPS: int = 7
_HALF: int = 3


def breathed_tail(durations: Sequence[Fraction], delay: Fraction) -> int:
    """The tail notes a line entering *delay* late drops so it ends BY the bar line, never its head (a stretto
    follower, a dovetailed companion): ``weave_line.breathe_tail`` restated once for every checker (a checker never
    imports weave/), the rule's expected value."""
    ends: list[Fraction] = list(accumulate(durations))
    return len(durations) - max(1, sum(1 for end in ends if end <= ends[-1] - delay))


def fold(steps: int) -> int:
    """A diatonic step count, octave-equivalent, folded into [-3, 3]."""
    step: int = steps % _STEPS
    return step - _STEPS if step > _HALF else step


@dataclass(frozen=True)
class LineRead:
    """The line on one part (module docstring): ``notes`` and ``refs`` by line index, the most common ``reference``,
    the ``bent`` indices off it, and the explaining ``edits`` by line index."""
    statement: Statement
    notes: dict[int, Note]
    refs: dict[int, int]
    reference: int | None
    bent: tuple[int, ...]
    edits: dict[int, NoteEdit]

    @property
    def found(self) -> bool:
        """The line sounds here: one reference holds and its head is on it (or an edit names the head's absence)."""
        return self.reference is not None and (self.refs.get(0) == self.reference or 0 in self.edits)


def _explains(edit: NoteEdit, note: Note | None, written: Fraction) -> bool:
    if note is None:
        return edit.after is None
    return edit.after is not None and note.duration != written and edit.after[1] == note.duration


def read_line(inp: FidelityInput, *, part: int, onset: Fraction, durations: Sequence[Fraction],
              levels: Sequence[int], inverted: bool) -> LineRead:
    """The line (``durations``, its pitch ``levels``, inverted or not) read on *part* from *onset* (module docstring)."""
    voice_notes: list[Note] = inp.voice_notes(part)
    statement: Statement = statement_at(voice_notes=voice_notes, onset=onset, durations=durations, levels=levels,
                                        inverted=inverted, reading=inp.reading)
    at: dict[Fraction, Note] = {n.onset: n for n in voice_notes}
    owed: list[Fraction] = [onset + s for s in accumulate(durations[:-1], initial=Fraction(0))]
    notes: dict[int, Note] = {i: at[o] for i, o in enumerate(owed) if o in at}
    sign: int = -1 if inverted else 1
    positions = {i: diatonic_position(n, inp.reading) for i, n in notes.items()}
    refs: dict[int, int] = {i: p - sign * levels[i] for i, p in positions.items() if p is not None}
    common = Counter(refs.values()).most_common(1)
    reference: int | None = common[0][0] if common else None
    edits: dict[int, NoteEdit] = {i: e for i, o in enumerate(owed) for e in inp.edits
                                  if (e.voice, e.onset) == (part, o) and _explains(e, notes.get(i), durations[i])}
    return LineRead(statement=statement, notes=notes, refs=refs, reference=reference,
                    bent=tuple(i for i, r in refs.items() if r != reference), edits=edits)
