"""The prepared SUSPENSION -- the one strong-beat dissonance the stretto gate admits (#0511).

`subject_dcp_stretto`'s strong-beat gate admitted the invertible consonances and rejected the
whole offset on anything else, so no certified stretto could ever contain a suspension: a
dissonance on a strong beat is what a suspension IS. Measured against Bach, that rule does not
describe the music it selects material for -- he sounds a dissonance on about one sounding
strong beat in five (145 of 710 across the inventions, 97 of 453 across the duetti) and over
HALF the duetti's are suspensions, 32 of 97
(`data/mined/{inventions,duetti}/strong_beat_dissonance.yaml`). The system already knew better
in two other places: `checker.piece_checker_dissonance` passes a realised suspension, and the
subject solver's own `unprepared_dissonance` law treats one
(`counterpoint_solver_legal_set.md`). The certifier was the half that did not.

Operator ruling 2026-09-21: admit the SUSPENSION ONLY -- not the appoggiatura, not the accented
passing tone. Neither of those is a SUSTAIN, and the sustain is the whole figure.

Three conditions, each one an adversarial review's correction to the obvious implementation
(#0511 records the review), and none of them optional:

1. A SUSPENDABLE DISSONANCE, tested BEFORE anything else. `INVERTIBLE_CONSONANCE_ST` excludes
   the perfect fourth (5) and fifth (7) for INVERTIBILITY, not for dissonance, so an admission
   hung on the whole strong-beat gate would send bare fifths past it into the weak-beat branch
   that counts them consonant. Only the seventh and the second may be suspended; 5, 6 and 7
   keep the unconditional reject.
2. THE VOICE WHOSE FIGURE IT IS. A stretto does not fix which voice is lower, so the admission
   must be closed under ``c -> 12 - c`` exactly as every consonance set here is: the 7-6 (class
   10 or 11, UPPER voice suspended) and its inversion the 2-3 (class 1 or 2, LOWER voice
   suspended) are one figure and are admitted together. The 9-8 is NOT admitted -- it inverts
   to a seventh abandoned downward by the lower voice, which resolves nothing, so a certificate
   issued for it would be false in half the arrangements it covers.
   Which voice is upper is read from the REALISED MIDI at the point and never from the
   register: since #0519 the register seats a line's head and does not own its contour, and
   measured over the six committed frames the follower sounds ABOVE the leader at 164 of
   12,878 strong-beat check points.
3. PREPARATION. The suspended note must have been consonant at its own attack. The clause this
   borrows from `piece_checker_dissonance` carries no preparation test and is safe there behind
   a chord-context gate, a figuration gate and a pedal exemption; here it issues a certificate
   that freezes into the committed library and is drawn by every imitative genre.

The resolution is read in DIATONIC positions (`subject_checker_pitch.diatonic_positions`) --
the unit in which "down by one step" is one thing. A semitone class cannot say it, and before
#0519 the realised line could not either.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import VoiceEvent
from subject_generator.subject_checker_voices import (
    INVERTIBLE_CONSONANCE_ST,
    sounding_index,
)

# The dissonance classes a suspension may sound, by the voice that must be holding it.
# UPPER: the 7-6 (m7 = 10, M7 = 11) resolving down to a sixth. LOWER: its inversion the 2-3
# (m2 = 1, M2 = 2) resolving down to a third. The two are ONE figure under `c -> 12 - c`, which
# is what keeps the certificate true whichever voice the seat puts on top; admitting either
# without the other would break that closure (correction 3).
UPPER_SUSPENSION_ST: frozenset[int] = frozenset({10, 11})
LOWER_SUSPENSION_ST: frozenset[int] = frozenset({1, 2})


@dataclass(frozen=True)
class SuspensionVoice:
    """One realised line in the two readings the figure needs.

    `events` carry the MIDI, which says which voice is on top here and whether the preparation
    was consonant; `positions` are the line's absolute DIATONIC positions on the same seat
    (`subject_checker_pitch.diatonic_positions`), the unit in which the resolution is one STEP
    down. Both readings are of ONE line -- the contour the composer wrote (#0519)."""
    events: list[VoiceEvent]
    positions: list[int]


def _prepared(
    *, voice: SuspensionVoice, index: int, other: SuspensionVoice,
) -> bool:
    """Was the suspended note CONSONANT when it was struck (correction 4)?

    A dissonance is prepared by sounding the same pitch consonantly on the position before it.
    The consonance asked for is the INVERTIBLE one: this is a stretto, so a preparation that
    holds in only one arrangement of the two voices prepares nothing."""
    attack: Fraction = voice.events[index].onset
    covering: list[VoiceEvent] = [e for e in other.events if e.onset <= attack < e.end]
    assert len(covering) <= 1, (
        f"one voice sounds {len(covering)} events at {attack}; expected at most one"
    )
    if not covering:
        return False   # the other voice is not sounding yet: nothing prepared this note
    gap: int = abs(voice.events[index].midi - covering[0].midi)
    return gap % 12 in INVERTIBLE_CONSONANCE_ST  # lawcheck: L028 pitch-class wrap of a semitone interval (an identity, not a clock)


def _is_suspension(
    *, voice: SuspensionVoice, other: SuspensionVoice, onset: Fraction, resolve_by: Fraction,
) -> bool:
    """Is *voice* SUSPENDED at *onset*: holding a note it attacked EARLIER, prepared
    consonantly at that attack, and resolving DOWN BY ONE DIATONIC STEP to its contiguous
    successor, struck before *resolve_by* (the next strong beat: Bach resolves every one of his
    53 two-voice suspensions before the next accent, `held_dissonance.yaml`, W7)?

    The three together are the figure. A note struck here is an appoggiatura, a note with no
    successor resolves nowhere, and a departure upward or by leap is not a resolution -- the
    ruling admits none of them.

    The sustain test is kept although `admits_suspension` cannot reach a case where it decides
    alone: a note struck AT the point is dissonant at its own attack, since that attack
    interval IS the point's, so the preparation test refuses it too. That subsumption is an
    accident of the admitted classes being disjoint from the consonances, not a property of
    the figure, and this helper's own contract is tested directly so the clause stays live."""
    index: int = sounding_index(events=voice.events, onset=onset)
    if voice.events[index].onset >= onset:
        return False
    if index + 1 >= len(voice.positions):
        return False
    if voice.positions[index + 1] != voice.positions[index] - 1:
        return False
    if voice.events[index + 1].onset >= resolve_by:
        return False
    return _prepared(voice=voice, index=index, other=other)


def admits_suspension(
    *, leader: SuspensionVoice, follower: SuspensionVoice,
    onset: Fraction, interval_st: int, resolve_by: Fraction,
) -> bool:
    """Is this strong-beat dissonance a PREPARED SUSPENSION the gate must admit (#0511)?
    *resolve_by* is the time the resolution must be struck before -- the caller's next strong
    beat, the bound the checker and the subject solver apply to a suspension too (W7).

    *interval_st* is the check point's interval CLASS (semitones mod 12). A class outside the
    two suspendable pairs answers False without reading the voices at all -- that is
    correction 1, and it is what keeps the bare perfect fourth and fifth on the unconditional
    strong-beat reject."""
    assert 0 <= interval_st < 12, (
        f"interval_st must be an interval CLASS in 0-11, got {interval_st}"
    )
    if interval_st not in UPPER_SUSPENSION_ST | LOWER_SUSPENSION_ST:
        return False
    lead_midi: int = leader.events[
        sounding_index(events=leader.events, onset=onset)].midi
    foll_midi: int = follower.events[
        sounding_index(events=follower.events, onset=onset)].midi
    upper, lower = (leader, follower) if lead_midi > foll_midi else (follower, leader)
    if interval_st in UPPER_SUSPENSION_ST:
        return _is_suspension(voice=upper, other=lower, onset=onset, resolve_by=resolve_by)
    return _is_suspension(voice=lower, other=upper, onset=onset, resolve_by=resolve_by)
