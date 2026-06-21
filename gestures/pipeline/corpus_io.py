"""Corpus access: open a vendored DB and read inferred keys.

Bypasses source.datalayer.db.open_database on purpose -- that resolves paths
via get_project_path into barok/db (outside serenda). The gestures/ rule
forbids any external pointer, so we point DatabaseManager straight at the
vendored copy under gestures/corpus/.
"""
import os
from typing import List, Optional

from source.datalayer import db as _db
from source.datalayer.piece import Piece
from source.diatonic.core.key import Key, Mode

from pipeline.constants import PITCH_CLASS_BY_NAME, TONIC_NAMES


def mode_name(key: Key) -> str:
    """'major' / 'minor' for a Key's mode (habitat provenance)."""
    return "major" if key.mode == Mode.MAJOR else "minor"


def tonic_name(key: Key) -> str:
    """Sharp-spelled tonic note name, e.g. 'F' (habitat provenance)."""
    return TONIC_NAMES[key.tonic]


def open_corpus(db_path: str) -> None:
    """Make `db_path` the active database for all datalayer queries."""
    assert os.path.exists(db_path), (
        f"corpus db not found: {db_path} -- copy it into gestures/corpus/ "
        f"(see gestures/README.md)"
    )
    _db._db_instance = _db.DatabaseManager(db_path)


def load_pieces(like_patterns: Optional[List[str]]) -> List[Piece]:
    """Load Piece rows; if like_patterns given, filter sourceFile by any of them."""
    if like_patterns is None:
        return Piece.select("SELECT * FROM tPiece")
    assert len(like_patterns) > 0, "like_patterns must be non-empty or None"
    clause = " OR ".join(f"sourceFile LIKE '{p}'" for p in like_patterns)
    return Piece.select(f"SELECT * FROM tPiece WHERE {clause}")


def build_key(name: Optional[str], mode_str: Optional[str]) -> Optional[Key]:
    """Build a Key from an inferred (pitch name, mode) pair, or None if absent.

    Uses inferpitch/infermode (the trustworthy fields), never the notated
    keypitch/keymode.
    """
    if name is None or mode_str is None:
        return None
    assert name in PITCH_CLASS_BY_NAME, (
        f"unknown inferpitch '{name}' -- extend PITCH_CLASS_BY_NAME in constants.py"
    )
    assert mode_str in ("major", "minor"), f"unexpected infermode '{mode_str}'"
    mode = Mode.MAJOR if mode_str == "major" else Mode.MINOR
    return Key(PITCH_CLASS_BY_NAME[name], mode)


def piece_key(piece: Piece) -> Optional[Key]:
    """Build a Key from a loaded Piece's inferred signature (convenience)."""
    signature = piece.infer_signature
    if signature is None:
        return None
    return build_key(signature[0], signature[1])
