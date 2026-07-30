# lawcheck: vendored
"""Corpus database management."""
import pickle
from pathlib import Path
from typing import List, Optional, Tuple, Union

from vendor.barok.datalayer.db import open_database
from vendor.barok.datalayer.note import Note
from vendor.barok.datalayer.piece import Piece
from vendor.barok.diatonic.config import Config
from vendor.barok.diatonic.data.diatonicpiece import DiatonicPiece
from vendor.barok.utility.melody import extract_melody
from vendor.barok.utility.progress import Progress
from vendor.barok.utility.transposer import Transposer, transpose_notes

# Self-contained default: keep all cache inside the src/corpus/ workspace
# (src/corpus/cache). Vendored from figaro, whose absolute cache path pointed
# outside serenda; the src/corpus/ rule forbids any external pointer.
_DEFAULT_CACHE_DIR = Path(__file__).resolve().parents[3] / "cache"


class Corpus:
    """Database of musical pieces for analysis."""

    def __init__(
        self,
        db: str = None,
        platform: str = None,
        config: Config = None,
        sql: str = None,
        cache_dir: str = None
    ) -> None:
        """Initialize corpus database."""
        if config is None:
            self.db = db
            self.platform = platform if platform else 'pc'
            self.sql = sql
            self.cache_dir = Path(cache_dir) if cache_dir else _DEFAULT_CACHE_DIR
        else:
            self.db = config.db
            self.platform = config.platform
            self.sql = sql if sql else config.sql
            self.cache_dir = Path(config.corpus_cache_dir) if hasattr(config, 'corpus_cache_dir') else _DEFAULT_CACHE_DIR
        self.pieces: List[Union[Piece, DiatonicPiece]] = []
        self.cache_dir.mkdir(exist_ok=True)

    def _cache_filename(
        self,
        min_notes: int,
        limit: int,
        melody_only: bool
    ) -> Path:
        """Generate cache filename based on query parameters."""
        suffix = "melody" if melody_only else "poly"
        return self.cache_dir / f"corpus_{min_notes}_{limit}_{suffix}.pkl"

    def get_piece(
        self,
        ID: int
    ) -> Optional[Union[Piece, DiatonicPiece]]:
        """Get piece by ID."""
        for piece in self.pieces:
            if piece.ID == ID:
                return piece
        return None

    def load(
        self,
        sql: str = None,
        min_notes: int = 100,
        limit: int = 9999,
        use_cache: bool = True,
        melody_only: bool = True
    ) -> None:
        """Load pieces from database.

        Args:
            sql: SQL query to select pieces
            min_notes: Minimum notes per piece
            limit: Maximum pieces to load
            use_cache: If True, use pickled cache if available
            melody_only: If True, extract melody and return DiatonicPiece.
                         If False, return polyphonic Piece.
        """
        if sql is None:
            sql = self.sql
        cache_file = self._cache_filename(min_notes, limit, melody_only)
        if use_cache and cache_file.exists():
            print(f"Loading from cache: {cache_file}")
            with open(cache_file, 'rb') as f:
                self.pieces = pickle.load(f)
            print(f"Loaded {len(self.pieces)} pieces from cache")
            return
        db = open_database(self.platform, self.db)
        if not db:
            raise RuntimeError(f"Could not open database {self.db}")
        query = sql
        if limit < 9999:
            query += f" limit {limit}"
        pieces = Piece.select(query)
        if not pieces:
            raise RuntimeError(f"No pieces found with sql {query}")
        print(f"Loaded {len(pieces)} pieces from database")
        valid_pieces: List[Union[Piece, DiatonicPiece]] = []
        progress = Progress(len(pieces), "Loading pieces")
        for i, piece in enumerate(pieces):
            try:
                notes = piece.notes()
                tp = Transposer(notes)
                shift = tp.optimum_transposition()
                if shift != 0:
                    notes = transpose_notes(notes, shift)
                    piece.set_notes(notes)
                if melody_only:
                    melody = extract_melody(piece)
                    if melody and len(melody) >= min_notes:
                        piece.set_notes(melody)
                        dp = DiatonicPiece.from_piece(piece)
                        valid_pieces.append(dp)
                else:
                    if len(notes) >= min_notes:
                        piece.set_notes(notes)
                        valid_pieces.append(piece)
            except Exception as e:
                print(f"Skipping piece {piece.ID}: {e}")
            progress.update(i)
        progress.done(f"Loaded {len(valid_pieces)} pieces")
        self.pieces = valid_pieces
        print(f"Saving to cache: {cache_file}")
        with open(cache_file, 'wb') as f:
            pickle.dump(self.pieces, f)
        print("Cache saved")

    def split_train_val(
        self,
        train_ratio: float = 0.8,
        seed: int = 42
    ) -> Tuple[List[Union[Piece, DiatonicPiece]], List[Union[Piece, DiatonicPiece]]]:
        """Split pieces into train and validation sets."""
        import random
        if not self.pieces:
            return [], []
        train_ratio = max(0.0, min(1.0, train_ratio))
        pieces_copy = self.pieces.copy()
        random.seed(seed)
        random.shuffle(pieces_copy)
        split_idx = int(len(pieces_copy) * train_ratio)
        if split_idx == 0 and len(pieces_copy) > 0 and train_ratio > 0:
            split_idx = 1
        return pieces_copy[:split_idx], pieces_copy[split_idx:]
