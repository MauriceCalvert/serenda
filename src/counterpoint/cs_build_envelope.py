# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic (octave * 7 + degree - 1) in the statement gate's seat; time is in 16th CELLS.

"""The ENVELOPE of the constructed line countersubject: what the pair gate and the octave inversion make illegal,
prevented at source (sg_engaging_subjects_solution.md 4.7 item 4; D010, generators prevent). The gate stays the
authority -- `evaluate_pair` re-checks every constructed pair with the real detectors -- so this is a construction
rule, not a second checker, and it is deliberately STRICTER than the detectors it anticipates.

A vertical is CONSONANT when it is a diatonic third, sixth or octave AND sounds 0, 3, 4, 8 or 9 semitones. The
fifth is left out: the line frame's exposition sounds the countersubject over the answer, an octave inversion
that turns every fifth into a fourth. A countersubject note is admitted after its prefix when:
  * it lies strictly below the subject at every offset it sounds through;
  * wherever a vertical in its span is not consonant, it is treated as the gate treats it. Where the countersubject
    attacks it, the countersubject is a passing note: approached by step, its departure FORCED to a step (that
    justifies an unprepared dissonance, whichever voice else attacks, and resolves its own exposed second). Where
    the subject attacks it too, the subject must leave that note by step: a leap away is a masked resolution in one
    orientation or the other, and a second the subject abandons is exposed over the countersubject. Where the
    subject attacks under a HELD countersubject note, the subject alone treats the dissonance, so it is a passing
    note, approached and left by step. (The first envelope demanded the passing subject in the both-attack case
    too, stricter than any detector; it refused a third of the stepwise moves into a beat -- 4.7's second hard
    stop);
  * a repeat is a real repeat, a step moves 1-2 semitones (never an augmented second), and a leap -- at most an
    octave -- starts and lands on a consonance;
  * where both voices attack, the vertical does not repeat a unison/octave, fifth or FOURTH class in similar
    motion (parallel fourths invert to parallel fifths).
"""
from dataclasses import dataclass

MAX_LEAP_STEPS: int = 7
_MAX_LEAP_SEMITONES: int = 12
_CONSONANT_STEPS: frozenset[int] = frozenset({0, 2, 5})
_CONSONANT_SEMITONES: frozenset[int] = frozenset({0, 3, 4, 8, 9})
_PARALLEL_CLASSES: frozenset[int] = frozenset({0, 5, 7})
_STEP_SEMITONES: range = range(1, 3)


@dataclass(frozen=True)
class Tone:
    """One note of either line: onset and length in 16th cells, diatonic position, spelled MIDI."""

    onset: int
    cells: int
    pos: int
    midi: int

    @property
    def end(self) -> int:
        return self.onset + self.cells


def consonant(upper: Tone, lower: Tone) -> bool:
    """A diatonic third, sixth or octave that also sounds as one."""
    steps: int = (upper.pos - lower.pos) % 7  # lawcheck: L028 diatonic interval class (an identity, not a clock)
    semitones: int = (upper.midi - lower.midi) % 12  # lawcheck: L028 pitch interval class (an identity)
    return steps in _CONSONANT_STEPS and semitones in _CONSONANT_SEMITONES


def sounding(line: list[Tone], cell: int) -> int:
    """The index of the note of *line* sounding at *cell*; the line must cover it."""
    hits: list[int] = [i for i, tone in enumerate(line) if tone.onset <= cell < tone.end]
    assert hits, f"no note sounds at cell {cell}: the subject line must cover the frame the countersubject fills"
    return hits[0]


def is_step(a: Tone, b: Tone) -> bool:
    return abs(b.pos - a.pos) == 1 and abs(b.midi - a.midi) in _STEP_SEMITONES


def _leaves_by_step(line: list[Tone], i: int) -> bool:
    """Note *i* is left by step to a contiguous successor."""
    return i + 1 < len(line) and line[i].end == line[i + 1].onset and is_step(line[i], line[i + 1])


def _passing(line: list[Tone], i: int) -> bool:
    """Note *i* is approached and left by step from contiguous neighbours."""
    return i > 0 and line[i - 1].end == line[i].onset and is_step(line[i - 1], line[i]) and _leaves_by_step(line, i)


def _melodic(subject: list[Tone], prev: Tone, cand: Tone, forced_step: bool) -> bool:
    span: int = abs(cand.pos - prev.pos)
    if forced_step or span == 1:
        return is_step(prev, cand)
    if span == 0:
        return cand.midi == prev.midi
    return (span <= MAX_LEAP_STEPS and abs(cand.midi - prev.midi) <= _MAX_LEAP_SEMITONES
            and consonant(subject[sounding(subject, prev.onset)], prev)
            and consonant(subject[sounding(subject, cand.onset)], cand))


def _parallel(subject: list[Tone], prev: Tone, cand: Tone) -> bool:
    """Both voices attack at *cand*'s onset, in similar motion, into the perfect or fourth class they left."""
    j: int = sounding(subject, cand.onset)
    if j == 0 or subject[j].onset != cand.onset:
        return False
    before, after = subject[j - 1], subject[j]
    subject_move, cs_move = after.midi - before.midi, cand.midi - prev.midi
    if subject_move == 0 or cs_move == 0 or (subject_move > 0) != (cs_move > 0):
        return False
    left: int = (before.midi - prev.midi) % 12  # lawcheck: L028 pitch interval class (an identity)
    arrived: int = (after.midi - cand.midi) % 12  # lawcheck: L028 pitch interval class (an identity)
    return left == arrived and left in _PARALLEL_CLASSES


def admit(*, subject: list[Tone], prefix: list[Tone], cand: Tone, forced_step: bool) -> bool | None:
    """Whether *cand* may follow *prefix* against the frozen *subject*: None when refused; otherwise True when its
    departure must be a step (it is a passing note), False when its departure is free. *forced_step* is the
    previous note's own verdict."""
    prev: Tone | None = prefix[-1] if prefix else None
    if prev is not None and (not _melodic(subject, prev, cand, forced_step) or _parallel(subject, prev, cand)):
        return None
    must_step: bool = False
    inside: set[int] = {i for i, s in enumerate(subject) if cand.onset < s.onset < cand.end}
    for j in sorted({sounding(subject, cand.onset)} | inside):
        s: Tone = subject[j]
        if s.pos <= cand.pos:
            return None
        if consonant(s, cand):
            continue
        if s.onset > cand.onset and not _passing(subject, j):
            return None
        if s.onset == cand.onset and not _leaves_by_step(subject, j):
            return None
        if s.onset <= cand.onset:
            if prev is None or prev.end != cand.onset or not is_step(prev, cand):
                return None
            must_step = True
    return must_step


def verify_line(*, subject: list[Tone], line: list[Tone]) -> bool:
    """The whole finished line replayed through the envelope with its final spelling; its last note cannot be a
    passing note, for nothing follows it."""
    forced: bool = False
    for i, tone in enumerate(line):
        verdict: bool | None = admit(subject=subject, prefix=line[:i], cand=tone, forced_step=forced)
        if verdict is None:
            return False
        forced = verdict
    return not forced
