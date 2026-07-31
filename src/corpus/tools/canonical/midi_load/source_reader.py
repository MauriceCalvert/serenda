"""The mido edge: one file -> SourceParse (A008 imperative shell of phase 0).

The header is validated by THIS module before mido sees the bytes, so a rejection is
loud and names the file (SPEC section 8 clause 9): a truncated or non-MIDI file, and any
SMPTE-division file (frame-based ticks; ``ppq`` does not exist and storing a frame rate
as ppq would silently wreck every derived position -- SPEC section 8 clause 3), fail here
with the path and the reason. ``ppq`` and ``midi_format`` are read from the header -- the
GIVEN values -- and cross-checked against mido's parse.
"""
from __future__ import annotations

import hashlib
import io

import mido

from corpus.tools.canonical.midi_load.chunk_parse import parse_chunk
from corpus.tools.canonical.midi_load.load_rows import SourceParse

_HEADER_LEN = 14                 # MThd(4) + length(4) + format(2) + ntrks(2) + division(2)
_CHUNK_HEADER = 8                # chunk id(4) + declared length(4)
_SMPTE_BIT = 0x8000              # division high bit set = SMPTE frame-based ticks


def read_source(*, path: str) -> SourceParse:
    with open(path, "rb") as handle:
        data = handle.read()
    _assert_header(path=path, data=data)
    midi_format = int.from_bytes(data[8:10], "big")
    ppq = int.from_bytes(data[12:14], "big")
    mid = mido.MidiFile(file=io.BytesIO(data))
    assert mid.ticks_per_beat == ppq, (
        f"{path}: mido reports {mid.ticks_per_beat} ticks per beat but the header "
        f"says {ppq} -- the file's header bytes and its parse disagree; inspect the "
        f"file before loading it."
    )
    declared = int.from_bytes(data[10:12], "big")
    actual = _count_chunks(data=data)
    assert declared == len(mid.tracks) == actual, (
        f"{path}: the header declares {declared} chunks, the file's chunk table "
        f"holds {actual} and the parse yielded {len(mid.tracks)}. A reader stops at "
        f"the declared count, so a chunk beyond it would be dropped in silence -- "
        f"the exact loss invariant 1 exists to forbid. Repair the file or exclude it."
    )
    chunks = tuple(parse_chunk(number=i, track=t) for i, t in enumerate(mid.tracks))
    return SourceParse(path=path, sha256=hashlib.sha256(data).hexdigest(), ppq=ppq,
                       midi_format=midi_format, chunks=chunks)


def _count_chunks(*, data: bytes) -> int:
    """Walk the chunk table by its declared lengths and count the MTrk chunks.

    A byte-scan for b'MTrk' would count those four bytes wherever they fall inside
    note or text data; only the positional walk is exact. Stops at the first chunk
    whose declared length runs past the file, so a truncated tail is not counted as
    a chunk that exists.
    """
    offset, chunks = _HEADER_LEN, 0
    while offset + _CHUNK_HEADER <= len(data):
        length = int.from_bytes(data[offset + 4:offset + _CHUNK_HEADER], "big")
        if offset + _CHUNK_HEADER + length > len(data):
            break
        chunks += int(data[offset:offset + 4] == b"MTrk")
        offset += _CHUNK_HEADER + length
    return chunks


def _assert_header(*, path: str, data: bytes) -> None:
    assert len(data) >= _HEADER_LEN, (
        f"{path}: {len(data)} bytes is shorter than a MIDI header -- the file is "
        f"truncated or not MIDI; it is NOT loaded (SPEC section 8 clause 9, never silently skipped)."
    )
    assert data[:4] == b"MThd", (
        f"{path}: does not start with MThd -- not a Standard MIDI File; not loaded."
    )
    midi_format = int.from_bytes(data[8:10], "big")
    assert midi_format in (0, 1, 2), (
        f"{path}: header declares format {midi_format}; SMF defines 0/1/2 only -- "
        f"the file is corrupt; not loaded."
    )
    division = int.from_bytes(data[12:14], "big")
    assert not division & _SMPTE_BIT, (
        f"{path}: SMPTE time division (0x{division:04x}) is rejected loudly (SPEC section 8 clause 3): "
        f"its ticks are frame-based and ppq does not exist for it. Convert the file "
        f"to PPQ division before loading, or exclude it from the corpus."
    )
    assert division > 0, (
        f"{path}: header declares 0 ticks per quarter -- corrupt; not loaded."
    )
