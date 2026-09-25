"""An SFZ patch read in full scope: its header blocks, and every region with what it inherits.

The one tokenizer for the SFZ forms the VPO and VCSL patches are written in (moved here from
``publisher.sfz_temper``, which tunes with it): a header is ``<name>``, an opcode is ``name=`` and
its value runs to the next token, so a sample path with spaces in it stays whole and several
opcodes may share a line. ``<global>``, ``<master>``, ``<group>`` and ``<region>`` opcodes inherit
inward, and a header resets its own scope and every scope inside it; any other header
(``<control>``, ``<curve>``) holds opcodes no region inherits. ``key=`` is lokey, hikey and
pitch_keycenter at once. Key values may be MIDI numbers or note names (c4 = 60).

Comments are stripped; ``#include`` and ``#define`` are refused, not expanded: a region's opcodes
would then depend on text this reader never saw.
"""
import re
from dataclasses import dataclass

_BLOCK_COMMENT: re.Pattern[str] = re.compile(r"/\*.*?\*/", re.DOTALL)
_LINE_COMMENT: re.Pattern[str] = re.compile(r"//[^\n]*")
_TOKEN: re.Pattern[str] = re.compile(r"<(\w+)>|([A-Za-z][A-Za-z0-9_]*)=")
_PREPROCESSOR: re.Pattern[str] = re.compile(r"#include|#define")
_NOTE_NAME: re.Pattern[str] = re.compile(r"([a-g])(#|b)?(-?\d+)")
_LETTER: dict[str, int] = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL: dict[str, int] = {"#": 1, "b": -1, "": 0}
SFZ_SCOPES: tuple[str, ...] = ("global", "master", "group", "region")   # outer to inner
_LOWEST, _HIGHEST = 0, 127


@dataclass(frozen=True)
class SfzBlock:
    """One header and its opcodes, in file order."""
    header: str
    opcodes: tuple[tuple[str, str], ...]


def sfz_uncommented(text: str) -> str:
    """*text* with its ``/* */`` and ``//`` comments removed."""
    return _LINE_COMMENT.sub("", _BLOCK_COMMENT.sub("", text))


def sfz_scope_blocks(text: str) -> list[SfzBlock]:
    """The (comment-free) patch as header blocks; each opcode's value runs to the next token."""
    matches: list[re.Match[str]] = list(_TOKEN.finditer(text))
    assert matches and matches[0][1], "an SFZ patch opens with a <header>; this one has none"
    blocks: list[tuple[str, list[tuple[str, str]]]] = []
    for i, match in enumerate(matches):
        end: int = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        if match[1]:
            assert not text[match.end():end].strip(), (
                f"stray text {text[match.end():end].strip()!r} after <{match[1]}>")
            blocks.append((match[1], []))
            continue
        value: str = text[match.end():end].strip()
        assert value, f"<{blocks[-1][0]}> opcode {match[2]}= has no value"
        blocks[-1][1].append((match[2], value))
    return [SfzBlock(header=h, opcodes=tuple(ops)) for h, ops in blocks]


def sfz_key(value: str) -> int:
    """A key opcode's value: a MIDI number or a note name (c4 = 60)."""
    name: re.Match[str] | None = _NOTE_NAME.fullmatch(value.lower())
    assert value.lstrip("-").isdigit() or name, f"{value!r} is not a MIDI key or a note name"
    key: int = int(value) if name is None else (
        _LETTER[name[1]] + _ACCIDENTAL[name[2] or ""] + (int(name[3]) + 1) * 12)
    assert _LOWEST <= key <= _HIGHEST, f"key {value!r} is outside MIDI {_LOWEST}-{_HIGHEST}"
    return key


def _spelled(opcodes: tuple[tuple[str, str], ...]) -> dict[str, str]:
    """One scope's opcodes by name, ``key=`` spelled out as the three it is."""
    out: dict[str, str] = {}
    for name, value in opcodes:
        out.update({"lokey": value, "hikey": value, "pitch_keycenter": value} if name == "key"
                   else {name: value})
    return out


def sfz_regions(text: str) -> list[dict[str, str]]:
    """Every ``<region>`` of *text*, in file order, as its own opcodes over those it inherits."""
    bare: str = sfz_uncommented(text)
    assert not _PREPROCESSOR.search(bare), (
        "the patch uses #include or #define, which publisher.sfz_regions does not expand; a "
        "region's opcodes would depend on text it never read")
    scopes: dict[str, dict[str, str]] = {name: {} for name in SFZ_SCOPES}
    regions: list[dict[str, str]] = []
    for block in sfz_scope_blocks(bare):
        if block.header not in SFZ_SCOPES:
            continue
        for inner in SFZ_SCOPES[SFZ_SCOPES.index(block.header):]:
            scopes[inner] = {}
        scopes[block.header] = _spelled(block.opcodes)
        if block.header == "region":
            regions.append({k: v for scope in SFZ_SCOPES for k, v in scopes[scope].items()})
    assert regions, "the SFZ text has no <region>"
    return regions
