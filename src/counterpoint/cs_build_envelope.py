# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic (octave * 7 + degree - 1) in the statement gate's seat; time is in 16th CELLS.

"""The ENVELOPE of the constructed line countersubject: what the pair gate and the octave inversion make illegal,
prevented at source (sg_engaging_subjects_solution.md 4.7 item 4; D010, generators prevent). The gate stays the
authority -- `evaluate_pair` re-checks every constructed pair with the real detectors -- so this is a construction
rule, not a second checker.

The simultaneous false relation (#0463) is NOT an envelope rule: a note's minor spelling is only final once its
successor is placed, so a walk-time veto refuses candidates on a provisional raise, and every refusal re-routes the
composer's shared draws -- measured, it changed 207 of 511 line-frame countersubjects where 15 rows clashed, and
invention refusals rose from 1 to 4 of 18 minor seeds. The sweep's statement gate refuses a clashing pair, so the
subject keeps its next constructed countersubject and nothing else moves.

A vertical is CONSONANT when it is a diatonic third, sixth or octave AND sounds 0, 3, 4, 8 or 9 semitones. The
fifth is left out: the line frame's exposition sounds the countersubject over the answer, an octave inversion
that turns every fifth into a fourth. A countersubject note is admitted after its prefix when:
  * it lies strictly below the subject at every offset it sounds through;
  * wherever a vertical in its span is not consonant, the gate's own clash detectors -- masked resolution, the
    exposed second over a sustain, the unprepared strong-beat dissonance -- are satisfied in both orientations the
    gate hears (cs_build_clash). The subject's treatment is known and refuses; the countersubject's own becomes the
    DEPARTURE its successor must make. (The envelope before ruling 3 demanded a passing countersubject and a subject
    leaving by step at every non-consonance, stricter than the gate and than Bach -- #0418's measurement);
  * its predecessor's departure admits the move; a repeat is a real repeat, a step moves 1-2 semitones (never an
    augmented second), and a leap -- at most an octave -- starts and lands on a consonance;
  * where both voices attack, the vertical does not repeat a unison/octave, fifth or FOURTH class in similar
    motion (parallel fourths invert to parallel fifths).
"""
from counterpoint.cs_build_clash import FREE, Departure, octave_lift, treat
from counterpoint.cs_build_tone import Tone, consonant, is_step, sounding

MAX_LEAP_STEPS: int = 7
_MAX_LEAP_SEMITONES: int = 12
_PARALLEL_CLASSES: frozenset[int] = frozenset({0, 5, 7})


def _melodic(subject: list[Tone], prev: Tone, cand: Tone, departure: Departure) -> bool:
    if not departure.admits(prev, cand):
        return False
    span: int = abs(cand.pos - prev.pos)
    if span == 1:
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


def admit(*, subject: list[Tone], prefix: list[Tone], cand: Tone, departure: Departure,
          metre: tuple[int, int]) -> Departure | None:
    """Whether *cand* may follow *prefix* against the frozen *subject*: None when refused, otherwise the departure
    its own successor must make. *departure* is the previous note's."""
    prev: Tone | None = prefix[-1] if prefix else None
    if prev is not None and (not _melodic(subject, prev, cand, departure) or _parallel(subject, prev, cand)):
        return None
    lift: int = octave_lift(subject=subject, positions=[t.pos for t in prefix] + [cand.pos])
    leaves: Departure = FREE
    inside: set[int] = {i for i, s in enumerate(subject) if cand.onset < s.onset < cand.end}
    for j in sorted({sounding(subject, cand.onset)} | inside):
        s: Tone = subject[j]
        if s.pos <= cand.pos:
            return None
        if consonant(s, cand):
            continue
        verdict: Departure | None = treat(subject=subject, j=j, cand=cand, prev=prev, metre=metre, lift=lift)
        if verdict is None:
            return None
        leaves = leaves.meet(verdict)
    return leaves


def verify_line(*, subject: list[Tone], line: list[Tone], metre: tuple[int, int]) -> bool:
    """The whole finished line replayed through the envelope with its final spelling; its last note cannot owe a
    step, for nothing follows it."""
    departure: Departure = FREE
    for i, tone in enumerate(line):
        verdict: Departure | None = admit(subject=subject, prefix=line[:i], cand=tone, departure=departure,
                                          metre=metre)
        if verdict is None:
            return False
        departure = verdict
    return not departure.needs_successor
