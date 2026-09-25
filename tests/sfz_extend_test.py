"""Tests for publisher.sfz_extend: an SFZ patch's key map extended downward by transposing its
lowest sample (operator ruling 2026-09-16, the English harpsichord's F1-A1), or upward by
transposing its highest (operator ruling 2026-09-25, the Renaissance Organ's keys 90-96)."""
from pathlib import Path

import pytest

from publisher.sfz_extend import extend_downward, extend_upward
from publisher.sfz_keys import sounding_keys

# The VCSL English harpsichord's shape: a struck group and a release group, one opcode a line,
# regions two keys wide from A#1 (34), sample paths holding spaces and commas.
_PATCH: str = (
    "<group>\r\ntrigger=attack\r\nampeg_release=0.350000\r\n\r\n"
    "<region>\r\nsample=Harp, E/Sus/A#0.wav\r\npitch_keycenter=34\r\nlokey=34\r\nhikey=35\r\n"
    "offset=199\r\nvolume=1.46\r\n\r\n"
    "<region>\r\nsample=Harp, E/Sus/C1.wav\r\npitch_keycenter=36\r\nlokey=36\r\nhikey=37\r\n\r\n"
    "<group>\r\ntrigger=release\r\n//ampeg_attack=0.100000\r\n\r\n"
    "<region>\r\nsample=Harp, E/Rel/C1.wav\r\npitch_keycenter=36\r\nlokey=36\r\nhikey=37\r\n\r\n"
    "<region>\r\nsample=Harp, E/Rel/A#0.wav\r\npitch_keycenter=34\r\nlokey=34\r\nhikey=35\r\n"
)


def _write(tmp_path: Path, text: str, name: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def check_every_group_reaches_the_new_lowest_key_from_its_own_lowest_sample(tmp_path: Path) -> None:
    """HOLD: both groups gain one region, keys 29-33, copying the lowest region's sample, offset
    and keycenter (34, so the sampler transposes down); the struck key map becomes 29-37."""
    out = extend_downward(_PATCH, 29, "generated")
    regions = [block for block in out.split("<region>")[1:]]
    added = [r for r in regions if "lokey=29" in r]
    assert len(added) == 2
    assert all("hikey=33" in r and "pitch_keycenter=34" in r for r in added)
    assert "sample=Harp, E/Sus/A#0.wav" in added[0] and "offset=199" in added[0]
    assert "sample=Harp, E/Rel/A#0.wav" in added[1]
    assert sounding_keys(_write(tmp_path, out, "out.sfz")) == frozenset(range(29, 38))


def check_every_original_line_is_kept(tmp_path: Path) -> None:
    """HOLD: the copy is the source plus the added regions -- nothing of the source is lost,
    the release group's commented-out opcode included."""
    out = extend_downward(_PATCH, 29, "generated")
    source_lines = [line for line in _PATCH.replace("\r\n", "\n").split("\n") if line]
    out_lines = out.split("\n")
    assert out_lines[0] == "// generated"
    for line in source_lines:
        assert line in out_lines, line
    assert len([l for l in out_lines if l]) == len(source_lines) + 1 + 2 * 6


@pytest.mark.parametrize("key", [34, 40])
def check_a_key_not_below_the_lowest_mapped_key_is_refused(key: int) -> None:
    """MUST-REJECT: nothing to extend."""
    with pytest.raises(AssertionError, match="not below"):
        extend_downward(_PATCH, key, "generated")


@pytest.mark.parametrize("patch, match", [
    ('#include "other.sfz"\n<region>\nsample=a.wav\nlokey=34\nhikey=35\npitch_keycenter=34\n',
     "not a bare header"),
    ("<region>\nsample=a.wav\nkey=34\npitch_keycenter=34\n", "key="),
    ("<region>\nsample=a.wav lokey=34\nhikey=35\npitch_keycenter=34\n", "two opcodes"),
    ("<region> sample=a.wav\nlokey=34\nhikey=35\npitch_keycenter=34\n", "not a bare header"),
    ("<region>\nsample=a.wav\nlokey=a#1\nhikey=35\npitch_keycenter=34\n", "numeric lokey"),
    ("<region>\nsample=a.wav\nlokey=34\nhikey=35\n", "pitch_keycenter"),
    ("<group>\ntrigger=attack\n", "no <region>"),
])
def check_a_patch_outside_the_one_opcode_form_is_refused(patch: str, match: str) -> None:
    """MUST-REJECT: every form the extender does not read, named, never guessed around."""
    with pytest.raises(AssertionError, match=match):
        extend_downward(patch, 29, "generated")


def check_every_group_reaches_the_new_highest_key_from_its_own_highest_sample(tmp_path: Path) -> None:
    """HOLD: both groups gain one region, keys 38-44, copying the highest region's sample and
    keycenter (36, so the sampler transposes up), placed after it; the struck key map becomes
    34-44 and every source line is kept."""
    out = extend_upward(_PATCH, 44, "generated")
    added = [r for r in out.split("<region>")[1:] if "lokey=38" in r]
    assert len(added) == 2
    assert all("hikey=44" in r and "pitch_keycenter=36" in r for r in added)
    assert "sample=Harp, E/Sus/C1.wav" in added[0] and "sample=Harp, E/Rel/C1.wav" in added[1]
    assert sounding_keys(_write(tmp_path, out, "out.sfz")) == frozenset(range(34, 45))
    out_lines = out.split("\n")
    assert all(line in out_lines for line in _PATCH.replace("\r\n", "\n").split("\n") if line)


@pytest.mark.parametrize("key", [37, 30])
def check_a_key_not_above_the_highest_mapped_key_is_refused(key: int) -> None:
    """MUST-REJECT: nothing to extend upward."""
    with pytest.raises(AssertionError, match="not above"):
        extend_upward(_PATCH, key, "generated")


def check_an_upward_extension_without_a_numeric_hikey_is_refused() -> None:
    """MUST-REJECT: the highest region's range must be MIDI numbers."""
    with pytest.raises(AssertionError, match="numeric hikey"):
        extend_upward("<region>\nsample=a.wav\nlokey=34\nhikey=c2\npitch_keycenter=34\n", 44, "g")
