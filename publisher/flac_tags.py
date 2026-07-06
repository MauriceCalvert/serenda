"""Write (and read) FLAC Vorbis-comment metadata in pure Python -- no encoder,
no external tool.

FluidSynth's libsndfile FLAC already carries a STREAMINFO block and a
vendor-only VORBIS_COMMENT block; ``write_vorbis_comments`` replaces the comment
block with one carrying the publisher's tags, keeping STREAMINFO, the vendor
string, and the audio frames byte-for-byte. FLAC metadata block HEADERS are
big-endian; the Vorbis comment BODY is little-endian (Vorbis spec). Defensive:
a non-FLAC input throws, never corrupts.
"""

import struct
from pathlib import Path

_FLAC_MARKER: bytes = b"fLaC"
_VORBIS_COMMENT_TYPE: int = 4
_LAST_BLOCK_FLAG: int = 0x80
_TYPE_MASK: int = 0x7F


def _parse_blocks(data: bytes) -> tuple[list[tuple[int, bytes]], int]:
    """Return the metadata blocks as ``(type, body)`` and the audio-frame offset."""
    assert data[:4] == _FLAC_MARKER, "not a FLAC stream (missing 'fLaC' marker)"
    off: int = 4
    blocks: list[tuple[int, bytes]] = []
    while True:
        header: int = data[off]
        length: int = int.from_bytes(data[off + 1:off + 4], "big")
        body: bytes = data[off + 4:off + 4 + length]
        assert len(body) == length, "truncated FLAC metadata block"
        blocks.append((header & _TYPE_MASK, body))
        off += 4 + length
        if header & _LAST_BLOCK_FLAG:
            return blocks, off


def _block_header(block_type: int, is_last: bool, length: int) -> bytes:
    flag: int = _LAST_BLOCK_FLAG if is_last else 0
    return bytes([flag | (block_type & _TYPE_MASK)]) + length.to_bytes(3, "big")


def _vendor_of(body: bytes) -> bytes:
    vlen: int = struct.unpack_from("<I", body, 0)[0]
    return body[4:4 + vlen]


def _encode_comment_block(vendor: bytes, comments: list[bytes]) -> bytes:
    out: bytearray = bytearray()
    out += struct.pack("<I", len(vendor)) + vendor
    out += struct.pack("<I", len(comments))
    for comment in comments:
        out += struct.pack("<I", len(comment)) + comment
    return bytes(out)


def write_vorbis_comments(path: Path, tags: dict[str, str]) -> None:
    """Replace ``path``'s Vorbis comments with ``tags`` (FIELD -> value)."""
    data: bytes = path.read_bytes()
    blocks, audio_off = _parse_blocks(data)
    audio: bytes = data[audio_off:]

    vendor: bytes = b"Serenda publisher"
    kept: list[tuple[int, bytes]] = []
    for block_type, body in blocks:
        if block_type == _VORBIS_COMMENT_TYPE:
            vendor = _vendor_of(body)          # preserve the encoder's vendor
            continue
        kept.append((block_type, body))

    comments: list[bytes] = [f"{k}={v}".encode("utf-8") for k, v in tags.items()]
    comment_block: bytes = _encode_comment_block(vendor, comments)

    out: bytearray = bytearray(_FLAC_MARKER)
    for block_type, body in kept:
        out += _block_header(block_type, is_last=False, length=len(body)) + body
    out += _block_header(_VORBIS_COMMENT_TYPE, is_last=True, length=len(comment_block))
    out += comment_block
    out += audio
    path.write_bytes(bytes(out))


def read_vorbis_comments(path: Path) -> dict[str, str]:
    """Read ``path``'s Vorbis comments back into a FIELD -> value dict."""
    blocks, _ = _parse_blocks(path.read_bytes())
    for block_type, body in blocks:
        if block_type != _VORBIS_COMMENT_TYPE:
            continue
        off: int = 4 + struct.unpack_from("<I", body, 0)[0]        # skip vendor
        count: int = struct.unpack_from("<I", body, off)[0]
        off += 4
        tags: dict[str, str] = {}
        for _ in range(count):
            clen: int = struct.unpack_from("<I", body, off)[0]
            off += 4
            key, _, value = body[off:off + clen].decode("utf-8").partition("=")
            tags[key] = value
            off += clen
        return tags
    return {}
