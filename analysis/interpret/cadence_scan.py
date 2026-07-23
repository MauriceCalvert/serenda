"""Flicker-immune arrival scan for cadence detection (spec T4). Reads scale degrees
already computed upstream: home-key degree (Tier-1 ``tNoteDeco``) for the FINAL cadence,
local-key degree (T3 ``tNoteRole``) for INTERIOR cadences. The final arrival anchors on
the last-bar tonic if present (an ornamented/elided final still cadences home); interior
arrivals are strong-beat bass notes at a rhythmic ARREST (an agogically long note), where
alone a running texture reposes. Pure + deterministic.
"""
from __future__ import annotations

from dataclasses import dataclass

_STRONG = 0.75
# arrival note >= 5x the median duration = a genuine agogic repose. Calibrated on the
# corpus: at 1.5x a running 16th texture floods ~14 false "cadences"/piece; 5x isolates
# the real reposes (~1.1 interior cadences/piece, D017's "interior cadences are rare"),
# and >=8x adds nothing -- the true reposes are already caught.
_ARREST = 5.0
# the closing tonic sits within the last N bass notes. Anchoring on OFFSET order (not
# tNote.bar, which is unreliable for the multi-movement containers, #0155) makes the
# final cadence robust: every named piece then closes on a recognised cadence.
_FINAL_REGION = 8
_EPS = 1e-9


@dataclass(frozen=True)
class Note:
    voice: str | None
    midi: int
    offset: float
    duration: float
    bar: int
    home_deg: int | None
    local_deg: int | None
    beat_strength: float


@dataclass(frozen=True)
class Arrival:
    approach_deg: int | None
    arrival_deg: int | None
    soprano_deg: int | None
    bar: int
    onset: float


def bass_voice(notes: list[Note]) -> str | None:
    sums: dict = {}
    for n in notes:
        acc = sums.setdefault(n.voice, [0, 0])
        acc[0] += n.midi
        acc[1] += 1
    return min(sums, key=lambda v: sums[v][0] / sums[v][1]) if sums else None


def median_duration(notes: list[Note]) -> float:
    durs = sorted(n.duration for n in notes)
    return durs[len(durs) // 2] if durs else 0.0


def final_arrival(notes: list[Note], bass: str | None) -> Arrival | None:
    """The home-key final cadence arrival: the last tonic bass note within the closing
    region (an ornamented/elided final still cadences home), else the last bass note.
    Degrees vs the HOME key (``home_deg``); anchored on offset order, not tNote.bar."""
    bnotes = [n for n in notes if n.voice == bass]
    if not bnotes:
        return None
    tonic = [n for n in bnotes[-_FINAL_REGION:] if n.home_deg == 1]
    arr = tonic[-1] if tonic else bnotes[-1]
    i = bnotes.index(arr)
    app = bnotes[i - 1] if i >= 1 else None
    return Arrival(app.home_deg if app else None, arr.home_deg,
                   _top_deg(notes, arr.offset, home=True), arr.bar, arr.offset)


def interior_arrivals(notes: list[Note], bass: str | None, med: float,
                      final_onset: float) -> list[Arrival]:
    """Strong-beat bass arrests before the final cadence. Degrees vs the LOCAL key
    (``local_deg``) -- an interior cadence confirms the key area it lands in."""
    bnotes = [n for n in notes if n.voice == bass]
    out: list[Arrival] = []
    for i, n in enumerate(bnotes):
        if n.offset >= final_onset - _EPS:
            break
        if n.beat_strength < _STRONG or n.duration < _ARREST * med:
            continue
        app = bnotes[i - 1] if i >= 1 else None
        out.append(Arrival(app.local_deg if app else None, n.local_deg,
                           _top_deg(notes, n.offset, home=False), n.bar, n.offset))
    return out


def _top_deg(notes: list[Note], offset: float, home: bool) -> int | None:
    at = [n for n in notes if abs(n.offset - offset) < _EPS]
    if not at:
        return None
    top = max(at, key=lambda n: n.midi)
    return top.home_deg if home else top.local_deg
