"""Voice-interaction measures for the single-piece digest.

Three things that are countable without knowing the form, and that between them
characterise a two-or-more-stream texture:

  crossings -- how often a stream sings above one that normally sits over it;
  doubling  -- runs where two streams attack together at the unison or octave, which
               is how a contrapuntal texture COLLAPSES (BWV 855 uses exactly two such
               bars, at its two structural seams, as its only punctuation);
  dovetail  -- attacks landing while another stream sustains, and notes sustaining
               across another stream's attack. This is the same measure the
               countersubject solver maximises (`countersubject_rhythm_life`), so a
               mined value here is directly comparable with a generated one.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.io.corpus_reader import Row, voices

_OCTAVE = 12
MIN_DOUBLE_RUN = 4      # consecutive doubled attacks before a run is worth reporting


@dataclass(frozen=True)
class DoubleRun:
    start_bar: int
    start_offset: float
    slots: int          # consecutive doubled attacks
    semitones: int      # 0 = unison, 12 = octave, 24 = double octave


def _by_onset(rows: list[Row]) -> list[tuple[float, list[Row]]]:
    grouped: dict[float, list[Row]] = {}
    for r in rows:
        grouped.setdefault(round(r.offset, 6), []).append(r)
    return sorted(grouped.items())


def _register_order(rows: list[Row]) -> dict[str, float]:
    """Each stream's mean pitch -- its nominal place in the texture."""
    return {track: sum(r.midi for r in line) / len(line)
            for track, line in voices(rows).items()}


def crossings(rows: list[Row]) -> list[tuple[int, str, str]]:
    """(bar, stream that went above, stream it crossed) per crossed simultaneity.
    A stream is 'above' another when its mean pitch is higher over the whole piece,
    so a crossing is measured against the texture's own norm, not a naming
    convention."""
    mean = _register_order(rows)
    out: list[tuple[int, str, str]] = []
    for _offset, sounding in _by_onset(rows):
        for hi in sounding:
            out += [(hi.bar, lo.track, hi.track) for lo in sounding
                    if mean[lo.track] > mean[hi.track] and lo.midi < hi.midi]
    return out


def doubling(rows: list[Row], *, min_run: int = MIN_DOUBLE_RUN) -> list[DoubleRun]:
    """Runs of consecutive simultaneities where exactly two streams attack together
    at a unison or octave. Short incidental doublings are filtered by `min_run`; what
    survives is a deliberate textural collapse."""
    runs: list[DoubleRun] = []
    run: list[tuple[float, int, int]] = []
    for offset, sounding in _by_onset(rows) + [(0.0, [])]:
        gap = abs(sounding[0].midi - sounding[1].midi) if len(sounding) == 2 else -1
        doubled = len(sounding) == 2 and gap % _OCTAVE == 0
        if doubled and (not run or run[-1][2] == gap):
            run.append((offset, sounding[0].bar, gap))
            continue
        if len(run) >= min_run:
            runs.append(DoubleRun(start_bar=run[0][1], start_offset=run[0][0],
                                  slots=len(run), semitones=run[0][2]))
        run = [(offset, sounding[0].bar, gap)] if doubled else []
    return runs


def dovetail(rows: list[Row]) -> int:
    """Interlock events: one stream attacking while another sustains, plus one
    sustaining across another's attack. Counted over every ordered stream pair, so
    the figure is comparable across pieces of the same stream count."""
    lines = voices(rows)
    total = 0
    for track, line in lines.items():
        held = [(r.offset, r.offset + r.duration) for r in line if r.duration > 0]
        onsets = {round(r.offset, 6) for r in line}
        for other, peer in lines.items():
            if other == track:
                continue
            total += sum(1 for r in peer
                         if any(lo < r.offset < hi for lo, hi in held))
            total += sum(1 for o in sorted(onsets)
                         if any(r.offset < o < r.offset + r.duration for r in peer))
    return total
