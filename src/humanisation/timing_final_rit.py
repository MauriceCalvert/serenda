"""The piece-final ritardando timing model (#0207).

Split from `timing_offsets` (M008): the closing-bars deceleration is one cohesive
concern and the offsets module was at its statement cap. `timing.apply_timing` sums
this alongside the other second-offset models; it is intensity-scaled there like the
rest.
"""
import math

from humanisation.analysis import PerfNote
from humanisation.profile import TimingProfile

_SECONDS_PER_WHOLE_AT_60: float = 4.0   # a whole note = 4 quarters; at 60 bpm, 4 s


def _final_ritardando_offsets(notes: list[PerfNote], tempo_bpm: int,
                              profile: TimingProfile) -> list[float]:
    """The PIECE-FINAL ritardando: the closing bars slow to ``rubato_final_decel`` over
    the last ``rubato_final_window_whole`` whole-notes of the whole piece. Measured on
    BWV846 -- a flat body then a strong final rit (76 -> 40 bpm, ~0.53x, over the last
    ~5 bars) -- so this is ABSOLUTE (keyed to the piece's end), not per-phrase, and much
    deeper than the gentle `rubato_max_decel` breath.

    Cumulative, like the phrase rubato: each inter-onset gap inside the window is
    stretched by ``1/multiplier``, and the stretch accumulates so every later note is
    pushed further back -- a genuine deceleration, not a per-note nudge. The multiplier
    eases 1.0 -> decel by a quarter-sine across the window, so the slowing deepens toward
    the final note. Notes before the window are untouched. `apply_timing` scales the
    whole thing by intensity, so a low humanisation setting relaxes it toward the
    mechanical close."""
    if not notes:
        return []
    end: float = max(n.onset + n.duration for n in notes)
    window: float = profile.rubato_final_window_whole
    decel: float = profile.rubato_final_decel
    win_start: float = end - window
    sec_per_whole: float = _SECONDS_PER_WHOLE_AT_60 * 60.0 / tempo_bpm
    order: list[int] = sorted(range(len(notes)), key=lambda i: (notes[i].onset, i))
    offsets: list[float] = [0.0] * len(notes)
    cumulative: float = 0.0
    prev_onset: float | None = None
    for i in order:
        onset: float = notes[i].onset
        if prev_onset is not None and onset > prev_onset and window > 0.0:
            frac: float = (min(onset, end) - win_start) / window
            if frac > 0.0:
                t: float = min(1.0, frac)
                multiplier: float = 1.0 + (decel - 1.0) * math.sin(t * math.pi / 2)
                base: float = (onset - prev_onset) * sec_per_whole
                cumulative += base / multiplier - base
        offsets[i] = cumulative
        prev_onset = onset
    return offsets
