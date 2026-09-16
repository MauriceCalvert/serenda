"""Tests for the SFZ key-map reader (publisher.sfz_keys, finding #0412).

A temperament certificate covers the keys a voice can sound, so the reader must get a patch's
key map right in the ways real patches write it -- note names, ``key=``, inheritance from
<group>, an #include, release triggers and keyswitch ranges -- and must refuse what it does not
model rather than guess.
"""
from pathlib import Path

import pytest

from publisher.sfz_keys import sounding_keys


def _patch(tmp_path: Path, text: str, name: str = "patch.sfz") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def check_region_ranges_note_names_and_key_are_read(tmp_path: Path) -> None:
    """HOLD: numbers, note names (c4 = 60), sharps and flats, and key= as a one-key range --
    with a sample path holding a space, as the VCSL paths do."""
    patch = _patch(tmp_path, "<region> sample=a b.wav lokey=60 hikey=61\n"
                             "<region> sample=c.wav lokey=c#4 hikey=eb4\n"
                             "<region> sample=d.wav key=g4 pitch_keycenter=67\n")
    assert sounding_keys(patch) == frozenset({60, 61, 62, 63, 67})


def check_a_region_inherits_its_groups_range_and_overrides_it(tmp_path: Path) -> None:
    patch = _patch(tmp_path, "<group> lokey=48 hikey=50\n<region> sample=a.wav\n"
                             "<region> sample=b.wav key=72\n"
                             "<group>\n<region> sample=c.wav lokey=30 hikey=30\n")
    assert sounding_keys(patch) == frozenset({48, 49, 50, 72, 30})


def check_release_regions_and_keyswitch_keys_sound_nothing(tmp_path: Path) -> None:
    """MUST-REJECT: a release sample does not answer a struck key, and a keyswitch key switches.
    A region with no range at all answers every key -- SFZ's default."""
    patch = _patch(tmp_path, "<group> trigger=release\n<region> sample=r.wav lokey=80 hikey=90\n"
                             "<group> sw_lokey=c2 sw_hikey=e2 sw_default=c2\n"
                             "<region> sample=s.wav lokey=36 hikey=41\n")
    assert sounding_keys(patch) == frozenset({41})
    everything = _patch(tmp_path, "<region> sample=all.wav\n", name="all.sfz")
    assert sounding_keys(everything) == frozenset(range(128))


def check_comments_are_ignored_and_includes_are_read_in_place(tmp_path: Path) -> None:
    (tmp_path / "high.sfzh").write_text("<region> sample=h.wav lokey=84 hikey=85\n",
                                        encoding="utf-8")
    patch = _patch(tmp_path, "// <region> lokey=0 hikey=10\n/* <region> key=20 */\n"
                             "<group>\n<region> sample=a.wav key=60\n#include \"high.sfzh\"\n")
    assert sounding_keys(patch) == frozenset({60, 84, 85})


def check_a_patch_that_moves_its_keys_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: note_offset shifts every key this reader would report."""
    patch = _patch(tmp_path, "<control> note_offset=12\n<region> sample=a.wav key=60\n")
    with pytest.raises(AssertionError, match="does not model"):
        sounding_keys(patch)


def check_a_key_that_is_not_a_key_is_refused(tmp_path: Path) -> None:
    patch = _patch(tmp_path, "<region> sample=a.wav lokey=middle hikey=64\n")
    with pytest.raises(AssertionError, match="is not a MIDI key"):
        sounding_keys(patch)
