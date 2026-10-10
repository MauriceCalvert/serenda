"""#0062 exposed weak-beat vertical seconds for the piece checker.

A literal vertical 2nd on a WEAK beat where at least one voice is
leap-isolated -- an exposed clang the strong-beat-scoped R015 check never
sees. A warning (D012). Split out of piece_checker (M008); re-exported
from checker.piece_checker.

The test at ONE vertical is `piece_checker_sonority.exposed_second` (G3d): the
grip search prices a grip's exposed second by that same function (L017).
"""

from fractions import Fraction

from common.domain import Note

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi
from checker.piece_checker_sonority import NO_MEMBERS, Members, exposed_second, leap_isolated, sounding
from checker.piece_checker_timeline import _note_index_at, _pair_vertical_indices


def _voice_leap_isolated(
    vnotes: list[Note],
    position: Fraction,
) -> bool:
    """True when the note sounding at *position* ATTACKS there and is both
    approached and left by leap (or has no contiguous step neighbour on
    either side) -- a melodically isolated note, neither a passing/neighbour
    tone nor a suspension.

    R015 forgives a vertical dissonance when EITHER voice treats it (one
    voice steps through as a passing/neighbour tone). That lenience is right
    on a strong beat, but it lets an exposed clang pass on a weak beat: when
    the OTHER voice is a clean neighbour yet THIS voice is plonked in by leap
    and leaps straight back out, the second is still audible as a wrong note.
    A sustained note (a held consonance or a suspension) is never isolated."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    return idx is not None and leap_isolated(vnotes, idx, position)


def _check_exposed_seconds(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    members: Members = NO_MEMBERS,
) -> list[PieceFault]:
    """#0062: a literal vertical 2nd on a WEAK beat where at least one voice
    is leap-isolated -- an exposed clang the strong-beat-scoped R015 check
    (`_check_strong_beat_dissonance`) never sees and whose either-voice
    lenience would wrongly forgive. A warning (D012): passing/neighbour 2nds
    stay free; this fires only on the isolated-leap sub-class.

    A SONORITY kind (G3d, `checker.piece_checker_sonority`): the 2nd may lie
    between any pitches the two parts sound (*members*: those struck with a
    line note); a member's leap isolation is its line note's."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_check_exposed_pair(
                va=va,
                vb=vb,
                a_notes=by_voice[va],
                b_notes=by_voice[vb],
                metre=metre,
                members=members,
            ))
    return faults


def _check_exposed_pair(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
    members: Members = NO_MEMBERS,
) -> list[PieceFault]:
    """The pair's exposed seconds: every common vertical the shared one-vertical test
    (`piece_checker_sonority.exposed_second`) reports, on the two parts' sounding pitches."""
    faults: list[PieceFault] = []
    for t, ia, ib in _pair_vertical_indices(a_notes=a_notes, b_notes=b_notes):
        second: tuple[int, int] | None = exposed_second(
            at=t, a_line=a_notes, ia=ia, a_pitches=sounding(a_notes[ia], members),
            b_line=b_notes, ib=ib, b_pitches=sounding(b_notes[ib], members), metre=metre)
        if second is None:
            continue
        faults.append(PieceFault(
            kind="exposed_second",
            onset=t,
            voices=(va, vb),
            detail=(
                f"exposed vertical 2nd ({midi(second[0])} against {midi(second[1])}) on a weak "
                f"beat: a voice is leap-isolated (leapt in and out), so the "
                f"clash is unprepared and unresolved (#0062)"
            ),
        ))
    return faults
