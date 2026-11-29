# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The committed HEAD TABLE of the voice-faithful heads mine, and its YAML emitter (subject_quality_first.md
P2; the reader is counterpoint.subject_heads_library).

`heads[n]` (n = 3..6) is the FULL joint distribution of the openings' first n notes, with no top-N cut: one
row per (shape, rhythm, selection, chromatic_unison, start), so a shape stays paired with the rhythm the same
part played it on and with where in the bar Bach started it, and the library's population filter (Q1:
selection), drawable filter (R2: repeats, chromatic_unison) and rhythm filter (start) are each one line over
rows, with nothing re-mined. A row carries:

- shape: pitch levels from 0 (diatonic steps, sharp spelling, transposed to C major / A minor);
- rhythm: the same notes' Duration values, speed-normalised by subject_extract.scale_factor and snapped to
  the note-value classes (analysis.device.note_value_class); an unsnappable value is NOTE_VALUE_IRREGULAR,
  kept here and dropped at the draw;
- selection: how the subject part was chosen (extract_subject_openings);
- class: counterpoint.gesture_source.classify(shape), the one classifier the composer reads;
- repeats: the shape's pitch-level zeros (counterpoint.line_restrikes over levels, alteration None), what the
  diatonic composer sounds as a re-strike; chromatic_unison: one of those zeros is a same-letter chromatic
  pair (G then G-sharp), a semitone Bach wrote;
- start: where the opening's first note sounds in its bar, one of HEAD_STARTS (downbeat, beat, half_beat,
  finer), in the metre the corpus has in force there (analysis.device.extract_subject_extent);
- count: how many openings.

Rows are ordered by count descending, then shape, rhythm, selection, chromatic_unison and start. `movements`
is the provenance: one row per opening, in catalogue order, with its start's class, its offset in the bar
(whole notes, as written) and the metre that offset is read in.
"""
from __future__ import annotations

import json
from collections import Counter
from collections.abc import Sequence

from analysis.device.extract_countersubject_io import _flow, _quoted
from analysis.device.extract_subject_openings import SubjectOpening
from analysis.device.note_value_class import snap_duration
from common.constants import HEAD_SELECTIONS, HEAD_STARTS
from counterpoint.gesture_source import classify
from counterpoint.head import HEAD_MAX_NOTES
from counterpoint.line_restrikes import restrikes
from counterpoint.subject_heads_library import HEAD_LENGTHS

_Head = tuple[tuple[int, ...], tuple[str, ...], str, bool, str]  # shape, rhythm, selection, chromatic, start

SUBJECT_PART: str = (
    "parts = actuators ((track, channel) streams) entering within the first bar of music, ordered by entry "
    "beat (3/den in a compound metre, else 1/den), then highest first note, then ordinal; the first whose "
    "5-note opening (attack gaps, and diatonic intervals whose first may differ by one step: a tonal answer) "
    "another part restates in its top or bottom notes within 12 bars is imitated, answer_onset its first "
    "restating onset; else the melody is the highest first note of the parts entering within one beat of the "
    "first attack; a one-part movement's part is one_part")
HEAD: str = (
    "the subject part's single-line prefix (stops at a chord, or at an attack made while an earlier note of "
    "the part still sounds: durationDoubt = 1 with the gate past the gap), first 3..6 notes; the plodding "
    "gate subject_extract.reject judged on the part's opening bars")
HEAD_START: str = (
    "where the head's first note sounds in its bar, in the metre the corpus has in force there (the movement's "
    "metre map, so a metre row at the origin overrides the header): downbeat on the bar line, beat on a later "
    "beat (3/den in a compound metre, else 1/den), half_beat on the beat's first division (a half in a simple "
    "metre, a third in a compound one), finer anywhere else")

_HEADER: tuple[str, ...] = (
    "# J.S. Bach's opening HEADS read VOICE-FAITHFULLY from canonical.db: one part's single-line prefix, the",
    "# subject part chosen by imitation (subject_quality_first.md P2). heads[n] is the joint distribution of",
    "# (shape, rhythm, selection, chromatic_unison, start) over the first n notes; the library draws ONLY the",
    "# imitated and one_part rows (operator ruling Q1, 2026-09-29) and, of those, only the heads with at most",
    "# one repeat and no chromatic pair (R2); it draws RHYTHMS only from those Bach started on a beat.",
    "# Every key is defined in data/mined/_corpus/_readme.md.",
    "# Regenerable: .venv\\Scripts\\python.exe tools\\research\\mine_subject_openings.py --db <main>\\corpus\\canonical.db")


def _head(opening: SubjectOpening, n: int) -> _Head:
    """The opening's first *n* notes as a table key."""
    notes = opening.notes[:n]
    return (tuple(note.pos - notes[0].pos for note in notes),
            tuple(snap_duration(value) for value in opening.values[:n]), opening.selection,
            any(a.pos == b.pos and a.midi != b.midi for a, b in zip(notes, notes[1:])), opening.start.cls)


def _rows(openings: Sequence[SubjectOpening], n: int) -> list[dict[str, object]]:
    """Every n-note head, counted per key, in table order."""
    counts: Counter[_Head] = Counter(_head(o, n) for o in openings if len(o.notes) >= n)
    ordered = sorted(counts.items(), key=lambda kc: (
        -kc[1], kc[0][0], kc[0][1], HEAD_SELECTIONS.index(kc[0][2]), kc[0][3], HEAD_STARTS.index(kc[0][4])))
    return [{"shape": list(shape), "rhythm": list(rhythm), "selection": selection, "class": classify(shape),
             "repeats": restrikes(shape, None), "chromatic_unison": chromatic, "start": start, "count": count}
            for (shape, rhythm, selection, chromatic, start), count in ordered]


def _provenance(opening: SubjectOpening) -> dict[str, object]:
    """One opening's provenance row, its head at the full HEAD_MAX_NOTES."""
    shape, rhythm, _, chromatic, start = _head(opening, HEAD_MAX_NOTES)
    return {"bwv": opening.bwv, "title": opening.title, "selection": opening.selection,
            "part_ordinal": opening.part_ordinal, "parts": opening.parts, "shape": list(shape),
            "rhythm": list(rhythm), "chromatic_unison": chromatic, "start": start,
            "start_offset": str(opening.start.offset), "start_metre": "/".join(map(str, opening.start.metre)),
            "answer_onset": None if opening.answer_onset is None else str(opening.answer_onset)}


def heads_table(openings: Sequence[SubjectOpening]) -> dict[str, object]:
    """The committed table's body: heads by note count, openings by selection, and the provenance."""
    return {"heads": {n: _rows(openings, n) for n in HEAD_LENGTHS},
            "by_selection": {s: sum(1 for o in openings if o.selection == s) for s in HEAD_SELECTIONS},
            "movements": [_provenance(o) for o in openings]}


def _scalar(value: object) -> str:
    """One YAML flow scalar: lists in flow, booleans and null in YAML's words, and text as an ASCII JSON
    string (a YAML double-quoted scalar), because corpus titles carry mis-decoded control characters
    (BWV 150's aria title holds a Mac-Roman 0x9F) that YAML refuses raw."""
    if isinstance(value, list):
        return "[" + ", ".join(_scalar(v) for v in value) + "]"
    if isinstance(value, bool) or value is None:
        return {True: "true", False: "false", None: "null"}[value]
    return json.dumps(value) if isinstance(value, str) else str(value)


def _mapping(row: dict[str, object]) -> str:
    """One row as a one-line YAML flow mapping, in the row's own key order."""
    return "{" + ", ".join(f"{key}: {_scalar(value)}" for key, value in row.items()) + "}"


def emit(*, table: dict, population: str, skipped: dict[str, int], stamp_json: str) -> str:
    """The committed YAML: provenance and census first, then the heads, then one row per opening."""
    lines: list[str] = [*_HEADER, "meta:", f"  corpus: {stamp_json}", f"  population: {_quoted(population)}",
                        f"  subject_part: {_quoted(SUBJECT_PART)}", f"  head: {_quoted(HEAD)}",
                        f"  head_start: {_quoted(HEAD_START)}",
                        f"  movements_read: {len(table['movements']) + sum(skipped.values())}",
                        f"  heads: {len(table['movements'])}", f"  by_selection: {_flow(table['by_selection'])}",
                        f"  skipped: {_flow(dict(sorted(skipped.items())))}", "heads:"]
    for n, rows in table["heads"].items():
        lines += [f"  {n}:"] + [f"    - {_mapping(row)}" for row in rows]
    lines += ["movements:"] + [f"  - {_mapping(row)}" for row in table["movements"]]
    return "\n".join(lines) + "\n"
