"""Realised-surface port of the CP-SAT objective (objective_attack / objective_attack_duet).

The solver objective (design S11.12) attaches terms to the grid MODEL to reorder the
feasible set. A construct-and-select candidate (episode_exchange) is ALREADY realised,
so the same per-attack, voice-profiled weights are summed over its two realised note lines
to rank the candidates -- the S15 step-2 ranking. Same weights (subject soprano 40/10/-25,
countersubject bass 25/25/0; run 40; contrary 30 / suspension 40 / imperfect 15), same
reorder-never-remove role (S2 commitment 3). A scorer, not a solver; it reuses check_piece's
realised timeline primitives.

The realised surface makes the per-attack semantics automatic: a voice's note list is its
attacks, so consecutive-note continuity already spans held notes, and every position in the
onset union is an attack -- so the imperfect reward, fired per onset where both voices sound,
is per-attack by construction (objective_attack_duet #22). Dovetail is dropped (fork 4): under
a fixed rhythm it is constant across the ranked candidates and cannot move the argmax.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
    PIECE_STEP_MAX_SEMITONES,
)
from common.domain import Note
from theory.metre import is_strong_beat_onset

from checker.piece_checker_timeline import _note_index_at, _sounding_walk, _split_by_voice
from counterpoint.objective_attack import W_LEAP, W_REARTICULATION, W_RUN_CONTINUITY, W_STEP
from counterpoint.objective_attack_duet import W_CONTRARY, W_IMPERFECT, W_SUSPENSION


def objective_score(notes: list[Note], metre: tuple[int, int]) -> int:
    """The per-attack, voice-profiled objective over the realised surface: higher is more
    musical (profiled melodic runs, contrary motion, suspensions, imperfect thirds). The
    subject (voice 0) prices a repeat; the countersubject bass does not."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    return _melodic(by_voice) + _duet(by_voice, metre)


def _melodic(by_voice: dict[int, list[Note]]) -> int:
    total: int = 0
    for vid, vnotes in sorted(by_voice.items()):
        p: int = 0 if vid == 0 else 1   # 0 = soprano (subject), 1 = bass (countersubject)
        deltas: list[int] = [b.pitch - a.pitch for a, b in zip(vnotes, vnotes[1:])]
        for d in deltas:
            if d == 0:
                total -= W_REARTICULATION[p]
            elif abs(d) <= PIECE_STEP_MAX_SEMITONES:
                total += W_STEP[p]
            else:
                total += W_LEAP[p]
        for d0, d1 in zip(deltas, deltas[1:]):
            if d0 != 0 and d1 != 0 and (d0 > 0) == (d1 > 0):
                total += W_RUN_CONTINUITY
    return total


def _duet(by_voice: dict[int, list[Note]], metre: tuple[int, int]) -> int:
    voices: list[int] = sorted(by_voice)
    if len(voices) != 2:
        return 0
    a, b = by_voice[voices[0]], by_voice[voices[1]]
    onsets: list[Fraction] = sorted({n.onset for n in a} | {n.onset for n in b})
    a_s: list[Note | None] = _sounding_walk(vnotes=a, positions=onsets)
    b_s: list[Note | None] = _sounding_walk(vnotes=b, positions=onsets)
    total: int = 0
    for i in range(1, len(onsets)):
        total += _contrary(ap=a_s[i - 1], ac=a_s[i], bp=b_s[i - 1], bc=b_s[i], t=onsets[i])
    for i, t in enumerate(onsets):
        ac, bc = a_s[i], b_s[i]
        if ac is None or bc is None:
            continue
        strong: bool = is_strong_beat_onset(onset=t, metre=metre)
        total += _imperfect(ac=ac, bc=bc, strong=strong)
        if strong:
            total += _suspension(a=a, b=b, ac=ac, bc=bc, t=t)
    return total


def _contrary(ap: Note | None, ac: Note | None, bp: Note | None, bc: Note | None, t: Fraction) -> int:
    """Contrary motion at one grid step (dovetail dropped, fork 4)."""
    if ac is None or bc is None:
        return 0
    a_moved: bool = ac.onset == t and ap is not None and ac.pitch != ap.pitch
    b_moved: bool = bc.onset == t and bp is not None and bc.pitch != bp.pitch
    if a_moved and b_moved and (ac.pitch > ap.pitch) != (bc.pitch > bp.pitch):
        return W_CONTRARY
    return 0


def _imperfect(ac: Note, bc: Note, strong: bool) -> int:
    """An imperfect consonance (a 3rd/6th/10th: consonant AND NOT perfect) at this onset,
    with extra weight on a strong beat -- the pitch that sounds the third."""
    ivc: int = abs(ac.pitch - bc.pitch) % 12   # lawcheck: L028 pitch-class reduction, interval mod the 12-semitone octave
    if ivc not in PIECE_CONSONANT_SEMITONE_CLASSES or ivc in PIECE_PERFECT_SEMITONE_CLASSES:
        return 0
    return W_IMPERFECT + (W_IMPERFECT if strong else 0)


def _suspension(a: list[Note], b: list[Note], ac: Note, bc: Note, t: Fraction) -> int:
    """A voice sustaining a dissonance into the strong beat *t* and resolving it
    down by step -- the licensed suspension shape the objective rewards."""
    ivc: int = abs(ac.pitch - bc.pitch) % 12   # lawcheck: L028 pitch-class reduction, interval mod the 12-semitone octave
    if ivc in PIECE_CONSONANT_SEMITONE_CLASSES:
        return 0
    return sum(
        W_SUSPENSION for vnotes, cur in ((a, ac), (b, bc)) if _resolves_down(vnotes=vnotes, cur=cur, t=t)
    )


def _resolves_down(vnotes: list[Note], cur: Note, t: Fraction) -> bool:
    """*cur* is SUSTAINED into *t* (attacked earlier) and steps down to its
    contiguous successor."""
    if cur.onset >= t:
        return False
    idx: int | None = _note_index_at(vnotes=vnotes, position=t)
    if idx is None or idx + 1 >= len(vnotes):
        return False
    nxt: Note = vnotes[idx + 1]
    return nxt.onset == cur.onset + cur.duration and 0 < cur.pitch - nxt.pitch <= PIECE_STEP_MAX_SEMITONES
