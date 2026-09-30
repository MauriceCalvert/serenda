# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""A Bach movement's OPENING read VOICE-FAITHFULLY: which part states the subject, and the single line it
plays (subject_quality_first.md P2; operator rulings R2 and Q1, 2026-09-29). Pure: the corpus reader is
`extract_subject_openings_io`, the committed table `subject_heads_table`.

Read voice by voice, every head is a gesture one of Bach's parts actually played. The old head source read
the TOP LINE of the whole texture, so another part's notes leaked in: BWV 776's left-hand downbeat glued
onto the right hand's run, a left-hand attack under a held note in BWV 827, BWV 872's answer read as its
subject.

- A PART is one actuator, one (track, channel) stream (`tActuator.ordinal` is MIDI order, never register).
  Its notes are timed and spelled by the countersubject mine's own conventions
  (`extract_countersubject_streams`): whole notes from the bar-1 downbeat; transposed to C major / A minor
  and spelled with sharps; a note SOUNDS to onset + Duration, or to its release where durationDoubt = 1.
- A part's SINGLE-LINE PREFIX stops at its first chord, or at its first attack made while an earlier note
  of the part still sounds (a doubted note whose gate outlasts the gap: a line moving under a held note).
- The SUBJECT PART. Candidates are the parts entering within the first bar of music, ordered by entry beat,
  then highest first note, then ordinal; the bar and the beat are those of the metre IN FORCE at the
  movement's origin (its metre map, where a metre row at the origin overrides the header). The first
  candidate whose five-note opening another part restates within twelve bars is IMITATED; the
  restatement's first onset is `answer_onset`, the true subject extent. A restatement has the same attack
  gaps and the same diatonic intervals, except that its FIRST interval may differ by one step (a tonal
  answer), and it is sought in the top and the bottom notes of every other part. No restatement: the MELODY, the highest first note among the parts entering within one beat of the
  first attack (a tune entering a beat after its accompaniment is still the tune; never drawn, Q1). A
  one-part movement is ONE_PART.
- Each opening records where its first note STARTS in its bar, in the metre the corpus has in force there,
  and, when imitated, its subject's LAST note before the answer, read uncapped (`extract_subject_extent`),
  and its CLOSE, that note with the one before it (`extract_subject_close`).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from analysis.device.countersubject_types import CsMovementRow, CsNote, CsNoteRow
# The countersubject mine's timing, spelling and sounding-end conventions, reused rather than restated.
from analysis.device.extract_countersubject_streams import (
    _ALTERNATIVES, _DURATION_DENOMINATOR, _QUARTERS_PER_WHOLE, _key_shift, _note,
)
from analysis.device.extract_subject_close import SubjectClose, subject_close
from analysis.device.extract_subject_extent import HeadStart, beat_of, head_start, subject_ending
from analysis.device.extract_subject_restatement import restates
from common.constants import HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART
from corpus.tools.canonical.decorate_key import parse_key
from corpus.tools.canonical.quantise_rebar import MetreMap, MetreSegment, segment_at
from corpus.tools.subject_extract import SUBJECT_MAX_NOTES, reject, scale_factor, subject
from theory.sg_constants import KM_MIN_NOTES

# The opening another part must restate for the subject part to count as imitated: its first five notes
# (four intervals and four attack gaps), restated starting within this many bars of the first attack.
_IMITATION_NOTES: int = 5
_IMITATION_BARS: int = 12


@dataclass(frozen=True)
class OpeningNote:
    """One attacked note of a part, timed from the bar-1 downbeat and spelled in C major / A minor."""
    onset: Fraction
    end: Fraction               # sounding end: onset + Duration, or the release of a doubted note
    midi: int                   # as written
    pos: int                    # diatonic position, sharp spelling, after transposing to C / Am
    value: Fraction             # the DB's Duration: the inter-onset interval, or a shorter notated value


Attack = tuple[OpeningNote, ...]    # one onset's notes in one part, highest first


@dataclass(frozen=True)
class SubjectOpening:
    """One movement's opening as its subject part plays it."""
    bwv: str                    # tWork.catalog_number
    title: str                  # tMovement.title
    selection: str              # HEAD_IMITATED, HEAD_MELODY or HEAD_ONE_PART
    part_ordinal: int           # the subject part's tActuator.ordinal
    parts: int                  # parts sounding in the movement
    notes: tuple[OpeningNote, ...]      # its single-line prefix, at most SUBJECT_MAX_NOTES notes
    values: tuple[Fraction, ...]        # their Duration values, speed-normalised (subject_extract)
    answer_onset: Fraction | None       # the imitating part's first restating onset; None unless imitated
    mode: str                           # 'major' or 'minor': the key read in C major / A minor (the spin census)
    start: HeadStart                    # where notes[0] sounds in its bar, in the metre in force there
    ending: OpeningNote | None          # the subject's last note before answer_onset (uncapped); None unknown
    close: SubjectClose | None          # that note and the one before it, values normalised; None unknown


def parts_of(row: CsMovementRow, notes: Sequence[CsNoteRow]) -> dict[int, tuple[Attack, ...]]:
    """Each part's attacks keyed by its MIDI ordinal, in onset order; an attack's notes highest first."""
    shift: int = _key_shift(label=row.key_label, where=row.label)
    whole: int = _QUARTERS_PER_WHOLE * row.ppq
    by_part: dict[int, dict[Fraction, list[OpeningNote]]] = {}
    for n in notes:
        timed: CsNote = _note(n, row=row, whole=whole, shift=shift)
        value = Fraction(n.duration).limit_denominator(_DURATION_DENOMINATOR)
        at: list[OpeningNote] = by_part.setdefault(n.ordinal, {}).setdefault(timed.onset, [])
        at.append(OpeningNote(onset=timed.onset, end=timed.end, midi=timed.midi, pos=timed.pos, value=value))
    return {o: tuple(tuple(sorted(at, key=lambda x: -x.midi)) for _, at in sorted(onsets.items()))
            for o, onsets in sorted(by_part.items())}


def single_line_prefix(attacks: Sequence[Attack]) -> tuple[OpeningNote, ...]:
    """The part's opening single line: its notes up to its first chord, or up to its first attack made while
    an earlier note of the part still sounds."""
    line: list[OpeningNote] = []
    sounding_until: Fraction | None = None
    for attack in attacks:
        if len(attack) > 1 or (sounding_until is not None and attack[0].onset < sounding_until):
            break
        line.append(attack[0])
        sounding_until = attack[0].end if sounding_until is None else max(sounding_until, attack[0].end)
    return tuple(line)


def _answer_onset(ordinal: int, parts: dict[int, tuple[Attack, ...]], limit: Fraction) -> Fraction | None:
    """Where another part first restates part *ordinal*'s five-note opening before *limit*; None when no
    part does, or when the part's single line is too short to have that opening."""
    prefix: tuple[OpeningNote, ...] = single_line_prefix(parts[ordinal])
    if len(prefix) < _IMITATION_NOTES:
        return None
    opening: tuple[OpeningNote, ...] = prefix[:_IMITATION_NOTES]
    edges = (tuple(at[edge] for at in attacks)
             for other, attacks in parts.items() if other != ordinal for edge in (0, -1))
    found = [start for line in edges
             if (start := restates(opening, line, after=opening[0].onset, limit=limit)) is not None]
    return min(found, default=None)


def select_subject_part(parts: dict[int, tuple[Attack, ...]], *, bar: Fraction,
                        beat: Fraction) -> tuple[int, str, Fraction | None]:
    """(the subject part's ordinal, how it was chosen, answer_onset): the first candidate another part
    imitates, else the melody -- the highest first note of the parts entering within one beat of the first
    attack (ties to the lower ordinal); a one-part movement's only part."""
    assert parts, "a movement with no sounding part has no opening -- the reader must skip it"
    if len(parts) == 1:
        return next(iter(parts)), HEAD_ONE_PART, None
    first: dict[int, OpeningNote] = {o: attacks[0][0] for o, attacks in parts.items()}
    t0: Fraction = min(note.onset for note in first.values())
    candidates: list[int] = sorted(
        (o for o in parts if first[o].onset < t0 + bar),
        key=lambda o: ((first[o].onset - t0) // beat, -first[o].midi, o))
    # A count of bars at the opening's bar length: the time span imitation is sought in.
    limit: Fraction = t0 + _IMITATION_BARS * bar  # lawcheck: L028 bars counted at the opening's bar length
    for ordinal in candidates:
        answer: Fraction | None = _answer_onset(ordinal, parts, limit)
        if answer is not None:
            return ordinal, HEAD_IMITATED, answer
    entering: list[int] = [o for o in parts if first[o].onset - t0 <= beat]
    return max(entering, key=lambda o: (first[o].midi, -o)), HEAD_MELODY, None


def opening_of(row: CsMovementRow, notes: Sequence[CsNoteRow], *, bwv: str, title: str,
               metre: MetreMap) -> SubjectOpening | str:
    """The movement's opening, or why it is skipped. The subject generator's own plodding gate
    (subject_extract.reject) judges the subject part's opening bars, read as that part's top line and
    speed-normalised by subject_extract.scale_factor; a single line under KM_MIN_NOTES notes holds no head.
    *metre* is the movement's own metre map (the corpus's bar authority). The bar and the beat the subject part,
    its imitation window and its opening bars are read in are those of the metre IN FORCE at the origin, never
    the header's: a tMovementMetre row there overrides the header (BWV 78's opening chorus is headed 4/4 and
    barred in 3/4). The head's start is read in the same map."""
    parts: dict[int, tuple[Attack, ...]] = parts_of(row, notes)
    origin: MetreSegment = segment_at(offset=Fraction(0), metre=metre)
    bar: Fraction = Fraction(origin.num, origin.den)
    beat: Fraction = beat_of(origin.num, origin.den)
    ordinal, selection, answer = select_subject_part(parts, bar=bar, beat=beat)
    chosen = subject([(at[0].onset, at[0].midi, at[0].value, int(at[0].onset // bar) + 1)
                      for at in parts[ordinal]])
    factor: int = scale_factor([value for _, _, value, _ in chosen])
    refusal: str | None = reject(chosen, factor)
    if refusal is not None:
        return f"subject_extract.reject: {refusal}"
    line: tuple[OpeningNote, ...] = single_line_prefix(parts[ordinal])
    prefix: tuple[OpeningNote, ...] = line[:SUBJECT_MAX_NOTES]
    if len(prefix) < KM_MIN_NOTES:
        return f"single line under {KM_MIN_NOTES} notes"
    return SubjectOpening(bwv=bwv, title=title, selection=selection, part_ordinal=ordinal, parts=len(parts),
                          notes=prefix, values=tuple(note.value * factor for note in prefix),
                          answer_onset=answer, mode=parse_key(row.key_label.split(_ALTERNATIVES)[0])[1],
                          start=head_start(prefix[0].onset, metre), ending=subject_ending(line, answer),
                          close=subject_close(line, answer, factor))
