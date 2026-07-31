"""Row value-objects the phase-0 loader emits (pure data, A008 functional core).

Every field is GIVEN (read from the file) or a load JUDGEMENT (junk_reason,
release_doubt) -- SPEC sections 3 and 8. ``number`` is always the 0-based chunk index
within the source file; the writer resolves it to a tTrack id. ``seq`` is the message's
0-based position in its chunk's FULL event stream (SPEC section 7): one index space over
tTimeSignature / tTempo / tKeySignature / tEvent, so global file order is
reconstructible and two conforming loaders store identical values.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NoteRow:
    number: int
    midi_note: int
    channel: int
    velocity: int
    onset_tick: int
    release_tick: int
    junk_reason: str | None
    release_doubt: str | None


@dataclass(frozen=True)
class TempoRow:
    number: int
    seq: int
    at_tick: int
    usec_per_quarter: int


@dataclass(frozen=True)
class TimeSigRow:
    number: int
    seq: int
    at_tick: int
    num: int
    den: int


@dataclass(frozen=True)
class KeySigRow:
    number: int
    seq: int
    at_tick: int
    key: str


@dataclass(frozen=True)
class EventRow:
    number: int
    seq: int
    at_tick: int
    kind: str
    channel: int | None
    num: int | None
    num2: int | None
    text: str | None


@dataclass(frozen=True)
class ChunkRows:
    number: int
    name: str
    junk_reason: str | None
    end_tick: int
    notes: tuple[NoteRow, ...]
    tempos: tuple[TempoRow, ...]
    time_sigs: tuple[TimeSigRow, ...]
    key_sigs: tuple[KeySigRow, ...]
    events: tuple[EventRow, ...]


@dataclass(frozen=True)
class SourceParse:
    path: str
    sha256: str
    ppq: int
    midi_format: int
    chunks: tuple[ChunkRows, ...]
