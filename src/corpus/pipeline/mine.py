"""Aggregate opening windows by signature -- the split discovery/emission design.

The DISCOVERY signature is pitch-intervals + COARSE (power-of-2) rhythm, mined
over the full corpus: identical contours with the same gross rhythm accumulate
under one signature regardless of fine rhythm or cleanliness, so counts and
distinctiveness are robust and every composer (incl. performance-MIDI Scarlatti)
contributes. This deliberately does NOT use SIATEC: a subject states its head
once, so the head signal is cross-subject, which aggregation by signature
captures.

The EMITTED rhythm comes from the notated (on_grid) occurrences of each
signature -- the modal fine 1/32 rhythm -- so dotted figures stay faithful in
the candidate the operator hears. Falls back to the modal coarse rhythm only
when a contour has no notated exemplar.
"""
import hashlib
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from vendor.barok.diatonic.core.key import Key
from vendor.barok.diatonic.core.note import DiatonicNote
from vendor.barok.diatonic.core.pattern import DiatonicPattern

from corpus.pipeline.constants import HEAD_WINDOW_LENGTHS
from corpus.pipeline.inferred_keys import mode_name, tonic_name
from corpus.pipeline.opening import OpeningNote, PieceOpening


@dataclass(frozen=True)
class Occurrence:
    """One window occurrence, with a listenable pointer back to the source.

    Carries the source piece's inferred tonal habitat (tonic/mode) and whether
    this window used any non-diatonic pitch, so the figure's aggregate habitat
    can route the affect/mode congruence steer downstream.
    """
    piece_id: int
    source_file: str
    first_bar: int
    last_bar: int
    is_clean: bool       # head notated (all durations exact on 1/32)
    tonic: str           # inferred tonic note name, e.g. "F"
    mode: str            # "major" / "minor"
    is_chromatic: bool   # any window note non-diatonic vs the inferred key


# L022-exempt: mutable aggregator -- accumulates occurrences/rhythm during mining.
@dataclass
class MinedFigure:
    """All occurrences of one discovery signature, plus rhythm for emission.

    The habitat aggregates (mode/key distributions, chromatic fraction) are
    computed from `occurrences` on demand -- never stored -- so they cannot
    drift from the occurrence list as figures are merged across composers.
    """
    signature: str
    intervals: Tuple[int, ...]
    occurrences: List[Occurrence] = field(default_factory=list)
    clean_fine: Counter = field(default_factory=Counter)   # fine rhythm, notated occs
    coarse: Counter = field(default_factory=Counter)        # coarse rhythm, all occs

    @property
    def count(self) -> int:
        return len(self.occurrences)

    @property
    def num_pieces(self) -> int:
        return len(set(occ.piece_id for occ in self.occurrences))

    @property
    def num_clean(self) -> int:
        return sum(1 for occ in self.occurrences if occ.is_clean)

    @property
    def rhythm_is_notated(self) -> bool:
        return len(self.clean_fine) > 0

    @property
    def modal_durations(self) -> Tuple[float, ...]:
        """Fine rhythm from notated occurrences; coarse fallback if none."""
        source = self.clean_fine if self.clean_fine else self.coarse
        return source.most_common(1)[0][0]

    @property
    def mode_distribution(self) -> Counter:
        """How many occurrences sit in minor vs major sources."""
        return Counter(occ.mode for occ in self.occurrences)

    @property
    def key_distribution(self) -> Counter:
        """How many occurrences sit in each tonic key, e.g. {'Dm': 2, 'Gm': 1}."""
        return Counter(f"{occ.tonic}{'m' if occ.mode == 'minor' else ''}"
                       for occ in self.occurrences)

    @property
    def chromatic_fraction(self) -> float:
        """Fraction of occurrences that used a non-diatonic pitch (0.0 if none)."""
        if not self.occurrences:
            return 0.0
        return sum(1 for occ in self.occurrences if occ.is_chromatic) / len(self.occurrences)

    @property
    def examples(self) -> List[Occurrence]:
        """All occurrences, ordered for a reproducible audition list / YAML."""
        return sorted(self.occurrences, key=lambda occ: (occ.piece_id, occ.first_bar))

    @property
    def example(self) -> Occurrence:
        """A single listenable pointer; prefer a notated (clean) source."""
        for occ in self.occurrences:
            if occ.is_clean:
                return occ
        return self.occurrences[0]


def _signature(pattern: DiatonicPattern) -> str:
    return hashlib.sha256(str(pattern.signature()).encode()).hexdigest()[:16]


def _diatonic(window: List[OpeningNote], key: Key, durations: Tuple[float, ...]) -> List[DiatonicNote]:
    """Build diatonic notes (pitch from key; given durations) with rising offsets."""
    notes: List[DiatonicNote] = []
    offset = 0.0
    for note, duration in zip(window, durations):
        degree, accidental = key.pitch_to_scale_degree(note.midi)
        notes.append(DiatonicNote(
            scale_degree=degree, accidental=accidental,
            duration=duration, offset=offset,
        ))
        offset += duration
    return notes


def mine_openings(
    openings: List[PieceOpening],
    lengths: Tuple[int, ...] = HEAD_WINDOW_LENGTHS,
) -> Tuple[Dict[str, MinedFigure], int, int]:
    """Returns (signature -> MinedFigure, total_windows, pieces_skipped)."""
    assert len(lengths) > 0, "need at least one window length"
    table: Dict[str, MinedFigure] = {}
    total_windows: int = 0
    skipped: int = 0
    smallest: int = min(lengths)
    for opening in openings:
        if opening.key is None or len(opening.notes) < smallest:
            skipped += 1
            continue
        tonic = tonic_name(opening.key)
        mode = mode_name(opening.key)
        for length in lengths:
            if len(opening.notes) < length:
                continue
            window = opening.notes[:length]
            coarse_durations = tuple(note.coarse_duration for note in window)
            fine_durations = tuple(note.fine_duration for note in window)
            window_clean = all(note.on_grid for note in window)
            # one diatonic reduction drives both the discovery signature (pitch
            # contour + coarse rhythm) and the chromatic flag (any accidental).
            dnotes = _diatonic(window, opening.key, coarse_durations)
            pattern = DiatonicPattern.from_notes(dnotes)
            window_chromatic = any(dnote.accidental != 0 for dnote in dnotes)
            signature = _signature(pattern)
            total_windows += 1
            figure = table.get(signature)
            if figure is None:
                figure = MinedFigure(signature=signature, intervals=pattern.intervals)
                table[signature] = figure
            figure.occurrences.append(Occurrence(
                piece_id=opening.piece_id,
                source_file=opening.source_file,
                first_bar=window[0].bar,
                last_bar=window[length - 1].bar,
                is_clean=window_clean,
                tonic=tonic,
                mode=mode,
                is_chromatic=window_chromatic,
            ))
            figure.coarse[coarse_durations] += 1
            if window_clean:
                figure.clean_fine[fine_durations] += 1
    return table, total_windows, skipped
