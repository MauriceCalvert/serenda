"""A discovery artefact must carry the corpus its ids came from (#0201/#0204).

Movement ids are assigned by the build. An UNSTAMPED discovery read against a later corpus
does not fail -- every id is present, pointing at different music -- so the stamp is the only
thing that makes the mismatch detectable at all. Measured 2026-08-01: the committed grammar
members span piece_id 45..1877 and `vMovement` spans 1..1976, so every stale id resolves. That
is a wrong answer, not an error, which is why it needs a gate rather than a fixed value.

`check_an_unstamped_discovery_is_refused_against_canonical` is the reject fixture: it is the
whole reason the legacy bare-list shape returns `None` rather than raising here.
"""
from __future__ import annotations

import json

import pytest

from analysis.device.discovery_io import read_discovery, write_discovery
from analysis.io.corpus_provenance import CorpusStamp
from analysis.io.membership import assert_same_corpus

_CANONICAL = CorpusStamp(schema="canonical", db_label="canonical.db",
                         derivations=("load@2.0.0@2026-07-31T19:08:43",))
_OTHER = CorpusStamp(schema="canonical", db_label="canonical.db",
                     derivations=("load@1.0.0@2026-07-01T00:00:00",))
_PIECES: list = [{"piece_id": 1111, "devices": []}, {"piece_id": 1112, "devices": []}]


def check_a_stamped_discovery_round_trips(tmp_path) -> None:
    path = tmp_path / "detected_raw.json"
    write_discovery(path, pieces=_PIECES, stamp=_CANONICAL)
    stamp, pieces = read_discovery(path)
    assert stamp == _CANONICAL
    assert pieces == _PIECES


def check_the_legacy_bare_list_reads_as_unstamped(tmp_path) -> None:
    """The old shape must still PARSE -- and yield no stamp. Failing here with a KeyError
    would report the wrong problem: the file is readable, it just cannot say which corpus it
    describes, and that is the provenance gate's sentence to pass, not this reader's."""
    path = tmp_path / "legacy.json"
    path.write_text(json.dumps(_PIECES), encoding="utf-8")
    stamp, pieces = read_discovery(path)
    assert stamp is None
    assert pieces == _PIECES


def check_an_unstamped_discovery_is_refused_against_canonical(tmp_path) -> None:
    """THE REJECT FIXTURE. An unstamped artefact against a canonical corpus must throw, naming
    the reason -- because its ids WOULD all resolve, silently, to different movements."""
    path = tmp_path / "legacy.json"
    path.write_text(json.dumps(_PIECES), encoding="utf-8")
    stamp, _ = read_discovery(path)
    with pytest.raises(AssertionError, match="no corpus stamp"):
        assert_same_corpus(stamp, _CANONICAL, source=str(path))


def check_a_discovery_from_a_DIFFERENT_corpus_generation_is_refused(tmp_path) -> None:
    """Stamped is not sufficient -- it must be stamped with THIS corpus. A rebuild changes the
    derivation stamps, and that is exactly when the ids stop meaning what they did."""
    path = tmp_path / "old.json"
    write_discovery(path, pieces=_PIECES, stamp=_OTHER)
    stamp, _ = read_discovery(path)
    with pytest.raises(AssertionError, match="corpus mismatch"):
        assert_same_corpus(stamp, _CANONICAL, source=str(path))


def check_a_matching_stamp_passes(tmp_path) -> None:
    """The positive direction, so a gate that always threw would fail."""
    path = tmp_path / "current.json"
    write_discovery(path, pieces=_PIECES, stamp=_CANONICAL)
    stamp, _ = read_discovery(path)
    assert_same_corpus(stamp, _CANONICAL, source=str(path))


def check_an_empty_discovery_is_refused(tmp_path) -> None:
    """An empty discovery evaluates nothing while reporting success."""
    path = tmp_path / "empty.json"
    write_discovery(path, pieces=[], stamp=_CANONICAL)
    with pytest.raises(AssertionError, match="no pieces"):
        read_discovery(path)
