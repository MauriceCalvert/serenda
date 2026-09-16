"""Minimal SMF (type 1) writer. Whole note = 1920 ticks (PPQ 480)."""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from pitch_model import Note

PPQ = 480
WHOLE = 4 * PPQ


def _vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append(0x80 | (n & 0x7F))
        n >>= 7
    return bytes(reversed(out))


def _track(events: List[Tuple[int, bytes]]) -> bytes:
    events.sort(key=lambda e: e[0])
    data = b""
    t = 0
    for tick, msg in events:
        data += _vlq(tick - t) + msg
        t = tick
    data += _vlq(0) + b"\xff\x2f\x00"
    return b"MTrk" + len(data).to_bytes(4, "big") + data


def write_midi(path: str, notes: Sequence[Note], n_voices: int,
               num: int, den: int, bpm: int = 84, program: int = 6) -> None:
    tracks: List[bytes] = []
    tempo = int(60_000_000 / bpm)
    meta: List[Tuple[int, bytes]] = [
        (0, b"\xff\x51\x03" + tempo.to_bytes(3, "big")),
        (0, bytes([0xFF, 0x58, 0x04, num, {1: 0, 2: 1, 4: 2, 8: 3}[den], 24, 8])),
    ]
    tracks.append(_track(meta))
    by_voice: Dict[int, List[Note]] = {v: [] for v in range(n_voices)}
    for n in notes:
        by_voice[n.voice].append(n)
    for v in range(n_voices):
        ev: List[Tuple[int, bytes]] = [(0, bytes([0xC0 | v, program]))]
        for n in by_voice[v]:
            on = int(Fraction(WHOLE) * n.on)
            off = int(Fraction(WHOLE) * n.off)
            assert Fraction(WHOLE) * n.on == on and Fraction(WHOLE) * n.off == off, n
            ev.append((on, bytes([0x90 | v, n.sp.midi, 80])))
            ev.append((off, bytes([0x80 | v, n.sp.midi, 0])))
        tracks.append(_track(ev))
    header = b"MThd" + (6).to_bytes(4, "big") + (1).to_bytes(2, "big") \
        + (len(tracks)).to_bytes(2, "big") + PPQ.to_bytes(2, "big")
    with open(path, "wb") as f:
        f.write(header + b"".join(tracks))
