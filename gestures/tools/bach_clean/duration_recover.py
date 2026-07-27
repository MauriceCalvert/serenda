"""Pure score-duration recovery from onsets + gate times (requantisation spec D8).

``rawDuration`` is a MIDI gate time -- how long the key was held -- not a notated duration
(spec S3.6). The score's duration of a note in a continuous voice IS its inter-onset
interval, measured on the trusted onset axis; the gate's only job is to reveal whether a
rest follows. Four branches:

  fill  the note occupies its whole span      -> Duration = IOI          (nothing guessed)
  rest  the gate falls clearly short          -> nearest notated to gate+delta, capped at IOI
  F1    final sonority (piece's last onset)   -> nearest notated to the RAW gate, no delta
  F2    voice drops out before the end        -> rest rule, capped at piece_end - onset

``delta`` is the file's articulation constant: the modal ``(IOI - gate)`` over consecutive
same-voice pairs. F1 takes no delta because sequencers do not gate the final note -- nothing
follows it, so no note-off gap is needed (measured: gate/(piece_end-onset) is 1.0000 at every
percentile p05..p95 for those notes).

A note is DOUBTFUL when its recovery is a guess that does not check out: the leftover does
not notate as a rest, or no notated value fits under the cap. `fill` is never doubtful --
it is measured, not inferred. Standard library only; no project imports beyond `rational`.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass

from tools.bach_clean import rational

_GAP = 1e-9         # onsets closer than this are the same instant (a chord)


@dataclass(frozen=True)  # L022-exempt: value object, built once, never field-mutated
class Recovered:
    duration: float
    doubt: bool
    branch: str


def articulation_delta(voices: list[list[tuple[float, float]]]) -> float:
    """The file's modal ``(IOI - gate)``. 0.0 when a piece has no consecutive pair at all."""
    gaps: collections.Counter = collections.Counter()
    for seq in voices:
        for (onset, gate), (nxt, _) in zip(seq, seq[1:]):
            if nxt - onset > _GAP:
                gaps[round(nxt - onset - gate, 8)] += 1
    return gaps.most_common(1)[0][0] if gaps else 0.0


def recover_piece(voices: list[list[tuple[float, float]]],
                  eps: float) -> list[list[Recovered]]:
    """One ``Recovered`` per note, per voice. ``voices`` hold ``(onset, gate)`` sorted."""
    assert all(seq for seq in voices), "empty voice sequence -- filter before recovering"
    delta = articulation_delta(voices)
    end_onset = max(seq[-1][0] for seq in voices)
    piece_end = max(onset + gate for seq in voices for onset, gate in seq)
    return [[_note(seq[i], nxt, delta, end_onset, piece_end, eps)
             for i, nxt in enumerate(_next_onsets(seq))] for seq in voices]


def _next_onsets(seq: list[tuple[float, float]]) -> list[float | None]:
    """The next STRICTLY LATER onset for each index, or None at the end of the voice.

    Computed in one backward sweep. Scanning forward per note instead is quadratic, which on
    a 6,000-note voice is the difference between milliseconds and minutes. Chord tones share
    an onset, so they all inherit the same next -- which is why the test is `> _GAP` rather
    than simply taking the following element.
    """
    out: list[float | None] = [None] * len(seq)
    for i in range(len(seq) - 2, -1, -1):
        out[i] = seq[i + 1][0] if seq[i + 1][0] - seq[i][0] > _GAP else out[i + 1]
    return out


def _note(note: tuple[float, float], nxt: float | None, delta: float, end_onset: float,
          piece_end: float, eps: float) -> Recovered:
    onset, gate = note
    if nxt is None:
        return _final(onset, gate, delta, end_onset, piece_end, eps)
    ioi = nxt - onset
    if ioi - gate <= delta + eps:
        return Recovered(ioi, False, "fill")              # measured from onsets, not inferred
    return _capped(gate + delta, ioi, eps, "rest")


def _final(onset: float, gate: float, delta: float, end_onset: float, piece_end: float,
           eps: float) -> Recovered:
    if abs(onset - end_onset) <= _GAP:                    # F1: un-gated final sonority
        value = rational.nearest_notated(gate)
        # confident while the raw value is already within the file's own articulation
        # constant of a notated value; beyond that we are guessing at an unwitnessed release.
        return Recovered(value, abs(value - gate) > max(delta, eps) + eps, "F1")
    return _capped(gate + delta, max(piece_end - onset, gate), eps, "F2")


def _capped(want: float, cap: float, eps: float, branch: str) -> Recovered:
    """Nearest notated value to ``want`` that fits under ``cap``; doubtful unless the leftover
    itself notates as a rest. Falling back to ``cap`` keeps `Duration <= IOI` inviolable."""
    value = rational.nearest_notated_capped(want, cap, eps)
    if value is None:
        return Recovered(cap, True, branch)
    leftover = cap - value
    if leftover <= eps:
        return Recovered(value, False, branch)            # fills the span; no rest to notate
    return Recovered(value, not rational.is_notated(leftover, eps), branch)
