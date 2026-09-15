"""Key-signature inference (Krumhansl-Schmuckler tonal profiles + cadence weighting).

Moved here from src/vendor/barok/utility/inferkeysignature.py (operator 2026-07-15) so
the key finder is a shared FOUNDATION utility -- analysis, gestures, and generation
infer key the same way, from one home. Pure algorithm: numpy + duration-weighted pitch
profiles, with no data-layer coupling. Feed it notes as (midi, duration) pairs
(`infer_key`) or any objects exposing `.midiNote` / `.Duration`
(`InferKeySignature.find_key_signature`).

The tonal profiles emphasise tonic/dominant harmony; the whole-piece key is the
duration-weighted, cadence-weighted vote across overlapping spans. This is far more
robust than "the final bass note is the tonic", which a stray inversion or a coda
flourish (or an out-of-range marker note) can defeat.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT, PITCH_CLASS_NAMES_MIXED

# Duration-weighted tonal profiles (index 0 = tonic), classical tonic/dominant emphasis.
_MAJOR_PROFILE: tuple[float, ...] = (7.0, 2.0, 3.5, 2.0, 5.0, 4.0, 2.0, 5.5, 2.0, 4.0, 2.0, 3.0)
_MINOR_PROFILE: tuple[float, ...] = (6.5, 2.5, 3.0, 5.0, 2.0, 3.5, 2.0, 4.5, 3.5, 3.0, 3.5, 3.0)
# The finder scans its roots in its own spelling, common.constants.PITCH_CLASS_NAMES_MIXED;
# common.constants.KEY_PC maps every spelling it can emit back to a pitch class, so a consumer
# can respell to its own convention -- analysis uses the internal sharp default.
# Sharp <-> flat for each black key, both ways: the pairing the sharp and flat tables state.
_ENHARMONIC: dict[str, str] = {
    **{s: f for s, f in zip(PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT) if s != f},
    **{f: s for s, f in zip(PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT) if s != f},
}
_SEGMENT_LEN = 16    # target span length (in whole-note-duration units)
_OVERLAP = 4         # span overlap


class InferKeySignature:
    """Whole-piece key inference by duration-weighted tonal-profile correlation, voted
    across overlapping spans with a bias toward the final (cadential) span."""

    def find_key_signature(self, notes: list) -> tuple[str, str]:
        """(key_name, mode) for the piece. `notes` = objects with `.midiNote`/`.Duration`."""
        assert notes, "find_key_signature: no notes to infer a key from"
        spans = self._segment(notes)
        span_keys = [self._analyse(span) for span in spans]
        return self._aggregate(span_keys)

    def _segment(self, notes: list) -> list[list]:
        """Split into overlapping spans of ~equal total duration (whole-piece if short)."""
        spans: list[list] = []
        current: list = []
        dur = 0.0
        for i, note in enumerate(notes):
            current.append(note)
            dur += note.Duration
            if dur >= _SEGMENT_LEN:
                spans.append(current)
                current = notes[max(0, i - _OVERLAP + 1):i + 1]
                dur = sum(n.Duration for n in current)
        if current:
            spans.append(current)
        return spans

    def _analyse(self, notes: list) -> tuple[str, str]:
        """Best (key_name, mode) for one span by tonal-profile cosine similarity."""
        counts = np.array(self._pc_durations(notes), dtype=float)
        scores: dict[tuple[str, str], float] = {}
        for mode, profile in (("major", _MAJOR_PROFILE), ("minor", _MINOR_PROFILE)):
            prof = np.array(profile, dtype=float)
            for pc, name in enumerate(PITCH_CLASS_NAMES_MIXED):
                scores[(name, mode)] = self._cosine(counts, np.roll(prof, pc))
        best = max(scores, key=scores.get)
        return self._ENH(best[0]), best[1]

    def _aggregate(self, keys: list[tuple[str, str]]) -> tuple[str, str]:
        """Vote across spans; later spans weigh more, the last span most."""
        weights = [1.0 + 0.5 * i for i in range(len(keys))]
        weights[-1] += 1.0
        tally: Counter = Counter()
        for (key, mode), w in zip(keys, weights):
            tally[(key, mode)] += w
        return tally.most_common(1)[0][0]

    @staticmethod
    def _pc_durations(notes: list) -> list[float]:
        """Duration-weighted pitch-class histogram (12 bins)."""
        acc: Counter = Counter()
        for note in notes:
            acc[note.midiNote % 12] += note.Duration
        return [acc.get(i, 0.0) for i in range(12)]

    @staticmethod
    def _cosine(counts: np.ndarray, profile: np.ndarray) -> float:
        denom = float(np.linalg.norm(counts) * np.linalg.norm(profile))
        return float(np.dot(counts, profile) / denom) if denom else 0.0

    @staticmethod
    def _ENH(name: str) -> str:
        return _ENHARMONIC.get(name, name)


class _NoteView:
    """A minimal note the finder reads (midi + duration), for the pair API."""
    __slots__ = ("midiNote", "Duration")

    def __init__(self, midi: int, duration: float) -> None:
        self.midiNote = midi
        self.Duration = duration


def infer_key(pairs: list[tuple[int, float]]) -> tuple[str, str]:
    """(key_name, mode) from (midi, duration) pairs. key_name may be sharp- or flat-spelled;
    map through common.constants.KEY_PC to respell to a caller's convention."""
    return InferKeySignature().find_key_signature([_NoteView(m, d) for m, d in pairs])
