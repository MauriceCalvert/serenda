"""Structured reader for a decorated `.txt` (the device-analyser Part-1 output).

Pure `parse(text) -> DecoratedPiece`: the committed decorations are the exact bytes the model
discovery labelled, so mining reads them (no DB, no re-decorate drift). File IO lives in the
driver (A008 -- this is core). The token grammar mirrors `device_labels` (PITCH:DEG:RHY:FLAGS).
NB the `.txt` carries NO offset, so only per-voice HORIZONTAL facts are recoverable here; vertical
/ timed facts (independent suspension, beat-span) need the DB (item-3 refinement).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_PC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_PITCH = re.compile(r"^([A-G]#?)(-?\d+)$")
_HEADER = re.compile(r"# piece (\d+)\s+tonic (\S+) (\w+)\s+bars (\d+)\s+voices (\d+)")
_BAR = re.compile(r"^-- bar\s+(\d+)(?:\s+harm\s+(\S+)\|(\S+))?")
_VOICE = re.compile(r"^\s+([SATBv]\d?):\s+(.*)$")


@dataclass(frozen=True)
class Tok:
    """One decorated note: midi pitch, scale-degree token, note-value denominator (0 = unknown),
    dotted?, chord-tone?, decorator-flagged suspension?, and the raw FLAGS string. `offset` and
    `duration` (whole-note units) are populated only by the DB-structured path (db_structured); the
    offset-free `.txt` leaves them 0.0 (finding #0166)."""
    midi:      int
    deg:       str
    rhy_denom: int
    dotted:    bool
    chordtone: bool
    susp:      bool
    flags:     str
    offset:    float = 0.0
    duration:  float = 0.0


@dataclass(frozen=True)
class DecoratedPiece:
    piece_id: int
    tonic:    str
    mode:     str
    n_voices: int
    bars:     dict[int, dict[str, tuple[Tok, ...]]]     # bar -> voice-label -> notes in order
    harm:     dict[int, tuple[str, str]]                # bar -> (first-half, second-half) harm labels


def parse_token(s: str) -> Tok:
    """Parse one `PITCH:DEG:RHY:FLAGS` token (e.g. `A#4:b6:32:=P`) to a Tok (offset/duration 0)."""
    parts = s.split(":")
    assert len(parts) == 4, f"decorated token {s!r} is not PITCH:DEG:RHY:FLAGS (4 fields)"
    pitch, deg, rhy, flags = parts
    m = _PITCH.match(pitch)
    assert m, f"decorated token {s!r} has an unparseable pitch {pitch!r}"
    midi = (int(m.group(2)) + 1) * 12 + _PC.index(m.group(1))
    body = rhy.rstrip(".")
    denom = int(body) if body.isdigit() else 0            # '~0.33' / '?' fallbacks -> unknown
    return Tok(midi=midi, deg=deg, rhy_denom=denom, dotted=rhy.endswith("."),
               chordtone=flags.startswith("="), susp="s" in flags, flags=flags)


def parse(text: str) -> DecoratedPiece:
    """Parse a decorated `.txt` into its structured form (pure)."""
    head = _HEADER.search(text)
    assert head, "decorated text has no '# piece ... tonic ... bars ... voices ...' header"
    bars: dict[int, dict[str, tuple[Tok, ...]]] = {}
    harm: dict[int, tuple[str, str]] = {}
    bar = 0
    for line in text.splitlines():
        bm = _BAR.match(line)
        if bm:
            bar = int(bm.group(1))
            bars[bar] = {}
            if bm.group(2):
                harm[bar] = (bm.group(2), bm.group(3))
            continue
        vm = _VOICE.match(line)
        if vm and bar:
            bars[bar][vm.group(1)] = tuple(parse_token(t) for t in vm.group(2).split())
    return DecoratedPiece(piece_id=int(head.group(1)), tonic=head.group(2), mode=head.group(3),
                          n_voices=int(head.group(5)), bars=bars, harm=harm)
