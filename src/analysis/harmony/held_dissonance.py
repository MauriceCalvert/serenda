"""HELD strong-beat dissonance: how long Bach sustains a dissonance into a strong beat, and what
its resolving step lands ON (W7, the certifiers' suspension rule).

`checker.piece_checker_dissonance._justified_index` -- and `counterpoint.law_dissonance`, which
mirrors it on the solver's grid -- justifies a dissonance SUSTAINED into a strong beat when the
held note's contiguous successor falls a step: however late that step comes, and whatever it
sounds against. Blind Bob refused a certified pair (`prize_C_11_00`, 2026-09-23) whose fourth is
held through BOTH strong beats of a bar and "resolved" at beat 4 onto another fourth. This census
asks Bach the two questions the rule never asks: does a held dissonance survive to the NEXT
strong beat, and does a suspension's step land on a consonance?

The unit is a HELD dissonance: a strong beat whose vertical is dissonant and at which at least
one voice's note was attacked BEFORE the beat -- the only shape the rule's suspension branch
reads. Per unit it records whether the same two notes still sound at the next strong beat
(`spans`: nothing struck between, the dissonance held across two accents), and, for each voice
whose held note is a checker SUSPENSION (its contiguous successor falls a step), what the step
lands on against the other voice at that moment -- consonant, dissonant, or open (the other voice
silent) -- and whether it comes before the next strong beat.

The dissonant classes, the note reading and the strong-beat grid are
`analysis.harmony.strong_beat_dissonance`'s, so the two censuses ask one question of one reading.
The stored duration is the corpus's inter-onset interval, truncated where a gate is held: a
truncated note reads as struck rather than held, so `held` and `spans` are LOWER bounds.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.harmony.strong_beat_dissonance import DISSONANT_CLASSES, Note, note_at

_SEMITONES: int = 12
# A step, for the resolution test: a semitone or a whole tone (the checker's own bound).
_STEP_SEMITONES: int = 2
CONSONANT, DISSONANT, OPEN = "consonant", "dissonant", "open"
LANDINGS: tuple[str, ...] = (CONSONANT, DISSONANT, OPEN)


@dataclass(frozen=True)
class HeldCensus:
    """One movement's held strong-beat dissonances. Counts only.

    `landing` and `late` count SUSPENSIONS (a voice's held note whose contiguous successor falls
    a step), one per suspending voice; `late` is those whose step comes at or after the next
    strong beat; `delays` is every suspension's beat-to-step time, in whole notes."""
    held: int
    spans: int
    suspensions: int
    landing: dict[str, int]
    late: int
    delays: tuple[Fraction, ...]


def _dissonant(hi: Note, lo: Note) -> bool:
    return (hi[2] - lo[2]) % _SEMITONES in DISSONANT_CLASSES  # lawcheck: L028 interval class


def _landing(*, step: Note, other: list[Note], upper: bool) -> str:
    """What a resolving step sounds against the other voice at the step's onset."""
    there: "Note | None" = note_at(rows=other, t=step[0])
    if there is None:
        return OPEN
    hi, lo = (step, there) if upper else (there, step)
    return DISSONANT if _dissonant(hi, lo) else CONSONANT


def _suspension_step(*, rows: list[Note], note: Note, t: Fraction) -> "Note | None":
    """The contiguous successor of *note*, held into *t*, when it falls a step; else None."""
    if note[0] >= t:
        return None
    successor: "Note | None" = note_at(rows=rows, t=note[0] + note[1])
    if successor is None or successor[0] != note[0] + note[1]:
        return None
    return successor if 0 < note[2] - successor[2] <= _STEP_SEMITONES else None


def census(*, upper: list[Note], lower: list[Note], strong: tuple[Fraction, ...]) -> HeldCensus:
    """The census over the movement's STRONG beats (the caller filters the grid, ascending)."""
    held = spans = late = 0
    landing: dict[str, int] = {name: 0 for name in LANDINGS}
    delays: list[Fraction] = []
    for i, t in enumerate(strong):
        hi, lo = note_at(rows=upper, t=t), note_at(rows=lower, t=t)
        if hi is None or lo is None or not _dissonant(hi, lo) or min(hi[0], lo[0]) >= t:
            continue
        held += 1
        after: "Fraction | None" = strong[i + 1] if i + 1 < len(strong) else None
        spans += after is not None and (note_at(rows=upper, t=after) == hi
                                        and note_at(rows=lower, t=after) == lo)
        for rows, note, other, is_upper in ((upper, hi, lower, True), (lower, lo, upper, False)):
            step: "Note | None" = _suspension_step(rows=rows, note=note, t=t)
            if step is None:
                continue
            landing[_landing(step=step, other=other, upper=is_upper)] += 1
            late += after is not None and step[0] >= after
            delays.append(step[0] - t)
    return HeldCensus(held=held, spans=spans, suspensions=sum(landing.values()),
                      landing=landing, late=late, delays=tuple(delays))
