"""A chord member performs as its line note (G3d design S7.4; humanisation/grip_perform.py, driver_sidecar).

The replay seam humanises each voice's LINE only (the line rule, theory.voice_line) and performs every member at its
line note's onset, duration and velocity, its own pitch: struck together, released together. The MUST-REJECT
fixtures: the pre-G3d seam (every note humanised as a melody) leaves a chord's members performed apart; the played
length left every member but one unphrased; the pairing refuses a humaniser that drops or re-orders a line note.
"""
from collections import Counter
from dataclasses import replace
from fractions import Fraction

import pytest

from common.formation_load import load_formation
from common.testing.dto_builders import a_note
from common.testing.service_builders import a_profile
from driver_sidecar import humanise_events_and_articulation_from_sidecar
from exordium.exordium_writer import _Event, _apply_played_length
from humanisation.analysis import PhraseSpan
from humanisation.engine import HumanisedNote, humanise_with_articulation
from humanisation.grip_perform import member_events
from humanisation.target import NoteArticulation, VoiceCurves
from mix.consort import load_consort
from mix.resolve import static_mix_plan

_f = Fraction
_KEYBOARD = load_formation("keyboard_2")
# Two bars of 4/4: a stepping RH line in 8ths (inegales and the melodic walk act on it) with a grip tone a third
# below every other 8th, over a quarter-note bass.
_LINE: tuple[int, ...] = (72, 74, 76, 77, 79, 77, 76, 74, 72, 74, 76, 77, 79, 81, 79, 77)
_GRIP_BELOW: dict[int, int] = {72: 69, 76: 72, 79: 76, 77: 74}


def _notes() -> list[tuple[object, bool]]:
    """(note, is a grip tone) in the order a composed piece lists them."""
    out: list[tuple[object, bool]] = []
    for i, p in enumerate(_LINE):
        out.append((a_note(pitch=p, onset=_f(i, 8), duration=_f(1, 8), voice=0), False))
        if i % 2 == 0:
            out.append((a_note(pitch=_GRIP_BELOW[p], onset=_f(i, 8), duration=_f(1, 8), voice=0), True))
    out += [(a_note(pitch=p, onset=_f(i, 4), duration=_f(1, 4), voice=1), False)
            for i, p in enumerate((48, 52, 55, 52, 53, 50, 55, 43))]
    return out


def _sidecar(notes: list[tuple[object, bool]], *, mark: object = True) -> dict:
    return {
        "profile": "harpsichord/baroque", "metre": [4, 4], "tempo_bpm": 96, "bar_length": [1, 1],
        "home_key": "C", "base_velocity": {"0": 84, "1": 72}, "programs": {"0": 6, "1": 6},
        "phrases": [[0.0, 2.0, True]], "thematic_spans": [],
        "notes": [{"pitch": n.pitch, "onset": [n.onset.numerator, n.onset.denominator],
                   "duration": [n.duration.numerator, n.duration.denominator], "voice": n.voice,
                   **({"grip": mark} if is_grip else {})} for n, is_grip in notes],
    }


def _performed(events: list[_Event]) -> dict[tuple[int, Fraction], set[tuple[Fraction, Fraction, int]]]:
    """(channel, performed onset) -> the (onset, duration, velocity) of every event struck there."""
    out: dict[tuple[int, Fraction], set[tuple[Fraction, Fraction, int]]] = {}
    for e in events:
        out.setdefault((e.channel, e.onset), set()).add((e.onset, e.duration, e.velocity))
    return out


class CheckTheReplaySeam:
    def check_every_grip_tone_performs_as_its_line_note(self) -> None:
        notes = _notes()
        events, _articulation = humanise_events_and_articulation_from_sidecar(
            _sidecar(notes), 1.0, formation=_KEYBOARD)
        assert len(events) == len(notes)
        rh = [e for e in events if e.channel == 0]
        groups = _performed(rh)
        assert len(groups) == len(_LINE), "every grip tone must be struck at its line note's performed onset"
        assert all(len(g) == 1 for g in groups.values()), (
            "a grip tone's duration or velocity differs from its line note's")

    def check_the_mid_and_human_mid_sound_the_same_pitches(self) -> None:
        notes = _notes()
        events, _articulation = humanise_events_and_articulation_from_sidecar(
            _sidecar(notes), 1.0, formation=_KEYBOARD)
        assert Counter((e.channel, e.pitch) for e in events) == Counter((n.voice, n.pitch) for n, _g in notes)

    def check_the_pre_g3d_seam_performed_a_chord_apart(self) -> None:
        # MUST-REJECT twin: every note humanised as a melody (the pre-G3d seam) leaves some chord's members on
        # different (onset, duration, velocity) -- the property above is load-bearing.
        notes = [n for n, _g in _notes()]
        performed, _ = humanise_with_articulation(
            notes=notes, base_velocity={0: 84, 1: 72}, profile=a_profile(instrument="harpsichord"),
            metre=(4, 4), tempo_bpm=96, bar_length=_f(1), phrases=[PhraseSpan(0.0, 2.0, True)], intensity=1.0,
            melody=0)
        rh = [e for e in performed if e.voice == 0]
        by_onset: dict[Fraction, set[tuple[Fraction, int]]] = {}
        for n in rh:
            by_onset.setdefault(n.onset, set()).add((n.duration, n.velocity))
        assert any(len(s) > 1 for s in by_onset.values())

    def check_an_unmarked_legacy_chord_performs_as_its_lowest_member(self) -> None:
        # Device D's tenth: an unmarked group whose line is its LOWEST member; the tenth above copies it.
        notes = [(a_note(pitch=p, onset=_f(i, 4), duration=_f(1, 4), voice=1), False)
                 for i, p in enumerate((48, 50, 52, 53, 55, 53, 52, 50))]
        notes.append((a_note(pitch=64, onset=_f(1, 4), duration=_f(1, 4), voice=1), False))
        notes += [(a_note(pitch=p, onset=_f(i, 2), duration=_f(1, 2), voice=0), False)
                  for i, p in enumerate((72, 74, 76, 72))]
        events, _articulation = humanise_events_and_articulation_from_sidecar(
            _sidecar(notes), 1.0, formation=_KEYBOARD)
        low = next(e for e in events if e.channel == 1 and e.pitch == 50)
        tenth = next(e for e in events if e.channel == 1 and e.pitch == 64)
        assert (tenth.onset, tenth.duration, tenth.velocity) == (low.onset, low.duration, low.velocity)

    def check_a_grip_mark_that_is_not_true_is_refused(self) -> None:
        with pytest.raises(AssertionError, match="not true"):
            humanise_events_and_articulation_from_sidecar(_sidecar(_notes(), mark=False), 1.0, formation=_KEYBOARD)


class CheckThePairing:
    _LINE_NOTES = [a_note(pitch=72, onset=_f(0), duration=_f(1, 8)), a_note(pitch=74, onset=_f(1, 8),
                                                                           duration=_f(1, 8))]
    _MEMBER = a_note(pitch=69, onset=_f(0), duration=_f(1, 8))

    def _played(self) -> list[HumanisedNote]:
        return [HumanisedNote(pitch=72, onset=_f(1, 64), duration=_f(3, 32), voice=0, velocity=80),
                HumanisedNote(pitch=74, onset=_f(9, 64), duration=_f(1, 16), voice=0, velocity=70)]

    def check_a_member_copies_its_line_notes_performance(self) -> None:
        out = member_events(performed=self._played(), lines=self._LINE_NOTES, members=[(self._MEMBER, self._LINE_NOTES[0])])
        assert out == [HumanisedNote(pitch=69, onset=_f(1, 64), duration=_f(3, 32), voice=0, velocity=80)]

    def check_no_member_no_event(self) -> None:
        assert member_events(performed=self._played(), lines=self._LINE_NOTES, members=[]) == []

    def check_a_dropped_line_note_is_refused(self) -> None:
        with pytest.raises(AssertionError, match="exactly once"):
            member_events(performed=self._played()[:1], lines=self._LINE_NOTES,
                          members=[(self._MEMBER, self._LINE_NOTES[0])])

    def check_a_reordered_voice_is_refused(self) -> None:
        swapped = [replace(p, pitch=q) for p, q in zip(self._played(), (74, 72))]
        with pytest.raises(AssertionError, match="re-ordered"):
            member_events(performed=swapped, lines=self._LINE_NOTES, members=[(self._MEMBER, self._LINE_NOTES[0])])


class CheckThePlayedLength:
    _, _CONSORT = load_consort("recorder_duo", voice_count=2)
    _MIX = static_mix_plan(_CONSORT, lead_voice=0, total=_f(4))

    def check_every_member_of_a_chord_is_phrased_alike(self) -> None:
        # MUST-REJECT on the pre-G3d pass: the member listed first saw its partner as the next onset (inter 0) and
        # kept its event whole, while the other was phrased -- the chord released apart.
        events = [_Event(onset=_f(0), duration=_f(1, 4), pitch=p, channel=0, velocity=80) for p in (72, 76)]
        events.append(_Event(onset=_f(1, 4), duration=_f(1, 4), pitch=74, channel=0, velocity=80))
        curves = {0: VoiceCurves(articulation={
            0: NoteArticulation(label="staccato", shaping=_f(1), rest_follows=False),
            480: NoteArticulation(label="staccato", shaping=_f(1), rest_follows=True)})}
        out = _apply_played_length(events=events, curves=curves, mix=self._MIX)
        chord = {(e.duration, e.velocity) for e in out if e.onset == 0}
        assert len(chord) == 1, f"the chord's members were played apart: {chord}"
        assert chord != {(_f(1, 4), 80)}, "the chord was left unphrased"
