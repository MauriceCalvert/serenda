"""The per-piece build plan -- the identity + scope decision computed once in Phase 1
and consumed by every later phase (spec S7: identity is the oracle for scope + split).

``PiecePlan`` is a frozen record of everything the pipeline decided about one *source*
piece: its BWV, provenance, track/compass facts, seam cuts, resolved movement
occasions, catalogue key, and -- derived from all of those -- a ``delete_reason``
(``""`` = kept) and a ``flagged`` bit (kept but no occasion -> name NULL, review).
"""
from __future__ import annotations

from dataclasses import dataclass

from tools.bach_clean.constants import (
    COLLECTION_SEAM_MIN, COMPASS_MAX, COMPASS_MIN, MAX_TRACKS, MIN_TRACKS)


@dataclass(frozen=True)
class PiecePlan:
    piece_id: int
    sourcefile: str
    bwv: int | None
    foreign: bool
    inst_ok: bool
    ntracks: int
    min_midi: int
    max_midi: int
    seams: tuple[tuple[float, float], ...]   # (cut onset, silence duration), by onset
    occasions: tuple[str, ...]   # resolved movement occasions, in order
    authkey: str | None
    cat_title: str

    @property
    def delete_reason(self) -> str:
        """First scope filter that deletes this piece; ``""`` if kept (spec S1/S2)."""
        if self.foreign:
            return "foreign"
        if not self.inst_ok:
            return "modern_or_pad"
        if not (MIN_TRACKS <= self.ntracks <= MAX_TRACKS):
            return "tracks"
        if self.min_midi < COMPASS_MIN or self.max_midi > COMPASS_MAX:
            return "junk_notes"
        if len(self.seams) >= COLLECTION_SEAM_MIN:
            return "collection"
        if self.bwv is None:
            return "no_bwv"
        return ""

    @property
    def kept(self) -> bool:
        return self.delete_reason == ""

    @property
    def flagged(self) -> bool:
        """Kept but un-nameable (no occasion resolved) -> name NULL, review (spec S3)."""
        return self.kept and not self.occasions

    @property
    def n_movements(self) -> int:
        """How many pieces this file becomes: title-count when there are enough seams
        to cut, else 1 (attacca / container kept whole -- spec S2, operator ruling)."""
        if len(self.occasions) <= 1:
            return 1
        return len(self.occasions) if len(self.seams) >= len(self.occasions) - 1 else 1
