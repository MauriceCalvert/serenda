"""Open a vendored corpus DB -- the sample-generation special case only.

Musical analysis reads the .note samples (corpus/samples/README.md), never the DB. This
survives solely so the corpus-prep tools (tools/setmetadata.py) can point
DatabaseManager at a vendored corpus/<name>.db without source.datalayer.db.
open_database's external get_project_path lookup. Nothing on the analysis path
imports it -- key/mode helpers live in pipeline/inferred_keys.py, openings in notesload.py.
"""
import os

from vendor.barok.datalayer import db as _db


def open_corpus(db_path: str) -> None:
    """Make `db_path` the active database for datalayer queries (prep only)."""
    assert os.path.exists(db_path), (
        f"corpus db not found: {db_path} -- copy it into <repo>/corpus/ "
        f"(see src/corpus/README.md)"
    )
    _db._db_instance = _db.DatabaseManager(db_path)
