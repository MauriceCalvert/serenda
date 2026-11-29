"""Harmonic-sequence detection for the DETECT device pass (item 3).

Named by the baroque convention: a descending-fifths circle (root up a 4th, step +3), a
descending step (-1) or third (-2) are `D.sequence.down`; their inverses are
`D.sequence.up`. Best-effort over scale-degree labels; the P/R gate judges it. Pure.

The SEARCH is `detect_seq_runs.sequence_runs`, which keeps each run whole and takes its
floor as a parameter; this module holds the DETECT pass's floor and the flat bar list the
discovery schema wants, so one walk serves both the pass and the measurement that looks
below the floor (`tools/research/mine_sequence_spans.py`, campaign item 5).
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.detect_seq_runs import DEGREE_SEMI, sequence_runs

# The DETECT pass's floor: two bars of constant root motion is a progression, three is the
# least that states a pattern and repeats it.
SEQ_MIN_BARS: int = 3

__all__ = ["DEGREE_SEMI", "SEQ_MIN_BARS", "sequence_devices"]


def sequence_devices(piece: DecoratedPiece, body: list) -> dict:
    """{'D.sequence.down': [bars], 'D.sequence.up': [bars]} for the sequence runs in the piece."""
    runs = sequence_runs(piece, body, min_bars=SEQ_MIN_BARS)
    return {name: [bar for first, length, _step in runs[name]
                   for bar in range(first, first + length)]
            for name in runs}
