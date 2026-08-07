"""How a named chord's TONES are realised in the notes under it (finding #0291, question 3).

A `tHarmony` row names a chord; it does not say the chord was sounded. In a two-hand
keyboard texture it cannot have been sounded whole -- four tones do not fit in two voices --
so "the planner drew a `dom7`" and "the seventh is audible" are different claims, and the
renderer question (voice a planned seventh literally, sometimes, or never) turns on the
second. This module asks the notes, per (span, chord tone):

  PRESENT     the tone's pitch class sounds anywhere in the span;
  AT ONSET    a note of it is sounding at the span's first instant -- stated WITH the chord
              rather than arriving inside it;
  VERTICAL    it overlaps in time with a note of a DIFFERENT tone of the same chord, which
              in two voices is the only way a chord is heard as harmony and not succession;
  MASS        the duration it holds inside the span, as a share of everything sounding;
  SHAPE       how its own line reaches and leaves it -- `leapt_to` is what an arpeggio does
              to a chord tone, `passing` is what a scale does to a tone that is not one.

THE LABEL IS NOT EVIDENCE. `tNoteRole.role` is deliberately unread: `interpret_nct.classify`
returns `chord` for any note belonging to the identified chord, so asking the role layer
whether a `dom7`'s seventh is a chord tone asks the identifier to confirm its own reading.

Nothing here re-derives what the corpus already states. Mass comes from
`interpret_windows.window_profiles` -- the same function on the same duration axis the
identifier weighed when it named the chord -- and the shape from the Tier-1 `leap_or_step` /
`contour` / `mel_doubt` decoration, never from a fresh interval subtraction (A007). Rungs are
named by `interpret_chords.inversion`, so a rung and `tHarmony.inversion` cannot disagree
about which tone is the third.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_chords import chord_pcs, inversion
from corpus.tools.canonical.interpret_windows import window_profiles

# Indexed by `interpret_chords.inversion`'s own 0..3 result, which is why they are not
# re-bucketed from the interval here.
RUNG_NAMES: tuple[str, ...] = ("root", "third", "fifth", "seventh")
# Every value `shape_of` can return. `edge` and `doubtful` are ABSTENTIONS -- the line ends
# there, or the corpus flagged its melodic successor as not a melodic one -- and a rate over
# shapes must divide by the decided ones, never by all of them.
SHAPES: tuple[str, ...] = ("leapt_to", "prepared", "passing", "neighbour", "stepped",
                           "edge", "doubtful")
UNDECIDED_SHAPES: frozenset[str] = frozenset({"edge", "doubtful"})
# Offsets are floats rounded to 6 dp upstream, so overlap at a boundary needs a tolerance;
# module-private at the same 1e-9 the identifier's own substrate uses, as interpret_harmony
# and interpret_chords each keep their own.
_EPS = 1e-9


@dataclass(frozen=True)
class RungReading:
    """One chord tone of one span. `carrier` is the actuator of its longest-sounding note,
    or -1 when the tone never sounds -- so a reader can tell WHICH stream stated it."""
    rung: str
    pitch_class: int
    mass: float
    share: float
    at_onset: bool
    vertical: bool
    shape: str
    carrier: int


def predecessors(notes: list[DecoNote]) -> dict[int, DecoNote | None]:
    """`note_id -> the note before it in its OWN actuator stream`, None at the line's head.

    The read order is (offset, midi), which is the positional order within a stream, so
    grouping preserves it -- but the grouping is done once per movement rather than per
    span, because indexing a neighbour off a re-filtered list is how #0193 happened."""
    streams: dict[int, list[DecoNote]] = {}
    for note in notes:
        streams.setdefault(note.actuator, []).append(note)
    out: dict[int, DecoNote | None] = {}
    for stream in streams.values():
        for index, note in enumerate(stream):
            out[note.note_id] = stream[index - 1] if index else None
    return out


def shape_of(*, note: DecoNote, before: DecoNote | None) -> str:
    """How `note`'s own line reaches and leaves it, from Tier-1 decoration alone.

    `before.leap_or_step` / `before.contour` describe the interval INTO this note (they are
    decorated onto the previous note, which is where the interval to its successor lives);
    `note`'s own describe the one out of it. A `mel_doubt` on either end means the corpus
    says that successor is not a melodic one -- a chord partner in the same stream, or a
    note whose duration is doubted -- and the honest answer there is an abstention.
    """
    if before is None or note.leap_or_step is None:
        return "edge"
    if before.mel_doubt or note.mel_doubt:
        return "doubtful"
    if before.contour == "same":
        return "prepared"
    if before.leap_or_step == "leap":
        return "leapt_to"
    if note.leap_or_step == "step" and note.contour != "same":
        return "passing" if before.contour == note.contour else "neighbour"
    return "stepped"


def read_rungs(*, notes: list[DecoNote], before: dict[int, DecoNote | None], lo: float,
               hi: float, root_pc: int, quality: str) -> tuple[RungReading, ...]:
    """One `RungReading` per tone of the chord named over `[lo, hi)`, in rung order.

    `notes` is the whole movement (the mass sweep needs everything that could overlap) and
    `before` its `predecessors` map, built once by the caller.
    """
    assert hi > lo, f"a chord span must have length, got [{lo}, {hi})"
    pcs = chord_pcs(root_pc, quality)
    profile = window_profiles(notes, [(Fraction(lo), Fraction(hi))])[0]
    total = sum(profile.values())
    assert total > 0, f"chord named over silence at [{lo}, {hi}) -- the identifier cannot"
    inside = [n for n in notes
              if n.offset < hi - _EPS and n.offset + n.duration > lo + _EPS]
    return tuple(
        _read_rung(pc=pc, pcs=pcs, root_pc=root_pc, mass=profile.get(pc, 0.0), total=total,
                   inside=inside, before=before, lo=lo, hi=hi)
        for pc in sorted(pcs, key=lambda p: inversion(root_pc, p)))


def _read_rung(*, pc: int, pcs: frozenset[int], root_pc: int, mass: float, total: float,
               inside: list[DecoNote], before: dict[int, DecoNote | None], lo: float,
               hi: float) -> RungReading:
    """The five questions, asked of one pitch class of one span."""
    carriers = [n for n in inside if n.pitch_class == pc]
    others = [n for n in inside if n.pitch_class in pcs and n.pitch_class != pc]
    longest = max(carriers, key=lambda n: _clipped(note=n, lo=lo, hi=hi), default=None)
    return RungReading(
        rung=RUNG_NAMES[inversion(root_pc, pc)], pitch_class=pc, mass=mass,
        share=mass / total,
        at_onset=any(n.offset <= lo + _EPS < n.offset + n.duration for n in carriers),
        vertical=any(_overlaps(one=a, two=b) for a in carriers for b in others),
        shape="edge" if longest is None else shape_of(
            note=longest, before=before[longest.note_id]),
        carrier=-1 if longest is None else longest.actuator)


def _clipped(*, note: DecoNote, lo: float, hi: float) -> float:
    """How long `note` sounds inside `[lo, hi)`."""
    return min(hi, note.offset + note.duration) - max(lo, note.offset)


def _overlaps(*, one: DecoNote, two: DecoNote) -> bool:
    """True when the two notes sound at the same instant."""
    return (one.offset < two.offset + two.duration - _EPS
            and two.offset < one.offset + one.duration - _EPS)
