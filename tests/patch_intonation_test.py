"""Checks for the intonation probe of a generated patch (`publisher.patch_intonation`): which
regions it sounds, where on the dynamic controller, and that each probe note sounds ONE region.

The last is what the probe exists for. Played through the patch itself, an inner dynamic band never
sounds alone, and a peak reading of a region beside 4% of a neighbour's crossfade power read the
NEIGHBOUR's pitch whenever that take's fundamental was the stronger -- one CC step moved a reading
by 40 cents (2026-09-29)."""
import mido
import pytest

from midi.midi_played import is_played_note_on, is_switch_arm
from publisher.patch_intonation import ProbeRegion, probe_midi, probe_regions, solo_patch_text
from publisher.sfz_build import Region, bands, patch_text
from publisher.sfz_regions import sfz_regions

_CC: int = 1


def _patch() -> str:
    """Two keys of a four-band patch on switch 25, laid out as the Philharmonia cello's."""
    spread = bands(4, (20, 110), 12)
    regions: list[Region] = [
        Region(sample=f"s-{key}-{slot}.wav", key=key, tune_cents=slot - 2, volume_db=0.0,
               fade_in=spread[slot][0], fade_out=spread[slot][1], switch_key=25)
        for key in (60, 61) for slot in range(4)]
    return patch_text(header=["probe"], groups=[(["ampeg_attack=0"], regions)], dynamic_cc=_CC,
                      switch_range=(24, 26))


def check_each_region_is_probed_at_the_lowest_value_of_its_peak() -> None:
    # The lowest value of an inner band's peak is the side of its SOFTER neighbour (the ladder
    # ascends), and the outer bands sound alone across their whole plateau.
    probes: list[ProbeRegion] = probe_regions(sfz_regions(_patch()), _CC)
    assert [(p.cc, round(p.power, 3)) for p in probes[:4]] == [
        (0, 1.0), (53, 0.958), (76, 0.958), (100, 1.0)]
    assert [p.tune for p in probes[:4]] == [-2.0, -1.0, 0.0, 1.0]
    assert {p.switch for p in probes} == {25} and [p.key for p in probes[::4]] == [60, 61]


def check_the_solo_copy_sounds_one_region_per_value() -> None:
    probes: list[ProbeRegion] = probe_regions(sfz_regions(_patch()), _CC)
    solo: list[dict[str, str]] = sfz_regions(solo_patch_text(_patch(), probes, _CC, "probe copy"))
    assert len(solo) == len(probes)
    for region, probe in zip(solo, probes):
        assert not any(name.startswith(("xfin_", "xfout_")) for name in region), region
        assert region["locc1"] == region["hicc1"] == str(probe.cc)
        assert region["tune"] == str(int(probe.tune)), "the probe copy keeps every region's tune"
    reach: list[tuple[str, str, str]] = [(r["pitch_keycenter"], r["sw_last"], r["locc1"])
                                         for r in solo]
    assert len(set(reach)) == len(reach), "no note reaches two regions"


def check_two_regions_one_note_would_reach_are_refused() -> None:
    # MUST-REJECT: a probe copy in which one note sounds two regions measures neither.
    probes: list[ProbeRegion] = probe_regions(sfz_regions(_patch()), _CC)
    clash: list[ProbeRegion] = [probes[0], ProbeRegion(**{**probes[1].__dict__, "cc": 0}),
                                *probes[2:]]
    with pytest.raises(AssertionError, match="share a probe value"):
        solo_patch_text(_patch(), clash, _CC, "probe copy")


def check_each_region_gets_its_arm_and_cc_before_its_note() -> None:
    probes: list[ProbeRegion] = probe_regions(sfz_regions(_patch()), _CC)[:2]
    mid, onsets = probe_midi(probes, passes=2, cc=_CC)
    tick: int = 0
    timeline: list[tuple[int, mido.Message]] = []
    for message in mid.tracks[1]:
        tick += message.time
        timeline.append((tick, message))
    notes: list[int] = [i for i, (_, m) in enumerate(timeline)
                        if is_played_note_on(m)]
    assert len(notes) == len(onsets) == 4, "one note per pass per region"
    for number, index in enumerate(notes):
        at, note = timeline[index]
        before: list[mido.Message] = [m for t, m in timeline if t == at - 1]
        assert any(is_switch_arm(m) and m.note == 25 for m in before)
        assert [m.value for m in before if m.type == "control_change"] == [
            probes[number // 2].cc], "the CC the region is probed at, a tick early"
        assert note.note == probes[number // 2].key
        assert abs(onsets[number] - at / 480 * 0.5) < 1e-9


def check_a_region_without_a_switch_is_not_armed() -> None:
    probe: ProbeRegion = ProbeRegion(sample="s.wav", key=60, switch=None, tune=0.0, cc=0,
                                     power=1.0)
    mid, _ = probe_midi([probe], passes=1, cc=_CC)
    assert [m.note for m in mid.tracks[1] if m.type == "note_on"] == [60]
