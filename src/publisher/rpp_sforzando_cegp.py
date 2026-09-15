r"""The byte-level codec for a Sforzando VST state inside a REAPER ``.rpp``.

This is the low-level half of :mod:`publisher.rpp_sforzando`: locating VST blocks,
splitting a block into REAPER's three parts, inflating the ``CEGP`` container to its
XML, and rebuilding the block around a rewritten payload with every length field
corrected. The public surgeon (``repoint_file``) lives in ``rpp_sforzando``; keep this
module free of policy so the frame arithmetic is testable and small.

A VST block's base64 lines, as REAPER writes them (all 29 blocks in the committed
fx_sources, VST3 and VST2 alike, measured 2026-09-15, #0367):
    line 0   the header: [u32 id][u32 magic][u32 n_in][n_in * u64 pin mask]
             [u32 n_out][n_out * u64 pin mask][u32 STATE_LEN] ...
    lines    the plugin state, exactly STATE_LEN bytes, 128 base64 columns a line
    last     the program trailer, on its own line
Sforzando's state (little-endian):
    [u32 A][u32 nProgram][u32 curProgram][u32 D] "CEGP" [u32 inflated_len] <zlib> <tail>
    D = size of the CEGP container = 4("CEGP") + 4(inflated_len) + len(zlib)
    A = D + 8   (the two 4-byte program fields between A and D)
A rewrite scales A, D, inflated_len and the header's STATE_LEN; every other byte is
preserved. No zlib level, memLevel or strategy reproduces Sforzando's own deflate bytes,
so a rebuilt stream always differs from the saved one -- and need not match: a level-9
rebuild renders (#0367).
"""
import base64
import re
import struct
import zlib

CEGP: bytes = b"CEGP"
_ZLIB_HEADER_LEN: int = 8  # "CEGP"(4) + u32 inflated_len(4) precede the zlib stream
_ZLIB_LEVEL: int = 9
_B64_WRAP: int = 128  # REAPER wraps chunk base64 at 128 columns
_U32: int = 4
_PIN_MASK_LEN: int = 8     # one u64 channel mask per plugin pin
_INPUT_COUNT_AT: int = 8   # the header's input-pin count follows [u32 id][u32 magic]
_BLOCK_PARTS: int = 3      # a header line, at least one state line, a trailer line
# The Sforzando slot's loaded patch, e.g. <Slot id="0" name="P:/lib/foo.sfz" ...>.
SLOT_PATH: re.Pattern[bytes] = re.compile(rb'name="([^"]*\.sfz)"')


def vst_blocks(lines: list[str]) -> list[tuple[int, int]]:
    """(header_index, close_index) for every ``<VST ...>`` ... ``>`` block."""
    blocks: list[tuple[int, int]] = []
    i: int = 0
    while i < len(lines):
        if "<VST " in lines[i]:
            j: int = i + 1
            while j < len(lines) and lines[j].strip() != ">":
                j += 1
            assert j < len(lines), f"unterminated <VST> block from line {i}"
            blocks.append((i, j))
            i = j
        i += 1
    return blocks


def _u32(data: bytes, at: int) -> int:
    assert len(data) >= at + _U32, (
        f"VST header is {len(data)} bytes, too short for its u32 at offset {at} -- refusing"
    )
    return int.from_bytes(data[at:at + _U32], "little")


def _state_len_at(header: bytes) -> int:
    """Offset of the header's u32 state length: past the id, the magic and both pin lists."""
    outputs_at: int = _INPUT_COUNT_AT + _U32 + _PIN_MASK_LEN * _u32(header, _INPUT_COUNT_AT)
    return outputs_at + _U32 + _PIN_MASK_LEN * _u32(header, outputs_at)


def is_sforzando(b64_lines: list[str]) -> bool:
    """Whether a VST block's state holds a Sforzando ``CEGP`` container; a native FX
    block (ReaVerb, ReaEQ) holds none and is never decoded further."""
    return CEGP in b"".join(base64.b64decode(s) for s in b64_lines[1:])


def decode_block(b64_lines: list[str]) -> tuple[bytes, bytes, bytes]:
    """(header, state, trailer) of a VST block's base64 lines. Refuses a block whose header
    does not declare exactly the state its lines carry -- the layout every REAPER-authored
    block has -- rather than read a frame it does not understand."""
    assert len(b64_lines) >= _BLOCK_PARTS, (
        f"a VST block needs a header, state and trailer line; this one has {len(b64_lines)}"
    )
    header: bytes = base64.b64decode(b64_lines[0])
    state: bytes = b"".join(base64.b64decode(s) for s in b64_lines[1:-1])
    declared: int = _u32(header, _state_len_at(header))
    assert declared == len(state), (
        f"unrecognised VST block: its header declares {declared} state bytes but its state "
        f"lines carry {len(state)} -- refusing to read or rewrite it"
    )
    return header, state, base64.b64decode(b64_lines[-1])


def inflate(state: bytes) -> tuple[bytes, int, bytes]:
    """Locate the ``CEGP`` container and inflate its payload. Returns
    (inflated_xml, cegp_offset, tail_bytes); tail is whatever trails the zlib stream
    (preserved verbatim on rebuild). Located by offset from ``CEGP`` so it is
    agnostic to the zlib header byte (compression level)."""
    cegp: int = state.find(CEGP)
    assert cegp >= _ZLIB_HEADER_LEN, "no CEGP container, or no room for its frame header"
    assert state.count(CEGP) == 1, "expected exactly one CEGP container in the state"
    obj = zlib.decompressobj()
    inflated: bytes = obj.decompress(state[cegp + _ZLIB_HEADER_LEN:]) + obj.flush()
    return inflated, cegp, obj.unused_data


def rebuild_state(state: bytes, new_inflated: bytes) -> bytes:
    """Rebuild the plugin state around a rewritten inflated payload, adjusting only
    the A, D and inflated_len length fields by the exact delta and preserving every
    other byte. Asserts the frame invariants it understands and refuses otherwise.
    The header's STATE_LEN is set when the state is spliced back (``encode_block``)."""
    _, cegp, tail = inflate(state)
    old_zlib: bytes = state[cegp + _ZLIB_HEADER_LEN: len(state) - len(tail)]
    prefix: bytes = state[:cegp]
    assert len(prefix) >= 8, "state prefix too short to hold the A/D length fields"
    a_old: int = int.from_bytes(prefix[0:4], "little")
    d_old: int = int.from_bytes(prefix[-4:], "little")
    assert d_old == _ZLIB_HEADER_LEN + len(old_zlib), (
        f"unrecognised CEGP frame (D={d_old}, expected {_ZLIB_HEADER_LEN + len(old_zlib)})"
        f" -- refusing to rewrite rather than risk corruption"
    )
    assert a_old == d_old + 8, (
        f"unrecognised VST frame (A={a_old}, expected D+8={d_old + 8}) -- refusing to rewrite"
    )
    new_zlib: bytes = zlib.compress(new_inflated, _ZLIB_LEVEL)
    delta: int = len(new_zlib) - len(old_zlib)
    new_prefix: bytes = (
        struct.pack("<I", a_old + delta) + prefix[4:-4] + struct.pack("<I", d_old + delta)
    )
    rebuilt: bytes = (
        new_prefix + CEGP + struct.pack("<I", len(new_inflated)) + new_zlib + tail
    )
    check_inflated, _, _ = inflate(rebuilt)  # verify the surgery before it reaches disk
    assert check_inflated == new_inflated, "post-rebuild inflate mismatch -- rewrite aborted"
    return rebuilt


def encode_block(lines: list[str], header_index: int, close: int,
                 block: tuple[bytes, bytes, bytes]) -> list[str]:
    """Splice a (header, state, trailer) block back over a VST block's base64 lines in
    REAPER's own layout: the header with its STATE_LEN set to this state's length, the
    state wrapped at 128 columns, the trailer on its own line. The ``<VST ...>`` line, the
    file's indent and the closing ``>`` are kept, and the splice is decoded back before
    it is returned."""
    header, state, trailer = block
    first: str = lines[header_index + 1]
    indent: str = first[: len(first) - len(first.lstrip())]
    at: int = _state_len_at(header)
    header = header[:at] + struct.pack("<I", len(state)) + header[at + _U32:]
    enc: str = base64.b64encode(state).decode()
    body: list[str] = [
        base64.b64encode(header).decode(),
        *(enc[i:i + _B64_WRAP] for i in range(0, len(enc), _B64_WRAP)),
        base64.b64encode(trailer).decode(),
    ]
    assert decode_block(body) == (header, state, trailer), (
        "post-splice decode mismatch -- rewrite aborted"
    )
    return lines[:header_index + 1] + [indent + b for b in body] + lines[close:]
