# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Bach's subject-close census over hand-built lines and openings (subject_quality_first.md addendum A5): the close
is the last two notes before the answer, read uncapped and speed-normalised like the head
(analysis.device.extract_subject_close); who enters the census, what it counts -- the unison measured -- and the
emitted section's round trip through the library's loader (analysis.device.subject_close_census,
counterpoint.subject_endings.read_close); how the report classes an approach (`close_kind`)."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from analysis.device.countersubject_types import CsMovementRow, CsNoteRow
from analysis.device.extract_subject_close import SubjectClose, subject_close
from analysis.device.extract_subject_extent import HeadStart
from analysis.device.extract_subject_openings import OpeningNote, SubjectOpening, opening_of
from analysis.device.subject_close_census import close_census, close_kind, emit_close
from common.constants import HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART, HEAD_START_DOWNBEAT, NOTE_VALUE_IRREGULAR
from corpus.tools.canonical.quantise_rebar import build_metre_map
from counterpoint.subject_endings import read_close

# Diatonic positions in C major / A minor letters: C4 = 28 (octave 4 * 7), so A4 = 33 and G4 = 32.
_C4, _D4, _E4, _G4, _A4, _B4, _C5 = 28, 29, 30, 32, 33, 34, 35
# Their MIDI in C major.
_MIDI: dict[int, int] = {_C4: 60, _D4: 62, _E4: 64, _G4: 67, _A4: 69, _B4: 71, _C5: 72}
_EIGHTH, _QUARTER = Fraction(1, 8), Fraction(1, 4)


def _note(pos: int, at: int, *, midi: int | None = None, value: Fraction = Fraction(1, 16)) -> OpeningNote:
    return OpeningNote(onset=Fraction(at, 16), end=Fraction(at + 1, 16), midi=_MIDI[pos] if midi is None else midi,
                       pos=pos, value=value)


def _line(positions: list[int]) -> list[OpeningNote]:
    return [_note(p, i) for i, p in enumerate(positions)]


# ---- the close (extract_subject_close.subject_close) ----

def check_the_close_is_the_last_two_notes_before_the_answer_read_uncapped() -> None:
    """A 20-note line answered at its 19th note: the close is notes 17 and 18, past the 16-note head cap; its
    values are the notes' Durations times the head's speed factor."""
    line = _line([_C4, _D4, _E4] * 6 + [_G4, _C5])
    close = subject_close(line, Fraction(18, 16), 2)
    assert close is not None and (close.lead, close.final) == (line[16], line[17])
    assert (close.lead_value, close.final_value) == (Fraction(1, 8), Fraction(1, 8))


def check_no_close_without_a_known_end_or_a_lead() -> None:
    """MUST-REJECT: no answer, a line that stops before the answer, and a subject whose only note before the
    answer is its first have no close -- never a default."""
    line = _line([_C4, _D4, _E4, _G4])
    assert subject_close(line, None, 1) is None
    assert subject_close(line, Fraction(5, 16), 1) is None
    assert subject_close(line, Fraction(1, 16), 1) is None
    assert subject_close(line, Fraction(3, 16), 1) == SubjectClose(line[1], line[2], Fraction(1, 16), Fraction(1, 16))


def check_a_speed_factor_below_one_is_refused() -> None:
    with pytest.raises(AssertionError, match="scale_factor"):
        subject_close(_line([_C4, _D4, _E4]), Fraction(2, 16), 0)


def check_an_imitated_openings_close_ends_on_its_ending_normalised_like_its_head() -> None:
    """A subject in 32nds (subject_extract.scale_factor 2) answered at the fifth: its close is its own last two
    notes before the answer, their values doubled exactly as the head's are."""
    row = CsMovementRow(label="fixture", time_num=4, time_den=4, origin_tick=0, ppq=24, key_label="C major",
                        metre_changes=0)
    subject = [72, 74, 76, 77, 79, 77, 76, 74]
    notes = [CsNoteRow(ordinal=1, midi=m, onset_tick=3 * i, release_tick=3 * i + 3, duration=1 / 32, duration_doubt=0)
             for i, m in enumerate(subject + [72, 71, 72, 74])]
    notes += [CsNoteRow(ordinal=2, midi=m - 5, onset_tick=24 + 3 * i, release_tick=27 + 3 * i, duration=1 / 32,
                        duration_doubt=0) for i, m in enumerate(subject)]
    opening = opening_of(row, sorted(notes, key=lambda n: n.onset_tick), bwv="0", title="fixture",
                         metre=build_metre_map(changes=((Fraction(0), 4, 4),)))
    assert isinstance(opening, SubjectOpening) and opening.selection == HEAD_IMITATED
    assert opening.answer_onset == Fraction(1, 4) and opening.close is not None
    assert opening.close.final == opening.ending and opening.ending.midi == 74
    assert opening.close.lead.midi == 76 and opening.close.lead.onset < opening.ending.onset
    assert opening.close.lead_value == opening.close.final_value == opening.values[0] == Fraction(1, 16)


# ---- the census ----

def _opening(lead: OpeningNote | None, final: OpeningNote | None, *, mode: str = "major",
             selection: str = HEAD_IMITATED, lead_value: Fraction = _EIGHTH,
             final_value: Fraction = _QUARTER) -> SubjectOpening:
    """An opening whose subject closes *lead* -> *final* (final None: its end is unknown; lead None: no lead)."""
    notes = (_note(_C4, 0), _note(_D4, 1), _note(_E4, 2))
    close = None if lead is None or final is None else SubjectClose(lead, final, lead_value, final_value)
    return SubjectOpening(bwv="0", title="fixture", selection=selection, part_ordinal=1, parts=2, notes=notes,
                          values=tuple(n.value for n in notes), answer_onset=Fraction(1), mode=mode,
                          start=HeadStart(offset=Fraction(0), metre=(4, 4), cls=HEAD_START_DOWNBEAT),
                          ending=final, close=close)


def check_the_census_counts_steps_semitones_and_values_the_unison_measured() -> None:
    """B C (a step, a semitone) twice, G C (a fourth), a repeated G and a same-letter G G-sharp: both unisons are
    MEASURED, under steps 0 with the semitones Bach wrote; the values are counted jointly, irregular kept."""
    census = close_census([
        _opening(_note(_B4, 14), _note(_C5, 15)), _opening(_note(_B4, 14), _note(_C5, 15), final_value=_EIGHTH),
        _opening(_note(_G4, 14), _note(_C5, 15)), _opening(_note(_G4, 14), _note(_G4, 15)),
        _opening(_note(_G4, 14), _note(_G4, 15, midi=68), lead_value=Fraction(5, 64))])
    assert census["subjects"] == 5 and census["skipped"] == {}
    assert census["approach"] == {0: {0: 1, 1: 1}, 1: {1: 2}, 3: {5: 1}}
    assert census["values"] == {"1/8": {"1/8": 1, "1/4": 3}, NOTE_VALUE_IRREGULAR: {"1/4": 1}}


def check_only_imitated_subjects_with_a_known_end_enter_and_a_leadless_one_is_counted() -> None:
    """MUST-REJECT: a melody or one-part opening never enters; an imitated subject with no known end is the
    endings census's skip; an ended subject with no lead is skipped and counted here, never defaulted."""
    step = (_note(_B4, 14), _note(_C5, 15))
    census = close_census([_opening(*step), _opening(*step, selection=HEAD_MELODY),
                           _opening(*step, selection=HEAD_ONE_PART), _opening(_note(_B4, 14), None),
                           _opening(None, _note(_C5, 15))])
    assert census["subjects"] == 1 and list(census["skipped"].values()) == [1]


def check_a_close_that_does_not_end_on_the_subjects_ending_is_refused() -> None:
    opening = _opening(_note(_B4, 14), _note(_C5, 15))
    stray = replace(opening, ending=_note(_C5, 13))
    with pytest.raises(AssertionError, match="subject's end"):
        close_census([stray])


def check_the_section_reads_back_through_the_loader_and_never_offers_the_unison(tmp_path: Path) -> None:
    census = close_census([_opening(_note(_B4, 14), _note(_C5, 15)), _opening(_note(_G4, 14), _note(_G4, 15)),
                           _opening(_note(_G4, 14), _note(_C5, 15), lead_value=Fraction(5, 64))])
    path = tmp_path / "subject_spin.yaml"
    path.write_text("\n".join(["meta:", "  corpus: {}", "spin:", "  3: {}", *emit_close(census)]) + "\n",
                    encoding="utf-8")
    table = read_close(path)
    assert table.approach == census["approach"] and table.values == census["values"]
    assert table.approaches() == {(1, 1): 1, (3, 5): 1}
    assert table.value_pairs([_EIGHTH, _QUARTER]) == {(_EIGHTH, _QUARTER): 2}


# ---- the report's classes (close_kind) ----

def check_an_approach_is_a_step_a_tonic_triad_skip_another_leap_or_a_repeat() -> None:
    """C major: B C a step, G C and an octave C C tonic-triad skips, D G another leap, C C a repeat. A minor:
    E A is a tonic-triad skip (5 to 1) and G-sharp A a step."""
    def kind(lead: int, final: int, mode: str = "major", lead_midi: int | None = None) -> str:
        opening = _opening(_note(lead, 14, midi=lead_midi), _note(final, 15), mode=mode)
        return close_kind(opening, opening.close)

    assert [kind(_B4, _C5), kind(_G4, _C5), kind(_C4, _C5), kind(_D4, _G4), kind(_C4, _C4)] == [
        "step", "tonic_triad_skip", "tonic_triad_skip", "other_leap", "repeat"]
    assert kind(_E4, _A4, "minor") == "tonic_triad_skip" and kind(_G4, _A4, "minor", lead_midi=68) == "step"
