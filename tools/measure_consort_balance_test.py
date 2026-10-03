"""The pure helpers of tools/measure_consort_balance.py: shared keys, sampled range, centroid, slope, part stats."""
import mido
import pytest

from measure_consort_balance import (part_stats, sampled_range, shared_keys,
                                     velocity_slope)


def check_shared_keys_is_the_intersection() -> None:
    assert shared_keys([(72, 98), (65, 91), (60, 86), (48, 79)]) == list(range(72, 80))


def check_shared_keys_refuses_disjoint_ranges() -> None:
    with pytest.raises(AssertionError, match="share no key"):
        shared_keys([(72, 95), (48, 71)])


def check_sampled_range_reads_attack_regions_only() -> None:
    regions = [{"lokey": "60", "hikey": "61"}, {"lokey": "c5", "hikey": "84"},
               {"lokey": "20", "hikey": "100", "trigger": "release"}]
    assert sampled_range(regions) == (60, 84)


def check_sampled_range_refuses_a_patch_without_attacks() -> None:
    with pytest.raises(AssertionError, match="no attack region"):
        sampled_range([{"lokey": "60", "hikey": "61", "trigger": "release"}])


def check_velocity_slope_is_least_squares() -> None:
    assert velocity_slope({40: -30.0, 60: -28.0, 80: -26.0}) == pytest.approx(0.1)


def check_velocity_slope_refuses_one_velocity() -> None:
    with pytest.raises(AssertionError, match="two velocities"):
        velocity_slope({64: -20.0})


def check_part_stats_counts_and_medians() -> None:
    mid = mido.MidiFile(ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=500_000, time=0)]))
    mid.tracks.append(mido.MidiTrack([
        mido.Message("note_on", note=72, velocity=70, time=0),
        mido.Message("note_off", note=72, velocity=0, time=480),
        mido.Message("note_on", note=74, velocity=80, time=0),
        mido.Message("note_on", note=74, velocity=0, time=480)]))
    [part] = part_stats(mid, [(60, 90)], set())
    assert (part.notes, part.sounding_s, part.median_velocity, part.median_key) == (2, 1.0, 75, 73)


def _switched() -> mido.MidiFile:
    """A VPO-style part: a keyswitch at velocity 1 below the range, a CC1 dynamic, one note at a flat 74."""
    mid = mido.MidiFile(ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([
        mido.Message("note_on", note=36, velocity=1, time=0),
        mido.Message("note_off", note=36, velocity=0, time=10),
        mido.Message("control_change", control=1, value=50, time=0),
        mido.Message("note_on", note=64, velocity=74, time=0),
        mido.Message("note_off", note=64, velocity=0, time=480)]))
    return mid


def check_part_stats_skips_keyswitches_and_reads_cc1() -> None:
    [part] = part_stats(_switched(), [(48, 93)], {0})
    assert (part.notes, part.median_velocity, part.median_key) == (1, 50, 64)


def check_part_stats_refuses_a_cc1_voice_without_cc1() -> None:
    mid = _switched()
    mid.tracks[0] = mido.MidiTrack(m for m in mid.tracks[0] if m.type != "control_change")
    with pytest.raises(AssertionError, match="reads CC1 and has none"):
        part_stats(mid, [(48, 93)], {0})


def check_part_stats_refuses_a_voice_count_mismatch() -> None:
    with pytest.raises(AssertionError, match="sounding tracks"):
        part_stats(_switched(), [(48, 93), (60, 90)], set())
