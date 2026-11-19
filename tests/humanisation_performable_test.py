"""Checks for the playability guard on the performance passes
(src/humanisation/performable.py).

Both clauses are falsifiable, so each ships the fixture it MUST reject.
`assert_performable` (the humanisation layer) refuses ANY same-voice overlap, a
sub-audible duration, a negative onset, and two notes of one voice on one tick.
`assert_no_stolen_note` (the writer, on the final event list) refuses only the
universal case -- a voice re-attacking a pitch it is still sounding, which the
writer emits as note_on before note_off on one key so the sampler's release
silences the new note. The shapes both must ACCEPT are pinned too: a release
that exactly touches the next attack, a same-onset pair inside one voice, and --
for the writer clause -- the consort fill's deliberate overlap ACROSS a pitch
change.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Note
from humanisation import humanise, load_profile
from humanisation.analysis import PerfNote, PhraseSpan
from humanisation.engine import _duration_on_grid
from humanisation.timing import space_attacks
from humanisation.performable import assert_no_stolen_note, assert_performable

_METRE: tuple[int, int] = (4, 4)
_BAR: Fraction = Fraction(1)
_TEMPO: int = 96


def _note(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice,
                degree=1)


def _guard(notes: list[Note]) -> None:
    assert_performable(notes, bar_length=_BAR, metre=_METRE, stage="fixture")


def _stolen(notes: list[Note]) -> None:
    assert_no_stolen_note(notes, bar_length=_BAR, metre=_METRE, stage="fixture")


# --- Fixtures the guard must reject -----------------------------------------


def check_guard_rejects_a_same_pitch_overrun() -> None:
    notes = [
        _note(60, Fraction(0), Fraction(1, 4), voice=0),
        _note(60, Fraction(3, 16), Fraction(1, 16), voice=0),
    ]
    with pytest.raises(AssertionError, match="silences the new note"):
        _guard(notes)


def check_guard_rejects_an_overrun_onto_a_different_pitch() -> None:
    notes = [
        _note(60, Fraction(0), Fraction(1, 4), voice=0),
        _note(62, Fraction(3, 16), Fraction(1, 16), voice=0),
    ]
    with pytest.raises(AssertionError, match="monophonic"):
        _guard(notes)


def check_guard_rejects_two_notes_of_one_voice_on_one_tick() -> None:
    notes = [
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
    ]
    with pytest.raises(AssertionError, match="same tick"):
        _guard(notes)


def check_guard_rejects_a_sub_audible_duration() -> None:
    notes = [_note(60, Fraction(0), Fraction(1, 1920), voice=0)]
    with pytest.raises(AssertionError, match="click, not"):
        _guard(notes)


def check_guard_rejects_a_negative_onset() -> None:
    notes = [_note(60, Fraction(-1, 8), Fraction(1, 8), voice=0)]
    with pytest.raises(AssertionError, match="negative onset"):
        _guard(notes)


# --- Shapes the guard must accept -------------------------------------------


def check_guard_accepts_a_release_that_touches_the_next_attack() -> None:
    # The writer orders note_off before note_on at one tick, so touching is
    # legato, not a collision -- even on a repeated pitch.
    _guard([
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(1, 8), Fraction(1, 8), voice=0),
    ])


def check_guard_accepts_a_same_onset_pair_inside_one_voice() -> None:
    # Two pitches attacking together are not each other's successor; both are
    # measured against the NEXT onset in the voice.
    _guard([
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
        _note(64, Fraction(0), Fraction(1, 8), voice=0),
        _note(67, Fraction(1, 8), Fraction(1, 8), voice=0),
    ])


def check_guard_accepts_voices_that_overlap_each_other() -> None:
    # The constraint is per voice: a sustained bass under a moving treble is
    # the ordinary two-voice texture, not a collision.
    _guard([
        _note(48, Fraction(0), Fraction(1), voice=0),
        _note(72, Fraction(0), Fraction(1, 4), voice=1),
        _note(74, Fraction(1, 4), Fraction(1, 4), voice=1),
    ])


# --- The writer clause: no voice re-attacks a pitch it is still sounding -----


def check_stolen_note_guard_rejects_a_repeated_pitch_overlap() -> None:
    notes = [
        _note(60, Fraction(0), Fraction(1, 4), voice=0),
        _note(60, Fraction(3, 16), Fraction(1, 16), voice=0),
    ]
    with pytest.raises(AssertionError, match="silences the new note"):
        _stolen(notes)


def check_stolen_note_guard_allows_an_overlap_across_a_pitch_change() -> None:
    # Overlap across a pitch change is a consort fill's connection (fill > 1), not this
    # clause's business.
    _stolen([
        _note(60, Fraction(0), Fraction(1, 4), voice=0),
        _note(62, Fraction(3, 16), Fraction(1, 16), voice=0),
    ])


def check_stolen_note_guard_allows_a_repeat_that_exactly_touches() -> None:
    _stolen([
        _note(60, Fraction(0), Fraction(3, 16), voice=0),
        _note(60, Fraction(3, 16), Fraction(1, 16), voice=0),
    ])


# --- The defect this fixes ---------------------------------------------------


def _repeated_pitch_figure() -> list[Note]:
    """The shape that produced the reported click: a voice re-attacking one
    pitch on a dotted-quaver / semiquaver tread, under a moving second voice."""
    notes: list[Note] = []
    for bar in range(4):
        base: Fraction = Fraction(bar)
        notes.append(_note(60, base, Fraction(3, 16), voice=1))
        notes.append(_note(60, base + Fraction(3, 16), Fraction(1, 16), voice=1))
        notes.append(_note(60, base + Fraction(1, 4), Fraction(3, 16), voice=1))
        notes.append(_note(60, base + Fraction(7, 16), Fraction(1, 16), voice=1))
        notes.append(_note(64, base + Fraction(1, 2), Fraction(1, 4), voice=1))
        notes.append(_note(62, base + Fraction(3, 4), Fraction(1, 4), voice=1))
        notes.append(_note(48, base, Fraction(1, 2), voice=0))
        notes.append(_note(50, base + Fraction(1, 2), Fraction(1, 2), voice=0))
    return notes


def check_shaping_never_leaves_a_note_sounding_past_its_successor() -> None:
    out = humanise(melody=0, 
        notes=_repeated_pitch_figure(), base_velocity={0: 76, 1: 80},
        profile=load_profile(instrument="harpsichord", style="baroque"),
        metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
        phrases=[PhraseSpan(start=0.0, end=2.0, is_cadential=False),
                 PhraseSpan(start=2.0, end=4.0, is_cadential=True)],
        intensity=1.0,
    )
    for voice in {n.voice for n in out}:
        line = sorted((n for n in out if n.voice == voice),
                      key=lambda n: n.onset)
        for note, nxt in zip(line, line[1:]):
            assert note.onset + note.duration <= nxt.onset, (
                f"voice {voice} pitch {note.pitch} at {note.onset} overruns "
                f"the attack at {nxt.onset}"
            )


def check_a_note_followed_by_a_rest_keeps_its_written_length() -> None:
    # The gate multiplies the room the note has, but a rest is not room: a note
    # must not stretch across it to reach the next attack.
    profile = load_profile(instrument="harpsichord", style="baroque")
    notes = [
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
        _note(62, Fraction(1, 2), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 80}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)],
                   intensity=1.0)
    first = next(n for n in out if n.pitch == 60)
    assert first.duration <= Fraction(1, 8)



def check_rounding_keeps_an_audible_duration_on_the_audible_side_of_the_grid() -> None:
    assert _duration_on_grid(0.01) == Fraction(20, 1920)
    assert _duration_on_grid(0.009) < 0.01
    assert _duration_on_grid(1 / 64) == Fraction(1, 64)


def check_timing_leaves_room_for_audible_attacks_without_splitting_a_chord() -> None:
    written = [PerfNote(i, 60+i, attack, 1/64, 0, 80, False)
               for i, attack in enumerate((0.0, 1/64, 1/64, 1/32))]
    displaced = [written[0], replace(written[1], onset=19/1920),
                 replace(written[2], onset=19/1920), written[3]]
    assert [n.onset for n in space_attacks(displaced, written)] == [0.0, 20/1920, 20/1920, 1/32]
