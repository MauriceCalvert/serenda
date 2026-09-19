"""The `.mid` subject import: what it reads, what it derives, and what it REFUSES.

Every refusal in the import path ships with an input it must reject (E007/laws.md): a chord, a
second channel, an anacrusis, an off-grid onset, a line past its frame, an opening degree the seat
arithmetic cannot rebuild, an ambitus wider than the solver's domain, and a name that is a path.
The reading itself is checked by ROUND TRIP against the realisation it inverts, so the two cannot
drift apart.
"""
from fractions import Fraction

import mido
import pytest

from counterpoint.gesture_legal import FAULT_NOTE_COUNT, FAULT_NOTE_VALUES, legality_faults
from subject_generator.subject_dcp_import_run import assert_import_name, resolve_metre
from subject_generator.subject_import_build import build_subject
from subject_generator.subject_import_degrees import read_degrees
from subject_generator.subject_import_grid import durations_on_grid, frame_bars
from subject_generator.subject_import_read import ImportedLine, read_line
from subject_generator.subject_import_zones import head_notes
from theory.harmony_scale import degrees_to_midi_with_octave

_TPB: int = 480
_BAR_4_4: int = _TPB * 4
# A clean 1-bar C major line: two crotchets, four semiquavers, a crotchet close on degree 5.
_DEGREES: tuple[int, ...] = (1, 2, 3, 1, 5, 5, 5)
_LEVELS: tuple[int, ...] = (0, 1, 2, 0, 4, 4, 4)
_DURATIONS: tuple[Fraction, ...] = (
    Fraction(1, 4), Fraction(1, 4), Fraction(1, 16), Fraction(1, 16),
    Fraction(1, 16), Fraction(1, 16), Fraction(1, 4))


def _pitches(key: str = "C", octave: int = 4) -> list[int]:
    return degrees_to_midi_with_octave(
        degrees=list(_DEGREES), pitch_levels=list(_LEVELS), home_key=key,
        opening_degree=_DEGREES[0], opening_octave=octave)


def _write(path, events: list[tuple[int, str, int]], metre: tuple[int, int] | None = (4, 4),
           channel: int = 0) -> None:
    """A .mid holding *events* as (absolute tick, 'on'|'off', pitch)."""
    mid = mido.MidiFile(ticks_per_beat=_TPB)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    if metre is not None:
        track.append(mido.MetaMessage(
            "time_signature", numerator=metre[0], denominator=metre[1], time=0))
    last: int = 0
    for tick, kind, pitch in sorted(events, key=lambda e: (e[0], e[1] == "on")):
        track.append(mido.Message(
            "note_on" if kind == "on" else "note_off", note=pitch, channel=channel,
            velocity=80 if kind == "on" else 0, time=tick - last))
        last = tick
    mid.save(str(path))


def _legato(pitches: list[int], durations=_DURATIONS, start: int = 0, gate: int = 9,
            channel: int = 0) -> list[tuple[int, str, int]]:
    """Events for *pitches*, each held *gate*/10 of its inter-onset interval."""
    events: list[tuple[int, str, int]] = []
    now: int = start
    for pitch, dur in zip(pitches, durations):
        ticks: int = int(dur * 4 * _TPB)
        events.append((now, "on", pitch))
        events.append((now + ticks * gate // 10, "off", pitch))
        now += ticks
    return events


def _subject_mid(tmp_path, **kwargs):
    path = tmp_path / "subject.mid"
    _write(path, _legato(_pitches(), **kwargs))
    return path


# --- reading ------------------------------------------------------------------------------

def check_read_line_recovers_the_written_notes(tmp_path) -> None:
    line: ImportedLine = read_line(_subject_mid(tmp_path))
    assert list(line.pitches) == _pitches()
    assert line.metre == (4, 4)
    assert line.onsets[0] == 0


def check_degrees_invert_the_realisation_exactly() -> None:
    """The reading is the inverse of the realisation it must agree with, in every key."""
    for key, octave in (("C", 4), ("D", 4), ("Am", 3), ("F#", 5)):
        read = read_degrees(pitches=tuple(_pitches(key, octave)), key=key)
        assert read.degrees == _DEGREES
        assert read.pitch_levels == _LEVELS
        assert read.alteration is None


def check_a_raised_leading_tone_reads_as_a_sharpened_degree_seven() -> None:
    """G# in A minor is degree 7 raised, not degree 1 lowered: internal spelling is SHARP."""
    read = read_degrees(pitches=(57, 68), key="Am")
    assert read.degrees == (1, 7)
    assert read.alteration == (0, 1)


def check_durations_are_inter_onset_intervals_and_the_last_fills_the_frame(tmp_path) -> None:
    line: ImportedLine = read_line(_subject_mid(tmp_path))
    got = durations_on_grid(line=line, metre=(4, 4), bars=1)
    assert got == _DURATIONS
    assert sum(got) == 1
    assert frame_bars(line=line, metre=(4, 4)) == 1


# --- refusals -----------------------------------------------------------------------------

def check_a_chord_is_refused(tmp_path) -> None:
    path = tmp_path / "chord.mid"
    _write(path, [(0, "on", 60), (0, "on", 64), (_BAR_4_4, "off", 60), (_BAR_4_4, "off", 64)])
    with pytest.raises(AssertionError, match="MONOPHONIC"):
        read_line(path)


def check_a_second_channel_is_refused(tmp_path) -> None:
    path = tmp_path / "two.mid"
    events = _legato(_pitches())
    mid = mido.MidiFile(ticks_per_beat=_TPB)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    last = 0
    for tick, kind, pitch in sorted(events, key=lambda e: (e[0], e[1] == "on")):
        track.append(mido.Message("note_on" if kind == "on" else "note_off", note=pitch,
                                  channel=0, velocity=80 if kind == "on" else 0, time=tick - last))
        last = tick
    track.append(mido.Message("note_on", note=48, channel=1, velocity=80, time=0))
    track.append(mido.Message("note_off", note=48, channel=1, velocity=0, time=10))
    mid.save(str(path))
    with pytest.raises(AssertionError, match="ONE"):
        read_line(path)


def check_an_anacrusis_is_refused(tmp_path) -> None:
    path = tmp_path / "pickup.mid"
    _write(path, _legato(_pitches(), start=_TPB))
    with pytest.raises(AssertionError, match="anacrusis"):
        durations_on_grid(line=read_line(path), metre=(4, 4), bars=2)


def check_an_off_grid_onset_is_refused(tmp_path) -> None:
    path = tmp_path / "offgrid.mid"
    events = _legato(_pitches())
    _write(path, [(tick + (7 if tick else 0), kind, pitch) for tick, kind, pitch in events])
    with pytest.raises(AssertionError, match="grid"):
        durations_on_grid(line=read_line(path), metre=(4, 4), bars=1)


def check_a_line_past_its_frame_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="--bars"):
        durations_on_grid(line=read_line(_subject_mid(tmp_path)), metre=(3, 4), bars=1)


def check_an_opening_degree_other_than_one_or_five_is_refused(tmp_path) -> None:
    """Degree 3 opens 2 of Bach's 54 measured expositions, and the seat arithmetic every library
    reader uses rebuilds only 1 or 5."""
    with pytest.raises(AssertionError, match="tonic"):
        build_subject(line=read_line(_subject_mid(tmp_path)), key="Am", metre=(4, 4), bars=1,
                      name="x", head_override=None)


def check_an_ambitus_beyond_a_twelfth_is_refused(tmp_path) -> None:
    path = tmp_path / "wide.mid"
    wide: list[int] = [60, 62, 64, 60, 84, 84, 84]
    _write(path, _legato(wide))
    with pytest.raises(AssertionError, match="semitones"):
        build_subject(line=read_line(path), key="C", metre=(4, 4), bars=1, name="x",
                      head_override=None)


# A non-ASCII name, built at run time so this source file stays ASCII itself (L019). An accented
# letter is a legal Python identifier, so `isidentifier` alone would admit it as a file stem.
_ACCENTED_NAME: str = "sujet" + chr(0xE9)


@pytest.mark.parametrize("name", ["a/b", "a\\b", "..", "a.b", "", "1st", _ACCENTED_NAME])
def check_a_name_that_is_a_path_or_not_a_word_is_refused(name: str) -> None:
    with pytest.raises(AssertionError):
        assert_import_name(name)


def check_a_file_without_a_time_signature_needs_an_explicit_metre(tmp_path) -> None:
    path = tmp_path / "nometre.mid"
    _write(path, _legato(_pitches()), metre=None)
    line: ImportedLine = read_line(path)
    with pytest.raises(AssertionError, match="--metre"):
        resolve_metre(line=line, override=None)
    assert resolve_metre(line=line, override=(4, 4)) == (4, 4)


# --- what is derived, and what is only reported --------------------------------------------

def check_the_head_arrives_on_its_first_longest_note() -> None:
    eighth, quarter, sixteenth = Fraction(1, 8), Fraction(1, 4), Fraction(1, 16)
    assert head_notes(durations=(eighth, eighth, eighth, quarter, eighth, eighth, quarter)) == 4
    # No note is longer than everything before it: the proportional fallback stands in.
    assert head_notes(durations=_DURATIONS) == 2


def check_the_composers_own_rules_are_reported_not_enforced(tmp_path) -> None:
    """A four-note subject of one note value breaks two composer rules; the import still builds it
    and names them (operator ruling 2026-09-19)."""
    four: tuple[Fraction, ...] = (Fraction(1, 4),) * 4
    path = tmp_path / "four.mid"
    _write(path, _legato([60, 62, 64, 67], durations=four))
    built = build_subject(line=read_line(path), key="C", metre=(4, 4), bars=1, name="four",
                          head_override=None)
    assert set(built.advisories) >= {FAULT_NOTE_COUNT, FAULT_NOTE_VALUES}
    assert built.subject.degrees == (1, 2, 3, 5)
    assert built.subject.gesture == "imported(four)"


def check_legality_faults_and_is_legal_agree() -> None:
    """is_legal is exactly 'no faults' -- the composer's verdict and the reported names are one
    check, so they cannot drift."""
    from counterpoint.gesture_legal import is_legal
    for durations in (_DURATIONS, (Fraction(1, 4),) * 4):
        degrees = _DEGREES[:len(durations)]
        levels = _LEVELS[:len(durations)]
        faults = legality_faults(degrees, levels, durations, "C", (4, 4))
        assert is_legal(degrees, levels, durations, "C", (4, 4)) == (not faults)


def check_a_built_subject_is_keyless_and_spelled_by_its_mode(tmp_path) -> None:
    """The stored subject carries a MODE, not the key the .mid was written in."""
    for source_key, expected in (("D", "C"), ("Ebm", "Am")):
        path = tmp_path / f"{expected}.mid"
        _write(path, _legato(_pitches(source_key, 4 if source_key == "D" else 3)))
        built = build_subject(line=read_line(path), key=source_key, metre=(4, 4), bars=1,
                              name="k", head_override=None)
        assert built.subject.home_key == expected
        assert built.subject.degrees == _DEGREES
        assert built.subject.pitch_levels == _LEVELS


# --- the SPELLING gate (the Yesterday case) -------------------------------------------------
# The solver binds every attacked note to its slot's WARRANTED spelling, so an imported note the
# table cannot offer makes every solve over that skeleton infeasible. Caught before solving, with
# the note named -- the alternative (and what happened once) is minutes of solving and a report
# blaming the counterpoint for one accidental.

def _slots(numerals: tuple[str, ...], key: str, bars: int, metre=(4, 4)):
    from subject_generator.subject_dcp_bridge import resolve_slots
    return resolve_slots(home_key=key, skeleton=list(numerals), n_bars=bars, metre=metre)


def _subject(pitches: list[int], key: str, durations=_DURATIONS):
    from subject_generator.subject_import_build import build_subject
    from subject_generator.subject_import_read import ImportedLine
    from fractions import Fraction as F
    onsets, now = [], F(0)
    for d in durations:
        onsets.append(now); now += d
    line = ImportedLine(pitches=tuple(pitches), onsets=tuple(onsets),
                        releases=tuple(o + d for o, d in zip(onsets, durations)), metre=(4, 4))
    return build_subject(line=line, key=key, metre=(4, 4), bars=1, name="s",
                         head_override=None).subject


def check_an_unwarranted_raise_is_a_spelling_fault() -> None:
    """A RAISED TONIC in a major key: no diatonic slot warrants it, so it is unspellable."""
    from subject_generator.subject_import_spelling import spelling_faults
    sharp_tonic: list[int] = [60, 62, 64, 61, 67, 67, 67]   # C# at note 4
    subject = _subject(sharp_tonic, "C")
    faults = spelling_faults(subject=subject, slots=_slots(("I",), "C", 1), key="C")
    assert [f.note for f in faults] == [4], f"expected note 4 unspellable, got {faults}"
    assert faults[0].degree == 1 and faults[0].alteration == 1


def check_a_minor_raised_seventh_is_spellable() -> None:
    """Degrees 6 and 7 of a minor key offer BOTH forms -- law_leading_tone decides, so the
    leading tone an imported minor subject carries is never a fault."""
    from subject_generator.subject_import_spelling import spelling_faults
    raised_seven: list[int] = [57, 59, 60, 68, 64, 64, 64]   # G# = degree 7 raised in A minor
    subject = _subject(raised_seven, "Am")
    assert subject.alteration is not None and 1 in subject.alteration
    assert spelling_faults(subject=subject, slots=_slots(("i",), "Am", 1), key="Am") == ()


def check_a_diatonic_subject_has_no_spelling_faults() -> None:
    from subject_generator.subject_import_spelling import spelling_faults
    subject = _subject(_pitches(), "C")
    assert subject.alteration is None
    assert spelling_faults(subject=subject, slots=_slots(("I",), "C", 1), key="C") == ()


def check_the_refusal_names_the_note_and_not_the_counterpoint() -> None:
    """The message must say SPELLING, not 'no clean countersubject' -- they are different faults
    with different fixes, and conflating them sent a reader looking at the wrong thing."""
    from subject_generator.subject_dcp_import import import_brief, skeleton_refusal
    subject = _subject([60, 62, 64, 61, 67, 67, 67], "C")
    brief = import_brief(subject=subject, bars=1, harmonic_rhythm="bar", invertible=True)
    message: str = skeleton_refusal(subject=subject, brief=brief, harmonic_rhythm="bar")
    assert "SPELL" in message and "note 4" in message
    assert "countersubject" not in message.lower()
