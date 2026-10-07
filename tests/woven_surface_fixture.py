"""Tier A fixtures for the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S9): a tiny woven plan, the
default example pair, and a FAITHFUL hand-laid surface with its complete realisation record.

Every pitch is laid by this module's own degree -> pitch map (``pitch_of``), never by the engine (E008: an admit
fixture is hand-laid, so a check cannot pass by agreeing with the producer it checks). A must-reject fixture is ONE
mutation of the faithful one (``mutated``, the ``canon_invariant_test`` pattern).

The faithful piece, 4/4, bar = one whole note, the default pair (subject C D E C crotchets, CS1 C B C E):
  bar 1  C   exposition: the subject in part 0
  bar 2  G   exposition: the answer (the subject in G) in part 1, CS1 in G in part 0
  bar 3  C   statement: the subject in part 0, CS1 in part 1
"""
from collections.abc import Iterable, Sequence
from dataclasses import replace
from fractions import Fraction

from checker.subject_statement_scan import Reading
from checker.woven_fidelity_types import FidelityInput
from common.domain import FormalPlan, GeneratedSubjectPair, Note
from common.domain_realisation import BodyNote, EditKind, EntryOwner, NoteEdit, Owner
from common.domain_realisation_entry import EntryRealisation, LineRealisation, WovenRecord
from common.testing.dto_builders import a_entry_spec, a_grid, a_pair, a_plan, a_slot

BAR: Fraction = Fraction(1)
_ROOTS: dict[str, tuple[int, tuple[int, ...]]] = {
    "C": (0, (0, 2, 4, 5, 7, 9, 11)), "G": (7, (0, 2, 4, 5, 7, 9, 11)), "F": (5, (0, 2, 4, 5, 7, 9, 11)),
    "Am": (9, (0, 2, 3, 5, 7, 8, 10)), "Em": (4, (0, 2, 3, 5, 7, 8, 10)), "Dm": (2, (0, 2, 3, 5, 7, 8, 10))}


def pitch_of(pos: int, key: str) -> int:
    """The natural-scale MIDI of diatonic position *pos* (0 = the key's tonic in octave -1) -- this module's own map."""
    root, scale = _ROOTS[key]
    return 12 + root + scale[pos % 7] + 12 * (pos // 7)


def lay(*, degrees: Sequence[int], levels: Sequence[int], durations: Sequence[Fraction], voice: int, onset: Fraction,
        key: str, octave: int, level: int = 0, inverted: bool = False) -> list[Note]:
    """A line laid from *onset* in *key*: its first note on ``degrees[0]`` (moved *level* steps) in *octave*, each
    later note *levels* steps from it (negated when *inverted*)."""
    sign: int = -1 if inverted else 1
    base: int = octave * 7 + (degrees[0] - 1) + level
    out: list[Note] = []
    for span, pl in zip(durations, levels):
        pos: int = base + sign * pl
        out.append(Note(pitch=pitch_of(pos, key), onset=onset, duration=span, voice=voice, degree=pos % 7 + 1,
                        local_key=key))
        onset += span
    return out


def subject(pair: GeneratedSubjectPair, **kw) -> list[Note]:
    return lay(degrees=pair.subject_degrees, levels=pair.subject_pitch_levels, durations=pair.subject_durations, **kw)


def cs1(pair: GeneratedSubjectPair, **kw) -> list[Note]:
    return lay(degrees=pair.cs1_degrees, levels=pair.cs1_pitch_levels, durations=pair.cs1_durations, **kw)


def body_of(notes: Iterable[Note], owner_of: dict[int, Owner], roles: dict[tuple[int, Fraction], str]
            ) -> tuple[BodyNote, ...]:
    """The record's body for *notes*: each owned by the entry whose bar it sounds in (*owner_of*, by 1-based bar)."""
    return tuple(BodyNote(voice=n.voice, onset=n.onset, pitch=n.pitch, duration=n.duration, degree=n.degree,
                          local_key=n.local_key or "", role=roles.get((n.voice, n.onset), "S"), ficta=0,
                          owner=owner_of[int(n.onset / BAR) + 1]) for n in notes)


def a_line(part: int, line: str = "S") -> LineRealisation:
    return LineRealisation(part=part, line=line, breath=(0, 0), displacement=Fraction(0), paced=False)


def an_entry_row(*, bar: int, lead: int, lines: tuple[LineRealisation, ...], kind: str = "statement",
                 treatment: str = "statement", follower: int | None = None, level: int = 0, axis: int | None = None,
                 delay: Fraction | None = None, kept: int | None = None, deviations: tuple = ()) -> EntryRealisation:
    return EntryRealisation(bar=bar, planned_treatment=treatment, kind=kind, lead=lead, follower=follower,
                            level=level, want=0, axis=axis, delay=delay, kept=kept, lines=lines,
                            deviations=deviations)


def faithful_plan() -> FormalPlan:
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=BAR, local_key="C"),
                         a_slot(start=BAR, end=2 * BAR, local_key="G", root_pc=7, chord_pcs=frozenset({7, 11, 2})),
                         a_slot(start=2 * BAR, end=3 * BAR, local_key="C")))
    entries = [a_entry_spec(bar=1, local_key="C", lead_voice=0, cause="exposition"),
               a_entry_spec(bar=2, local_key="G", lead_voice=1, cause="exposition"),
               a_entry_spec(bar=3, local_key="C", lead_voice=0, cause="arrival")]
    return a_plan(voice_count=2, total_bars=3, body_bars=3, entries=entries, cadences=[], harmonic_grid=grid)


def faithful() -> FidelityInput:
    """The faithful piece (module docstring), its record complete: every check admits it."""
    pair, plan = a_pair(), faithful_plan()
    notes = (subject(pair, voice=0, onset=Fraction(0), key="C", octave=5)
             + subject(pair, voice=1, onset=BAR, key="G", octave=4) + cs1(pair, voice=0, onset=BAR, key="G", octave=5)
             + subject(pair, voice=0, onset=2 * BAR, key="C", octave=5) + cs1(pair, voice=1, onset=2 * BAR, key="C", octave=4))
    roles = {(n.voice, n.onset): "CS1" for n in notes[8:12] + notes[16:20]}
    rows = (an_entry_row(bar=1, lead=0, lines=(a_line(0),)),
            an_entry_row(bar=2, lead=1, lines=(a_line(0, "CS1"), a_line(1))),
            an_entry_row(bar=3, lead=0, lines=(a_line(0), a_line(1, "CS1"))))
    record = WovenRecord(entries=rows, stamps=(), episodes=(), edits=(), spellings=(),
                         body=body_of(notes, {b: EntryOwner(bar=b) for b in (1, 2, 3)}, roles))
    return fidelity_input(plan=plan, pair=pair, notes=sorted(notes, key=lambda n: (n.onset, n.voice)), record=record)


def fidelity_input(*, plan: FormalPlan, pair: GeneratedSubjectPair, notes: Sequence[Note], record: WovenRecord,
                   edits: Sequence[NoteEdit] = (), cadences: dict | None = None) -> FidelityInput:
    """The check input over *notes* and *record*, its reading built from the record's own ficta and every edit (the
    record's and the extra *edits*, e.g. a breath's), as the compose-time call builds it."""
    every: tuple[NoteEdit, ...] = tuple(record.edits) + tuple(edits)
    reading = Reading(grid=plan.harmonic_grid, ficta={(b.voice, b.onset): b.ficta for b in record.body if b.ficta},
                      lifts=frozenset((e.voice, e.onset) for e in every if e.kind == EditKind.LIFT),
                      edited={(e.voice, e.onset): e.after[1] for e in every if e.after is not None})
    return FidelityInput(plan=plan, pair=pair, notes=list(notes), record=record, bar=BAR, reading=reading,
                         edits=every, cadences=cadences or {})


def mutated(inp: FidelityInput, *, notes: Sequence[Note] | None = None, record: WovenRecord | None = None,
            edits: Sequence[NoteEdit] | None = None) -> FidelityInput:
    """*inp* with ONE thing changed (its notes, its record or its extra edits), the reading rebuilt to match."""
    base_edits = tuple(e for e in inp.edits if e not in (record or inp.record).edits) if edits is None else edits
    return fidelity_input(plan=inp.plan, pair=inp.pair, notes=inp.notes if notes is None else notes,
                          record=inp.record if record is None else record, edits=base_edits, cadences=dict(inp.cadences))


def without(notes: Sequence[Note], voice: int, onset: Fraction) -> list[Note]:
    return [n for n in notes if (n.voice, n.onset) != (voice, onset)]


def moved(notes: Sequence[Note], voice: int, onset: Fraction, **changes) -> list[Note]:
    return [replace(n, **changes) if (n.voice, n.onset) == (voice, onset) else n for n in notes]
