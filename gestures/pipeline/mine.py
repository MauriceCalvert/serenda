"""Aggregate anchored opening windows across a corpus by signature.

The unit of frequency is one opening window per (piece, length). Identical
windows across pieces accumulate under one DiatonicPattern.signature() -- the
shared keyspace also used for the baseline, so Bach and baseline counts are
directly comparable. This deliberately does NOT use SIATEC: SIATEC finds
repeats *within* one sequence, but a subject states its head once; the head
signal is cross-subject, which is exactly what aggregation by signature
captures.

Openings arrive from fastload on the 1/32 grid (binary + dotted, triplet-free);
by default only notated, triplet-free heads are mined.
"""
import hashlib
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from source.diatonic.core.note import DiatonicNote
from source.diatonic.core.pattern import DiatonicPattern

from pipeline.constants import HEAD_WINDOW_LENGTHS
from pipeline.fastload import PieceOpening


@dataclass
class Occurrence:
    """One window occurrence, with a listenable pointer back to the source."""
    piece_id: int
    source_file: str
    first_bar: int
    last_bar: int


@dataclass
class MinedFigure:
    """All occurrences of one signature, plus what's needed to render it."""
    signature: str
    intervals: Tuple[int, ...]
    occurrences: List[Occurrence] = field(default_factory=list)
    duration_tuples: Counter = field(default_factory=Counter)

    @property
    def count(self) -> int:
        return len(self.occurrences)

    @property
    def num_pieces(self) -> int:
        return len(set(occ.piece_id for occ in self.occurrences))

    @property
    def modal_durations(self) -> Tuple[float, ...]:
        """The most common absolute rhythm among occurrences (signatures are
        augmentation-invariant, so the absolute rhythm must come from data)."""
        return self.duration_tuples.most_common(1)[0][0]

    @property
    def example(self) -> Occurrence:
        return self.occurrences[0]


def _signature(pattern: DiatonicPattern) -> str:
    return hashlib.sha256(str(pattern.signature()).encode()).hexdigest()[:16]


def _to_diatonic(opening: PieceOpening) -> List[DiatonicNote]:
    """Opening notes -> diatonic notes. opening.key must be present."""
    key = opening.key
    assert key is not None, "caller must check key is not None"
    result: List[DiatonicNote] = []
    for note in opening.notes:
        degree, accidental = key.pitch_to_scale_degree(note.midi)
        result.append(DiatonicNote(
            scale_degree=degree,
            accidental=accidental,
            duration=note.duration,
            offset=note.offset,
        ))
    return result


def mine_openings(
    openings: List[PieceOpening],
    lengths: Tuple[int, ...] = HEAD_WINDOW_LENGTHS,
) -> Tuple[Dict[str, MinedFigure], int, int]:
    """Returns (signature -> MinedFigure, total_windows, pieces_skipped).

    total_windows is the denominator for per-1k frequency. pieces_skipped
    counts pieces with no inferred key or too few opening notes.
    """
    assert len(lengths) > 0, "need at least one window length"
    table: Dict[str, MinedFigure] = {}
    total_windows: int = 0
    skipped: int = 0
    smallest: int = min(lengths)
    for opening in openings:
        if opening.key is None or len(opening.notes) < smallest:
            skipped += 1
            continue
        diatonic = _to_diatonic(opening)
        for length in lengths:
            if len(diatonic) < length:
                continue
            pattern = DiatonicPattern.from_notes(diatonic[:length])
            signature = _signature(pattern)
            total_windows += 1
            figure = table.get(signature)
            if figure is None:
                figure = MinedFigure(signature=signature, intervals=pattern.intervals)
                table[signature] = figure
            figure.occurrences.append(Occurrence(
                piece_id=opening.piece_id,
                source_file=opening.source_file,
                first_bar=opening.notes[0].bar,
                last_bar=opening.notes[length - 1].bar,
            ))
            figure.duration_tuples[pattern.durations] += 1
    return table, total_windows, skipped
