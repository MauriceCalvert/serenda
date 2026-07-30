"""Corpus-DB normalisations applied during metadata prep (setmetadata).

Two data-quality fixes for the build_baroque extracts. `build_subset` copies the
source tMeta verbatim and every tTrack row, so:
  * a piece whose source carried no tempo stays tempo-less -> default it; and
  * a track whose notes all fell outside the opening window (or was empty at
    source) survives as an empty track and overcounts the piece's voices -> drop
    it.

Both are idempotent: a second run defaults no tempo and drops no track. Serenda-
authored (governed by lawcheck), unlike the vendored setmetadata that calls it.
"""
import logging
import os

from vendor.barok.datalayer.db import DatabaseManager

logger = logging.getLogger("corpus_normalise")

# Missing-tempo default (BPM), stored like every other tempo meta (integer).
DEFAULT_TEMPO_BPM = 99


def default_missing_tempo(db: DatabaseManager) -> int:
    """Insert a `tempo` meta of DEFAULT_TEMPO_BPM for each piece lacking one.

    Returns the number of pieces defaulted.
    """
    return db.execute(
        "INSERT INTO tMeta (piece, type, value) "
        "SELECT p.ID, 'tempo', ? FROM tPiece p "
        "WHERE NOT EXISTS ("
        "    SELECT 1 FROM tMeta m WHERE m.piece = p.ID AND m.type = 'tempo'"
        ")",
        (DEFAULT_TEMPO_BPM,),
    )


def drop_empty_tracks(db: DatabaseManager) -> int:
    """Delete every track that carries no notes (it overcounts a piece's voices).

    A track is empty iff no tNote references its ID. The `IS NOT NULL` guard keeps
    the NOT IN from being poisoned by a stray NULL track ref. Returns the number
    of tracks removed.
    """
    return db.execute(
        "DELETE FROM tTrack WHERE ID NOT IN ("
        "    SELECT DISTINCT track FROM tNote WHERE track IS NOT NULL"
        ")"
    )


def normalise_corpus(db: DatabaseManager) -> None:
    """Apply every corpus normalisation to the open DB, then commit."""
    assert os.path.basename(db.db_path).lower() != "bach.db", (
        "bach.db is retired read-only for provenance (canonical_corpus_spec.md section 12): "
        "normalise defaults tempo and DELETEs empty tracks, both forbidden writes on "
        "the retired corpus. Point at another composer's DB."
    )
    tempos = default_missing_tempo(db)
    tracks = drop_empty_tracks(db)
    logger.info("normalise: defaulted %d tempo, dropped %d empty track(s)", tempos, tracks)
    db.commit()
