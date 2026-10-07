# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""IDENTITY FROM PITCH -- the shared matcher every plan-fidelity check reads (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md
S5, check E0).

``Note.degree`` and ``Note.local_key`` are LABELS minted beside the pitch; they never reach the .note or the .mid. So
no check accepts a note on its labels alone: ``pitch_matches_label`` holds only where the sounding pitch is the
label's natural pitch class (the NATURAL scale the weave mints through, ``weave_place``) moved by an alteration the
plan or the record names -- the slot's planned raise (``HarmonicSlot.raised_natural_pcs``, the one alteration
channel) or a recorded tonal-answer ficta. ``diatonic_position`` then undoes that alteration and a recorded octave
LIFT and reads the note's position on its key's natural scale, and every interval a check compares is a difference of
positions, never of MIDI: G G F realised G# G F (the descent rule) stays a repeat, C-D-G never matches C-E-G, and an
unrecorded octave drop fails whatever its contour.

``statement_at`` reads one line (the subject, prime or inverted, or a countersubject) on one part from an onset: the
owed onsets are the onset plus the EXCLUSIVE prefix sums of the line's durations; each must carry a note of the
written duration or of the shorter one an edit names there, and the kept notes' positions must move as the line's
pitch levels do (negated for an inversion), so one constant -- the line's reference position -- holds for all.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from theory.grid_harmony import slot_at
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi, parse_key

_PCS: int = 12
_LIFT: int = 12
NoteKey = tuple[int, Fraction]   # (voice, onset)


@dataclass(frozen=True)
class Reading:
    """What the record says may alter a note: the plan's ``grid`` (its slots' raises), the recorded tonal-answer
    ``ficta`` semitones and octave ``lifts`` per (voice, onset), and the duration an edit left a note at."""
    grid: HarmonicGrid | None
    ficta: Mapping[NoteKey, int]
    lifts: frozenset[NoteKey]
    edited: Mapping[NoteKey, Fraction]


@dataclass(frozen=True)
class Statement:
    """A line read on one part (module docstring): the line indices found at their owed onsets (``kept``), those with
    no note there (``missing``), those whose note attacks inside the owed span instead (``late``), those whose note
    has a duration no edit explains (``short``), those whose pitch fails its label or the line's contour (``off``),
    and the line's reference position when ONE constant holds over the kept notes (``reference``, else None)."""
    kept: tuple[int, ...]
    missing: tuple[int, ...]
    late: tuple[int, ...]
    short: tuple[int, ...]
    off: tuple[int, ...]
    reference: int | None

    @property
    def whole(self) -> bool:
        return not (self.missing or self.late or self.short or self.off) and self.reference is not None


def _scale(local_key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=local_key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def natural_pc(degree: int, local_key: str) -> int:
    """The pitch class of ``degree`` on ``local_key``'s NATURAL scale (natural minor), the scale the weave mints."""
    assert 1 <= degree <= 7, f"a degree is 1-7, got {degree}"
    root_pc, scale = _scale(local_key)
    return (root_pc + scale[degree - 1]) % _PCS


def _delta(note: Note, grid: HarmonicGrid | None, ficta: int) -> int | None:
    """The semitones the sounding pitch lies from its label's natural pitch class, when an alteration the plan or the
    record names explains them (0, the recorded ficta, the slot's raise of either); else None."""
    assert note.local_key, f"v{note.voice}@{note.onset}: a woven note carries the key it was minted in"
    natural: int = natural_pc(note.degree, note.local_key)
    raised: frozenset[int] = slot_at(grid, note.onset).raised_natural_pcs if grid is not None else frozenset()
    allowed: list[int] = [0, ficta] + [d + 1 for d in (0, ficta) if (natural + d) % _PCS in raised]
    return next((d for d in allowed if (natural + d) % _PCS == note.pitch % _PCS), None)


def pitch_matches_label(note: Note, grid: HarmonicGrid | None, ficta: int) -> bool:
    """E0: the sounding pitch is the label's natural pitch class moved only by a named alteration (module docstring)."""
    return _delta(note, grid, ficta) is not None


def diatonic_position(note: Note, reading: Reading) -> int | None:
    """The note's position on its key's natural scale, its named alteration and recorded lift undone; None where the
    pitch fails its label (E0)."""
    key: NoteKey = (note.voice, note.onset)
    delta: int | None = _delta(note, reading.grid, reading.ficta.get(key, 0))
    if delta is None:
        return None
    root_pc, scale = _scale(note.local_key or "")
    natural: int = note.pitch - delta - (_LIFT if key in reading.lifts else 0)
    return diatonic_pos_of_midi(midi=natural, root_pc=root_pc, scale=scale)


def _found(voice_notes: Sequence[Note], onset: Fraction, span: Fraction) -> tuple[Note | None, bool]:
    """The note attacking at ``onset``, and whether another attacks inside [onset, onset + span) instead."""
    at: Note | None = next((n for n in voice_notes if n.onset == onset), None)
    return at, at is None and any(onset < n.onset < onset + span for n in voice_notes)


def statement_at(*, voice_notes: Sequence[Note], onset: Fraction, durations: Sequence[Fraction],
                 levels: Sequence[int], inverted: bool, reading: Reading) -> Statement:
    """The line (``durations``, its pitch ``levels``) read on one part's notes from ``onset`` (module docstring)."""
    assert len(durations) == len(levels) and durations, "a line has one pitch level per duration"
    sign: int = -1 if inverted else 1
    kept, missing, late, short, off, refs = [], [], [], [], [], set()
    owed: Fraction = onset
    for i, (span, level) in enumerate(zip(durations, levels)):
        note, inside = _found(voice_notes, owed, span)
        position: int | None = None if note is None else diatonic_position(note, reading)
        if note is None:
            (late if inside else missing).append(i)
        elif position is None:
            off.append(i)
        elif note.duration not in (span, reading.edited.get((note.voice, owed))):
            short.append(i)
        else:
            kept.append(i)
            refs.add(position - sign * level)
        owed += span
    return Statement(kept=tuple(kept), missing=tuple(missing), late=tuple(late), short=tuple(short), off=tuple(off),
                     reference=next(iter(refs)) if len(refs) == 1 else None)
