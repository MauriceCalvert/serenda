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
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PIECE_STEP_MAX_SEMITONES, PIECE_VERTICAL_MIN_DURATION
from common.domain import Note

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import _pair_vertical_indices, _split_by_voice

# Minor/major second in semitones -- the literal adjacent clash the ear catches (as exposed_second_over_sustain).
_SECOND_CLASSES: frozenset[int] = frozenset({1, 2})
KIND: str = "unresolved_struck_second"


def unresolved_struck_second(
    notes: list[Note],
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    decided_from: Fraction | None = None,
) -> list[PieceFault]:
    """Every literal 2nd two voices strike together with neither resolving it by step (module docstring). With
    *decided_from* (a generator's search over lines still being written, `realizer.support_cost`), only the clashes
    DECIDED by the notes given: both voices' next notes present, the later of them at or after *decided_from* -- a note
    at the lines' frontier is undecided, never read as unresolved."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    voices: list[int] = sorted(by_voice)
    faults: list[PieceFault] = []
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_pair_faults(va=va, vb=vb, a=by_voice[va], b=by_voice[vb], retrieved_spans=retrieved_spans,
                                       decided_from=decided_from))
    return faults


def _undecided(*, a: list[Note], ia: int, b: list[Note], ib: int, decided_from: Fraction | None) -> bool:
    """Whether a search's clash is not yet decided by the notes given (`unresolved_struck_second`)."""
    if decided_from is None:
        return False
    if ia + 1 >= len(a) or ib + 1 >= len(b):
        return True
    return max(a[ia + 1].onset, b[ib + 1].onset) < decided_from


def _pair_faults(
    *, va: int, vb: int, a: list[Note], b: list[Note], retrieved_spans: tuple[tuple[Fraction, Fraction], ...],
    decided_from: Fraction | None,
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    for t, ia, ib in _pair_vertical_indices(a_notes=a, b_notes=b):
        na, nb = a[ia], b[ib]
        if na.onset != t or nb.onset != t or _in_spans(t, retrieved_spans):
            continue
        if abs(na.pitch - nb.pitch) not in _SECOND_CLASSES:
            continue
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        if _steps_on(line=a, idx=ia) or _steps_on(line=b, idx=ib):
            continue
        if _undecided(a=a, ia=ia, b=b, ib=ib, decided_from=decided_from):
            continue
        faults.append(PieceFault(
            kind=KIND, onset=t, voices=(va, vb),
            detail=(f"{midi(na.pitch)} and {midi(nb.pitch)} struck together a 2nd apart and NEITHER resolves by step "
                    f"-- both leap away, rest, hold or end (an untreated clash; Bach: 0 in the inventions and "
                    f"sinfonias)"),
        ))
    return faults


def _steps_on(*, line: list[Note], idx: int) -> bool:
    """The note at *idx* MOVES to a contiguous successor by a step: a resolution. A repeated note is none (docs/
    Tier3_Design/toccata.md S6s.9: capriccio Gm/1005 b16, the bass's D3 re-struck while the tenor's E-flat3 leapt a
    tritone, read as treated; Bach 0 -> 0 under this rule in the inventions and sinfonias)."""
    if idx + 1 >= len(line):
        return False
    cur, nxt = line[idx], line[idx + 1]
    return nxt.onset == cur.onset + cur.duration and 1 <= abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
