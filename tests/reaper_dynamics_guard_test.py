"""The reaper interface refuses a dead-flat render: `assert_dynamics_present` hard-
fails if any sounding voice carries no MOVING dynamic-CC stream over its first
notes -- the signature of a cc-mode render (VPO) whose dynamic curve was dropped
(composed with no target), which the sampler renders at one dead level because it
de-emphasises velocity (operator ruling 2026-07-12).

Falsifiable three ways: a voice of notes with NO CC is rejected; a CONSTANT CC1 is
still flat and rejected; a MOVING CC1 stream passes.
"""
import sys
from pathlib import Path

import mido
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr  # noqa: E402


def _mid(cc_values: "list[int] | None") -> mido.MidiFile:
    """A one-voice MIDI: three notes, optionally preceded by a CC1 stream."""
    mid = mido.MidiFile()
    track = mido.MidiTrack()
    mid.tracks.append(track)
    if cc_values is not None:
        for value in cc_values:
            track.append(mido.Message("control_change", control=1, value=value, time=0))
    for pitch in (60, 62, 64):
        track.append(mido.Message("note_on", note=pitch, velocity=80, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, time=240))
    return mid


def check_moving_cc_dynamics_pass() -> None:
    rr.assert_dynamics_present(_mid([50, 70, 90]))   # a moving CC1 stream: alive


def check_no_cc_dynamics_hard_fails() -> None:
    with pytest.raises(AssertionError, match="dynamic stream"):
        rr.assert_dynamics_present(_mid(None))       # notes, no CC1: dead-flat


def check_constant_cc_dynamics_hard_fails() -> None:
    with pytest.raises(AssertionError, match="dynamic stream"):
        rr.assert_dynamics_present(_mid([64, 64, 64]))  # a CC1 that never moves: flat


def _armed_mid(*, moves_at: int | None) -> mido.MidiFile:
    """One voice of `_DYNAMICS_CHECK_NOTES` played notes, each armed a tick early at switch key 24,
    velocity 1, as the keyswitch writer arms it. CC1 sits at 64 and, when *moves_at* is given,
    rises to 80 just before that played note."""
    mid = mido.MidiFile()
    track = mido.MidiTrack([mido.Message("control_change", control=1, value=64, time=0)])
    mid.tracks.append(track)
    for index in range(rr._DYNAMICS_CHECK_NOTES):
        if index == moves_at:
            track.append(mido.Message("control_change", control=1, value=80, time=0))
        track.append(mido.Message("note_on", note=24, velocity=1, time=0))
        track.append(mido.Message("note_off", note=24, velocity=0, time=1))
        track.append(mido.Message("note_on", note=60, velocity=74, time=0))
        track.append(mido.Message("note_off", note=60, velocity=0, time=239))
    return mid


def check_switch_arms_do_not_shorten_the_dynamics_window() -> None:
    """FALSIFYING: the stream moves only after 60% of the window's PLAYED notes. Counted as notes,
    the arms would end the window after half of them, before the move, and a living render would
    be refused as flat."""
    rr.assert_dynamics_present(_armed_mid(moves_at=int(0.6 * rr._DYNAMICS_CHECK_NOTES)))


def check_armed_flat_dynamics_still_fail() -> None:
    """MUST-REJECT: arms must not make a flat render pass -- the same armed voice on a CC1 that
    never moves is dead-flat."""
    with pytest.raises(AssertionError, match="dynamic stream"):
        rr.assert_dynamics_present(_armed_mid(moves_at=None))
