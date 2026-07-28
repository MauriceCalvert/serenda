"""Phase 7 -- one reject fixture per S10 invariant, plus the gated accept report.

Every check tampers with a VALID corpus until exactly one invariant fails, then
asserts certify names it. The accept check is the mirror: a corpus holding legal
oddities (an unassigned note, a source with no encoding) must certify GREEN *and*
show both in its report -- an unfalsifiable report is exactly the pattern the spec's
2026-07-28 revision retired.
"""
from __future__ import annotations

import mido
import pytest

from canonical_fixture import RAN_AT, off, on
from certify_fixture import build_valid, empty_exclusions, stripped_ddl
from tools.canonical.canonical_certify import certify


def _run(tmp_path, conn, db_path, sources):
    conn.commit()
    conn.close()
    return certify(db_path=db_path, sources_dir=sources,
                   exclusions_path=empty_exclusions(tmp_path))


def _invariants(result) -> list[int]:
    return sorted({v.invariant for v in result.violations})


def check_a_valid_corpus_certifies_green(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]


def check_accept_report_shows_the_legal_oddities(tmp_path) -> None:
    """S11: the REPORT is gated too -- otherwise 'reported' proves nothing.

    A note outside every window and a source carrying no encoding are both LEGAL
    (S10.2) and must both surface as non-zero counts in a GREEN certify.
    """
    conn, db_path, sources = build_valid(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=480), on(62), off(62, t=480)]])
    second_onset = conn.execute(
        "SELECT MAX(onset_tick) FROM tNote").fetchone()[0]
    conn.execute("UPDATE tEncoding SET tick_hi = ?, notes = ?",
                 (second_onset, second_onset and 1))
    _add_unencoded_source(conn, sources=sources)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]
    unassigned = [r for r in result.reports if r.startswith("unassigned notes")]
    sourceless = [r for r in result.reports if r.startswith("sources with no")]
    assert unassigned == ["unassigned notes (outside every window): 1"]
    assert sourceless == [
        "sources with no encoding (unidentified/unsegmented): 1"]


def _add_unencoded_source(conn, *, sources: str) -> None:
    """A real, loaded source that phase 2 could not identify -- the legal case."""
    import os

    from canonical_fixture import make_file
    from tools.canonical.midi_load.load_source import load_file
    path = make_file(os.path.join(sources, "12 Polonaises_F.12 - No.2 in G.mid"),
                     tracks=[[on(64), off(64, t=480)]])
    derivation = conn.execute("SELECT MIN(ID) FROM tDerivation").fetchone()[0]
    load_file(conn, path=path, derivation=int(derivation), imported=RAN_AT)


def check_a_lost_event_fails_invariant_one(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path, tracks=[[
        mido.MetaMessage("marker", text="Allegro"), on(60), off(60, t=480)]])
    conn.execute("DELETE FROM tEvent WHERE kind = 'marker'")
    assert 1 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_lost_note_fails_invariant_one(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("DELETE FROM tNote WHERE ID = (SELECT MAX(ID) FROM tNote)")
    assert 1 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_an_undeclared_missing_source_fails_invariant_one(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    from canonical_fixture import make_file
    import os
    make_file(os.path.join(sources, "never_loaded.mid"),
              tracks=[[on(60), off(60, t=480)]])
    result = _run(tmp_path, conn, db_path, sources)
    assert 1 in _invariants(result)
    assert any("neither loaded nor declared" in v.message for v in result.violations)


def check_overlapping_windows_fail_invariant_two(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
                 "boundary_confidence, derivation) VALUES (1, 2, '', 'filename', "
                 "0.9, 1)")
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk, is_canonical, canonical_reason, "
                 "canonical_stamp) SELECT 2, source, 0, tick_hi, tracks, notes, 0, 0, "
                 "1, 'only_encoding', canonical_stamp FROM tEncoding WHERE ID = 1")
    assert 2 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_wrong_notes_count_fails_invariant_two(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET notes = notes + 7")
    assert 2 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_two_canonicals_on_one_movement_fail_invariant_three(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    hi = conn.execute("SELECT tick_hi FROM tEncoding").fetchone()[0]
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk, is_canonical, canonical_reason) "
                 "VALUES (1, 1, ?, ?, 1, 0, 0, 0, 1, 'only_encoding')",
                 (hi, hi + 1))
    assert 3 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_null_canonical_reason_fails_invariant_three(tmp_path) -> None:
    """Schema-forbidden, so built against a constraint-stripped DB (S11)."""
    conn, db_path, sources = build_valid(tmp_path, stripped=True)
    conn.execute("UPDATE tEncoding SET canonical_reason = NULL")
    assert 3 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_junk_canonical_beside_a_clean_sibling_fails_invariant_three(
        tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    hi = conn.execute("SELECT tick_hi FROM tEncoding").fetchone()[0]
    conn.execute("UPDATE tEncoding SET is_junk = 1, junk_notes = notes")
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk) VALUES (1, 1, ?, ?, 1, 0, 0, 0)",
                 (hi, hi + 1))
    result = _run(tmp_path, conn, db_path, sources)
    assert 3 in _invariants(result)
    assert any("must win" in v.message for v in result.violations)


def check_a_duplicate_ordinal_fails_invariant_four(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path, stripped=True)
    conn.execute("INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
                 "boundary_confidence, derivation) VALUES (1, 1, '', 'filename', "
                 "0.9, 1)")
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk, is_canonical, canonical_reason) "
                 "SELECT 2, source, tick_lo, tick_hi, tracks, notes, junk_notes, 0, "
                 "1, 'only_encoding' FROM tEncoding WHERE ID = 1")
    assert 4 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_ordinal_zero_fails_invariant_four(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path, stripped=True)
    conn.execute("UPDATE tMovement SET ordinal = 0")
    assert 4 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_movement_with_no_encoding_fails_invariant_four(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
                 "boundary_confidence, derivation) VALUES (1, 9, '', 'filename', "
                 "0.9, 1)")
    assert 4 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_an_ordinal_gap_is_legal(tmp_path) -> None:
    """The BWV147 case: identity, not sequence -- gaps must NOT be gated."""
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tMovement SET ordinal = 10")
    assert _run(tmp_path, conn, db_path, sources).green


def check_an_overwritten_operator_pin_fails_invariant_five(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET canonical_reason = 'operator'")
    assert 5 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_stale_stamp_is_reported_not_failed(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) "
                 "VALUES ('quantise', '2.0.0', ?)", (RAN_AT,))
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green
    assert any("stale tNote.quantise_stamp stamps" in r for r in result.reports)


def check_voices_disagreeing_with_tvoice_rows_fails_invariant_six(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET voices = 3")
    assert 6 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_gate_constant_differing_across_a_source_fails_invariant_six(
        tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    hi = conn.execute("SELECT tick_hi FROM tEncoding").fetchone()[0]
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk, gate_constant) VALUES (1, 1, ?, ?, 1, "
                 "0, 0, 1, 480)", (hi, hi + 1))
    conn.execute("UPDATE tEncoding SET gate_constant = 192 WHERE ID = 1")
    assert 6 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_an_inverted_window_fails_invariant_seven(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET tick_lo = tick_hi + 10")
    assert 7 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_window_past_the_source_end_fails_invariant_seven(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET tick_hi = tick_hi + 10000")
    assert 7 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_foreign_encoding_voice_fails_invariant_eight(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
                 "boundary_confidence, derivation) VALUES (1, 2, '', 'filename', "
                 "0.9, 1)")
    conn.execute("INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
                 "notes, junk_notes, is_junk, is_canonical, canonical_reason) "
                 "VALUES (2, 1, 100000, 100001, 1, 0, 0, 0, 1, 'only_encoding')")
    conn.execute("INSERT INTO tVoice (encoding, idx, separation, confidence, "
                 "derivation) VALUES (2, 0, 'test', 1.0, 1)")
    conn.execute("UPDATE tEncoding SET voices = 1 WHERE ID = 2")
    conn.execute("UPDATE tNote SET voice = 1 WHERE ID = 1")
    assert 8 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_is_junk_disagreeing_with_its_ratio_fails_invariant_nine(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tEncoding SET is_junk = 1")
    assert 9 in _invariants(_run(tmp_path, conn, db_path, sources))


def check_a_release_doubt_note_counted_as_junk_fails_invariant_nine(
        tmp_path) -> None:
    """S5's split, gated: a real note read imperfectly is never junk."""
    conn, db_path, sources = build_valid(tmp_path, tracks=[[
        on(60), on(60, t=240), off(60, t=240)]])
    conn.execute("UPDATE tEncoding SET junk_notes = 1")
    result = _run(tmp_path, conn, db_path, sources)
    assert 9 in _invariants(result)
    assert any("release_doubt notes are NOT junk" in v.message
               for v in result.violations)


def check_a_tampered_note_fails_invariant_ten(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tNote SET onset_tick = onset_tick + 3 WHERE ID = 1")
    result = _run(tmp_path, conn, db_path, sources)
    assert 10 in _invariants(result)


def check_a_drifted_source_file_fails_invariant_ten(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.execute("UPDATE tSource SET sha256 = 'not the real digest'")
    result = _run(tmp_path, conn, db_path, sources)
    assert 10 in _invariants(result)
    assert any("changed since the load" in v.message for v in result.violations)


def check_the_constraint_stripper_actually_strips() -> None:
    """A toothless stripper would make every stripped reject vacuous."""
    stripped = stripped_ddl()
    assert "CHECK (" not in stripped and "UNIQUE (" not in stripped
    assert "CREATE TABLE tMovement" in stripped


def check_certify_refuses_a_missing_exclusions_roster(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    conn.commit()
    conn.close()
    with pytest.raises(AssertionError, match="exclusions roster not found"):
        certify(db_path=db_path, sources_dir=sources,
                exclusions_path=str(tmp_path / "absent.yaml"))
