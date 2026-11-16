"""A SECOND STRUCK IN TWO VOICES AT ONCE THAT NEITHER RESOLVES -- the clash R015 files with Bach's own accented
dissonance (data/mined/_readme.md, the 2026-10-09 re-mine; Bob's BLOCKER on organ trio F/6 bar 32).

Two voices ATTACK a literal 2nd on the same onset, both at least the checker's vertical minimum long, and NEITHER
MOVES to a contiguous successor by a step: each leaps away, rests, holds, repeats its note or ends (a repeated note was
read as a step until toccata.md S6s.9). R015
(`unprepared_dissonance`) reports a strong-beat dissonance neither voice prepared, and Bach commits it (37 in the 15
inventions, `checker_bach_calibration.md` S1) -- a treated accented dissonance resolves in one voice. This is the
clash NO voice treats: measured on the engine's own reading of Bach (`analysis.proof.corpus_check.movement_notes`),
0 in the inventions' 474 bars and the sinfonias' 544. An ERROR (his ear approved, 2026-10-09): an error tier that
refuses none of Bach, and hard at the weave's own gate (`weave_gate.WEAVE_HARD_KINDS`) -- as a warning it moved no note,
the weave admitting it off a cadence. Scoped out of a verbatim retrieved cadence gesture, as every sibling check is.

A SONORITY kind (G3d, `checker.piece_checker_sonority`): every pitch one part strikes is read against every pitch the
other strikes at that onset (a line note and the members struck with it), and a pitch steps on when its part's next
contiguous attack sounds any pitch within a step of it. A 2nd inside one part (one hand) is not this kind. The literal
2nd (`struck_second`) and the step-on test (`steps_on_any`) are the sonority module's, which the grip search's veto
calls too (L017).
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PIECE_VERTICAL_MIN_DURATION
from common.domain import Note
from theory.voice_line import voice_members

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_sonority import Members, sounding, steps_on_any, struck_second
from checker.piece_checker_timeline import _pair_vertical_indices, _split_by_voice

KIND: str = "unresolved_struck_second"


def unresolved_struck_second(
    notes: list[Note],
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    decided_from: Fraction | None = None,
    open_at: tuple[Fraction, ...] = (),
) -> list[PieceFault]:
    """Every literal 2nd two voices strike together with neither resolving it by step (module docstring). With
    *decided_from* (a generator's search over lines still being written, `realizer.support_cost`), only the clashes
    DECIDED by the notes given: both voices' next notes present, the later of them at or after *decided_from* -- a note
    at the lines' frontier is undecided, never read as unresolved.

    *open_at* (a planner judging one span before its neighbour is written, `planner.entry_planner_build`): the onsets
    where unwritten material begins. A clash is OPEN, and not reported, where one of its notes is its voice's last in
    the notes given and ends exactly at one of them: that voice's next attack is the neighbour's, contiguous, and may
    yet step on. A voice that rests before the frontier cannot (a step must be contiguous, `_steps_on`), so a clash
    only such voices could treat is decided now."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    members: Members = voice_members(notes=notes)
    voices: list[int] = sorted(by_voice)
    faults: list[PieceFault] = []
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_pair_faults(va=va, vb=vb, a=by_voice[va], b=by_voice[vb], members=members,
                                       retrieved_spans=retrieved_spans, decided_from=decided_from,
                                       open_at=open_at))
    return faults


def _open(*, line: list[Note], idx: int, open_at: tuple[Fraction, ...]) -> bool:
    """The note at *idx* is its voice's last in the notes given and ends where unwritten material begins
    (`unresolved_struck_second`'s *open_at*): the neighbour's first attack may still step on from it."""
    note: Note = line[idx]
    return idx + 1 >= len(line) and any(note.onset + note.duration == at for at in open_at)


def _undecided(*, a: list[Note], ia: int, b: list[Note], ib: int, decided_from: Fraction | None) -> bool:
    """Whether a search's clash is not yet decided by the notes given (`unresolved_struck_second`)."""
    if decided_from is None:
        return False
    if ia + 1 >= len(a) or ib + 1 >= len(b):
        return True
    return max(a[ia + 1].onset, b[ib + 1].onset) < decided_from


def _pair_faults(
    *, va: int, vb: int, a: list[Note], b: list[Note], members: Members,
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...], decided_from: Fraction | None,
    open_at: tuple[Fraction, ...],
) -> list[PieceFault]:
    """The pair's faults: at each onset both parts attack, the first pitch pair (one sounding pitch of each part,
    `piece_checker_sonority.sounding`) a literal 2nd apart that neither part steps on from."""
    faults: list[PieceFault] = []
    for t, ia, ib in _pair_vertical_indices(a_notes=a, b_notes=b):
        na, nb = a[ia], b[ib]
        if na.onset != t or nb.onset != t or _in_spans(t, retrieved_spans):
            continue
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        clash: tuple[int, int] | None = next(
            ((pa, pb) for pa in sounding(na, members) for pb in sounding(nb, members)
             if struck_second(pa, pb)
             and not _steps_on(line=a, idx=ia, pitch=pa, members=members)
             and not _steps_on(line=b, idx=ib, pitch=pb, members=members)), None)
        if clash is None or _undecided(a=a, ia=ia, b=b, ib=ib, decided_from=decided_from):
            continue
        if _open(line=a, idx=ia, open_at=open_at) or _open(line=b, idx=ib, open_at=open_at):
            continue
        faults.append(PieceFault(
            kind=KIND, onset=t, voices=(va, vb),
            detail=(f"{midi(clash[0])} and {midi(clash[1])} struck together a 2nd apart and NEITHER resolves by "
                    f"step -- both leap away, rest, hold or end (an untreated clash; Bach: 0 in the inventions and "
                    f"sinfonias)"),
        ))
    return faults


def _steps_on(*, line: list[Note], idx: int, pitch: int, members: Members) -> bool:
    """*pitch*, struck by the note at *idx* (its line note or a member), MOVES on by step: the voice's next
    CONTIGUOUS attack sounds a pitch a step from it (`steps_on_any`; a repeat is none, toccata.md S6s.9)."""
    if idx + 1 >= len(line):
        return False
    cur, nxt = line[idx], line[idx + 1]
    return nxt.onset == cur.onset + cur.duration and steps_on_any(nxt=sounding(nxt, members), pitch=pitch)
