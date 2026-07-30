"""Falsifiable guards for the bach.db retirement (canonical_corpus_spec.md section 12).

bach.db is read-only provenance; every retired write channel must REFUSE it, and
each refusal is proven here by driving the tool at a bach target (E007). The
#0204 lesson: a convention that "we don't write to it any more" is exactly the
assurance that already failed, so the refusal is an assert, not a habit.
"""
import sqlite3

import pytest

import corpus.tools.build_baroque as build_baroque_mod
from vendor.barok.datalayer.db import DatabaseManager
from corpus.tools.corpus_normalise import normalise_corpus
from corpus.tools.setmetadata import set_meta_data


def check_setmetadata_refuses_bach(tmp_path) -> None:
    with pytest.raises(AssertionError, match="retired read-only"):
        set_meta_data("bach", str(tmp_path))


def check_normalise_refuses_bach(tmp_path) -> None:
    path = str(tmp_path / "bach.db")
    sqlite3.connect(path).close()
    dm = DatabaseManager(path)
    with pytest.raises(AssertionError, match="retired read-only"):
        normalise_corpus(dm)
    dm.conn.close()


def check_build_baroque_refuses_bach_target(tmp_path, monkeypatch) -> None:
    all_db = str(tmp_path / "all.db")
    sqlite3.connect(all_db).close()
    monkeypatch.setattr(build_baroque_mod, "_TARGETS", {"bach": "Bach"})
    with pytest.raises(AssertionError, match="extraction target"):
        build_baroque_mod.build_baroque(all_db, str(tmp_path), None)
