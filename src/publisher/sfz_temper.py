"""Tune an SFZ patch to a temperament: a copy whose every key carries its pitch class's offset.

A temperament is a property of the instrument, not of each note: a harpsichord tuned to
Werckmeister III plays every C with the same offset, in every octave, whatever else sounds. So
the render plays the temperament from the PATCH, not from the MIDI (#0469). Each region is split
into one region per key it answers, and each copy sets ``tune`` to the region's own sample
correction plus that key's tempered offset. A double-stop, a ringing tail and a switched
articulation layer are then all in tune, and a voice's pitch wheel is left free.

Read in full SFZ scope: ``<global>``, ``<master>``, ``<group>`` and ``<region>`` opcodes inherit
inward, and a header resets its own scope and every scope inside it. ``key=`` is lokey, hikey and
pitch_keycenter at once. Key values may be MIDI numbers or note names (c4 = 60). A region's copy
states its own ``lokey``, ``hikey``, ``pitch_keycenter`` and ``tune``, which override anything it
inherits. Every other opcode is written back in its own scope, verbatim and in order. Comments are
dropped.

Refused, not guessed around: ``#include`` and ``#define``, and every opcode that moves which pitch
a key sounds besides ``tune`` and ``pitch_keycenter`` (``transpose``, ``pitch_keytrack``,
``note_offset``, ``octave_offset``, ``pitch``). Under those, a key's tempered offset would land on
another pitch class.
"""
import re
from collections.abc import Sequence
from dataclasses import dataclass

_BLOCK_COMMENT: re.Pattern[str] = re.compile(r"/\*.*?\*/", re.DOTALL)
_LINE_COMMENT: re.Pattern[str] = re.compile(r"//[^\n]*")
_TOKEN: re.Pattern[str] = re.compile(r"<(\w+)>|([A-Za-z][A-Za-z0-9_]*)=")
_REFUSED: re.Pattern[str] = re.compile(
    r"#include|#define|\b(?:transpose|pitch_keytrack|note_offset|octave_offset|pitch)\s*=")
_NOTE_NAME: re.Pattern[str] = re.compile(r"([a-g])(#|b)?(-?\d+)")
_LETTER: dict[str, int] = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL: dict[str, int] = {"#": 1, "b": -1, "": 0}
_SCOPES: tuple[str, ...] = ("global", "master", "group", "region")   # outer to inner
_KEY_OPCODES: frozenset[str] = frozenset({"key", "lokey", "hikey", "pitch_keycenter", "tune"})
_LOWEST, _HIGHEST = 0, 127
_PITCH_CLASSES: int = 12
_TUNE_DECIMALS: int = 3


@dataclass(frozen=True)
class _Block:
    """One header and its opcodes, in file order."""
    header: str
    opcodes: tuple[tuple[str, str], ...]


def _blocks(text: str) -> list[_Block]:
    """The patch as header blocks; each opcode's value runs to the next token, so a sample path
    with spaces in it stays whole."""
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
    return [_Block(header=h, opcodes=tuple(ops)) for h, ops in blocks]


def _key(value: str) -> int:
    """A key opcode's value: a MIDI number or a note name (c4 = 60)."""
    name: re.Match[str] | None = _NOTE_NAME.fullmatch(value.lower())
    assert value.lstrip("-").isdigit() or name, f"{value!r} is not a MIDI key or a note name"
    key: int = int(value) if name is None else (
        _LETTER[name[1]] + _ACCIDENTAL[name[2] or ""] + (int(name[3]) + 1) * 12)
    assert _LOWEST <= key <= _HIGHEST, f"key {value!r} is outside MIDI {_LOWEST}-{_HIGHEST}"
    return key


def _key_facts(opcodes: Sequence[tuple[str, str]]) -> dict[str, str]:
    """The key-placement opcodes one scope sets, with ``key=`` spelled out as the three it is."""
    facts: dict[str, str] = {}
    for name, value in opcodes:
        if name == "key":
            facts.update(lokey=value, hikey=value, pitch_keycenter=value)
        elif name in _KEY_OPCODES:
            facts[name] = value
    return facts


def _region_copies(inherited: dict[str, str], region: _Block,
                   offsets_cents: Sequence[float]) -> list[str]:
    """One region per key the region answers, each tuned to that key's pitch class."""
    facts: dict[str, str] = {**inherited, **_key_facts(region.opcodes)}
    low: int = _key(facts.get("lokey", str(_LOWEST)))
    high: int = _key(facts.get("hikey", str(_HIGHEST)))
    assert low <= high, f"a region answers keys {low}-{high}, an empty range"
    correction: float = float(facts.get("tune", "0"))
    kept: list[str] = [f"{n}={v}" for n, v in region.opcodes if n not in _KEY_OPCODES]
    centre: list[str] = ([f"pitch_keycenter={_key(facts['pitch_keycenter'])}"]
                         if "pitch_keycenter" in facts else [])
    lines: list[str] = []
    for key in range(low, high + 1):
        tune: float = round(correction + offsets_cents[key % _PITCH_CLASSES], _TUNE_DECIMALS)
        lines += ["<region>", *kept, *centre, f"lokey={key}", f"hikey={key}", f"tune={tune:g}", ""]
    return lines


def temper_patch(text: str, offsets_cents: Sequence[float], generated_note: str) -> str:
    """*text* with every region tuned key by key to *offsets_cents* (index 0 = C), headed by the
    ``//`` comment lines of *generated_note*."""
    assert len(offsets_cents) == _PITCH_CLASSES, (
        f"a temperament needs one offset per pitch class (12), got {len(offsets_cents)}")
    stripped: str = _LINE_COMMENT.sub("", _BLOCK_COMMENT.sub("", text))
    refused: re.Match[str] | None = _REFUSED.search(stripped)
    assert refused is None, (
        f"the patch uses {refused[0].rstrip('= ')!r}, which moves the pitch a key sounds (or hides "
        f"text) in a way publisher.sfz_temper does not model; a key's tempered offset would land "
        f"on another pitch class. Teach sfz_temper that opcode before tuning this patch")
    scopes: dict[str, dict[str, str]] = {name: {} for name in _SCOPES}
    out: list[str] = [f"// {line}" for line in generated_note.split("\n")]
    regions: int = 0
    for block in _blocks(stripped):
        if block.header in _SCOPES:
            for inner in _SCOPES[_SCOPES.index(block.header):]:
                scopes[inner] = {}
        if block.header == "region":
            inherited: dict[str, str] = {k: v for scope in _SCOPES[:-1]
                                         for k, v in scopes[scope].items()}
            out += _region_copies(inherited, block, offsets_cents)
            regions += 1
            continue
        if block.header in _SCOPES:
            scopes[block.header] = _key_facts(block.opcodes)
        out += ["", f"<{block.header}>", *(f"{n}={v}" for n, v in block.opcodes)]
    assert regions, "the SFZ text has no <region>, so there is nothing to tune"
    return "\n".join(out).rstrip("\n") + "\n"
