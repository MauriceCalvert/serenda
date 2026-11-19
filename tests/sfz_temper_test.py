"""Tests for tuning an SFZ patch key by key (publisher.sfz_temper, #0469).

The tuned copy is what every render loads, so each key must sound exactly its sample's own
correction plus its pitch class's tempered offset, whatever scope the key range, keycenter and
correction were written in -- and a patch that moves pitch in a way the writer does not model
must be refused rather than tuned onto the wrong pitch class.
"""
import re

import pytest

from publisher.sfz_temper import temper_patch

# C +10, C# +1, ... one distinct offset per pitch class, so a key tuned by the wrong class shows.
_OFFSETS: tuple[float, ...] = tuple(10.0 + k for k in range(12))


def _regions(text: str) -> list[dict[str, str]]:
    """Each written <region>'s own opcodes (the copy states every tuned opcode at region scope)."""
    blocks = re.split(r"<region>", text)[1:]
    return [dict(re.findall(r"^([a-z_0-9]+)=(.*)$", re.split(r"<\w+>", b)[0], re.M))
            for b in blocks]


def _by_key(text: str) -> dict[int, dict[str, str]]:
    return {int(r["lokey"]): r for r in _regions(text)}


def check_each_key_of_a_region_gets_its_own_region_and_offset() -> None:
    """HOLD: a region answering keys 60-62 becomes three, each hikey = lokey, each tuned by its
    own key's pitch class, every other opcode kept."""
    text = temper_patch("<region>\nsample=a b/C4.wav\npitch_keycenter=60\nlokey=60\nhikey=62\n"
                        "volume=-3\n", _OFFSETS, "note")
    regions = _by_key(text)
    assert sorted(regions) == [60, 61, 62]
    for key, region in regions.items():
        assert region["hikey"] == str(key)
        assert float(region["tune"]) == _OFFSETS[key % 12]
        assert region["sample"] == "a b/C4.wav" and region["volume"] == "-3"
        assert region["pitch_keycenter"] == "60"
    assert text.startswith("// note\n")


def check_the_sample_correction_is_kept_and_the_offset_added() -> None:
    """HOLD: VPO patches correct a sample's own pitch with tune=; the copy adds the temperament
    to it, never replaces it -- whether the correction is the region's or inherited."""
    text = temper_patch("<group>\ntune=-5\n<region>\nsample=a.wav\nkey=62\n"
                        "<region>\nsample=b.wav\nkey=64\ntune=7.5\n", _OFFSETS, "note")
    regions = _by_key(text)
    assert float(regions[62]["tune"]) == -5 + _OFFSETS[2]
    assert float(regions[64]["tune"]) == 7.5 + _OFFSETS[4]


def check_key_and_note_names_and_inherited_ranges_are_read_in_scope() -> None:
    """HOLD: key= is lokey, hikey and pitch_keycenter at once; note names are keys (c4 = 60); a
    range set on the group reaches its regions, and a new group forgets the last one's."""
    text = temper_patch("<group>\nlokey=c4\nhikey=c#4\npitch_keycenter=c4\n<region>\nsample=a.wav\n"
                        "<group>\n<region>\nsample=b.wav\nkey=a#2\n", _OFFSETS, "note")
    regions = _by_key(text)
    assert sorted(regions) == [46, 60, 61]
    assert regions[46]["pitch_keycenter"] == "46" and regions[61]["pitch_keycenter"] == "60"
    assert "lokey=c4" in text   # the group's own opcodes are written back in its scope


def check_switches_release_regions_and_control_headers_pass_through() -> None:
    """HOLD: keyswitch opcodes, a release trigger and <control> are not keys to tune."""
    text = temper_patch("<control>\ndefault_path=..\\libs\\\n<group>\nsw_lokey=24\nsw_hikey=25\n"
                        "sw_last=24\n<region>\nsample=r.wav\ntrigger=release\nkey=60\n",
                        _OFFSETS, "note")
    assert "<control>\ndefault_path=..\\libs\\" in text
    assert "sw_lokey=24" in text and "sw_last=24" in text
    (region,) = _regions(text)
    assert region["trigger"] == "release" and float(region["tune"]) == _OFFSETS[0]


def check_two_opcodes_on_one_line_are_both_read() -> None:
    """HOLD: the VPO violin writes several opcodes per line."""
    text = temper_patch("<region> sample=..\\x\\4_C-PB.wav key=60 volume=-28 tune=3\n",
                        _OFFSETS, "note")
    (region,) = _regions(text)
    assert region["sample"] == "..\\x\\4_C-PB.wav" and region["volume"] == "-28"
    assert float(region["tune"]) == 3 + _OFFSETS[0]


@pytest.mark.parametrize("opcode", [
    "transpose=12", "pitch_keytrack=0", "note_offset=12", "octave_offset=1", "pitch=20"])
def check_refuses_an_opcode_that_moves_the_pitch_a_key_sounds(opcode: str) -> None:
    """MUST-REJECT: under any of these a key's offset would land on another pitch class."""
    with pytest.raises(AssertionError, match="moves the pitch a key sounds"):
        temper_patch(f"<group>\n{opcode}\n<region>\nsample=a.wav\nkey=60\n", _OFFSETS, "note")


@pytest.mark.parametrize("line", ['#include "x.sfzh"', "#define $K 60"])
def check_refuses_includes_and_defines(line: str) -> None:
    """MUST-REJECT: hidden text the copy could not carry beside the source."""
    with pytest.raises(AssertionError, match="does not model"):
        temper_patch(f"{line}\n<region>\nsample=a.wav\nkey=60\n", _OFFSETS, "note")


def check_refuses_a_patch_with_no_region_stray_text_or_a_bad_key() -> None:
    """MUST-REJECT: nothing to tune; text that is no opcode; a key that is no key."""
    with pytest.raises(AssertionError, match="no <region>"):
        temper_patch("<group>\nvolume=1\n", _OFFSETS, "note")
    with pytest.raises(AssertionError, match="stray text"):
        temper_patch("<region> junk sample=a.wav\n", _OFFSETS, "note")
    with pytest.raises(AssertionError, match="not a MIDI key"):
        temper_patch("<region>\nsample=a.wav\nkey=h4\n", _OFFSETS, "note")
    with pytest.raises(AssertionError, match="one offset per pitch class"):
        temper_patch("<region>\nsample=a.wav\nkey=60\n", _OFFSETS[:7], "note")


def check_fixed_playback_keeps_only_the_first_round_robin_sample() -> None:
    text = temper_patch(
        "<global> pitch_random=12 <group> seq_position=1 seq_length=2 amp_random=1.5 "
        "<region> key=60 sample=first.wav delay_random=0.012 "
        "<group> seq_position=2 seq_length=2 <region> key=60 sample=second.wav "
        "<group> <region> key=61 sample=independent.wav", _OFFSETS, "fixed")
    assert [region["sample"] for region in _regions(text)] == ["first.wav", "independent.wav"]
    assert "random=" not in text and "seq_" not in text


def check_random_region_selection_requires_a_fixed_mapping() -> None:
    with pytest.raises(AssertionError, match="fixed sample mapping"):
        temper_patch("<region> key=60 sample=a.wav hirand=0.5", _OFFSETS, "fixed")


def check_patch_playback_policy_removes_delay_without_removing_controller_gain() -> None:
    source = "<group> delay_cc1=0.05 gain_cc1=34 <region> key=60 sample=a.wav"
    original = temper_patch(source, _OFFSETS, "original")
    corrected = temper_patch(source, _OFFSETS, "corrected", removed_opcodes=("delay_cc1",))
    assert "delay_cc1=0.05" in original
    assert "delay_cc1" not in corrected
    assert "gain_cc1=34" in corrected
