"""Fast opening-window loader, rhythm-faithful.

A head only needs the first few notes of one voice, so we fetch just the
opening raw notes via one windowed query (seconds at corpus scale, vs minutes
for Piece.notes() which loads + normalises + chordifies every note).

Rhythm handling DIVERGES from Piece.notes() on purpose. That loader snaps
durations with quantise_duration -- powers of 2 only -- which mangles the
dotted (3/16, 3/8) rhythms that head_gestures.yaml itself uses. We instead read
durations on the 1/32 grid: binary + dotted, but NOT triplets (hard-learned --
triplets can't be robustly quantised). 32 divides 96, so values stay exact
through DiatonicPattern.signature(). The true (unshifted) metric position lives
only in rawOffset; bar is derived here (stored bar is shifted to 1 -- see the
corpus-offset-shifted memory).

By default (clean_only) we mine only heads whose durations are all exact on
1/32 -- one test that means BOTH notated (performance MIDI sits off the grid,
e.g. piece 21's arbitrary floats) AND triplet-free. This is reading, not
quantising: clean durations are already exact (verified -- track 4393 sits
exactly on 1/32). Performance heads need the coarse quantiser and are excluded.
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from source.datalayer.db import get_db
from source.diatonic.core.key import Key

from pipeline.constants import RHYTHM_GRID
from pipeline.corpus_io import build_key

# Opening notes live near offset 0; this bound keeps the window scan tiny.
_RAW_OFFSET_BOUND: float = 32.0
_DEFAULT_TIME: Tuple[int, int] = (4, 4)
_GRID_TOL: float = 1e-6


@dataclass
class OpeningNote:
    midi: int
    offset: float     # 1/96-snapped, piece-shifted (first note -> 0)
    duration: float   # 1/96-snapped (dotted/triplet preserved)
    bar: int          # 1-based, derived from offset + time signature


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

    A head where every duration is on the 1/32 grid is both notated (a human
    performance would not land exactly) and triplet-free (1/12, 1/24 are off
    the grid) -- the sheet-vs-human filter and no-triplet filter at once.
    """
    return abs(value * grid - round(value * grid)) < _GRID_TOL


def _piece_filter(like_patterns: Optional[List[str]]) -> Tuple[str, str]:
    """Return (extra JOIN, trailing AND-clause) restricting to matching pieces."""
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


def _snap_opening(
    raw_rows: List, max_notes: int, num: int, den: int
) -> Tuple[List[OpeningNote], bool]:
    """Earliest voice, same-offset collapsed to top note, 1/32-snapped.

    Returns (notes, head_exact) where head_exact is True iff every emitted
    duration was already exact on the 1/32 grid (notated, triplet-free).
    """
    earliest_track = raw_rows[0]["track"]
    voice = [r for r in raw_rows if r["track"] == earliest_track]
    shift = voice[0]["rawOffset"]
    bar_length = num / den
    notes: List[OpeningNote] = []
    seen_offsets: set = set()
    head_exact = True
    for row in voice:
        offset = snap_to_grid(row["rawOffset"] - shift)
        if offset in seen_offsets:
            continue
        seen_offsets.add(offset)
        raw_duration = row["rawDuration"]
        if not is_on_grid(raw_duration):
            head_exact = False
        # clamp to one grid step so a grace note never snaps to zero duration
        duration = max(1, round(raw_duration * RHYTHM_GRID)) / RHYTHM_GRID
        notes.append(OpeningNote(
            midi=int(row["midiNote"]),
            offset=offset,
            duration=duration,
            bar=int(offset / bar_length) + 1,
        ))
        if len(notes) >= max_notes:
            break
    return notes, head_exact


def load_openings(
    like_patterns: Optional[List[str]],
    max_notes: int,
    window: int = 24,
    clean_only: bool = True,
) -> List[PieceOpening]:
    """Opening of every matching piece's earliest voice, rhythm-faithful.

    With clean_only (default), keeps only heads whose durations are exact on
    the 1/32 grid -- i.e. notated and triplet-free; performance MIDI and
    triplet heads are excluded.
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
        key = build_key(piece_meta.get("inferpitch"), piece_meta.get("infermode"))
        notes, head_exact = _snap_opening(raw_rows, max_notes, num, den)
        if clean_only and not head_exact:
            continue
        openings.append(PieceOpening(
            piece_id=piece_id, source_file=source_file, key=key, notes=notes,
        ))
    return openings
