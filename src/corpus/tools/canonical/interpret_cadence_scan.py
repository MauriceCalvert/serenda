"""Flicker-immune arrival scan for cadence detection (Tier 2, T4). Pure + deterministic.

Ported from the retired `analysis/interpret/cadence_scan.py`, re-keyed voice -> STREAM and
reading `DecoNote` plus the T3 local degree, so it no longer needs a row type of its own: the
old `Note` dataclass existed to carry the join of tNote + tNoteDeco + tNoteRole, and
`decorate_read.DecoNote` already carries all of it but the local degree, which arrives as a
side map.

Works from scale degrees computed upstream: the HOME-key degree (Tier-1 `tNoteDeco.degree`) for
the final cadence, the LOCAL-key degree (T3 `tNoteRole.local_degree`) for interior ones. The
final arrival anchors on the last tonic bass note in the closing region (an ornamented or elided
final still cadences home); interior arrivals are strong-beat bass notes at a rhythmic ARREST
(an agogically long note), where alone a running texture reposes.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_read import DecoNote

_STRONG = 0.75
# arrival note >= 5x the median duration = a genuine agogic repose. Calibrated on the corpus:
# at 1.5x a running 16th texture floods ~14 false "cadences"/movement; 5x isolates the real
# reposes (~1.1 interior cadences/movement, D017's "interior cadences are rare"), and >=8x adds
# nothing -- the true reposes are already caught.
_ARREST = 5.0
# the closing tonic sits within the last N bass notes. Anchoring on OFFSET order rather than on
# the bar makes the final cadence robust for a movement whose bars are absent.
_FINAL_REGION = 8
_EPS = 1e-9


@dataclass(frozen=True)
class Arrival:
    approach_deg: int | None
    arrival_deg: int | None
    soprano_deg: int | None
    bar: int | None
    onset: float


def median_duration(notes: list[DecoNote]) -> float:
    """Median sounding length, over the notes whose length the corpus does not doubt.

    The arrest test compares one note's length against this median, so a median computed from
    inter-onset truncations would be pulled short and would let ordinary notes read as reposes.
    Falls back to every note only when the movement has no undoubted length at all.
    """
    trusted = sorted(n.duration for n in notes if n.duration_doubt == 0)
    durs = trusted or sorted(n.duration for n in notes)
    return durs[len(durs) // 2] if durs else 0.0


def final_arrival(notes: list[DecoNote], bass: str | None) -> Arrival | None:
    """The home-key final cadence arrival: the last tonic bass note within the closing region,
    else the last bass note. Degrees vs the HOME key; anchored on offset order."""
    bnotes = [n for n in notes if n.actuator == bass]
    if not bnotes:
        return None
    tonic = [n for n in bnotes[-_FINAL_REGION:] if n.degree == 1]
    arrival = tonic[-1] if tonic else bnotes[-1]
    i = bnotes.index(arrival)
    approach = bnotes[i - 1] if i >= 1 else None
    return Arrival(approach.degree if approach else None, arrival.degree,
                   _top_degree(notes, arrival.offset, None), arrival.bar, arrival.offset)


def interior_arrivals(notes: list[DecoNote], bass: str | None, med: float,
                      final_onset: float,
                      local: dict[int, int | None]) -> list[Arrival]:
    """Strong-beat bass arrests before the final cadence. Degrees vs the LOCAL key -- an
    interior cadence confirms the key area it lands in.

    A note with no `beat_strength` (its movement's metre refused) can never be a strong-beat
    arrival, so a metre-less movement yields no interior cadences rather than arbitrary ones.
    """
    bnotes = [n for n in notes if n.actuator == bass]
    out: list[Arrival] = []
    for i, n in enumerate(bnotes):
        if n.offset >= final_onset - _EPS:
            break
        if n.beat_strength is None or n.beat_strength < _STRONG:
            continue
        if n.duration_doubt == 1 or n.duration < _ARREST * med:
            continue
        approach = bnotes[i - 1] if i >= 1 else None
        out.append(Arrival(local.get(approach.note_id) if approach else None,
                           local.get(n.note_id),
                           _top_degree(notes, n.offset, local), n.bar, n.offset))
    return out


def _top_degree(notes: list[DecoNote], offset: float,
                local: dict[int, int | None] | None) -> int | None:
    """The scale degree of the highest note sounding at ``offset`` -- home-key when ``local``
    is None, otherwise the local-key degree from the T3 map."""
    at = [n for n in notes if abs(n.offset - offset) < _EPS]
    if not at:
        return None
    top = max(at, key=lambda n: n.midi)
    return top.degree if local is None else local.get(top.note_id)
