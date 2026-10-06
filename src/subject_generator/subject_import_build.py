# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Assemble an imported `.mid` line into a frozen product-A `Subject` (the import path's last step).

A `Subject` is exactly what the countersubject solve freezes (counterpoint.library.fill_library),
so once a `.mid` becomes one, the whole existing pipeline -- CS1, the answer, CS2, invertibility,
stretto, the manifest -- follows with nothing changed. This module is the join.

Two kinds of rule are applied, and the difference is the operator's ruling of 2026-09-19. A
STRUCTURAL rule is one the machinery cannot survive, so it REFUSES:

  * the subject must open on degree 1 or 5. `theory.harmony_scale.degrees_to_midi_or_none` seats
    a line from its opening degree, and every library reader rebuilds that degree as 1 or 5
    (subject_dcp_render, subject_dcp_pool.layer_one) because the sweep only ever opens there. It
    is also what Bach does: his subjects open on degree 3 in 2 of 54 measured expositions.
  * the ambitus must be within a twelfth (gesture_legal.AMBITUS_CAP_ST), the span the
    register-neutral solve domain is built from (counterpoint.solve_register). A wider line has
    no seat in the solver's domain at all.

Every OTHER check in counterpoint.gesture_legal is the composer's own accept/reject -- how many
notes, how many note values, no augmented second, no four-note oscillation. Those are reported
and not enforced: they gate what the machine may WRITE, and an imported subject is the operator's,
not the machine's.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Subject
from counterpoint.gesture_legal import AMBITUS_CAP_ST, legality_faults
from counterpoint.pair_export import subject_zones
from midi.subject_demo_seat import canonical_key
from subject_generator.subject_import_degrees import DiatonicLine, read_degrees
from subject_generator.subject_import_grid import durations_on_grid
from subject_generator.subject_import_read import ImportedLine
from subject_generator.subject_import_zones import head_notes


# The opening degrees the library seats a subject from: the tonic and the dominant, the two the
# sweep enumerates (subject_dcp_brief) and the two every row reader rebuilds.
_OPENING_DEGREES: tuple[int, ...] = (1, 5)


@dataclass(frozen=True)
class ImportedSubject:
    """A `.mid` read as a frozen subject, with what the reader DERIVED (so the tool can report it)
    and what it chose not to enforce (`advisories`: the composer's own rules this line breaks)."""
    subject:    Subject
    head_notes: int
    bars:       int
    advisories: tuple[str, ...]


def build_subject(
    *, line: ImportedLine, key: str, metre: tuple[int, int], bars: int, name: str,
    head_override: int | None,
) -> ImportedSubject:
    """The imported *line*, read in *key*, as a frozen subject over a *bars*-bar *metre* frame.
    The subject is stamped in the accidental-free canonical key of its MODE, because a library
    subject carries a mode and not a key (subject_source_dcp)."""
    durations: tuple[Fraction, ...] = durations_on_grid(line=line, metre=metre, bars=bars)
    read: DiatonicLine = read_degrees(pitches=line.pitches, key=key)
    assert read.degrees[0] in _OPENING_DEGREES, (
        f"the subject opens on degree {read.degrees[0]} of {key}; a library subject opens on the "
        f"tonic (1) or the dominant (5) -- the two the seat arithmetic and every row reader "
        f"rebuild, and the two Bach writes (he opens on degree 3 in 2 of 54 measured "
        f"expositions). Transpose the opening note, or write the subject from 1 or 5 -- or, for a partite "
        f"tune, name its source with `tune:` in the brief (partite_genre.md S13), which seats no answer")
    ambitus: int = max(line.pitches) - min(line.pitches)
    assert ambitus <= AMBITUS_CAP_ST, (
        f"the subject spans {ambitus} semitones; the solver's register-neutral domain is built "
        f"from a {AMBITUS_CAP_ST}-semitone ceiling (a twelfth), so a wider line has no seat in it. "
        f"Narrow the line's compass")
    head: int = head_override if head_override is not None else head_notes(durations=durations)
    assert 0 < head < len(durations), (
        f"--head-notes {head} must name at least one note and leave a close behind it in a "
        f"{len(durations)}-note subject")
    home_key: str = canonical_key(key)
    subject = Subject(
        degrees=read.degrees, pitch_levels=read.pitch_levels, durations=durations,
        alteration=read.alteration, zones=subject_zones(len(durations), head_notes=head),
        gesture=f"imported({name})", home_key=home_key, metre=metre)
    return ImportedSubject(
        subject=subject, head_notes=head, bars=bars,
        advisories=legality_faults(read.degrees, read.pitch_levels, durations, home_key, metre))
