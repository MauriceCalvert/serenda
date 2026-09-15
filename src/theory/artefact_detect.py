"""Dissonance-artefact detection over a composed piece -- the read-only measurement stage.

Names what the engine ACTUALLY produced, against the vocabulary in `artefact_vocabulary`.

Chord membership is read from the SLOT and nowhere else: `HarmonicSlot.chord_pcs` is the
authority on what the harmony is at an onset. A trace line or an engraved annotation is prose
ABOUT the slot and must never be parsed back as data.

It sits in `theory` rather than `analysis` because the annotation sink reads it and A009
forbids annotation importing analysis -- and because the vocabulary is shared with corpus
measurement, so it belongs below both, not beside either.

Nothing here alters a note. It observes what the engine already produced, so a piece is
byte-identical whether or not it is detected.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from theory.artefact_vocabulary import (
    ARTEFACT_ANTICIPATION,
    ARTEFACT_BY_CELL,
    ARTEFACT_KINDS,
    ARTEFACT_PEDAL,
    RETAINED,
    motion,
)
from theory.grid_harmony import slot_at
from theory.voice_line import voice_lines


@dataclass(frozen=True)
class DetectedArtefact:
    """One artefact, anchored to the NOTE that carries it."""
    voice:    int
    onset:    Fraction   # absolute, whole-note units -- the coordinates HarmonicSlot uses
    duration: Fraction   # the labelled note's own length
    kind:     str

    def __post_init__(self) -> None:
        assert self.kind in ARTEFACT_KINDS, (
            f"artefact kind {self.kind!r} not in {sorted(ARTEFACT_KINDS)}"
        )
        assert self.duration > 0, f"artefact at {self.onset} has duration {self.duration}"


def _covered(*, note: Note, grid: HarmonicGrid) -> list:
    """Every slot this note sounds in, not merely the one it is struck in."""
    end: Fraction = note.onset + note.duration
    slots = [s for s in grid.slots if s.start < end and s.end > note.onset]
    assert slots, f"note at {note.onset} covers no harmonic slot"
    return slots


def _is_chord_tone_at_onset(*, note: Note, grid: HarmonicGrid) -> bool:
    """Membership of the chord the note is STRUCK in -- the right question only about ARRIVAL,
    since an anticipation is defined by belonging to the harmony it lands in."""
    return note.pitch % 12 in slot_at(  # lawcheck: L028 midi -> pitch class, the fold chord_pcs is stated in
        grid=grid, onset=note.onset).chord_pcs


def _is_foreign_while_sounding(*, note: Note, grid: HarmonicGrid) -> bool:
    """True if some chord this note sounds THROUGH does not contain it.

    Onset membership is the wrong test for a held tone, and that error hid a whole species: a
    properly-prepared suspension is CONSONANT when struck and turns dissonant only once the
    harmony moves under it, so the onset chord contains it and it reads as an ordinary chord
    tone. The harmony can also move mid-note while the bass has already changed, which is
    exactly how a real 9-8 cadence escaped detection."""
    return any(
        note.pitch % 12 not in s.chord_pcs  # lawcheck: L028 midi -> pitch class, the fold chord_pcs is stated in
        for s in _covered(note=note, grid=grid)
    )


def _spans_a_change(*, note: Note, grid: HarmonicGrid) -> bool:
    """True if this note sounds across a slot boundary into a chord it does NOT belong to.

    NECESSARY for a pedal but nowhere near sufficient, and that is the whole subtlety: a
    SUSPENSION straddles a harmony change too -- being caught by the moving harmony is exactly
    what turns the held tone dissonant. So this alone catches every suspension ever written,
    and `_classify` must name the step geometry FIRST."""
    if len(_covered(note=note, grid=grid)) < 2:
        return False
    return _is_foreign_while_sounding(note=note, grid=grid)


def detect(*, notes: list[Note], grid: HarmonicGrid) -> tuple[DetectedArtefact, ...]:
    """Every artefact the piece carries, ascending by (onset, voice).

    A note is an artefact only where the SLOT says it is foreign -- so a piece whose surface is
    entirely chord tones yields an empty tuple, which is a true report and not a failure.

    Each voice is read as its LINE (`theory.voice_line`), exactly as the piece checker reads it: an
    equal-duration double-stop is its lowest member, and any other same-voice overlap is refused
    (D008). Approach and departure are questions about a line. Read as successive notes, a chord
    member has its PARTNER for a neighbour, so the geometry falls silent and the tone is misnamed
    `pedal`; and every member carries a label of its own, two at one instant on one strand, which
    no engraving can print (#0378). On a strictly monophonic line each label spans only its own
    note, so labels within a voice cannot overlap.
    """
    found: list[DetectedArtefact] = []
    for voice, seq in sorted(voice_lines(notes=notes).items()):
        for i, note in enumerate(seq):
            kind: str | None = _classify(seq=seq, i=i, grid=grid)
            if kind is None:
                continue
            found.append(DetectedArtefact(
                voice=voice, onset=note.onset, duration=note.duration, kind=kind,
            ))
    found.sort(key=lambda a: (a.onset, a.voice))
    return tuple(found)


def _classify(*, seq: list[Note], i: int, grid: HarmonicGrid) -> str | None:
    """The kind of artefact `seq[i]` is, or None when it is an ordinary chord tone.

    ORDER IS LOAD-BEARING. A dissonance that RESOLVES is named by its resolution; a pedal is
    one that does not -- the harmony moves under it and it simply sits. Testing for the pedal
    first labels every suspension a pedal (see `_spans_a_change`), so the step geometry is
    read first and wins wherever it names the tone."""
    named: str | None = _named_by_geometry(seq=seq, i=i, grid=grid)
    if named is not None:
        return named
    if _spans_a_change(note=seq[i], grid=grid):
        return ARTEFACT_PEDAL
    return None


def _named_by_geometry(*, seq: list[Note], i: int, grid: HarmonicGrid) -> str | None:
    """The artefact the step geometry names, or None where the geometry cannot speak: an
    ordinary chord tone, a voice's first or last note, a tone with a rest beside it, or a
    repeat that lands nowhere. `seq` is one voice's LINE (`voice_lines`), so a neighbour is
    always the real previous or next note of the line, never a chord partner."""
    note: Note = seq[i]
    if not _is_foreign_while_sounding(note=note, grid=grid):
        return None
    if i == 0 or i + 1 >= len(seq):
        return None
    prev: Note = seq[i - 1]
    nxt: Note = seq[i + 1]
    # Only ADJACENT notes carry approach/departure: a rest between them means the tone was
    # neither stepped into nor stepped away from, whatever the pitches happen to be.
    if prev.onset + prev.duration != note.onset:
        return None
    if note.onset + note.duration != nxt.onset:
        return None
    approach: str = motion(note.pitch - prev.pitch)
    departure: str = motion(nxt.pitch - note.pitch)
    # A retained DEPARTURE onto a chord tone is the next harmony arriving early.
    if departure == RETAINED and _is_chord_tone_at_onset(note=nxt, grid=grid):
        return ARTEFACT_ANTICIPATION
    if departure == RETAINED:
        return None
    return ARTEFACT_BY_CELL[(approach, departure)]
