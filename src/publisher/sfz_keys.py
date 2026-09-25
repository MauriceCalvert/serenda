"""Which MIDI keys an SFZ patch can sound (#0412).

A temperament certificate must cover every key a consort voice can sound, and cannot cover a key
its patch has no sample for: a note there is silent in every render, so it has no pitch to be in
or out of temperament. An instrument file and its patch can disagree -- the Renaissance Organ's own
patch maps keys 36-89 against a compass reaching 96 (#0420), as the VCSL Flemish harpsichord mapped 29-84
against 89 before the English replaced it -- so the probe reads the part of each compass the patch
sounds, and the certificate records the rest as silent.

Read from the patch text itself, #includes expanded in place: each region's key range is its own
``lokey``/``hikey``/``key``, else its group's, master's or global's, else SFZ's default 0-127. A
region triggered on release sounds nothing when a key is struck; a key inside a keyswitch range
switches rather than sounds. A construct that moves keys this reader does not model
(``octave_offset``, ``note_offset``, ``#define``) is refused, not guessed around.
"""
import re
from pathlib import Path

_BLOCK_COMMENT: re.Pattern[str] = re.compile(r"/\*.*?\*/", re.DOTALL)
_LINE_COMMENT: re.Pattern[str] = re.compile(r"//[^\n]*")
_INCLUDE: re.Pattern[str] = re.compile(r'#include\s+"([^"]+)"')
_UNMODELLED: re.Pattern[str] = re.compile(r"\b(?:octave_offset|note_offset)\s*=|#define\b")
_TOKEN: re.Pattern[str] = re.compile(
    r"<(\w+)>|\b(lokey|hikey|key|sw_lokey|sw_hikey|trigger)=(\S+)")
_NOTE_NAME: re.Pattern[str] = re.compile(r"([a-g])(#|b)?(-?\d+)")
_LETTER: dict[str, int] = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_ACCIDENTAL: dict[str, int] = {"#": 1, "b": -1, "": 0}
_SCOPES: tuple[str, ...] = ("global", "master", "group", "region")   # outer to inner
_SILENT_TRIGGERS: frozenset[str] = frozenset({"release", "release_key"})
_LOWEST, _HIGHEST = 0, 127


def _text(sfz: Path, seen: frozenset[Path]) -> str:
    """*sfz*'s text, comments stripped and each #include replaced by the included text."""
    assert sfz.is_file() and sfz not in seen, (
        f"SFZ file {sfz} is missing or includes itself, so its key map cannot be read")
    text: str = _LINE_COMMENT.sub("", _BLOCK_COMMENT.sub("", sfz.read_text(
        encoding="utf-8", errors="replace")))
    return _INCLUDE.sub(lambda m: _text((sfz.parent / m[1]).resolve(), seen | {sfz}), text)


def _key(token: str, sfz: Path) -> int:
    """A key opcode's value, a MIDI number or a note name (c4 = 60)."""
    name = _NOTE_NAME.fullmatch(token.lower())
    assert token.lstrip("-").isdigit() or name, f"{sfz}: {token!r} is not a MIDI key"
    return int(token) if name is None else (
        _LETTER[name[1]] + _ACCIDENTAL[name[2] or ""] + (int(name[3]) + 1) * 12)


def sounding_keys(sfz: Path) -> frozenset[int]:
    """Every key at which *sfz* sounds a region when the key is struck."""
    text: str = _text(sfz, frozenset())
    assert not _UNMODELLED.search(text), (
        f"{sfz} moves or renames keys (octave_offset, note_offset or #define), which the probe's "
        f"key-map reader does not model; teach publisher.sfz_keys before certifying it")
    scopes: dict[str, dict[str, str]] = {name: {} for name in _SCOPES}
    regions: list[dict[str, str]] = []
    header: str | None = None
    for match in [*_TOKEN.finditer(text), None]:
        if header == "region" and (match is None or match[1]):
            regions.append({k: v for scope in _SCOPES for k, v in scopes[scope].items()})
        if match is not None and match[1]:
            header = match[1] if match[1] in _SCOPES else None
            for inner in _SCOPES[_SCOPES.index(header):] if header else ():
                scopes[inner] = {}
        elif match is not None and header is not None:
            # `key=` is lokey and hikey at once, at its own scope's precedence.
            names: tuple[str, ...] = ("lokey", "hikey") if match[2] == "key" else (match[2],)
            scopes[header].update({name: match[3] for name in names})
    return frozenset(_region_keys(regions, sfz))


def _region_keys(regions: list[dict[str, str]], sfz: Path) -> set[int]:
    switches: set[int] = {k for r in regions if "sw_lokey" in r
                          for k in range(_key(r["sw_lokey"], sfz),
                                         _key(r.get("sw_hikey", r["sw_lokey"]), sfz) + 1)}
    struck: set[int] = {k for r in regions if r.get("trigger", "attack") not in _SILENT_TRIGGERS
                        for k in range(_key(r.get("lokey", str(_LOWEST)), sfz),
                                       _key(r.get("hikey", str(_HIGHEST)), sfz) + 1)}
    return struck - switches
