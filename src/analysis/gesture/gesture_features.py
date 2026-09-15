"""The 29-d gesture feature vector for a 2-voice piece (finding #118, D1).

Reduces a corpus_reader Piece to a melody (higher-average voice, top note per
onset) and a bass (lower voice, bottom note per onset), then stacks the frozen
per-voice tonal + rhythmic histograms, the two sequence fractions, and three
coordination features -- the exact vector the ruler was validated on
(validate_method2.py feats; the research script is deleted, read it with
`git show 0d63d788:src/corpus/research/validate_method2.py`). Returns None for a piece that is not a clean two-voice
texture (not 2 tracks, or too few notes), so a region drops it.
"""

import random
from statistics import mean

from analysis.io.corpus_reader import Row, voices
from analysis.gesture.gesture_figures import (
    Line, rhythm_histogram, sequence_fraction, tonal_histogram,
)

_MIN_MELODY_NOTES: int = 30
_MIN_BASS_NOTES: int = 20
_GAP_OCTAVE: float = 12.0
_MAX_DENSITY_RATIO: float = 3.0


def _reduce(rows: list[Row], *, top: bool) -> Line:
    """One voice as a monophonic line: the top (melody) or bottom (bass) note per
    rounded onset, in onset order (validate_method2 load_line)."""
    by_onset: dict[float, list[Row]] = {}
    for r in rows:
        by_onset.setdefault(round(r.offset, 4), []).append(r)
    pick = max if top else min
    out: Line = []
    for onset in sorted(by_onset):
        r = pick(by_onset[onset], key=lambda x: x.midi)
        out.append((onset, r.midi, r.duration, r.bar, r.beat))
    return out


def melody_bass(rows: list[Row]) -> tuple[Line, Line] | None:
    """One piece's (melody, bass) reduced lines from its note rows, or None if it is
    not a two-voice texture with enough notes in each part."""
    parts = voices(rows)
    if len(parts) != 2:
        return None
    ordered = sorted(parts.values(), key=lambda rs: mean(r.midi for r in rs))
    bass = _reduce(ordered[0], top=False)
    melody = _reduce(ordered[1], top=True)
    if len(melody) < _MIN_MELODY_NOTES or len(bass) < _MIN_BASS_NOTES:
        return None
    return melody, bass


def shuffle_line(line: Line, rng: random.Random) -> Line:
    """Keep each note's time slot (offset, bar, beat); permute the (midi, duration)
    values -- the order-scramble control that destroys contour but not the metric
    grid (validate_method2 shuffle_line)."""
    values: list[tuple[int, float]] = [(m, d) for _o, m, d, _b, _be in line]
    rng.shuffle(values)
    return [(o, values[i][0], values[i][1], b, be)
            for i, (o, _m, _d, b, be) in enumerate(line)]


def _coordination(melody: Line, bass: Line) -> list[float]:
    """The three two-voice coordination features: onset-sync fraction, mean
    registral gap (octaves), note-density ratio (validate_method2 coord)."""
    mel_on = {round(o, 4) for o, _m, _d, _b, _be in melody}
    bas_on = {round(o, 4) for o, _m, _d, _b, _be in bass}
    sync = len(mel_on & bas_on) / len(mel_on) if mel_on else 0.0
    mel_at = {round(o, 4): m for o, m, _d, _b, _be in melody}
    bas_at = {round(o, 4): m for o, m, _d, _b, _be in bass}
    gaps = [mel_at[o] - bas_at[o] for o in mel_at.keys() & bas_at.keys()]
    gap = mean(gaps) / _GAP_OCTAVE if gaps else 0.0
    density = min(len(mel_on) / len(bas_on), _MAX_DENSITY_RATIO) if bas_on else 0.0
    return [sync, gap, density]


def feature_vector(rows: list[Row], tonic: int,
                   rng: random.Random | None = None) -> list[float] | None:
    """The 29-d gesture vector for one piece's note ``rows`` (None if not a clean
    two-voice texture). ``rng`` given => contour-scrambled first (the order
    control)."""
    lines = melody_bass(rows)
    if lines is None:
        return None
    melody, bass = lines
    if rng is not None:
        melody, bass = shuffle_line(melody, rng), shuffle_line(bass, rng)
    return (tonal_histogram(melody, tonic) + tonal_histogram(bass, tonic)
            + rhythm_histogram(melody) + rhythm_histogram(bass)
            + [sequence_fraction(melody), sequence_fraction(bass)]
            + _coordination(melody, bass))
