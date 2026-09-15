"""#0062 exposed weak-beat vertical seconds for the piece checker.

A literal vertical 2nd on a WEAK beat where at least one voice is
leap-isolated -- an exposed clang the strong-beat-scoped R015 check never
sees. A warning (D012). Split out of piece_checker (M008); re-exported
from checker.piece_checker.
"""

from fractions import Fraction

from common.constants import (
    PIECE_STEP_MAX_SEMITONES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import Note
from theory.metre import bar_length, is_strong_beat_onset

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import (
    _is_pedal_index,
    _note_index_at,
    _pair_vertical_indices,
)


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
    return idx is not None and _leap_isolated_index(vnotes=vnotes, idx=idx, position=position)


def _leap_isolated_index(vnotes: list[Note], idx: int, position: Fraction) -> bool:
    """`_voice_leap_isolated` for the note at *idx*, the one sounding at *position*."""
    cur: Note = vnotes[idx]
    if cur.onset < position:
        return False
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    approached_by_step: bool = (
        prv is not None
        and prv.onset + prv.duration == cur.onset
        and 0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    left_by_step: bool = (
        nxt is not None
        and nxt.onset == cur.onset + cur.duration
        and 0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    return not approached_by_step and not left_by_step


def _check_exposed_seconds(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    """#0062: a literal vertical 2nd on a WEAK beat where at least one voice
    is leap-isolated -- an exposed clang the strong-beat-scoped R015 check
    (`_check_strong_beat_dissonance`) never sees and whose either-voice
    lenience would wrongly forgive. A warning (D012): passing/neighbour 2nds
    stay free; this fires only on the isolated-leap sub-class."""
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
            ))
    return faults


def _check_exposed_pair(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    bl: Fraction = bar_length(metre=metre)
    for t, ia, ib in _pair_vertical_indices(a_notes=a_notes, b_notes=b_notes):
        # Strong beats are the existing guard's job; a strong-beat exposed
        # second is already an unprepared_dissonance. This is the weak-beat
        # complement, so they never double-flag.
        if is_strong_beat_onset(onset=t, metre=metre):
            continue
        na: Note = a_notes[ia]
        nb: Note = b_notes[ib]
        # A LITERAL adjacent second only -- the muddy close clash the ear
        # catches, not a compound 9th and not the wider dissonances (4ths,
        # 7ths) that are idiomatic in passing on a weak beat.
        if not (0 < abs(na.pitch - nb.pitch) <= PIECE_STEP_MAX_SEMITONES):
            continue
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        lower_notes, lower_idx = (a_notes, ia) if na.pitch <= nb.pitch else (b_notes, ib)
        if _is_pedal_index(vnotes=lower_notes, idx=lower_idx, bl=bl):
            continue
        if not (
            _leap_isolated_index(vnotes=a_notes, idx=ia, position=t)
            or _leap_isolated_index(vnotes=b_notes, idx=ib, position=t)
        ):
            continue
        faults.append(PieceFault(
            kind="exposed_second",
            onset=t,
            voices=(va, vb),
            detail=(
                f"exposed vertical 2nd ({midi(na.pitch)} against {midi(nb.pitch)}) on a weak "
                f"beat: a voice is leap-isolated (leapt in and out), so the "
                f"clash is unprepared and unresolved (#0062)"
            ),
        ))
    return faults
