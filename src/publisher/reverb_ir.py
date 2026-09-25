"""The impulse response a reverb-bus REAPER project convolves with: read it, and point it at
the repo's own copy for a render (#0240, #0470).

ReaVerb stores its IR as an ABSOLUTE, machine-specific path inside an opaque VST state chunk,
so moving the checkout silently breaks every committed bus. REAPER answers a missing IR with a
modal "Replace missing file" dialog, which a headless `-renderproject` cannot answer: the
render BLOCKS FOREVER, or runs on past it with the convolution offline, reports success and
writes a DRY file (#0240). It broke once on 2026-08-01 (import-root collapse) and again on
2026-09-17, when the repo moved from `D:\\projects\\Barok\\barok\\source\\serenda` (#0470).

So a render never trusts the committed path (operator ruling 2026-09-17, "make it absolutely
robust", superseding the 2026-08-01 read-only ruling). The IR lives in the repo, in `ir/`
beside its bus. `render_bus_text` takes the IR's FILE NAME from the committed chunk, finds that
file there, and returns the bus text with ReaVerb pointed at its absolute path on this machine.
Before REAPER runs the render reads the path back out of the generated project and refuses
unless it names an existing file. The committed buses are never rewritten by a render.

The chunk layout (both committed buses, measured 2026-09-17). The block's base64 lines are
REAPER's usual frame (``publisher.rpp_sforzando_cegp``): a header declaring the state length,
the state, and a trailer. ReaVerb's state is
    [40 bytes of parameters] "FILELDR\\0" [u32 block_len] [u32 kind] path "\\0"
with ``block_len = 4 + len(path) + 1``, and the path is the last thing in the state. A rewrite
changes only the path, block_len and the header's state length. It refuses any other shape
rather than guess: two ReaVerbs, no or two FILELDR, a block_len that disagrees with the path,
bytes after the path's NUL, or a non-ASCII path (the chunk's encoding is not documented). Every
other byte is kept, and the rewritten block is decoded again and compared before it is returned.

ReaVerb's WET and DRY gains are the 2nd and 3rd little-endian f32 of the 40 parameter bytes, linear
(measured 2026-09-25 by rendering one organ note through each committed bus, with the room and
without: the chamber bus, 0.2512 / 1.0, returned a copy of the dry at the send's own level one
pre-delay late; the organ bus, 1.0 / 0.0, returned none). A bus is a pure return
(reverb_setup.md section 2.2), so ``render_bus_text`` refuses one whose Dry is not zero -- it
replays every voice one pre-delay late -- or whose Wet is, which renders dry.
``with_reaverb_gains`` sets them, as the IR path is set: every other byte kept.
"""
import struct
from dataclasses import dataclass
from pathlib import Path

from publisher.rpp_sforzando_cegp import decode_block, encode_block, vst_blocks

_REAVERB_HEADER: str = '<VST "VST: ReaVerb'
_IR_TAG: bytes = b"FILELDR\x00"
_WET_AT: int = 4           # ReaVerb's wet gain: the 2nd little-endian f32 of its parameters
_DRY_AT: int = 8           # its dry gain: the 3rd
_F32: str = "<f"
_U32: int = 4
_TERMINATOR: bytes = b"\x00"
_LITTLE: str = "little"
IR_DIR_NAME: str = "ir"


@dataclass(frozen=True)
class _ReaverbState:
    """One ReaVerb block cut at its IR path: the line span, the frame parts, the state bytes
    ahead of the FILELDR tag, the file-kind field, and the path."""
    header_index: int
    close_index: int
    header: bytes
    trailer: bytes
    prefix: bytes
    kind: bytes
    path: str


def _read(lines: list[str]) -> _ReaverbState:
    """The one ReaVerb block of a project's lines, parsed and checked."""
    spans: list[tuple[int, int]] = [(h, c) for h, c in vst_blocks(lines)
                                    if lines[h].strip().startswith(_REAVERB_HEADER)]
    assert len(spans) == 1, (
        f"a reverb bus must hold exactly ONE ReaVerb instance, found {len(spans)}; the shared "
        f"convolution room is configured once by hand (docs/Tier5_Guides/reverb_setup.md)")
    header_index, close = spans[0]
    header, state, trailer = decode_block(
        [lines[i].strip() for i in range(header_index + 1, close)])
    assert state.count(_IR_TAG) == 1, (
        f"ReaVerb's state carries {state.count(_IR_TAG)} FILELDR blocks, not one: with none its "
        f"convolution is empty and every render is DRY; with several the IR is ambiguous. Load "
        f"one IR in REAPER and re-save the bus")
    at: int = state.find(_IR_TAG)
    head: int = at + len(_IR_TAG)
    block_len: int = int.from_bytes(state[head:head + _U32], _LITTLE)
    kind: bytes = state[head + _U32:head + 2 * _U32]
    raw: bytes = state[head + 2 * _U32:]
    end: int = raw.find(_TERMINATOR)
    assert end >= 0, "the ReaVerb IR path has no NUL terminator; the VST state is truncated"
    assert block_len == _U32 + end + len(_TERMINATOR), (
        f"the ReaVerb FILELDR block claims {block_len} bytes but the path that follows it is "
        f"{end} characters: the chunk is not REAPER's own. Re-save the bus in REAPER")
    assert end + len(_TERMINATOR) == len(raw), (
        f"{len(raw) - end - 1} bytes follow ReaVerb's IR path, a layout publisher.reverb_ir does "
        f"not know; refusing to read or rewrite it")
    assert raw[:end].isascii(), (
        f"the ReaVerb IR path {raw[:end]!r} is not ASCII, and the chunk's text encoding is "
        f"undocumented; refusing to guess it")
    return _ReaverbState(header_index=header_index, close_index=close, header=header,
                         trailer=trailer, prefix=state[:at], kind=kind,
                         path=raw[:end].decode("ascii"))


def impulse_response_path(*, rpp_text: str) -> Path:
    """The IR path ReaVerb will open, decoded out of its VST state."""
    return Path(_read(rpp_text.split("\n")).path)


def _rewritten(lines: list[str], old: _ReaverbState, prefix: bytes, path: str) -> str:
    """*lines* with the ReaVerb block holding *prefix* and *path*, every other byte of *old* kept,
    decoded again and compared before it is returned."""
    encoded: bytes = path.encode("ascii") + _TERMINATOR
    state: bytes = (prefix + _IR_TAG + (_U32 + len(encoded)).to_bytes(_U32, _LITTLE)
                    + old.kind + encoded)
    rewritten: list[str] = encode_block(lines, old.header_index, old.close_index,
                                        (old.header, state, old.trailer))
    new: _ReaverbState = _read(rewritten)
    assert (new.path, new.prefix, new.kind, new.trailer) == (path, prefix, old.kind, old.trailer), (
        "the rewritten ReaVerb block does not read back as the state it was given; rewrite aborted")
    return "\n".join(rewritten)


def with_impulse_response(*, rpp_text: str, ir: Path) -> str:
    """*rpp_text* with its ReaVerb pointed at *ir*, every other byte kept."""
    path: str = str(ir)
    assert path.isascii() and _TERMINATOR.decode() not in path, (
        f"IR path {path!r} must be ASCII with no NUL to be written into ReaVerb's chunk; move the "
        f"checkout to an ASCII path")
    lines: list[str] = rpp_text.split("\n")
    old: _ReaverbState = _read(lines)
    return _rewritten(lines, old, old.prefix, path)


def reaverb_gains(*, rpp_text: str) -> tuple[float, float]:
    """ReaVerb's (wet, dry) linear gains, decoded out of its VST state."""
    prefix: bytes = _read(rpp_text.split("\n")).prefix
    assert len(prefix) >= _DRY_AT + _U32, (
        f"ReaVerb's parameters are {len(prefix)} bytes, too few to hold its wet and dry gains")
    return (struct.unpack_from(_F32, prefix, _WET_AT)[0], struct.unpack_from(_F32, prefix, _DRY_AT)[0])


def with_reaverb_gains(*, rpp_text: str, wet: float, dry: float) -> str:
    """*rpp_text* with ReaVerb's wet and dry linear gains set, every other byte kept."""
    lines: list[str] = rpp_text.split("\n")
    old: _ReaverbState = _read(lines)
    prefix: bytearray = bytearray(old.prefix)
    struct.pack_into(_F32, prefix, _WET_AT, wet)
    struct.pack_into(_F32, prefix, _DRY_AT, dry)
    return _rewritten(lines, old, bytes(prefix), old.path)


def _assert_wet_only(rpp_path: Path, text: str) -> None:
    wet, dry = reaverb_gains(rpp_text=text)
    assert dry == 0.0, (
        f"the reverb bus {rpp_path} passes ReaVerb's DRY signal at {dry:g} (linear): every voice "
        f"would sound again one pre-delay late, the slap of reverb_setup.md section 7. The bus is a "
        f"pure return: set ReaVerb Dry = -inf (publisher.reverb_ir.with_reaverb_gains)")
    assert wet > 0.0, f"the reverb bus {rpp_path} has ReaVerb Wet at -inf: it would render dry"


def render_bus_text(*, rpp_path: Path) -> tuple[str, Path]:
    """The bus at *rpp_path* as a render uses it: its ReaVerb pointed at the IR of the same file
    name in ``ir/`` beside the bus, which must exist, and wet-only. Returns (text, that IR).
    Render-edge IO."""
    text: str = rpp_path.read_text(encoding="utf-8")
    _assert_wet_only(rpp_path, text)
    name: str = impulse_response_path(rpp_text=text).as_posix().replace("\\", "/").rsplit("/", 1)[-1]
    ir: Path = (rpp_path.parent / IR_DIR_NAME / name).resolve()
    assert ir.is_file(), (
        f"the reverb bus {rpp_path} convolves with {name!r}, which is not in {ir.parent}: the IR "
        f"lives in the repo beside its bus. Commit it there (with its attribution, "
        f"reverb_setup.md) or pass --no-reverb to render dry deliberately")
    return with_impulse_response(rpp_text=text, ir=ir), ir


def assert_impulse_response_present(*, rpp_text: str, where: str) -> Path:
    """Refuse a render whose project names an IR that is not on disk, BEFORE REAPER is invoked:
    a missing IR hangs the headless render on a modal dialog or renders it dry."""
    ir: Path = impulse_response_path(rpp_text=rpp_text)
    assert ir.is_file(), (
        f"{where} names a reverb impulse response that is not there:\n    {ir}\n"
        f"REAPER meets a missing IR with a modal 'Replace missing file' dialog that a headless "
        f"-renderproject cannot answer, so this render would HANG; dismissed, it renders DRY and "
        f"still reports success. Pass --no-reverb to render dry deliberately")
    return ir
