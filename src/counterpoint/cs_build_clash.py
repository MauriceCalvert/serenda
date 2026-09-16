# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic in the statement gate's seat; time is in 16th CELLS.

"""The CLASH rules of the constructed line countersubject's envelope (sg_engaging_subjects_solution.md 4.7, ruling 3):
where a vertical is not a consonance, exactly what the pair gate's own detectors demand of it, in both orientations
the gate hears -- the statement seat, and the countersubject lifted by the octave certification's exchange shift.

Ruling 3 relaxed these rules to Bach's practice. Measured (4.7, #0418): at Bach's countersubject beat entries the
detectors fire at 0.5% as sounded, while the envelope's former proxy -- any non-consonance forces a passing
countersubject and a subject leaving by step -- refused 17.8% of his stepwise entries and 60% of the constructed
line's step candidates. So the rules are now the detectors' own conditions, anticipated at source (D010):
  * masked_resolution (checker.piece_checker_proximity): a note dissonant in an orientation, left by a leap that the
    other voice's distance there undercuts (nearer, or as near and under PIECE_MASK_EQUIDISTANT_MIN_SEMITONES);
  * exposed_second_over_sustain (checker.piece_checker_exposed_sustain): a note attacking a literal second under a
    partner that covers and outlasts it, not resolved by a semitone step;
  * unprepared_dissonance (checker.piece_checker_dissonance): a strong-beat dissonance neither voice justifies -- the
    subject by resolving down by step or passing, the countersubject by the departure it is then held to.
A subject-side violation refuses the candidate; a countersubject-side one becomes its DEPARTURE, what its successor
must do. The lift is a lower bound from the notes placed so far: a lower later note only lifts the line further,
widening every lifted distance, so a candidate admitted here is never masked by the final lift. Stricter than the
detectors only where they spare a context the construction cannot see: the pedal and the arpeggiated tritone.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_MASK_EQUIDISTANT_MIN_SEMITONES
from common.constants import PIECE_STEP_MAX_SEMITONES as _STEP
from counterpoint.certify import exchange_shift
from counterpoint.cs_build_line import CELL
from counterpoint.cs_build_tone import Tone, successor
from theory.metre import is_strong_beat_onset

_OCTAVE_STEPS: int = 7
_OCTAVE_SEMITONES: int = 12


@dataclass(frozen=True)
class Departure:
    """How a countersubject note's successor must leave it: by a semitone step (falling, when *down*), or by at most
    *widest* semitones (None: unbounded here; the melodic rules still cap it)."""

    widest: int | None = None
    step: bool = False
    down: bool = False

    def meet(self, other: "Departure") -> "Departure":
        bounds: list[int] = [w for w in (self.widest, other.widest) if w is not None]
        return Departure(widest=min(bounds) if bounds else None, step=self.step or other.step,
                         down=self.down or other.down)

    @property
    def needs_successor(self) -> bool:
        return self.step

    def admits(self, prev: Tone, cand: Tone) -> bool:
        move: int = cand.midi - prev.midi
        if self.step:
            return 0 < abs(move) <= _STEP and (move < 0 or not self.down)
        return self.widest is None or abs(move) <= self.widest


FREE: Departure = Departure()
_BY_STEP: Departure = Departure(step=True)
_DOWN_BY_STEP: Departure = Departure(step=True, down=True)


def octave_lift(*, subject: list[Tone], positions: list[int]) -> int:
    """The semitones the octave certification lifts a countersubject by, as far as *positions* decide it."""
    shift: int = exchange_shift(
        subject_degrees=[t.pos % _OCTAVE_STEPS + 1 for t in subject],  # lawcheck: L028 diatonic-degree wrap (an identity)
        subject_pitch_levels=[t.pos - subject[0].pos for t in subject],
        cs_degrees=[p % _OCTAVE_STEPS + 1 for p in positions],  # lawcheck: L028 diatonic-degree wrap (an identity)
        cs_pitch_levels=[p - positions[0] for p in positions], distance=_OCTAVE_STEPS)
    assert shift % _OCTAVE_STEPS == 0, f"the octave certification shifted by {shift} steps, not whole octaves"  # lawcheck: L028 diatonic octave wrap (an identity)
    return shift // _OCTAVE_STEPS * _OCTAVE_SEMITONES


def _dissonant(d: int) -> bool:
    return d % _OCTAVE_SEMITONES not in PIECE_CONSONANT_SEMITONE_CLASSES  # lawcheck: L028 pitch interval class (an identity)


def _masked(d: int, leap: int) -> bool:
    return _dissonant(d) and leap > _STEP and (d < leap or (d == leap and d < PIECE_MASK_EQUIDISTANT_MIN_SEMITONES))


def _outlasts(partner: Tone, attacker: Tone) -> bool:
    """The detector's sustain: *partner* covers *attacker*'s whole span and began earlier or lasts longer."""
    return (partner.onset <= attacker.onset and partner.end >= attacker.end
            and (partner.onset < attacker.onset or partner.cells > attacker.cells))


def _semitone_step(a: Tone, b: Tone | None) -> bool:
    return b is not None and 0 < abs(b.midi - a.midi) <= _STEP


def _subject_refuses(*, subject: list[Tone], j: int, cand: Tone, distances: tuple[int, int]) -> bool:
    """The subject attacks at or after the candidate and its own treatment of the vertical is a fault."""
    s: Tone = subject[j]
    nxt: Tone | None = successor(subject, j)
    if s.onset < cand.onset:
        return False
    leap: int = abs(nxt.midi - s.midi) if nxt is not None else 0
    masked: bool = any(_masked(d, leap) for d in distances)
    exposed: bool = any(0 < d <= _STEP for d in distances) and _outlasts(cand, s) and not _semitone_step(s, nxt)
    return masked or exposed


def _subject_justifies(subject: list[Tone], j: int, at: int) -> bool:
    s: Tone = subject[j]
    nxt: Tone | None = successor(subject, j)
    down: bool = nxt is not None and 0 < s.midi - nxt.midi <= _STEP
    if s.onset < at or down:
        return down
    return j > 0 and successor(subject, j - 1) is not None and _semitone_step(subject[j - 1], s) and _semitone_step(s, nxt)


def treat(*, subject: list[Tone], j: int, cand: Tone, prev: Tone | None, metre: tuple[int, int],
          lift: int) -> Departure | None:
    """The candidate against the non-consonant subject note *j*: None when the subject's treatment is a fault, else
    the departure the candidate is held to."""
    s: Tone = subject[j]
    distances: tuple[int, int] = (s.midi - cand.midi, cand.midi + lift - s.midi)
    assert min(distances) > 0, (
        f"the countersubject at MIDI {cand.midi} must lie below the subject's {s.midi} and above it lifted {lift}: "
        "the envelope's below-the-subject rule and the exchange shift guarantee both")
    if _subject_refuses(subject=subject, j=j, cand=cand, distances=distances):
        return None
    leaves: Departure = FREE
    if s.onset <= cand.onset:
        bounds: list[int] = [max(_STEP, d if d >= PIECE_MASK_EQUIDISTANT_MIN_SEMITONES else d - 1)
                             for d in distances if _dissonant(d)]
        leaves = Departure(widest=min(bounds)) if bounds else FREE
        if any(0 < d <= _STEP for d in distances) and _outlasts(s, cand):
            leaves = leaves.meet(_BY_STEP)
    at: int = max(s.onset, cand.onset)
    if (is_strong_beat_onset(onset=Fraction(at) * CELL, metre=metre) and any(_dissonant(d) for d in distances)
            and not _subject_justifies(subject, j, at)):
        approached: bool = cand.onset == at and prev is not None and prev.end == at and _semitone_step(prev, cand)
        leaves = leaves.meet(_BY_STEP if approached else _DOWN_BY_STEP)
    return leaves
