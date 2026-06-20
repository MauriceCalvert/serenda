"""Fast opening-window loader for the split discovery/emission design.

A head only needs the first few notes of one voice, so we fetch just the
opening raw notes via one windowed query (seconds at corpus scale, vs minutes
for Piece.notes()).

Each note carries TWO durations, for the two jobs rhythm does here:
  - coarse_duration = quantise_duration(raw)  -- powers of 2, robust on noisy
    (human-performed) input. Used for the DISCOVERY signature, over the FULL
    corpus, so frequency/distinctiveness are robust and every composer counts.
  - fine_duration = snap_to_grid(raw, 1/32)   -- binary + dotted, triplet-free.
    Used for the EMITTED rhythm, but only from notes that were already exact on
    1/32 (on_grid) -- i.e. notated. That keeps dotted figures faithful in the
    candidate the operator hears, while the coarse grid handles coverage.

The true (unshifted) metric position lives only in rawOffset; bar is derived
here (stored bar is shifted to 1 -- see the corpus-offset-shifted memory).
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from source.datalayer.db import get_db
from source.diatonic.core.key import Key
from source.utility.inferkeysignature import InferKeySignature
from source.utility.quantise import quantise_duration

from pipeline.constants import RHYTHM_GRID
from pipeline.corpus_io import build_key

# Reused across pieces -- construction only sets fixed tonal profiles.
_INFERER = InferKeySignature()

# Opening notes live near offset 0; this bound keeps the window scan tiny.
_RAW_OFFSET_BOUND: float = 32.0
_DEFAULT_TIME: Tuple[int, int] = (4, 4)
_GRID_TOL: float = 1e-6


@dataclass
class OpeningNote:
    midi: int
    bar: int               # 1-based, derived from a fine-snapped offset
    coarse_duration: float  # quantise_duration(raw) -- power of 2, for discovery
    fine_duration: float    # snap_to_grid(raw, 1/32) -- for emission
    on_grid: bool           # raw exact on 1/32 (notated, triplet-free)


@dataclass
class PieceOpening:
    piece_id: int
    source_file: str
    key: Optional[Key]
    notes: List[OpeningNote] = field(default_factory=list)


def snap_to_grid(value: float, grid: int = RHYTHM_GRID) -> float:
    """Snap to the nearest 1/grid."""
    return round(value * grid) / grid


def is_on_grid(value: float, grid: int = RHYTHM_GRID) -> bool:
    """True if value is (within tolerance) an exact multiple of 1/grid.

    On the 1/32 grid this means notated (a human performance would not land
    exactly) AND triplet-free (1/12, 1/24 are off the grid).
    """
    return abs(value * grid - round(value * grid)) < _GRID_TOL


def _piece_filter(like_patterns: Optional[List[str]]) -> Tuple[str, str]:
    if not like_patterns:
        return "", ""
    clause = " OR ".join(f"p.sourceFile LIKE '{pat}'" for pat in like_patterns)
    return "JOIN tPiece p ON t.piece = p.ID", f"AND ({clause})"


def _load_sources(like_patterns: Optional[List[str]]) -> Dict[int, str]:
    if not like_patterns:
        rows = get_db().select("SELECT ID, sourceFile FROM tPiece")
    else:
        clause = " OR ".join(f"sourceFile LIKE '{pat}'" for pat in like_patterns)
        rows = get_db().select(f"SELECT ID, sourceFile FROM tPiece WHERE {clause}")
    return {row["ID"]: row["sourceFile"] for row in rows}


def _load_meta() -> Dict[int, Dict[str, str]]:
    rows = get_db().select(
        "SELECT piece, type, value FROM tMeta "
        "WHERE type IN ('inferpitch', 'infermode', 'timenum', 'timeden')"
    )
    meta: Dict[int, Dict[str, str]] = defaultdict(dict)
    for row in rows:
        meta[row["piece"]][row["type"]] = row["value"]
    return meta


def _load_raw_openings(like_patterns: Optional[List[str]], window: int) -> Dict[int, List]:
    extra_join, extra_where = _piece_filter(like_patterns)
    sql = f"""
        SELECT piece, track, midiNote, rawOffset, rawDuration FROM (
            SELECT t.piece AS piece, n.track AS track, n.midiNote AS midiNote,
                   n.rawOffset AS rawOffset, n.rawDuration AS rawDuration,
                   ROW_NUMBER() OVER (
                       PARTITION BY t.piece
                       ORDER BY n.rawOffset, -n.midiNote, n.rawDuration
                   ) AS rn
            FROM tNote n
                 JOIN tTrack t ON n.track = t.ID
                 {extra_join}
            WHERE n.rawOffset < {_RAW_OFFSET_BOUND} {extra_where}
        )
        WHERE rn <= {window}
        ORDER BY piece, rn
    """
    rows = get_db().select(sql)
    by_piece: Dict[int, List] = defaultdict(list)
    for row in rows:
        by_piece[row["piece"]].append(row)
    return by_piece


def _time_signature(meta: Dict[str, str]) -> Tuple[int, int]:
    num = meta.get("timenum")
    den = meta.get("timeden")
    if num is None or den is None:
        return _DEFAULT_TIME
    num_i, den_i = int(num), int(den)
    if num_i <= 0 or den_i <= 0:
        return _DEFAULT_TIME
    return num_i, den_i


def _build_opening(raw_rows: List, max_notes: int, num: int, den: int) -> List[OpeningNote]:
    """Earliest voice, same-offset collapsed to top note; both grids computed."""
    earliest_track = raw_rows[0]["track"]
    voice = [r for r in raw_rows if r["track"] == earliest_track]
    shift = voice[0]["rawOffset"]
    bar_length = num / den
    notes: List[OpeningNote] = []
    seen_offsets: set = set()
    for row in voice:
        offset = snap_to_grid(row["rawOffset"] - shift)
        if offset in seen_offsets:
            continue
        seen_offsets.add(offset)
        raw_duration = row["rawDuration"]
        # clamp so a grace note never snaps to zero duration
        fine = max(1, round(raw_duration * RHYTHM_GRID)) / RHYTHM_GRID
        notes.append(OpeningNote(
            midi=int(row["midiNote"]),
            bar=int(offset / bar_length) + 1,
            coarse_duration=quantise_duration(raw_duration),
            fine_duration=fine,
            on_grid=is_on_grid(raw_duration),
        ))
        if len(notes) >= max_notes:
            break
    return notes


@dataclass
class _PitchDur:
    """Minimal duck-typed note for key_signature (it reads .midiNote, .Duration)."""
    midiNote: int
    Duration: float


def _key_for(piece_meta: Dict[str, str], raw_rows: List) -> Optional[Key]:
    """Inferred key: prefer the stored inferpitch/infermode; else infer with the
    project's cadence-weighted InferKeySignature over the fetched pitches
    (recovers pieces all.db left un-keyed). Tonal Baroque states the home key at
    the opening, so the opening window is a reliable sample."""
    key = build_key(piece_meta.get("inferpitch"), piece_meta.get("infermode"))
    if key is not None:
        return key
    sample = [
        _PitchDur(int(row["midiNote"]), float(row["rawDuration"]))
        for row in raw_rows
        if 0 <= int(row["midiNote"]) <= 127
    ]
    if not sample:
        return None
    name, mode = _INFERER.find_key_signature(sample)
    return build_key(name, mode)


def load_openings(like_patterns: Optional[List[str]], max_notes: int, window: int = 64) -> List[PieceOpening]:
    """Opening of every matching piece's earliest voice (the FULL corpus).

    No cleanliness filter: discovery runs over everyone (coarse rhythm); the
    fine rhythm of each candidate is sourced downstream from its notated
    (on_grid) occurrences. window is wide enough that the Krumhansl-Schmuckler
    fallback has a real pitch sample when a piece lacks a stored key.
    """
    assert max_notes >= 2, "need at least 2 notes for a pattern"
    assert window >= max_notes, "window must cover max_notes after collapsing"
    sources = _load_sources(like_patterns)
    meta = _load_meta()
    raw = _load_raw_openings(like_patterns, window)
    openings: List[PieceOpening] = []
    for piece_id, source_file in sources.items():
        raw_rows = raw.get(piece_id)
        if not raw_rows:
            continue
        piece_meta = meta.get(piece_id, {})
        num, den = _time_signature(piece_meta)
        key = _key_for(piece_meta, raw_rows)
        notes = _build_opening(raw_rows, max_notes, num, den)
        openings.append(PieceOpening(
            piece_id=piece_id, source_file=source_file, key=key, notes=notes,
        ))
    return openings
