"""Tests for the per-piece half of the temperament gate (publisher.bend_delivery, #0412).

The event lines are built the way a render builds them -- a voice track tempered by
``publisher.temperament.temper_track`` and serialised by ``reaper_render._voice_event_lines`` --
so the holds exercise the real transport and the rejects break it in the ways that would leave a
certified patch sounding out of temperament: no bend sent, a bend of the wrong size, a voice on
another channel than the one its certificate was measured on.
"""
import sys
from pathlib import Path

import mido
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr
from publisher.bend_delivery import assert_bends_delivered
from publisher.temperament import Temperament, load_temperament, temper_track

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
_RUN: tuple[int, ...] = (60, 64, 67, 69, 71, 72, 62)


def _werckmeister(span: float = 200.0) -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=span)


def _track(channel: int) -> mido.MidiTrack:
    track = mido.MidiTrack()
    for note in _RUN:
        track.append(mido.Message("note_on", note=note, velocity=80, time=0, channel=channel))
        track.append(mido.Message("note_off", note=note, velocity=0, time=240, channel=channel))
    return track


def _lines(track: mido.MidiTrack) -> list[str]:
    return rr._voice_event_lines(track).event_lines


def check_every_note_of_every_voice_sent_its_bend_passes() -> None:
    """HOLD: a two-voice render, each voice tempered on its own channel."""
    voices = [(i, _lines(temper_track(_track(i), _werckmeister()))) for i in (0, 1)]
    assert_bends_delivered(voices=voices, temperament=_werckmeister())


def check_bends_that_were_never_sent_are_refused() -> None:
    """MUST-REJECT: the untempered track -- what every render was before #0366."""
    with pytest.raises(AssertionError, match="pitch wheel holds None"):
        assert_bends_delivered(voices=[(0, _lines(_track(0)))], temperament=_werckmeister())


def check_bends_of_the_wrong_size_are_refused() -> None:
    """MUST-REJECT: bends scaled for a 400-cent wheel are half the size this render needs."""
    lines = _lines(temper_track(_track(0), _werckmeister(span=400.0)))
    with pytest.raises(AssertionError, match="out of temperament"):
        assert_bends_delivered(voices=[(0, lines)], temperament=_werckmeister())


def check_a_voice_on_another_channel_than_its_index_is_refused() -> None:
    """MUST-REJECT: voice 2 sounding on channel 3 plays through a slot nobody certified."""
    lines = _lines(temper_track(_track(2), _werckmeister()))
    with pytest.raises(AssertionError, match="must sound on channel N"):
        assert_bends_delivered(voices=[(1, lines)], temperament=_werckmeister())


def check_a_line_that_is_not_a_midi_event_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not a REAPER MIDI event"):
        assert_bends_delivered(voices=[(0, ["HASDATA 1 480 QN"])], temperament=_werckmeister())
