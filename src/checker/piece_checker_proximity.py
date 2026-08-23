"""Perceptual proximity: a dissonance resolved by LEAP must be the NEAREST pitch.

Operator ruling 2026-08-19. The echappee rule (step in, leap out) governs NOTATION -- which voice a
non-chord tone belongs to and how it resolves on paper. It says nothing about which resolution the
EAR picks. By auditory stream segregation (Bregman) the ear resolves a dissonance to the nearest
available pitch, ACROSS voice labels. So a dissonance that resolves by LEAP is heard as resolving
instead into whatever OTHER voice sounds nearer to it than its own leap-resolution does -- a phantom
cross-voice resolution. The bar-16 trap: upper C4 over lower B3 leaps an octave up to C5, but B3 is
a semitone away, so the ear takes B3 -- the notated echappee-up reads as a resolution DOWN into the
bass.

RULE: a note that (a) is dissonant against another voice and (b) resolves by LEAP (its contiguous
successor is more than a step away) is a violation when, at the instant it sounds, any other voice
lies as close or CLOSER to it than that leap-resolution. A CADENCE-SCOPED error (D012, operator
ruling 2026-08-23): it gates the piece inside an authentic-cadence span, a warning elsewhere -- but
stays a hard fault UNCONDITIONALLY at the context-free two-voice subject/seat gates
(TWO_VOICE_HARD_ERROR_KINDS / PAIR_GATE_HARD_KINDS), which have no span context. Fix upstream so it is
never generated where it gates. In two voices this reduces to: the other voice's simultaneous pitch is
<= the leap distance from a note it is dissonant with, which then leaps.

SCOPE (operator ruling 2026-08-23, finding 0314; D012): the rule is scoped OUT of an episode's directed
FREE TAIL (`_check_masked_resolutions(free_tail_spans=)`) -- there the fault is not PRODUCED at all.
D012 forbids a Fux-strict rule applied uniformly across all phrase positions; a directed 2-voice
transition is fast running figuration that idiomatically sheds its leading tone by leap (Bach produces
masked resolutions freely in 2-voice -- ~4.7/movement in the gold-standard corpus -- and a blind ear
read heard no defect at the trigger). The phantom needs a sustained dissonant sonority; a glancing
sixteenth in a run does not carry it. Outside the free tail the fault is still produced at every
position; its SEVERITY is then cadence-scoped (error at an authentic cadence, warning elsewhere) in
`piece_checker_spans._assign_severities` -- the two scopes compose (free-tail removes the fault;
cadence-scope tiers what remains).
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_STEP_MAX_SEMITONES
from common.domain import Note

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import _note_sounding_at

KIND: str = "masked_resolution"


def _nearest_masker(
    *, cur: Note, leap: int, others: list[int], by_voice: dict[int, list[Note]],
) -> tuple[int, Note] | None:
    """The (voice, pitch) of the nearest OTHER voice that masks *cur*'s leap-resolution: *cur*
    must be dissonant against at least one sounding voice, and the nearest sounding voice must lie
    within *leap* of *cur* (as close or closer than the resolution). None when the resolution is
    the nearest pitch (clean)."""
    sounding: list[tuple[int, Note]] = []
    for w in others:
        p: Note | None = _note_sounding_at(vnotes=by_voice[w], position=cur.onset)
        if p is not None:
            sounding.append((w, p))
    if not sounding:
        return None
    dissonant: bool = any(
        abs(p.pitch - cur.pitch) % 12 not in PIECE_CONSONANT_SEMITONE_CLASSES for _, p in sounding
    )
    if not dissonant:
        return None
    near_w, near_p = min(sounding, key=lambda wp: abs(wp[1].pitch - cur.pitch))
    if abs(near_p.pitch - cur.pitch) <= leap:
        return near_w, near_p
    return None


def _check_masked_resolutions(
    by_voice: dict[int, list[Note]],
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[PieceFault]:
    """Every dissonance-resolved-by-leap whose resolution is undercut by a nearer voice (design
    S16.4). An error: a leap-resolution the ear does not follow because a nearer pitch steals it.

    *free_tail_spans* scopes the rule OUT of an episode's directed free tail (operator ruling
    2026-08-23, finding 0314). D012 forbids applying a Fux-strict rule uniformly across all phrase
    positions; a directed 2-voice transition is fast running figuration that idiomatically sheds its
    leading tone by leap (Bach does this; a blind ear read of the trigger heard no defect, and the
    corpus shows Bach produces masked resolutions freely in 2-voice). The phantom needs a sustained
    dissonant sonority to arise; a glancing sixteenth in a run does not carry it. Default () exempts
    nothing, so every other position -- and the episode-seat cross-rep check that passes no spans --
    is unchanged."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice)
    for v in voices:
        others: list[int] = [w for w in voices if w != v]
        vnotes: list[Note] = by_voice[v]
        for idx in range(len(vnotes) - 1):
            cur: Note = vnotes[idx]
            if _in_spans(cur.onset, free_tail_spans):
                continue                       # directed free tail: fast figuration, not a phantom
            nxt: Note = vnotes[idx + 1]
            if nxt.onset != cur.onset + cur.duration:
                continue                       # a rest follows -- not a leap-resolution
            leap: int = abs(nxt.pitch - cur.pitch)
            if leap <= PIECE_STEP_MAX_SEMITONES:
                continue                       # resolves by step, not by leap
            masker = _nearest_masker(cur=cur, leap=leap, others=others, by_voice=by_voice)
            if masker is None:
                continue
            near_w, near_p = masker
            faults.append(PieceFault(
                kind=KIND, onset=cur.onset, voices=(v, near_w),
                detail=(
                    f"{midi(cur.pitch)} resolves by leap to {midi(nxt.pitch)} ({leap} st), but "
                    f"{midi(near_p.pitch)} sounds only {abs(near_p.pitch - cur.pitch)} st away in "
                    f"another voice -- nearer than the resolution, so the ear takes it as a "
                    f"cross-voice resolution (masked resolution)"
                ),
            ))
    return faults
