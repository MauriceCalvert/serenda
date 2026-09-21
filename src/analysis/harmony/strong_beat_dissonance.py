"""What the two voices sound on a STRONG beat, and how Bach TREATS a dissonance there.

#0511. `subject_generator.subject_dcp_stretto._check_verdict` rejects a stretto offset
outright -- not costs it, rejects it -- for any 2nd, 4th, 7th or tritone on a strong beat.
A suspension IS a dissonance on a strong beat, by definition, so no certified stretto in any
frame can contain one, and blind Bob has refused four duetti in a row saying exactly that.
This is the measurement that decides whether Bach's own two-voice writing agrees with the
rule, and -- if it does not -- what the rule should be replaced by.

The unit is the METRE'S beat (`analysis.form.beat_grid`), kept where
`theory.metre.is_strong_beat_onset` calls it strong -- beats 1 and 3 of a 4/4 bar, the
downbeat alone of a triple bar, every third eighth of a compound one. A beat where either
voice is silent is OPEN and counted apart: it is neither consonant nor dissonant, and folding
it into the denominator would make a resting piece look consonant.

A dissonance is classed by the THREE SHAPES `checker.piece_checker_dissonance._justified_index`
names -- the system's own test, turned around and asked of Bach instead of of our output:
SUSPENSION (sustained into the beat, resolving down by step), APPOGGIATURA (attacked on the
beat, resolving down by step, however approached) and PASSING (attacked on the beat, approached
by step from a contiguous predecessor and left by step either way). Anything else is
UNJUSTIFIED. Every shape needs a CONTIGUOUS successor, as the checker requires. A beat is
classed by the better-justified of its two voices, because the checker clears a vertical when
EITHER voice justifies it.

The checker's further exemptions -- its figuration gate on notes shorter than an eighth, its
pedal rule, its arpeggiated tritone -- are NOT applied here, so `unjustified` is an upper
bound on what it would actually fault.

`duration` is the corpus's stored inter-onset interval, truncated where an actuator's gate is
held; `analysis.io.canonical_reader` says a digest that cares about length must read that
ratio and say so. A truncated note reads as attacked ON the beat rather than sustained into
it, which can only move a suspension into the appoggiatura column, never the other way.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.form.beat_grid import polyphony_at

# Interval classes that are dissonant in two parts: 2nds, 4th, tritone, 7ths. Exactly the
# complement of `subject_dcp_stretto.WEAK_CONSONANCE_ST` within the twelve, so the census asks
# the gate's own question and not a second opinion about what a dissonance is.
DISSONANT_CLASSES: frozenset[int] = frozenset({1, 2, 5, 6, 10, 11})
_SEMITONES: int = 12
# A step, for the approach and resolution tests: a semitone or a whole tone.
_STEP_SEMITONES: int = 2
# The three treatments the checker names, best-justified first, then its refusal.
SUSPENSION, APPOGGIATURA, PASSING, UNJUSTIFIED = (
    "suspension", "appoggiatura", "passing", "unjustified")
TREATMENTS: tuple[str, ...] = (SUSPENSION, APPOGGIATURA, PASSING, UNJUSTIFIED)

Note = tuple[Fraction, Fraction, int]


@dataclass(frozen=True)
class StrongBeatCensus:
    """One movement's strong-beat census. Counts only -- shares are the report's arithmetic."""
    strong_beats: int
    open_beats: int
    polyphonic_beats: int
    consonant: int
    dissonant: int
    treatments: dict[str, int]


def note_at(*, rows: list[Note], t: Fraction) -> "Note | None":
    """The NOTE one voice sounds at *t*, or None. Top of a double stop, which is
    `beat_grid.sounding_at`'s convention; the note itself rather than its pitch, because the
    treatment tests need its onset, its predecessor and its successor."""
    live: list[Note] = [n for n in rows if n[0] <= t < n[0] + n[1]]
    return max(live, key=lambda note: note[2]) if live else None


def _ends_at(*, rows: list[Note], t: Fraction) -> "Note | None":
    """The note whose sounding ENDS exactly at *t* -- the contiguous predecessor."""
    ending: list[Note] = [n for n in rows if n[0] + n[1] == t]
    return max(ending, key=lambda note: note[2]) if ending else None


def treatment(*, rows: list[Note], note: Note, t: Fraction) -> str:
    """How *note*, sounding a dissonance at strong beat *t*, is treated -- one of
    `TREATMENTS`, mirroring `piece_checker_dissonance._justified_index`."""
    onset, duration, midi = note
    successor: "Note | None" = note_at(rows=rows, t=onset + duration)
    if successor is None or successor[0] != onset + duration:
        return UNJUSTIFIED
    resolves_down: bool = 0 < midi - successor[2] <= _STEP_SEMITONES
    if onset < t:
        return SUSPENSION if resolves_down else UNJUSTIFIED
    if resolves_down:
        return APPOGGIATURA
    predecessor: "Note | None" = _ends_at(rows=rows, t=onset)
    stepped_in: bool = (predecessor is not None
                        and 0 < abs(midi - predecessor[2]) <= _STEP_SEMITONES)
    stepped_out: bool = 0 < abs(successor[2] - midi) <= _STEP_SEMITONES
    return PASSING if stepped_in and stepped_out else UNJUSTIFIED


def _beat_treatment(*, upper: list[Note], lower: list[Note], hi: Note, lo: Note,
                    t: Fraction) -> str:
    """The better-justified of the two voices' treatments: the checker clears a vertical when
    EITHER voice justifies it, so a beat is only unjustified when neither does."""
    both: tuple[str, str] = (treatment(rows=upper, note=hi, t=t),
                             treatment(rows=lower, note=lo, t=t))
    return next(name for name in TREATMENTS if name in both)


def census(*, upper: list[Note], lower: list[Note], strong: tuple[Fraction, ...]
           ) -> StrongBeatCensus:
    """The census over the movement's STRONG beats (the caller filters the grid)."""
    tally: dict[str, int] = {name: 0 for name in TREATMENTS}
    counts: dict[str, int] = {name: 0 for name in ("open", "poly", "consonant")}
    for t in strong:
        hi, lo = note_at(rows=upper, t=t), note_at(rows=lower, t=t)
        if hi is None or lo is None:
            counts["open"] += 1
            continue
        counts["poly"] += (polyphony_at(rows=upper, t=t) > 1
                           or polyphony_at(rows=lower, t=t) > 1)
        if (hi[2] - lo[2]) % _SEMITONES not in DISSONANT_CLASSES:
            counts["consonant"] += 1
            continue
        tally[_beat_treatment(upper=upper, lower=lower, hi=hi, lo=lo, t=t)] += 1
    return StrongBeatCensus(
        strong_beats=len(strong), open_beats=counts["open"],
        polyphonic_beats=counts["poly"], consonant=counts["consonant"],
        dissonant=sum(tally.values()), treatments=tally)


def shares(row: StrongBeatCensus) -> dict[str, "float | None"]:
    """`dissonant_share` over the SOUNDING strong beats, the rest over the dissonant ones. A
    share whose denominator is zero is None -- never a default, never a division."""
    sounding: int = row.consonant + row.dissonant
    justified: int = row.dissonant - row.treatments[UNJUSTIFIED]
    return {"dissonant_share": None if not sounding else row.dissonant / sounding,
            "justified_share": None if not row.dissonant else justified / row.dissonant,
            "suspension_share": (None if not row.dissonant
                                 else row.treatments[SUSPENSION] / row.dissonant)}
