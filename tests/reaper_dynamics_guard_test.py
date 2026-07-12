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
