"""Tests for the temperament probe's plan (publisher.temperament_probe, finding #0412).

The probe is what a consort's certificate is measured on, so its shape is part of the evidence:
every key a voice can play lies in some octave band, every band holds all 12 pitch classes, each
key sounds its passes back to back, voices play one at a time, each on its own channel -- the
channel of its consort index, where a piece's voice sounds too.
"""
import pytest

from publisher.temperament_probe import (
    BAND_KEYS, NOTE_SECONDS, band_lows, probe_midi, probe_notes,
)


def check_bands_tile_the_compass_with_the_top_band_anchored() -> None:
    """The harpsichord's deep bass (29-40) is a band of its own; an exact tiling adds no band."""
    assert band_lows((29, 89)) == (29, 41, 53, 65, 77, 78)
    assert band_lows((53, 76)) == (53, 65)
    assert band_lows((60, 91)) == (60, 72, 80)
    for compass in ((29, 89), (53, 76), (60, 91), (34, 69), (26, 60)):
        covered = {k for low in band_lows(compass) for k in range(low, low + BAND_KEYS)}
        assert covered == set(range(compass[0], compass[1] + 1))   # every key, nothing outside


def check_a_compass_narrower_than_an_octave_is_refused() -> None:
    """MUST-REJECT: a band short of 12 pitch classes has no fit to stand on."""
    with pytest.raises(AssertionError, match="narrower than an octave"):
        band_lows((60, 70))


def check_each_key_sounds_its_passes_in_a_row_voice_after_voice() -> None:
    notes = probe_notes(compasses=[(60, 71), (48, 71)], passes=3)
    first = [n for n in notes if n.voice == 0]
    second = [n for n in notes if n.voice == 1]
    assert len(first) == 12 * 3 and len(second) == 2 * 12 * 3
    assert [(n.key, n.pass_index) for n in first[:4]] == [(60, 0), (60, 1), (60, 2), (61, 0)]
    assert {n.band_low for n in second} == {48, 60}
    onsets = [n.onset_tick for n in notes]
    assert onsets == sorted(onsets) and len(set(onsets)) == len(onsets)   # one note at a time
    assert first[1].onset_seconds - first[0].onset_seconds == pytest.approx(NOTE_SECONDS)
    assert second[0].onset_seconds - first[-1].onset_seconds > 2 * NOTE_SECONDS   # a gap


def check_a_key_needs_two_passes_to_have_a_spread() -> None:
    """MUST-REJECT: one pass per key leaves no standard error to judge the band by."""
    with pytest.raises(AssertionError, match="at least two"):
        probe_notes(compasses=[(60, 71)], passes=1)


def check_the_probe_midi_plays_each_voice_alone_on_its_own_channel() -> None:
    notes = probe_notes(compasses=[(60, 71), (48, 59)], passes=2)
    mid = probe_midi(notes)
    assert len(mid.tracks) == 3 and not any(m.type == "note_on" for m in mid.tracks[0])
    for voice, track in enumerate(mid.tracks[1:]):
        events = [m for m in track if m.type in ("note_on", "note_off")]
        assert {m.channel for m in events} == {voice}
        assert [m.type for m in events] == ["note_on", "note_off"] * 24   # never two at once
        resets = [m for m in track if m.type == "control_change"]
        assert [(m.channel, m.control, m.value, m.time) for m in resets] == [(voice, 120, 0, 0)] * 24
        tick, onsets = 0, []
        for message in track:
            tick += message.time
            onsets += [tick] if message.type == "note_on" else []
        assert onsets == [n.onset_tick for n in notes if n.voice == voice]
