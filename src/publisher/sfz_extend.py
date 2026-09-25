"""Extend an SFZ patch's key map DOWNWARD or UPWARD by transposing its outermost sample.

The house harpsichord (VCSL "Harpsichord, English", operator ruling 2026-09-16) samples keys
A#1-F6 (34-89) while the instrument's compass reaches F1 (29), so a composed F1-A1 was silent in
every render (#0420). Operator, 2026-09-16: fill the gap by pitching the lowest samples down --
no note of any piece changes. In each ``<group>`` (the struck sustain and the release group
alike) one region is added that plays keys ``lowest_key`` to one below the group's lowest mapped
key, from that lowest region's own sample and ``pitch_keycenter``; the sampler transposes it down.
Every original line is kept verbatim.

The organ is the same gap at the other end (operator ruling 2026-09-25, the Renaissance Organ made
the default once its room was fixed): VCSL "Renaissance Organ - Full" samples keys 36-89 while the
organ's compass reaches 96. ``extend_upward`` adds, in each group, one region playing keys one
above the group's highest mapped key up to ``highest_key``, from that highest region's own sample
and ``pitch_keycenter``; the sampler transposes it up.

The patches this is for write one opcode per line under bare headers, so that is the only form
read (``publisher.sfz_blocks``). Anything else -- two opcodes on one line, an opcode on a header line, ``#include``,
``#define``, a ``key=`` opcode, a note-name ``lokey`` -- is refused rather than guessed around,
naming the line.
"""
from publisher.sfz_blocks import sfz_blocks, sfz_opcodes, sfz_text


def _key(region: list[str], name: str) -> int:
    value: str = sfz_opcodes(region).get(name, "")
    assert value.isdigit(), (
        f"region {region} has no numeric {name}; the extender needs every region's key range "
        f"written as MIDI numbers")
    return int(value)


def _lokey(region: list[str]) -> int:
    return _key(region, "lokey")


def _hikey(region: list[str]) -> int:
    return _key(region, "hikey")


def _extension(region: list[str], key: int, upward: bool) -> list[str]:
    """A copy of *region* answering the keys between its own range and *key*, from its own
    sample and pitch_keycenter (so every note of it is transposed toward *key*)."""
    ops: dict[str, str] = sfz_opcodes(region)
    assert "pitch_keycenter" in ops and ops.get("hikey", "").isdigit(), (
        f"the outermost region {region} needs a numeric hikey and a pitch_keycenter to be "
        f"transposed")
    lokey: int = _lokey(region)
    hikey: int = _hikey(region)
    assert upward or key < lokey, (
        f"key {key} is not below the group's lowest mapped key {lokey}; nothing to extend")
    assert not upward or key > hikey, (
        f"key {key} is not above the group's highest mapped key {hikey}; nothing to extend")
    values: dict[str, int] = ({"lokey": hikey + 1, "hikey": key} if upward
                              else {"lokey": key, "hikey": lokey - 1})
    return [region[0]] + [f"{name}={values[name]}" if (name := line.split("=", 1)[0]) in values
                          else line for line in region[1:]]


def _extended_group(group: list[list[str]], key: int, upward: bool) -> list[list[str]]:
    """*group* (its header block and the blocks under it) with the extension region placed just
    before its lowest region, or just after its highest; a header block with no region under it
    passes through."""
    regions: list[list[str]] = [b for b in group if b[0] == "<region>"]
    if not regions:
        return group
    if upward:
        highest: list[str] = max(regions, key=_hikey)
        at: int = group.index(highest) + 1
        return [*group[:at], [""], _extension(highest, key, upward), *group[at:]]
    lowest: list[str] = min(regions, key=_lokey)
    at = group.index(lowest)
    return [*group[:at], _extension(lowest, key, upward), [""], *group[at:]]


def _extend(text: str, key: int, generated_note: str, upward: bool) -> str:
    blocks: list[list[str]] = sfz_blocks(text)
    assert any(b[0] == "<region>" for b in blocks[1:]), (
        "the SFZ text has no <region>, so there is no sample to transpose")
    out: list[list[str]] = [blocks[0]]
    group: list[list[str]] = []
    for block in blocks[1:]:
        if block[0] == "<group>" and group:
            out.extend(_extended_group(group, key, upward))
            group = []
        group.append(block)
    out.extend(_extended_group(group, key, upward))
    return sfz_text(generated_note, out)


def extend_downward(text: str, lowest_key: int, generated_note: str) -> str:
    """*text* with every group's key map reaching down to *lowest_key*, headed by the ``//``
    comment lines of *generated_note*."""
    return _extend(text, lowest_key, generated_note, upward=False)


def extend_upward(text: str, highest_key: int, generated_note: str) -> str:
    """*text* with every group's key map reaching up to *highest_key*, headed by the ``//``
    comment lines of *generated_note*."""
    return _extend(text, highest_key, generated_note, upward=True)
