"""The RUNNER as the second voice's solve reads it (stage M1w, the design C's S2.3, C3's S4; figure_memory.md S4.2):
the runner's PLANNED notes (fill 1, fixed input) over a span and a bar either side, as written -- the natural pitches
D013's pair reads, as the walk's seeded veto does -- and as they SOUND in the render's joint spelling, which the metric
class reads (A.0 R33: a natural F5 sounding F#5 in an applied-dominant window is a different class)."""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Sequence
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid
from common.domain_line_plan import RawNote
from emission.emit import spell_and_emit
from planner.spun_line_span import Sounded

# A passing or neighbour note moves into and out of itself by at most this (a step: a semitone or a tone; A3b.3).
_STEP_SEMITONES: int = 2


class RunnerLine:
    """One part's notes as (onset, duration, MIDI), answering what sounds at a time and what was last attacked."""

    def __init__(self, notes: Sequence[tuple[Fraction, Fraction, int]]) -> None:
        self.notes: list[tuple[Fraction, Fraction, int]] = sorted(notes)
        self.offs: list[Fraction] = [o for o, _d, _m in self.notes]
        self.longest: Fraction = max((d for _o, d, _m in self.notes), default=Fraction(0))

    def at(self, when: Fraction) -> int | None:
        """The highest pitch sounding at *when*, None where the part is silent."""
        hi: int = bisect_right(self.offs, when)
        lo: int = bisect_right(self.offs, when - self.longest)
        live: list[int] = [m for o, d, m in self.notes[lo:hi] if o + d > when]
        return max(live) if live else None

    def last_attack(self, when: Fraction) -> int | None:
        """The pitch of the last note attacked at or before *when*."""
        i: int = bisect_right(self.offs, when)
        return self.notes[i - 1][2] if i else None

    def treated(self, when: Fraction) -> bool:
        """Whether the note attacked at *when* is approached AND left by step (one or two semitones) from the part's
        neighbouring attacks: a passing or neighbour note (A3b.3)."""
        i: int = bisect_left(self.offs, when)
        assert i < len(self.offs) and self.offs[i] == when, f"no attack at {when}: `treated` reads an attacked note"
        if i == 0 or i + 1 == len(self.offs):
            return False
        before, here, after = self.notes[i - 1][2], self.notes[i][2], self.notes[i + 1][2]
        return 1 <= abs(here - before) <= _STEP_SEMITONES and 1 <= abs(after - here) <= _STEP_SEMITONES

    def attacks_between(self, lo: Fraction, hi: Fraction) -> list[Fraction]:
        """The attacks strictly inside (lo, hi)."""
        return [o for o in self.offs if lo < o < hi]

    def pair_across(self, *, prev: Fraction, at: Fraction, end: Fraction) -> tuple[int, int] | None:
        """D013's runner pair across an attack at *at* (sounding to *end*) from a note attacked at *prev*: the runner's
        last sounding note before the attack and its first from it (design C S2.1); None where it is silent."""
        before: list[Fraction] = [t for t in [prev, *self.attacks_between(prev, at)] if self.at(t) is not None]
        after: list[Fraction] = [t for t in [at, *self.attacks_between(at, end)] if self.at(t) is not None]
        return (self.at(max(before)), self.at(min(after))) if before and after else None


def runner_lines(*, spec: FigurationSpec, sounded: Sounded, runner: int,
                 grid: HarmonicGrid) -> tuple[RunnerLine, RunnerLine]:
    """The runner's planned notes over the span and a bar either side: as written (natural, D013's) and as they
    SOUND in the render's joint spelling (the class's, A.0 R33)."""
    raw: list[RawNote] = [n for (bar, _w), notes in sounded.get(runner, {}).items()
                          if spec.start_bar - 1 <= bar <= spec.start_bar + spec.bars for n in notes]
    spelled = spell_and_emit({runner: raw}, grid)
    return (RunnerLine([(o, d, m) for o, d, m, _g in raw]),
            RunnerLine([(n.onset, n.duration, n.pitch) for n in spelled]))
