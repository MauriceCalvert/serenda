"""Chord-statement acceptance for a certified-exchange seat (thin-two-part / #0314).

`rank_seated` certifies a development for voice-leading and register but is BLIND to the
episode's harmonic grid, so it can seat a clean two-voice line that leaves a moving half-bar
slot's root or third silent. These two helpers are the seat's grid-aware acceptance check; they
live in their own module so `render_certified_exchange` stays under the M008 cap. Split is a pure
symbol move -- `render_certified_exchange` imports and re-exports them, and reaches nothing here
that it did not already reach.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from episode.render_certified_context import result_notes
from episode.render_repetition_frame import _RepFrame
from episode.render_types import RepetitionResult, _EpisodeContext


def _slot_stated(*, heard: frozenset[int], slot: HarmonicSlot) -> bool:
    """True iff *heard* (pitch classes sounding in the slot window) covers the slot's chord
    tones -- the root, the chordal third and any diminished-fifth or seventh; the perfect fifth
    is omissible. This is DELIBERATELY stricter than the piece checker
    (`check_chord_stated`): since the operator's 2026-08-24 ruling the checker no longer requires
    the perfect third (it is implied by the tonal line, corpus 11-18% omitted), but the certified
    DEVELOPMENT is the genre's showcase, so its seat gate still prefers a candidate that spells
    the full triad -- a third-omitting development is passed over for a fuller one, and only when
    NONE states the third does the rep fall through (to the joint solve, whose surface is now
    checker-clean either way). So this is a quality bias for the showcase, not the piece's error
    standard: the root and a dim/aug fifth are essential in both; the third only here.

    Raise emulation: the rep realises in ONE frame key (`result_notes`, natural scale -- the S15
    slice deferral), and a warranted leading tone is spelled chromatic only at `_finalise_notes`.
    A raised chord tone is therefore counted stated when its NATURAL scale form sounds AND the slot
    warrants that raise (`raised_natural_pcs`) -- exactly the pitch class the spelled note the piece
    checker reads will carry. There is no lowered counterpart: the slot declares raises only
    (#0360, sharp-only internal)."""
    omissible_fifth: int = (slot.root_pc + 7) % 12  # lawcheck: L028 pitch-class wrap -- identity
    for cp in slot.chord_pcs:
        if cp == omissible_fifth:
            continue  # root + third fix identity and quality; the perfect fifth is free
        if cp in heard:
            continue
        if (cp - 1) % 12 in heard and (cp - 1) % 12 in slot.raised_natural_pcs:  # lawcheck: L028 pitch-class wrap
            continue  # sounds natural now, spelled UP to cp (warranted leading tone)
        return False
    return True


def unstated_slots(
    *, result: RepetitionResult, ctx: _EpisodeContext, frame: _RepFrame,
    prior_notes: list[Note],
) -> int:
    """How many of the slots the seated rep covers it leaves without their essential chord tones,
    in the accumulated episode context (`_slot_stated`): one `chord_not_stated` each, a checker
    WARNING, so a fault the candidate's rank pays for (operator ruling 2026-10-07,
    `render_certified_rank.priced_faults`), never a gate.

    The gap this closes: `rank_seated` certifies a candidate for voice-leading and register
    (`seat_faults`) but is BLIND to the episode grid, so it can seat a clean development that
    leaves a moving half-bar slot's structural tone silent -- the residual chord_not_stated of
    finding 0314 / the thin-two-part task. The episode grid's harmony must be STATED, not merely
    implied by a tidy line: corpus (planner_authority_measurements S8.11) measures Bach omitting
    the root 0% and, over a sustained window, the third only 4.7%. A candidate that under-states a
    slot ranks after one that states it, so the selection reorders to a chord-stating diminution
    variant rather than degrading the seat; if none states it the caller falls through to the joint
    solve, and the under-stating candidate seats only where that solve would refuse the piece.

    Judged over the accumulated context (prior reps + this candidate), as the whole-piece checker
    is, so a tone a neighbouring rep already sounds in a straddling slot is not counted missing.
    The slots counted are the ones this rep OPENS -- its own responsibility. Half-bar reps and
    half-bar slots align, so this is every slot the rep covers; a slot it merely inherits is the
    prior rep's to state."""
    cand: list[Note] = result_notes(result=result, leader_voice=frame.leader_voice, ctx=ctx)
    rep_end: Fraction = max(n.onset + n.duration for n in cand)
    context: list[Note] = prior_notes + cand
    return sum(1 for slot in ctx.harmonic_grid.slots
               if frame.rep_onset <= slot.start < rep_end
               and not _slot_stated(heard=_heard(context=context, slot=slot), slot=slot))


def _heard(*, context: list[Note], slot: HarmonicSlot) -> frozenset[int]:
    """The pitch classes *context* sounds inside *slot*."""
    return frozenset(
        n.pitch % 12 for n in context  # lawcheck: L028 pitch-class fold of a MIDI pitch
        if n.onset < slot.end and n.onset + n.duration > slot.start
    )
