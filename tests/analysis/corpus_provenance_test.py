"""Falsifiable checks for the corpus-provenance stamp (E007, spec S13).

The stamp exists because movement ids do NOT survive a canonical rebuild, so a bach.db id
read against canonical.db resolves to a DIFFERENT movement rather than to nothing. Two
properties therefore have to hold at once, and each one has a reject fixture below:

  * a stamp must SEPARATE what is genuinely a different corpus generation -- different
    composer, different build, different pass version, different run;
  * a stamp must NOT separate the same corpus seen from a different checkout, or the gate
    cries wolf on every worktree and gets disabled.
"""
from __future__ import annotations

import pytest

from analysis.io.corpus_reader import open_ro
from analysis.io.corpus_provenance import (CorpusStamp, from_json, is_canonical_schema, stamp_of,
                                    to_json)
from tests.analysis.provenance_fixture import DERIVATIONS, make_canonical, make_legacy


def check_legacy_db_stamps_as_legacy(tmp_path) -> None:
    """A legacy corpus has no derivation rows, so its basename is the whole identity."""
    conn = open_ro(make_legacy(tmp_path / "telemann.db", [1, 2]))
    stamp = stamp_of(conn, str(tmp_path / "telemann.db"))
    assert stamp == CorpusStamp(schema="legacy", db_label="telemann.db", derivations=())
    assert not is_canonical_schema(conn), "legacy fixture must not read as canonical"


def check_canonical_db_stamps_its_derivations(tmp_path) -> None:
    """The canonical stamp carries every pass as `pass@version@ran_at`, sorted."""
    conn = open_ro(make_canonical(tmp_path / "canonical.db", [1, 2]))
    stamp = stamp_of(conn, str(tmp_path / "canonical.db"))
    assert stamp.schema == "canonical" and stamp.db_label == "canonical.db"
    assert stamp.derivations == ("load@1.0.0@2026-07-29T15:09:24",
                                 "select@1.0.0@2026-07-29T15:09:24"), stamp.derivations


def check_same_corpus_from_two_checkouts_stamps_equal(tmp_path) -> None:
    """The false-mismatch guard: identity is the BASENAME, never the path. A worktree and
    the main checkout reach the same DB by different paths and must agree -- if they did
    not, the gate would fire on every worktree run and be turned off."""
    (tmp_path / "main").mkdir()
    (tmp_path / "wt").mkdir()
    one = make_canonical(tmp_path / "main" / "canonical.db", [1])
    two = make_canonical(tmp_path / "wt" / "canonical.db", [1])
    assert stamp_of(open_ro(one), one) == stamp_of(open_ro(two), two)


def check_different_composers_do_not_stamp_equal(tmp_path) -> None:
    """REJECT: two legacy corpora sharing a schema are still different id spaces. Without
    the basename in the identity both would stamp `('legacy', ())` and a telemann artefact
    would pass against corelli."""
    a = make_legacy(tmp_path / "telemann.db", [1, 2])
    b = make_legacy(tmp_path / "corelli.db", [1, 2])
    assert stamp_of(open_ro(a), a) != stamp_of(open_ro(b), b)


def check_rebuild_does_not_stamp_equal(tmp_path) -> None:
    """REJECT: a rebuild at an UNCHANGED pass version. Movement ids are reassigned by the
    build, so `ran_at` must be identity -- otherwise every pre-rebuild artefact silently
    outlives the id space it was mined from."""
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    rebuilt = tuple((p, v, "2026-08-02T09:00:00") for p, v, _ in DERIVATIONS)
    one = make_canonical(tmp_path / "a" / "canonical.db", [1])
    two = make_canonical(tmp_path / "b" / "canonical.db", [1], derivations=rebuilt)
    assert stamp_of(open_ro(one), one) != stamp_of(open_ro(two), two)


def check_new_pass_version_does_not_stamp_equal(tmp_path) -> None:
    """REJECT: the same run with `select` bumped. A re-selection changes which encoding is
    canonical, so the artefact's membership claim no longer holds."""
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    bumped = tuple((p, "2.0.0" if p == "select" else v, r) for p, v, r in DERIVATIONS)
    one = make_canonical(tmp_path / "a" / "canonical.db", [1])
    two = make_canonical(tmp_path / "b" / "canonical.db", [1], derivations=bumped)
    assert stamp_of(open_ro(one), one) != stamp_of(open_ro(two), two)


def check_canonical_without_derivations_is_rejected(tmp_path) -> None:
    """REJECT: canonical schema but an empty tDerivation -- a DB that cannot say how it was
    built. Stamping it `()` would make it collide with every other unbuilt canonical DB."""
    path = make_canonical(tmp_path / "canonical.db", [1], derivations=())
    with pytest.raises(AssertionError) as e:
        stamp_of(open_ro(path), path)
    assert "tDerivation carries no Tier-1 stamps" in str(e.value), str(e.value)


def check_stamp_round_trips_through_json(tmp_path) -> None:
    """An artefact writes the stamp and reads it back unchanged, or the gate compares
    something other than what was mined."""
    path = make_canonical(tmp_path / "canonical.db", [1])
    stamp = stamp_of(open_ro(path), path)
    assert from_json(to_json(stamp), source="fixture") == stamp


@pytest.mark.parametrize("raw, want", [
    ("canonical.db", "must be a mapping"),
    ({"db_label": "x.db"}, "schema must be one of"),
    ({"schema": "movement", "db_label": "x.db"}, "schema must be one of"),
    ({"schema": "legacy", "db_label": ""}, "non-empty db_label"),
    ({"schema": "legacy"}, "non-empty db_label"),
    ({"schema": "canonical", "db_label": "x.db", "derivations": "load@1.0.0@t"},
     "must be a list"),
    ({"schema": "canonical", "db_label": "x.db", "derivations": [7]}, "must be a list"),
])
def check_malformed_stamp_is_rejected(raw: object, want: str) -> None:
    """REJECT: every way an artefact's stamp field can be wrong. External data is assumed
    faulty (CLAUDE.md), and a half-read stamp would compare unequal for the wrong reason."""
    with pytest.raises(AssertionError) as e:
        from_json(raw, source="fixture")
    assert want in str(e.value), f"unhelpful message for {raw!r}: {e.value}"
