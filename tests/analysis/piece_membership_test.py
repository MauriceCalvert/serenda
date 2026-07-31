"""Falsifiable tests for the id-carrying-artefact gate (E007, #0201, spec S13).

The gate used to rest on id PORTABILITY: the legacy corpus and the corpus its retired
cleaning fork derived shared ids (that build copied then deleted, so a survivor kept its
row id -- measured 2026-07-28, 877 shared ids, 0 mismatches), so an id either meant the
same piece or was ABSENT, never a different one. Absence was therefore the only failure
worth checking.

`canonical.db` ends that. Movement ids are assigned afresh by the build (S13, *"ids do not
survive"*), so a bach.db id read there resolves to a DIFFERENT movement -- present, wrong,
and silent. Membership cannot see it. So the gate now checks IDENTITY first
(`assert_same_corpus`) and membership second, and the checks below cover both:

  * wrong corpus -- a mismatched stamp, and the unstamped-against-canonical case that is
    what every pre-repoint artefact looks like;
  * absence -- the original bach_prelude 54->47 and bach_concerto 7->0 cases;
  * and the two things that must NOT fail: an unstamped LEGACY read (the untouched
    composer DBs, whose ids are stable) and a matching stamp.

Every check is synthetic (no corpus DB), so they run everywhere rather than skipping.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from analysis.device.extract_type_grammars import build_grammars
from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present
from analysis.io.corpus_provenance import stamp_of
from tests.analysis.provenance_fixture import make_canonical, make_legacy


def check_present_ids_pass(tmp_path: Path) -> None:
    """Every id resolving is the whole precondition -- the gate must then be silent."""
    conn = open_ro(make_legacy(tmp_path / "c.db", [1, 2, 3]))
    assert_pieces_present(conn, [1, 3], db_label="c.db", source="fixture")


def check_absent_id_is_rejected(tmp_path: Path) -> None:
    """REJECT: ids the corpus does not hold. This is the bach_prelude 54->47 case, and
    the message must name the missing pieces rather than merely counting them."""
    conn = open_ro(make_legacy(tmp_path / "c.db", [1, 2, 3]))
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(conn, [2, 7, 9], db_label="fixture.db", source="fixture")
    msg = str(e.value)
    assert "7" in msg and "9" in msg, f"missing ids not named: {msg}"
    assert "fixture.db" in msg, f"target DB not named: {msg}"
    assert "MEMBERSHIP" in msg, f"cause not explained: {msg}"


def check_empty_id_list_is_rejected(tmp_path: Path) -> None:
    """REJECT: an empty join. This is bach_concerto 7->0 -- concerti are exactly what the
    2-to-4-voice filter removes -- and it must fail rather than analyse nothing successfully."""
    conn = open_ro(make_legacy(tmp_path / "c.db", [1, 2, 3]))
    with pytest.raises(AssertionError, match="no piece ids"):
        assert_pieces_present(conn, [], db_label="fixture.db", source="fixture")


def check_missing_id_list_is_capped(tmp_path: Path) -> None:
    """A wholesale mismatch must stay readable: name the first 12, count the rest."""
    conn = open_ro(make_legacy(tmp_path / "c.db", [1]))
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(conn, list(range(100, 140)), db_label="fixture.db", source="fixture")
    msg = str(e.value)
    assert "and 28 more" in msg, f"long id list not capped: {msg}"
    assert "139" not in msg, f"capped list leaked the tail: {msg}"


def check_unstamped_artefact_against_canonical_is_rejected(tmp_path: Path) -> None:
    """REJECT: the whole reason the stamp exists. Ids 1 and 2 are PRESENT in this corpus,
    so membership passes and the join looks healthy -- but an unstamped artefact is a
    pre-repoint one carrying bach.db piece ids, which address different movements. The
    check discriminates: it fails if identity is dropped, or ordered after membership."""
    path = make_canonical(tmp_path / "canonical.db", [1, 2, 3])
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(open_ro(path), [1, 2], db_label="canonical.db",
                              source="discovery_raw.json")
    msg = str(e.value)
    assert "no corpus stamp" in msg, f"cause not named: {msg}"
    assert "discovery_raw.json" in msg, f"artefact not named: {msg}"


def check_unstamped_artefact_against_legacy_passes(tmp_path: Path) -> None:
    """The converse, and the reason the gate is not simply 'stamp required': the composer
    DBs are untouched and their ids stable, so an unstamped legacy read is the status quo.
    Requiring a stamp there would break every live work-set for no safety gain."""
    conn = open_ro(make_legacy(tmp_path / "telemann.db", [1, 2]))
    assert_pieces_present(conn, [1, 2], db_label="telemann.db", source="fixture")


def check_mismatched_stamp_is_rejected(tmp_path: Path) -> None:
    """REJECT: an artefact mined from one corpus joined to another. Both hold id 1, so
    only identity can catch this."""
    telemann = make_legacy(tmp_path / "telemann.db", [1, 2])
    corelli = make_legacy(tmp_path / "corelli.db", [1, 2])
    mined_from = stamp_of(open_ro(telemann), telemann)
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(open_ro(corelli), [1], db_label=corelli,
                              source="fixture", artefact=mined_from)
    msg = str(e.value)
    assert "corpus mismatch" in msg, f"cause not named: {msg}"
    assert "telemann.db" in msg and "corelli.db" in msg, f"both corpora not named: {msg}"


def check_matching_stamp_passes(tmp_path: Path) -> None:
    """A stamped artefact read against the corpus it was mined from is the happy path,
    and it must not be collateral damage of the identity check."""
    path = make_canonical(tmp_path / "canonical.db", [1, 2, 3])
    stamp = stamp_of(open_ro(path), path)
    assert_pieces_present(open_ro(path), [1, 3], db_label="canonical.db",
                          source="fixture", artefact=stamp)


def check_canonical_membership_does_not_read_vpiece(tmp_path: Path) -> None:
    """The membership surface follows the schema. canonical.db deliberately exposes no
    `vPiece` (S12 poisons the name), so a gate still hardcoding it raises OperationalError
    here instead of the clean absence AssertionError this asserts."""
    path = make_canonical(tmp_path / "canonical.db", [1, 2])
    stamp = stamp_of(open_ro(path), path)
    with pytest.raises(AssertionError, match="MEMBERSHIP"):
        assert_pieces_present(open_ro(path), [1, 99], db_label="canonical.db",
                              source="fixture", artefact=stamp)


def check_extract_type_grammars_gates_before_mining(tmp_path: Path) -> None:
    """REJECT: a discovery covering a piece the target corpus filtered out.

    Discriminating, not merely raising: ungated, piece 99 reaches `total_bars`, which
    fails with "missing/bad metre". Requiring the MEMBERSHIP wording rejects that path,
    so the check fails if the gate is removed OR moved after the mining loop.
    """
    db = make_legacy(tmp_path / "fixture.db", [1, 2])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text(json.dumps([
        {"piece_id": 1, "mode": "major", "devices": [{"name": "D.imitate", "bars": "1-4"}]},
        {"piece_id": 99, "mode": "minor", "devices": [{"name": "D.imitate", "bars": "1-4"}]},
    ]), encoding="utf-8")
    with pytest.raises(AssertionError) as e:
        build_grammars(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
                       out_dir=tmp_path / "out")
    msg = str(e.value)
    assert "99" in msg and "MEMBERSHIP" in msg, f"gate did not fire first: {msg}"
    assert not (tmp_path / "out").exists(), "grammars were written despite the failed gate"


def check_empty_discovery_is_rejected(tmp_path: Path) -> None:
    """REJECT: an empty discovery would emit zero grammars and report success."""
    db = make_legacy(tmp_path / "fixture.db", [1])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text("[]", encoding="utf-8")
    with pytest.raises(AssertionError, match="no pieces"):
        build_grammars(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
                       out_dir=tmp_path / "out")
