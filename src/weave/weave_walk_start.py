# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's lawful STARTS (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C5). At the first walking
half bar a walk starts on a seat, after a lead-in from the foundation's own end (``weave_walk_half.lead_in``). The
joins from the foundation's last note before the episode (``weave_walk_step.prev_bass``) through the lead-in into the
seat are ``hard_ok``'s own N4 pairs (a step or a consonant leap within an octave as spelled, nothing repeated); and at
the first half bar ``hard_ok``'s treatment window is the whole line, so it also judges that note's and each lead-in
note's treatment against the uppers, each read with its neighbours -- the note before, the lead-in, the seat, never
the figure (C5b). A (seat, lead-in) whose history fails either yields no candidate under any figure of the plan.
``lawful_starts`` lists the others, in the search's order (the seats' order, then the lead-ins'), once per plan
(``WalkSearch.walk``); a walk whose reachable seats meet none of them returns at once -- exactly what enumerating their
candidates produced (none, no node spent, nothing cut).
"""
from collections.abc import Sequence

from common.domain import Note
from weave.weave_walk_against import treated_before
from weave.weave_walk_contour import spelled_ok
from weave.weave_walk_frame import Frame
from weave.weave_walk_half import lead_in
from weave.weave_walk_seat import BassNote, as_notes, pitch_of, seats

Start = tuple[int, list[BassNote]]      # the seat's position and the lead-in before it


def _joined(line: Sequence[BassNote]) -> bool:
    """Every join of *line* lawful: ``hard_ok``'s N4 pairs."""
    return all(a.pitch != b.pitch and spelled_ok(b.pos - a.pos, abs(b.pitch - a.pitch)) for a, b in zip(line, line[1:]))


def _opens(fr: Frame, line: list[BassNote], uppers: Sequence[Note]) -> bool:
    """*line* (the note before the walk, the lead-in, the seat) joins lawfully, and every note before the seat is
    treated against *uppers* -- each read with neighbours inside *line*, never the figure (C5b)."""
    return _joined(line) and treated_before(fr, as_notes(fr, line), uppers, len(line) - 1)


def lawful_starts(fr: Frame, k: int, before: Sequence[BassNote], uppers: Sequence[Note]) -> list[Start]:
    """Half bar *k*'s (seat, lead-in) starts whose history -- the joins from *before*'s last note into the seat, and
    that note's and the lead-in's treatment against the plan's *uppers* -- is lawful, in the search's order (module
    docstring)."""
    t = fr.halves[k]
    out: list[Start] = []
    for _member, pos in seats(fr, k):
        seat: BassNote = BassNote(pos, pitch_of(fr, pos, t), t, fr.quaver)
        out += [(pos, li) for li in lead_in(fr, k, pos) if _opens(fr, list(before[-1:]) + li + [seat], uppers)]
    return out
