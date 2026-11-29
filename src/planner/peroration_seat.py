"""The peroration stretto's SEAT -- ruling (a) of 2026-09-23 (charter S5.1 item 15; spec
`fingerprints_w2_devices.md` S4.4a).

The tightest self stretto stays at the peroration, *"with its register fixed so it is not buried
low"*. Nothing gave the peroration a register of its own: its leader was fitted to the dramaturgic
arc's post-climax (falling) register target, and its follower took the first clean anchor of the
grid, an octave below the leader. Blind Bob heard the result as *"bar 1 again with an echo
underneath"* and *"a smeared doubling, not two voices"*.

The seat is two corpus facts (`tools/research/probe_peroration_register.py`, the `exact` population):
- **A return pile's leader stands at its voice's HIGHEST entry level** -- 2 of 2 (BWV 773 C5, BWV 775
  D5). So the leader aims at the highest first pitch its voice has sounded at an earlier SUBJECT
  entry. Bach's final entries do not climb above the opening (9 of 15 inventions start at it), so the
  aim is a level the piece has already sounded, never a new one.
- **A cross-voice pile at the octave stands a DOUBLE octave apart** -- 8 of 8 in the inventions; the
  partner is BWV 802's single-octave pair in the duetti. So the follower aims 24 semitones from the
  leader, on its role's side.

The seat is an AIM, not a clamp: `pl_anchored_octaves` still ranks overflow outside the instrument's
planning band first, so where the lifted line would overflow, the band decides (no band is relaxed).
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import EntrySpec, GeneratedSubjectPair
from planner.entry_planner_octaves import _degree_octave_midi

# The treatment whose peroration takes the pinned seat: the self stretto ruling (a) names.
_PINNED_TREATMENT: str = "stretto"
# A pile at the octave stands two octaves apart (8 of 8 cross-voice octave piles in the inventions).
_PILE_SPREAD_SEMITONES: int = 24
# An inversion's lead line is not the subject, so its first pitch is no subject entry level.
_NOT_THE_SUBJECT: str = "inversion"


@dataclass(frozen=True)
class PinnedSeat:
    """Where a peroration stretto's two openings aim: the leader at `lead_first` (MIDI), the follower
    `spread` semitones from the leader's actual opening, on its role's side."""
    lead_first: int
    spread: int


def _subject_first_midi(*, spec: EntrySpec, pair: GeneratedSubjectPair) -> int:
    """The MIDI pitch *spec*'s lead voice opens the subject on: the subject's first degree at the
    lead's first octave in the entry's key."""
    return _degree_octave_midi(
        degree=pair.subject_degrees[0], octave=spec.octaves[spec.lead_voice][0], key=spec.local_key)


def peroration_seat(
    *, entries: list[EntrySpec], lead_voice: int, pair: GeneratedSubjectPair, treatment: str,
) -> PinnedSeat | None:
    """The pinned seat of a peroration whose treatment is the self stretto, or None for any other
    treatment (a statement peroration keeps the ordinary grid).

    The pool is every earlier entry *lead_voice* led with the subject, read at the SEAT the planner
    gave it: the subject's first degree at the lead's first octave in the entry's key, which is the
    arithmetic `_fit_and_assign` seated it by -- the exposition's answer included, tonal or real (a
    tonal answer's head then SOUNDS a step away, at the fourth, but it was seated at this level). An
    inversion's lead line is the inverted subject, seated by its own degrees, so it is left out. The
    exposition gives every voice a statement or an answer, so the pool is never empty on a real
    plan (the sinfonia's middle voice may lead nothing else: seed 1003)."""
    if treatment != _PINNED_TREATMENT:
        return None
    firsts: list[int] = [
        _subject_first_midi(spec=e, pair=pair) for e in entries
        if e.lead_voice == lead_voice and e.treatment != _NOT_THE_SUBJECT]
    assert firsts, (
        f"the peroration stretto is led by voice {lead_voice}, which led no subject entry before it "
        f"({len(entries)} entries planned): the exposition gives every voice an entry, so the plan "
        f"reaching here lost one")
    return PinnedSeat(lead_first=max(firsts), spread=_PILE_SPREAD_SEMITONES)
