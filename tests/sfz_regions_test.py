"""Checks for `publisher.sfz_regions` -- an SFZ patch's regions with the opcodes they inherit.

The positives: a region inherits global < master < group and overrides it; a new group resets the
group scope (and the region scope inside it); ``key=`` is lokey, hikey and pitch_keycenter; a
``<control>`` block is inherited by nobody; several opcodes may share a line and a sample path may
hold spaces. The reject fixtures (E007): an #include, a #define, a patch with no region, stray
text after a header and a key that is no key.
"""
import pytest

from publisher.sfz_regions import sfz_key, sfz_regions

# The VPO shape: a <control> default, groups whose opcodes share lines with their regions.
_PATCH: str = (
    "// Solo Violin\n<control>\nset_cc1=64\n<global> amp_veltrack=60\n"
    "<group> sw_last=c2 volume=-36 /* the sustain layer */\n"
    "<region> sample=..\\libs\\Solo Violin\\Vibrato\\4_C-PB.wav key=60 volume=-37\n"
    "<region> sample=Vibrato/4_Db-PB.wav lokey=c#4 hikey=62 pitch_keycenter=61\n"
    "<group> xfin_lovel=63\n<region> sample=Spiccato/4_C-PB.wav lokey=60 hikey=62\n")


def check_regions_inherit_their_scopes_and_override_them() -> None:
    first, second, third = sfz_regions(_PATCH)
    assert first == {"amp_veltrack": "60", "sw_last": "c2", "volume": "-37",
                     "sample": "..\\libs\\Solo Violin\\Vibrato\\4_C-PB.wav",
                     "lokey": "60", "hikey": "60", "pitch_keycenter": "60"}
    assert (second["volume"], second["lokey"], second["hikey"]) == ("-36", "c#4", "62")
    assert third == {"amp_veltrack": "60", "xfin_lovel": "63", "sample": "Spiccato/4_C-PB.wav",
                     "lokey": "60", "hikey": "62"}


def check_control_opcodes_are_inherited_by_no_region() -> None:
    assert all("set_cc1" not in r for r in sfz_regions(_PATCH))


def check_key_values_read_as_numbers_or_note_names() -> None:
    assert [sfz_key(v) for v in ("60", "c4", "c#4", "db4", "a-1")] == [60, 60, 61, 61, 9]


@pytest.mark.parametrize("text", [
    '#include "other.sfz"\n<region> sample=a.wav',
    "#define $KEY 60\n<region> sample=a.wav key=$KEY",
    "<group> volume=-6\n",
    "<region> stray sample=a.wav",
])
def check_refuses_a_patch_it_cannot_read_whole(text: str) -> None:
    with pytest.raises(AssertionError):
        sfz_regions(text)


def check_refuses_a_key_that_is_no_key() -> None:
    with pytest.raises(AssertionError):
        sfz_key("h4")
