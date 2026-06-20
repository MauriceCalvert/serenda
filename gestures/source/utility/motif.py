from typing import Iterable
from math import isclose
from source.datalayer.note import Note
from source.utility.constants import (
    MIDI_REST, MIDI_PIECE_CHANGE, MIDI_LOWEST, MIDI_HIGHEST, QUANTEPSILON
)

def is_motif(notes: list[Note]) -> bool:
    """
    Decide whether a contiguous sequence of Notes qualifies as a (strict) motif.
    Formalized intrinsic criteria (piece-external recurrence is intentionally excluded):
    1) Cardinality: 3 ≤ N ≤ 9
    2) Total duration (in whole notes ≈ bars in 4/4): 0.5 ≤ T ≤ 2.0
    3) All notes are pitched tones (no rests, no piece-change sentinels) and within MIDI range
    4) Rhythmic identity: at least two distinct durations (tolerance = QUANTEPSILON)
    5) Melodic non-monotonicity: interval list contains at least one positive and one negative value
       (zeros allowed but not sufficient). This enforces a direction change for N ≥ 3.
    Assumptions:
    - Note.Duration/Offset are expressed in whole notes (as per Note docstring).
    - This function only checks intrinsic, local properties; verification of reoccurrence or
      transformability elsewhere in the piece must be done by higher-level analysis.
    Returns:
        True if all strict intrinsic criteria are met, else False.
    """
    # ---- Basic structural checks
    if not isinstance(notes, list):
        return False
    n: int = len(notes)
    if n < 3 or n > 9:
        return False
    # ---- Validate notes and accumulate total duration
    total_duration: float = 0.0
    durations: list[float] = []
    pitches: list[int] = []
    for idx, note in enumerate(notes):
        assert isinstance(note, Note), f"{note} is not Note"
        midi = note.midiNote
        if midi in (MIDI_REST, MIDI_PIECE_CHANGE):
            return False
        assert (MIDI_LOWEST <= midi <= MIDI_HIGHEST), f"{MIDI_LOWEST} <= {midi} <= {MIDI_HIGHEST} !"
        dur = note.Duration
        total_duration += dur
        durations.append(dur)
        pitches.append(midi)
    # ---- Duration window (½ to 2 whole notes)
    if total_duration < 0.5 - QUANTEPSILON or total_duration > 2.0 + QUANTEPSILON:
        return False
    # ---- Rhythmic identity: at least two distinct durations (with tolerance)

    def _distinct_count(vals: Iterable[float], tol: float) -> int:
        uniq: list[float] = []
        for v in vals:
            if not any(isclose(v, u, rel_tol=0.0, abs_tol=tol) for u in uniq):
                uniq.append(v)
        return len(uniq)
    if _distinct_count(durations, QUANTEPSILON) < 2:
        return False
    # ---- Melodic non-monotonicity: require both ascending and descending motion somewhere
    # Compute semitone intervals (allow zeros but they do not count toward non-monotonicity)
    intervals: list[int] = [pitches[i + 1] - pitches[i] for i in range(n - 1)]
    if all(iv == 0 for iv in intervals):
        return False  # trivial monotone repetition
    has_up: bool = any(iv > 0 for iv in intervals)
    has_down: bool = any(iv < 0 for iv in intervals)
    if not (has_up and has_down):
        return False  # purely monotone (all up or all down, possibly with repeats)
    # Passed all intrinsic, strict checks
    return True
