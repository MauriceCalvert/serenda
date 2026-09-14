"""Dissonance-artefact detection over a composed piece -- the read-only measurement stage.

The artefact VOCABULARY is a closed enumeration fixed by geometry, so it belongs in code: a
non-chord tone is named by how it is ENTERED (by step, by leap, or by retaining the previous
pitch), how it is LEFT, and the DIRECTION of its departure. Crossing those exhausts the space,
so there is no residual branch and no confidence score -- every populated cell has a name. That
closure is the point: the corpus interpreter's residual branch is exactly what mislabelled
~2,000 held-tones-resolving-up as `passing` at confidence 0.2, because it had no cell for the
retardation.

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

from common.constants import PIECE_STEP_MAX_SEMITONES
from common.domain import HarmonicGrid, Note
from theory.grid_harmony import slot_at

# The artefact names, ASCII-canonical (L026: code carries no glyphs). Closed -- a new name
# means a new geometric cell, which means this set and `_NAME_BY_CELL` move together.
ARTEFACT_SUSPENSION:   str = "suspension"
ARTEFACT_RETARDATION:  str = "retardation"
ARTEFACT_PASSING:      str = "passing"
ARTEFACT_NEIGHBOUR:    str = "neighbour"
ARTEFACT_APPOGGIATURA: str = "appoggiatura"
ARTEFACT_ESCAPE:       str = "escape"
ARTEFACT_ANTICIPATION: str = "anticipation"
ARTEFACT_PEDAL:        str = "pedal"
ARTEFACT_FREE:         str = "free"

ARTEFACT_KINDS: frozenset[str] = frozenset({
    ARTEFACT_SUSPENSION, ARTEFACT_RETARDATION, ARTEFACT_PASSING, ARTEFACT_NEIGHBOUR,
    ARTEFACT_APPOGGIATURA, ARTEFACT_ESCAPE, ARTEFACT_ANTICIPATION, ARTEFACT_PEDAL,
    ARTEFACT_FREE,
})

# The three ways a tone is entered or left. `RETAINED` is the same sounding pitch again --
# the articulation a suspension leans from and an anticipation lands on.
_STEP_UP:   str = "step_up"
_STEP_DOWN: str = "step_down"
_LEAP_UP:   str = "leap_up"
_LEAP_DOWN: str = "leap_down"
_RETAINED:  str = "retained"

# The closed cross-product. Absent keys are the two retained-departure cells, which are
# decided before this table is consulted (anticipation and pedal are not step geometry).
_NAME_BY_CELL: dict[tuple[str, str], str] = {
    (_RETAINED,  _STEP_DOWN): ARTEFACT_SUSPENSION,
    (_RETAINED,  _STEP_UP):   ARTEFACT_RETARDATION,
    (_RETAINED,  _LEAP_UP):   ARTEFACT_FREE,
    (_RETAINED,  _LEAP_DOWN): ARTEFACT_FREE,
    (_STEP_UP,   _STEP_UP):   ARTEFACT_PASSING,
    (_STEP_DOWN, _STEP_DOWN): ARTEFACT_PASSING,
    (_STEP_UP,   _STEP_DOWN): ARTEFACT_NEIGHBOUR,
    (_STEP_DOWN, _STEP_UP):   ARTEFACT_NEIGHBOUR,
    (_LEAP_UP,   _STEP_UP):   ARTEFACT_APPOGGIATURA,
    (_LEAP_UP,   _STEP_DOWN): ARTEFACT_APPOGGIATURA,
    (_LEAP_DOWN, _STEP_UP):   ARTEFACT_APPOGGIATURA,
    (_LEAP_DOWN, _STEP_DOWN): ARTEFACT_APPOGGIATURA,
    (_STEP_UP,   _LEAP_UP):   ARTEFACT_ESCAPE,
    (_STEP_UP,   _LEAP_DOWN): ARTEFACT_ESCAPE,
    (_STEP_DOWN, _LEAP_UP):   ARTEFACT_ESCAPE,
    (_STEP_DOWN, _LEAP_DOWN): ARTEFACT_ESCAPE,
    (_LEAP_UP,   _LEAP_UP):   ARTEFACT_FREE,
    (_LEAP_UP,   _LEAP_DOWN): ARTEFACT_FREE,
    (_LEAP_DOWN, _LEAP_UP):   ARTEFACT_FREE,
    (_LEAP_DOWN, _LEAP_DOWN): ARTEFACT_FREE,
}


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


def _motion(semitones: int) -> str:
    if semitones == 0:
        return _RETAINED
    if 0 < semitones <= PIECE_STEP_MAX_SEMITONES:
        return _STEP_UP
    if -PIECE_STEP_MAX_SEMITONES <= semitones < 0:
        return _STEP_DOWN
    return _LEAP_UP if semitones > 0 else _LEAP_DOWN


def _is_chord_tone(*, note: Note, grid: HarmonicGrid) -> bool:
    return note.pitch % 12 in slot_at(  # lawcheck: L028 midi -> pitch class, the fold chord_pcs is stated in
        grid=grid, onset=note.onset).chord_pcs


def _spans_a_change(*, note: Note, grid: HarmonicGrid) -> bool:
    """True if this note sounds across a slot boundary into a chord it does NOT belong to --
    a tone the harmony moves underneath, which is what a pedal is. Read from the slots the
    note actually covers, never from its length alone."""
    end: Fraction = note.onset + note.duration
    covered = [s for s in grid.slots if s.start < end and s.end > note.onset]
    assert covered, f"note at {note.onset} covers no harmonic slot"
    if len(covered) < 2:
        return False
    return any(note.pitch % 12 not in s.chord_pcs  # lawcheck: L028 midi -> pitch class, the fold chord_pcs is stated in
               for s in covered)


def detect(*, notes: list[Note], grid: HarmonicGrid) -> tuple[DetectedArtefact, ...]:
    """Every artefact the piece carries, ascending by (onset, voice).

    A note is an artefact only where the SLOT says it is not a chord tone -- so a piece whose
    surface is entirely chord tones yields an empty tuple, which is a true report and not a
    detector failure.
    """
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for v in by_voice:
        by_voice[v].sort(key=lambda n: n.onset)

    found: list[DetectedArtefact] = []
    for voice in sorted(by_voice):
        seq: list[Note] = by_voice[voice]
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
    """The kind of artefact `seq[i]` is, or None when it is an ordinary chord tone or the
    geometry is unreadable (a voice's first or last note has only one neighbour)."""
    note: Note = seq[i]
    # The pedal is read first: it is defined by the harmony MOVING under a held tone, not by
    # how the tone was approached, so the step table cannot express it.
    if _spans_a_change(note=note, grid=grid):
        return ARTEFACT_PEDAL
    if _is_chord_tone(note=note, grid=grid):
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
    approach: str = _motion(note.pitch - prev.pitch)
    departure: str = _motion(nxt.pitch - note.pitch)
    # A retained DEPARTURE onto a chord tone is the next harmony arriving early.
    if departure == _RETAINED and _is_chord_tone(note=nxt, grid=grid):
        return ARTEFACT_ANTICIPATION
    if departure == _RETAINED:
        return None
    return _NAME_BY_CELL[(approach, departure)]
