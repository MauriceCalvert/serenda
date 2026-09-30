"""The voice-faithful heads mine over hand-built part streams (subject_quality_first.md P2): the subject part,
its single line, the imitation test, the skips, where the head starts in its bar and where the subject ends
(extract_subject_extent), the joint head table and its round trip through the library's loader
(analysis.device.extract_subject_openings and its siblings; counterpoint.subject_heads_library).

Every fixture is at 12 ticks per quarter, so a whole note is 48 ticks, a crotchet 12 and a 16th 3; the origin
is tick 0 and the metre 4/4 (a bar is 48 ticks). Pitches are MIDI; C major unless the check names a key.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from analysis.device.countersubject_types import CsMovementRow, CsNoteRow
from analysis.device.extract_subject_extent import head_start, subject_ending
from analysis.device.extract_subject_openings import (
    OpeningNote, SubjectOpening, opening_of, parts_of, select_subject_part, single_line_prefix,
)
from analysis.device.extract_subject_openings_io import read_openings
from analysis.device.extract_subject_restatement import restates
from analysis.device.note_value_class import snap_duration
from analysis.device.subject_heads_table import emit, heads_table
from common.constants import (
    HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART, HEAD_START_BEAT, HEAD_START_DOWNBEAT, HEAD_START_FINER,
    HEAD_START_HALF_BEAT, HEAD_STARTS, MINED_DIR, NOTE_VALUE_IRREGULAR,
)
from corpus.tools.canonical.quantise_rebar import MetreMap, build_metre_map
from counterpoint.gesture_source import classify
from counterpoint.subject_heads_library import HEAD_LENGTHS, drawable, read_table

_PPQ: int = 12
_WHOLE: int = 48
_BAR: Fraction = Fraction(1)
_BEAT: Fraction = Fraction(1, 4)
_S: int = 3                   # a 16th, in ticks
_STAMP: str = '{"schema": "canonical", "db_label": "fixture.db", "derivations": []}'
# C major MIDI: C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5
_C4, _D4, _E4, _F4, _G4, _A4, _B4 = 60, 62, 64, 65, 67, 69, 71
_C5, _D5, _E5, _F5, _G5, _A5 = 72, 74, 76, 77, 79, 81


def _movement(*, key: str = "C major", metre: tuple[int, int] = (4, 4)) -> CsMovementRow:
    return CsMovementRow(label="fixture", time_num=metre[0], time_den=metre[1], origin_tick=0, ppq=_PPQ,
                         key_label=key, metre_changes=0)


def _metre(metre: tuple[int, int] = (4, 4), *changes: tuple[Fraction, int, int]) -> MetreMap:
    """The movement's metre map as the corpus builds it: the header metre at 0, then each change."""
    return build_metre_map(changes=((Fraction(0), *metre), *changes))


def _n(ordinal: int, midi: int, at: int, ticks: int = _S, *, release: int | None = None) -> CsNoteRow:
    """A note; a *release* past the next attack makes it a DOUBTED held note (durationDoubt = 1)."""
    return CsNoteRow(ordinal=ordinal, midi=midi, onset_tick=at,
                     release_tick=at + ticks if release is None else release,
                     duration=ticks / _WHOLE, duration_doubt=0 if release is None else 1)


def _line(ordinal: int, midis: list[int], start: int, ticks: int = _S) -> list[CsNoteRow]:
    """Consecutive notes of one part, *ticks* apart, from tick *start*."""
    return [_n(ordinal, m, start + i * ticks, ticks) for i, m in enumerate(midis)]


def _opening(notes: list[CsNoteRow], **kw: str) -> SubjectOpening:
    opening = opening_of(_movement(**kw), notes, bwv="0", title="fixture", metre=_metre())
    assert isinstance(opening, SubjectOpening), opening
    return opening


def _shape(opening: SubjectOpening) -> tuple[int, ...]:
    return tuple(n.pos - opening.notes[0].pos for n in opening.notes[:6])


# ---- MUST-REJECT 1: a bass downbeat before the melody never becomes head note 1 (the 784/776 shape) ----

def check_a_bass_downbeat_a_16th_early_is_never_head_note_1() -> None:
    """The old top-line read glued the left hand's downbeat C3 onto the right hand's run (BWV 776)."""
    subject = [_E5, _D5, _E5, _F5, _G5, _A5, _G5, _F5]
    notes = [_n(2, 48, 0, 6)] + _line(1, subject, _S) + _line(2, [n - 24 for n in subject], _WHOLE)
    opening = _opening(notes)
    assert opening.notes[0].midi == _E5 and all(n.midi != 48 for n in opening.notes)
    assert (opening.selection, opening.part_ordinal) == (HEAD_IMITATED, 1)
    assert _shape(opening) == (0, -1, 0, 1, 2, 3)
    assert opening.answer_onset == Fraction(1)


# ---- MUST-REJECT 2: another part's attack under a held melody note never enters the head (815) ----

def check_another_parts_attack_under_a_held_note_never_enters_the_head() -> None:
    melody = [_n(1, _C5, 0, 24)] + _line(1, [_D5, _E5, _F5, _G5, _A5], 24)
    under = _line(2, [_E4, _F4, _G4], 6)            # attacked while C5 is held
    opening = _opening(melody + under)
    assert [n.midi for n in opening.notes] == [_C5, _D5, _E5, _F5, _G5, _A5]


def check_an_attack_under_a_held_note_of_its_own_part_ends_the_single_line() -> None:
    """A doubted note whose gate outlasts the gap: the part's line moves under it, so the line ends there."""
    held = [_n(1, _C5, 0, _S), _n(1, _G5, _S, _S, release=_S + 24), _n(1, _E5, 2 * _S), _n(1, _D5, 3 * _S)]
    prefix = single_line_prefix(parts_of(_movement(), held)[1])
    assert [n.midi for n in prefix] == [_C5, _G5]


# ---- MUST-REJECT 3: a higher answer entering never replaces the subject part (872) ----

def check_a_higher_answer_never_replaces_the_subject_part() -> None:
    subject = [_C4, _E4, _C4, _G4, _F4, _E4, _D4, _C4]
    for answer_at in (_WHOLE, 24):                   # in bar 2, and inside bar 1 (a stretto answer)
        notes = _line(3, subject, 0, 6) + _line(1, [n + 12 for n in subject], answer_at, 6)
        ordinal, selection, answer = select_subject_part(parts_of(_movement(), notes), bar=_BAR, beat=_BEAT)
        assert (ordinal, selection, answer) == (3, HEAD_IMITATED, Fraction(answer_at, _WHOLE))


# ---- MUST-REJECT 4: a chord in the subject part ends the prefix ----

def check_a_chordal_opening_gives_no_head() -> None:
    notes = [_n(1, _C4, 0), _n(1, _E4, 0), _n(1, _G4, 0)] + _line(1, [_A4, _B4, _C5, _D5, _E5, _F5], _S)
    assert opening_of(_movement(), notes, bwv="0", title="chords", metre=_metre()) == "single line under 3 notes"


def check_a_chord_after_three_notes_ends_the_head_there() -> None:
    notes = _line(1, [_C5, _D5, _E5], 0) + [_n(1, _F4, 3 * _S), _n(1, _A4, 3 * _S)] + _line(1, [_G5] * 4, 12)
    assert [n.midi for n in _opening(notes).notes] == [_C5, _D5, _E5]


# ---- MUST-REJECT 5: an imitated lower part is chosen over an un-imitated higher accompaniment ----

def check_an_imitated_lower_part_beats_an_unimitated_higher_one() -> None:
    subject = [_C4, _D4, _E4, _C4, _G4, _F4, _E4, _D4]
    notes = (_line(1, [_C5, _G5, _E5, _G5, _C5, _G5, _E5, _G5], 0, 6) + _line(2, subject, 0, 6)
             + _line(3, [n - 12 for n in subject], _WHOLE, 6))
    ordinal, selection, _ = select_subject_part(parts_of(_movement(), notes), bar=_BAR, beat=_BEAT)
    assert (ordinal, selection) == (2, HEAD_IMITATED)


def check_no_imitation_takes_the_highest_part_entering_within_a_beat_as_the_melody() -> None:
    """A tune entering a beat after its bass is still the tune; a part entering later is not considered."""
    notes = (_line(2, [48, 55, 52, 55], 0, 12) + _line(1, [_E5, _D5, _C5, _D5, _E5], 12, 6)
             + _line(3, [_A5, _G5, _F5], 18, 6))
    ordinal, selection, answer = select_subject_part(parts_of(_movement(), notes), bar=_BAR, beat=_BEAT)
    assert (ordinal, selection, answer) == (1, HEAD_MELODY, None)


def check_a_one_part_movement_is_one_part() -> None:
    opening = _opening(_line(1, [_C5, _D5, _E5, _C5, _G5], 0))
    assert (opening.selection, opening.part_ordinal, opening.answer_onset) == (HEAD_ONE_PART, 1, None)


# ---- the restatement test ----

def _notes(midis: list[int], gaps: list[int], start: int = 0) -> list[OpeningNote]:
    """One part's notes, *gaps* ticks apart, as the reader times and spells them."""
    rows = [_n(1, m, start + sum(gaps[:i])) for i, m in enumerate(midis)]
    return [attack[0] for attack in parts_of(_movement(), rows)[1]]


def check_a_tonal_answer_one_step_off_at_its_head_restates_and_two_steps_do_not() -> None:
    opening = _notes([_C5, _G5, _F5, _E5, _D5], [_S] * 4)
    tonal = _notes([_G4, _C5, _B4, _A4, _G4], [_S] * 4, start=_WHOLE)        # a fifth answered by a fourth
    wide = _notes([_G4, _B4, _A4, _G4, _F4], [_S] * 4, start=_WHOLE)         # a fifth answered by a third
    assert restates(opening, tonal, after=Fraction(0), limit=Fraction(12)) == Fraction(1)
    assert restates(opening, wide, after=Fraction(0), limit=Fraction(12)) is None


def check_a_restatement_in_another_rhythm_or_outside_the_window_is_not_found() -> None:
    opening = _notes([_C5, _D5, _E5, _F5, _G5], [_S] * 4)
    slower = _notes([_C4, _D4, _E4, _F4, _G4], [6] * 4, start=_WHOLE)
    later = _notes([_C4, _D4, _E4, _F4, _G4], [_S] * 4, start=12 * _WHOLE)
    assert restates(opening, slower, after=Fraction(0), limit=Fraction(12)) is None
    assert restates(opening, later, after=Fraction(0), limit=Fraction(12)) is None
    assert restates(opening, opening, after=Fraction(0), limit=Fraction(12)) is None   # never before *after*


# ---- where the head starts in its bar (extract_subject_extent.head_start) ----

def check_a_head_start_is_classed_by_the_metre_in_force() -> None:
    simple, compound = _metre((4, 4)), _metre((6, 8))
    cases = [(simple, Fraction(0), HEAD_START_DOWNBEAT), (simple, Fraction(2), HEAD_START_DOWNBEAT),
             (simple, Fraction(3, 4), HEAD_START_BEAT), (simple, Fraction(5, 4), HEAD_START_BEAT),
             (simple, Fraction(1, 8), HEAD_START_HALF_BEAT), (simple, Fraction(1, 16), HEAD_START_FINER),
             (compound, Fraction(3, 8), HEAD_START_BEAT), (compound, Fraction(1, 8), HEAD_START_HALF_BEAT),
             (compound, Fraction(1, 16), HEAD_START_FINER), (compound, Fraction(1, 4), HEAD_START_HALF_BEAT)]
    for metre, onset, cls in cases:
        assert head_start(onset, metre).cls == cls, (onset, metre)
    assert head_start(Fraction(5, 4), simple).offset == Fraction(1, 4)
    assert {head_start(Fraction(k, 16), simple).cls for k in range(16)} == set(HEAD_STARTS)


def check_a_metre_change_moves_the_bar_line_the_start_is_read_from() -> None:
    """MUST-REJECT: 4/4 changing to 3/4 at bar 2 -- a note 3/4 into bar 2's 3/4 bar is its bar 3 downbeat,
    never the header metre's beat 4; and the metre named is the one in force."""
    metre = _metre((4, 4), (Fraction(1), 3, 4))
    assert head_start(Fraction(7, 4), metre) == (Fraction(0), (3, 4), HEAD_START_DOWNBEAT)
    assert head_start(Fraction(3, 4), metre) == (Fraction(3, 4), (4, 4), HEAD_START_BEAT)


def check_an_unusable_metre_map_is_refused() -> None:
    with pytest.raises(AssertionError, match="usable metre"):
        head_start(Fraction(0), build_metre_map(changes=()))


def check_the_opening_records_its_first_notes_start() -> None:
    subject = [_E5, _D5, _E5, _F5, _G5, _A5, _G5, _F5]
    opening = _opening(_line(1, subject, 12 + _S))           # a 16th after beat 2: a finer start
    assert (opening.start.offset, opening.start.cls) == (Fraction(5, 16), HEAD_START_FINER)


# ---- where the subject ends (extract_subject_extent.subject_ending) ----

def check_the_subject_ends_on_its_last_note_before_the_answer_read_uncapped() -> None:
    """An 18-note subject: its end is its own 18th note, never the 16-note cap's last."""
    subject = [_C5, _D5, _E5, _F5, _G5, _F5, _E5, _D5] * 2 + [_E5, _G4]
    notes = _line(1, subject + [_C5, _B4], 0) + _line(2, [n - 12 for n in subject], len(subject) * _S)
    opening = _opening(notes)
    assert opening.selection == HEAD_IMITATED and opening.answer_onset == Fraction(len(subject) * _S, _WHOLE)
    assert len(opening.notes) == 16 and opening.ending is not None and opening.ending.midi == _G4
    assert opening.ending.onset == Fraction((len(subject) - 1) * _S, _WHOLE)


def check_a_note_struck_at_the_answers_onset_is_never_the_subjects_end() -> None:
    """MUST-REJECT (P4: to answer_onset, exclusive): the note the subject part strikes as the answer enters."""
    line = [attack[0] for attack in parts_of(_movement(), _line(1, [_C5, _D5, _E5, _F5, _G5, _A5], 0))[1]]
    assert subject_ending(line, Fraction(4 * _S, _WHOLE)).midi == _F5
    assert subject_ending(line, Fraction(4 * _S + 1, _WHOLE)).midi == _G5


def check_no_end_is_read_without_an_answer_or_past_the_lines_last_note() -> None:
    """MUST-REJECT: an unimitated opening, and a single line that stops before the answer, have no end."""
    line = [attack[0] for attack in parts_of(_movement(), _line(1, [_C5, _D5, _E5, _F5], 0))[1]]
    assert subject_ending(line, None) is None
    assert subject_ending(line, Fraction(4 * _S, _WHOLE)) is None          # the line's last note is before it
    assert subject_ending(line, Fraction(3 * _S, _WHOLE)).midi == _E5       # its last note AT the answer: known
    assert _opening(_line(1, [_C5, _D5, _E5, _C5, _G5], 0)).ending is None  # one part: no answer


# ---- MUST-REJECT 6: a keyless movement and a non-BWV catalogue are skipped and counted, never defaulted ----

_SCHEMA: str = """
CREATE TABLE tWork (ID INTEGER PRIMARY KEY, catalog TEXT, catalog_number TEXT, work_key TEXT);
CREATE TABLE tFile (ID INTEGER PRIMARY KEY, work INTEGER, ppq INTEGER);
CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, file INTEGER, ordinal INTEGER, title TEXT, time_num INTEGER,
                        time_den INTEGER, origin_tick INTEGER, key TEXT, preferred INTEGER);
CREATE TABLE tMovementMetre (movement INTEGER, at_tick INTEGER, num INTEGER, den INTEGER);
CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INTEGER, ordinal INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INTEGER, midiNote INTEGER, onset_tick INTEGER,
                    release_tick INTEGER, Duration REAL, durationDoubt INTEGER, bar INTEGER);
CREATE TABLE tNoteJunk (note INTEGER);
"""


def _corpus(movements: list[tuple[str, str, str | None, str | None, int, list[int]]]) -> sqlite3.Connection:
    """An in-memory corpus: per movement (catalog, number, movement key, work key, preferred, one part's
    MIDI in 16ths; an empty part has its notes bar-less)."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    for i, (catalog, number, key, work_key, preferred, midis) in enumerate(movements, start=1):
        conn.execute("INSERT INTO tWork VALUES (?, ?, ?, ?)", (i, catalog, number, work_key))
        conn.execute("INSERT INTO tFile VALUES (?, ?, ?)", (i, i, _PPQ))
        conn.execute("INSERT INTO tMovement VALUES (?, ?, 1, ?, 4, 4, 0, ?, ?)", (i, i, f"m{i}", key, preferred))
        conn.execute("INSERT INTO tActuator VALUES (?, ?, 1)", (i, i))
        for j, midi in enumerate(midis or [_C5, _D5, _E5]):
            conn.execute("INSERT INTO tNote (actuator, midiNote, onset_tick, release_tick, Duration, "
                         "durationDoubt, bar) VALUES (?, ?, ?, ?, ?, 0, ?)",
                         (i, midi, j * _S, j * _S + _S, _S / _WHOLE, 1 if midis else None))
    return conn


def check_keyless_and_foreign_catalogue_movements_are_skipped_and_counted_never_defaulted() -> None:
    f_major = [65, 67, 69, 70, 72, 74]           # F G A B-flat C D: B-flat is a 4th above F, not a repeat
    conn = _corpus([("BWV", "1", None, None, 1, [_C5, _D5, _E5, _F5]),
                    ("BWV Anh", "2", "C major", None, 1, [_C5, _D5, _E5, _F5]),
                    ("BWV", "3", "C major", None, 1, [_C5, _D5, _E5, _F5]),
                    ("BWV", "4", None, "F major", 1, f_major),
                    ("BWV", "5", "C major", None, 1, []),
                    ("BWV", "6", "C major", None, 0, [_C5, _D5, _E5, _F5])])
    openings, skipped = read_openings(conn)
    assert [o.bwv for o in openings] == ["3", "4"]
    assert _shape(openings[1]) == (0, 1, 2, 3, 4, 5)           # spelled in F major, never C's B-sharp read
    assert dict(skipped) == {"no key (neither tMovement.key nor tWork.work_key names one key)": 1,
                             "catalog BWV Anh (not J.S. Bach's BWV)": 1, "no bar-bearing notes": 1}


def check_the_reader_reads_the_head_start_in_the_metre_row_at_the_origin_never_the_header() -> None:
    """BWV 78's shape: headed 4/4 with a 3/4 row at its origin. A line entering at the third crotchet is on a
    later beat either way; one entering at the fourth is on the downbeat of 3/4's bar 2, never 4/4's beat 4."""
    for rest, start in ((2, HEAD_START_BEAT), (3, HEAD_START_DOWNBEAT)):
        conn = _corpus([("BWV", "78", "C major", None, 1, [_C5, _D5, _E5, _F5])])
        conn.execute("UPDATE tNote SET onset_tick = onset_tick + ?, release_tick = release_tick + ?",
                     (rest * 12, rest * 12))
        conn.execute("INSERT INTO tMovementMetre VALUES (1, 0, 3, 4)")
        (opening,), _ = read_openings(conn)
        assert (opening.start.cls, opening.start.metre) == (start, (3, 4))


def check_the_subject_part_and_its_imitation_window_are_read_in_the_metre_row_at_the_origin() -> None:
    """MUST-REJECT (BWV 78 '1.Chorus', 248 '4.Aria', 661, 1060 'Adagio'): headed 4/4 with a 3/4 row at the
    origin, twelve bars are nine whole notes, so an answer ten whole notes in is outside the window and the
    opening is the melody; read in the header's 4/4 the same notes are imitated."""
    subject = [_E5, _D5, _E5, _F5, _G5, _A5, _G5, _F5]
    notes = _line(1, subject, 0) + _line(2, [n - 12 for n in subject], 10 * _WHOLE)
    header = opening_of(_movement(), notes, bwv="0", title="fixture", metre=_metre())
    barred = opening_of(_movement(), notes, bwv="0", title="fixture", metre=_metre((4, 4), (Fraction(0), 3, 4)))
    assert isinstance(header, SubjectOpening) and isinstance(barred, SubjectOpening)
    assert (header.selection, header.answer_onset) == (HEAD_IMITATED, Fraction(10))
    assert (barred.selection, barred.part_ordinal, barred.answer_onset) == (HEAD_MELODY, 1, None)


# ---- MUST-REJECT 7: a same-letter chromatic pair is flagged and counts as a pitch-level zero ----

def _one_part(midis: list[int]) -> SubjectOpening:
    return _opening(_line(1, midis, 0))


def check_a_same_letter_chromatic_pair_sets_chromatic_unison_and_counts_as_a_zero() -> None:
    chromatic, repeated = _one_part([_G4, 68, _A4, _B4]), _one_part([_G4, _G4, _A4, _B4])
    rows = {(tuple(r["shape"]), r["chromatic_unison"]): r for r in heads_table([chromatic, repeated])["heads"][4]}
    assert rows[((0, 0, 1, 2), True)]["repeats"] == 1 == rows[((0, 0, 1, 2), False)]["repeats"]


# ---- the table ----

def _openings() -> list[SubjectOpening]:
    return [_one_part([_C5, _D5, _E5, _F5, _G5, _A5]), _one_part([_C5, _D5, _E5, _F5, _G5, _A5]),
            _one_part([_E5, _D5, _E5, _C5, _G5]), _one_part([_G4, _G4, _G4, _A4]),
            _one_part([_C5, _G5, _F5, _E5, _D5, _C5, _B4])]


def check_the_table_counts_classes_repeats_and_order() -> None:
    openings = _openings()
    table = heads_table(openings)
    for n in HEAD_LENGTHS:
        rows = table["heads"][n]
        assert sum(r["count"] for r in rows) == sum(1 for o in openings if len(o.notes) >= n)
        assert all(r["class"] == classify(tuple(r["shape"])) for r in rows)
        assert all(r["repeats"] == sum(1 for a, b in zip(r["shape"], r["shape"][1:]) if a == b) for r in rows)
        keys = [(-r["count"], r["shape"]) for r in rows]
        assert keys == sorted(keys)
        assert all(r["start"] == HEAD_START_DOWNBEAT for r in rows)          # every fixture line starts at 0
    assert table["by_selection"] == {HEAD_IMITATED: 0, HEAD_MELODY: 0, HEAD_ONE_PART: 5}
    assert all((m["start"], m["start_offset"], m["start_metre"]) == (HEAD_START_DOWNBEAT, "0", "4/4")
               for m in table["movements"])


def check_one_shape_started_on_two_beats_is_two_rows_of_one_head() -> None:
    """The start is one more key of the joint row: the same notes from the downbeat and from a 16th after
    it are two rows, their counts the head's."""
    midis = [_C5, _D5, _E5, _F5, _G5, _A5]
    table = heads_table([_one_part(midis), _one_part(midis), _opening(_line(1, midis, _S))])
    rows = [r for r in table["heads"][6] if r["shape"] == [0, 1, 2, 3, 4, 5]]
    assert sorted((r["start"], r["count"]) for r in rows) == [(HEAD_START_DOWNBEAT, 2), (HEAD_START_FINER, 1)]
    assert table["movements"][2]["start_offset"] == "1/16"


def check_the_emitted_table_loads_through_the_librarys_own_checks(tmp_path: Path) -> None:
    path = tmp_path / "subject_heads.yaml"
    path.write_text(emit(table=heads_table(_openings()), population="fixture", skipped={"no key": 1},
                         stamp_json=_STAMP), encoding="utf-8")
    table = read_table(path)
    assert sum(r.count for r in table[3]) == 5
    assert not any(drawable(r) for r in table[3] if r.repeats > 1)        # G G G A: two repeats, never drawn
    assert yaml.safe_load(path.read_text(encoding="utf-8"))["meta"]["movements_read"] == 6


def check_an_unsnappable_value_is_the_irregular_bucket() -> None:
    assert snap_duration(Fraction(1, 16)) == "1/16" and snap_duration(Fraction(3, 16)) == "3/16"
    assert snap_duration(Fraction(1, 12)) == "1/12" and snap_duration(Fraction(5, 64)) == NOTE_VALUE_IRREGULAR


# ---- committed data: a fact about Bach, not past output (E008) ----

def check_bwv_784_is_imitated_with_the_right_hands_own_head() -> None:
    table = yaml.safe_load((MINED_DIR / "_corpus" / "subject_heads.yaml").read_text(encoding="utf-8"))
    rows = [r for r in table["movements"] if r["bwv"] == "784"]
    assert [(r["selection"], r["part_ordinal"], r["shape"]) for r in rows] == [
        (HEAD_IMITATED, 1, [0, 3, 5, 4, 0, 4])]
