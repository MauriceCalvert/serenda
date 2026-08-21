r"""The byte-level codec for a Sforzando VST state chunk inside a REAPER ``.rpp``.

This is the low-level half of :mod:`publisher.rpp_sforzando`: locating VST blocks,
decoding their base64 state, inflating the ``CEGP`` container to its XML, and
rebuilding that container around a rewritten payload with corrected length fields.
The public surgeon (``repoint_file``) lives in ``rpp_sforzando``; keep this module
free of policy so the frame arithmetic is testable and small.

Chunk frame (little-endian), after the standalone VST-magic line:
    [u32 A][u32 nProgram][u32 curProgram][u32 D] "CEGP" [u32 inflated_len] <zlib> <tail>
    D = size of the CEGP container = 4("CEGP") + 4(inflated_len) + len(zlib)
    A = D + 8   (the two 4-byte program fields between A and D)
Only A, D and inflated_len scale with the payload; every other byte is preserved.
"""
import base64
import re
import struct
import zlib

CEGP: bytes = b"CEGP"
_ZLIB_HEADER_LEN: int = 8  # "CEGP"(4) + u32 inflated_len(4) precede the zlib stream
_ZLIB_LEVEL: int = 9
_B64_WRAP: int = 128  # REAPER wraps chunk base64 at 128 columns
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


def decode_state(b64_lines: list[str]) -> bytes:
    """The plugin state chunk: base64 of every line AFTER the standalone VST-magic
    line0, concatenated. Each line is a whole number of base64 quanta, so the
    concatenation decodes cleanly."""
    return b"".join(base64.b64decode(s) for s in b64_lines[1:])


def inflate(chunk: bytes) -> tuple[bytes, int, bytes]:
    """Locate the ``CEGP`` container and inflate its payload. Returns
    (inflated_xml, cegp_offset, tail_bytes); tail is whatever trails the zlib stream
    (preserved verbatim on rebuild). Located by offset from ``CEGP`` so it is
    agnostic to the zlib header byte (compression level)."""
    cegp: int = chunk.find(CEGP)
    assert cegp >= _ZLIB_HEADER_LEN, "no CEGP container, or no room for its frame header"
    assert chunk.count(CEGP) == 1, "expected exactly one CEGP container in the state"
    obj = zlib.decompressobj()
    inflated: bytes = obj.decompress(chunk[cegp + _ZLIB_HEADER_LEN:]) + obj.flush()
    return inflated, cegp, obj.unused_data


def rebuild_state(chunk: bytes, new_inflated: bytes) -> bytes:
    """Rebuild the state chunk around a rewritten inflated payload, adjusting only
    the A, D and inflated_len length fields by the exact delta and preserving every
    other byte. Asserts the frame invariants it understands and refuses otherwise."""
    _, cegp, tail = inflate(chunk)
    old_zlib: bytes = chunk[cegp + _ZLIB_HEADER_LEN: len(chunk) - len(tail)]
    prefix: bytes = chunk[:cegp]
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


def encode_block(lines: list[str], header: int, close: int, chunk: bytes) -> list[str]:
    """Splice a rebuilt state ``chunk`` back into the VST block, preserving the
    ``<VST ...>`` header line, the standalone magic line0, the file's indent, and the
    closing ``>``. The chunk base64 is re-wrapped at REAPER's 128 columns."""
    magic_line: str = lines[header + 1]
    indent: str = magic_line[: len(magic_line) - len(magic_line.lstrip())]
    enc: str = base64.b64encode(chunk).decode()
    wrapped: list[str] = [indent + enc[i:i + _B64_WRAP] for i in range(0, len(enc), _B64_WRAP)]
    return lines[:header + 2] + wrapped + lines[close:]
