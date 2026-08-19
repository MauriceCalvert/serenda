"""D3 exposed-second gate: an escape tone leaping off a sustained second.

The two-voice-strict exposed second check_piece's whole-piece tiers miss
(finding 0313): a voice ATTACKS a literal 2nd against a partner that SUSTAINS
it, then does NOT resolve by step -- it leaps away, rests, or holds -- an
unresolved 2nd, exposed in bare two-voice texture. check_piece's strong-beat
dissonance tier skips weak beats, and its weak-beat exposed_second forgives a
step-approach (piece_checker_exposed_seconds._voice_leap_isolated), so this
class passes silently. Scoped to the D3 slice standard (certify_slice);
deliberately NOT wired into check_piece, where it would over-fire on real
Bach's fuller-texture echappees (design counterpoint_solver_legal_set.md
S13/S15). Reuses check_piece's realised timeline primitives -- the sanctioned
detector reuse, never a re-implementation.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PIECE_STEP_MAX_SEMITONES, PIECE_VERTICAL_MIN_DURATION
from common.domain import Note
from theory.metre import bar_length

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import (
    _is_pedal_at,
    _note_index_at,
    _note_sounding_at,
    _pair_common_offsets,
    _split_by_voice,
)

# Minor/major second in semitones -- the literal adjacent clash the ear catches.
_SECOND_CLASSES: frozenset[int] = frozenset({1, 2})
KIND: str = "exposed_second_over_sustain"


def exposed_second_over_sustain(
    notes: list[Note],
    metre: tuple[int, int],
) -> list[PieceFault]:
    """Every escape-tone-over-sustain second in the realised two-voice slice."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    bl: Fraction = bar_length(metre=metre)
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice)
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_pair_faults(
                va=va, vb=vb, a=by_voice[va], b=by_voice[vb], bl=bl,
            ))
    return faults


def _pair_faults(
    *, va: int, vb: int, a: list[Note], b: list[Note], bl: Fraction,
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    for t in _pair_common_offsets(a_notes=a, b_notes=b):
        na: Note | None = _note_sounding_at(vnotes=a, position=t)
        nb: Note | None = _note_sounding_at(vnotes=b, position=t)
        assert na is not None and nb is not None, "common offset lost a note"
        if abs(na.pitch - nb.pitch) not in _SECOND_CLASSES:
            continue
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        lower: list[Note] = a if na.pitch <= nb.pitch else b
        if _is_pedal_at(vnotes=lower, position=t, bl=bl):
            continue
        if (_unresolved(atk=a, atk_n=na, prt_n=nb, t=t)
                or _unresolved(atk=b, atk_n=nb, prt_n=na, t=t)):
            faults.append(PieceFault(
                kind=KIND, onset=t, voices=(va, vb),
                detail=(
                    f"{midi(na.pitch)} against {midi(nb.pitch)}: a voice attacks a held "
                    f"2nd and does not resolve by step -- it leaps away, rests, or holds "
                    f"(exposed unresolved 2nd over a sustain, finding 0313)"
                ),
            ))
    return faults


def _unresolved(*, atk: list[Note], atk_n: Note, prt_n: Note, t: Fraction) -> bool:
    """The attacking voice attacks the 2nd at *t*, the partner SUSTAINS it across
    the attacker's whole span, and the attacker does NOT resolve by step to a
    contiguous successor. A step (either direction) to the very next note is a
    passing/neighbour treatment and is spared; leaping away, a rest between
    (the finding-0313 shape), a re-struck repeat, or ending on the 2nd are all
    unresolved -- whatever the approach was."""
    if atk_n.onset != t:
        return False
    end: Fraction = t + atk_n.duration
    partner_covers: bool = prt_n.onset <= t and prt_n.onset + prt_n.duration >= end
    partner_sustains: bool = prt_n.onset < t or prt_n.duration > atk_n.duration
    if not (partner_covers and partner_sustains):
        return False
    idx: int | None = _note_index_at(vnotes=atk, position=t)
    assert idx is not None, "a voice sounds at its own onset"
    if idx + 1 >= len(atk):
        return True     # the 2nd ends the line, never resolved
    nxt: Note = atk[idx + 1]
    if nxt.onset != end:
        return True     # a rest follows -- the 2nd is abandoned (finding 0313)
    return not 0 < abs(nxt.pitch - atk_n.pitch) <= PIECE_STEP_MAX_SEMITONES
