"""Phases 5-6 -- the quality vector and the declarative selection engine.

Two rejects carry the most weight. S14: a rule keying on a raw count is refused at
LOAD, because an encoding with a written-out repeat must not read as richer. S10.5: an
operator pin survives recomputation -- the whole point of a hand-pinned choice.
"""
from __future__ import annotations

import os

import pytest

from canonical_fixture import RAN_AT, load_fixture, make_file, off, on
from corpus.tools.canonical.midi_load.load_source import load_file
from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_select import select_canonical
from corpus.tools.canonical.encoding_quality import measure_quality
from corpus.tools.canonical.selection_engine import choose, load_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "selection_rules.yaml"))
_PINS = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "operator_pins.yaml"))
_PPQ = 480


def _movement(conn, *, number: str = "846", ordinal: int = 1) -> int:
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) "
                 "VALUES ('seg', 'test', ?)", (RAN_AT,))
    work = conn.execute(
        "INSERT INTO tWork (catalog, catalog_number, variant, title) "
        "VALUES ('BWV', ?, '', 'Test')", (number,)).lastrowid
    return int(conn.execute(
        "INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
        "boundary_confidence, derivation) VALUES (?, ?, '', 'filename', 0.9, "
        "(SELECT MAX(ID) FROM tDerivation))", (work, ordinal)).lastrowid)


def _encode(conn, *, movement: int, source: int, notes: int) -> int:
    hi = conn.execute("SELECT COALESCE(MAX(release_tick), 0) + 1 FROM tNote n "
                      "JOIN tTrack t ON n.track = t.ID WHERE t.source = ?",
                      (source,)).fetchone()[0]
    return int(conn.execute(
        "INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, channels, "
        "notes) VALUES (?, ?, 0, ?, 1, 1, ?)",
        (movement, source, hi, notes)).lastrowid)


def _percussion_track(count: int, clean: int):
    track = []
    for i in range(clean):
        track += [on(60 + (i % 12), t=0 if i else 0), off(60 + (i % 12), t=120)]
    for _ in range(count):
        track += [on(36, ch=9), off(36, t=120, ch=9)]
    return track


def check_is_junk_flips_only_above_the_budget(tmp_path) -> None:
    """REJECT: exactly JUNK_MAX is NOT junk -- the gate is strictly greater."""
    conn = load_fixture(tmp_path, tracks=[_percussion_track(2, 98)], ppq=_PPQ)
    movement = _movement(conn)
    encoding = _encode(conn, movement=movement, source=1, notes=100)
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    junk, is_junk, notes = conn.execute(
        "SELECT junk_notes, is_junk, notes FROM tEncoding WHERE ID = ?",
        (encoding,)).fetchone()
    assert (junk, notes) == (2, 100)
    assert junk / notes == JUNK_MAX and is_junk == 0


def check_release_doubt_never_counts_toward_junk(tmp_path) -> None:
    """S10.9's reject: a real note read imperfectly is not a note that should not
    sound."""
    track = [on(60), on(60, t=240), off(60, t=240)]
    conn = load_fixture(tmp_path, tracks=[track], ppq=_PPQ)
    movement = _movement(conn)
    _encode(conn, movement=movement, source=1, notes=2)
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    assert conn.execute("SELECT junk_notes, is_junk FROM tEncoding").fetchone() == (
        0, 0)
    assert conn.execute(
        "SELECT COUNT(*) FROM tNoteReleaseDoubt").fetchone()[0] == 1


def check_grid_class_flags_an_off_grid_onset(tmp_path) -> None:
    # ppq 1024: one tick is 1/4096 of a whole note, which neither grid represents,
    # so an odd tick is genuinely off-grid (at ppq 480 nothing can be).
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=1024),
                                           on(62, t=1), off(62, t=100)]], ppq=1024)
    movement = _movement(conn)
    _encode(conn, movement=movement, source=1, notes=2)
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    assert conn.execute(
        "SELECT grid_class, onsets_displaced FROM tEncoding").fetchone() == (
        "flagged", 1)


def check_grid_class_is_coarse_when_every_onset_is_binary(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480),
                                           on(62), off(62, t=240)]], ppq=_PPQ)
    movement = _movement(conn)
    _encode(conn, movement=movement, source=1, notes=2)
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    assert conn.execute(
        "SELECT grid_class, onsets_displaced FROM tEncoding").fetchone() == (
        "coarse", 0)


def check_rules_refuse_a_raw_count_key(tmp_path) -> None:
    """REJECT (S14): written-out repeats must not make an encoding look richer."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: quantise_quality\n    kind: ranked\n"
                     "    keys:\n      - {column: notes, order: desc}\n")
    with pytest.raises(AssertionError, match="raw count"):
        load_rules(path)


def check_rules_refuse_an_unknown_kind(tmp_path) -> None:
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: whatever\n    kind: coin_flip\n")
    with pytest.raises(AssertionError, match="unknown rule kind"):
        load_rules(path)


def _candidate(**kwargs) -> dict:
    base = dict(ID=1, source=1, path="x.mid", notes=100, tracks=1,
                grid_class="coarse", onsets_displaced=0, duration_doubt=0,
                metre_reliable=1, gate_constant=0, onset_dispersion=0.0,
                tempo_events=1, nonbinary_durations=0, is_junk=0, is_canonical=0,
                canonical_reason=None, pinned=False)
    base.update(kwargs)
    return base


def check_quality_ranking_prefers_the_cleaner_encoding() -> None:
    rules = load_rules(_RULES)
    clean = _candidate(ID=1, source=1, path="a.mid")
    dirty = _candidate(ID=2, source=2, path="b.mid", grid_class="flagged",
                       onsets_displaced=40)
    winner, reason = choose([dirty, clean], rules=rules)
    assert (winner["ID"], reason) == (1, "quantise_quality")


def check_a_written_out_repeat_does_not_win_on_length() -> None:
    """S14, made falsifiable: the same music written out twice has twice the notes
    AND twice the doubtful ones. Per note the two are identical, so the ratio must
    tie and a later rule must decide -- a RAW count key would hand it to the longer
    one. The named_source rule settles it here, proving the counts did not."""
    rules = load_rules(_RULES)
    short = _candidate(ID=1, source=1, path="/x/bwv0846_01.mid", notes=100,
                       duration_doubt=4, onsets_displaced=2, tempo_events=3)
    repeat = _candidate(ID=2, source=2, path="/x/Prelude in C, BWV846.mid",
                        notes=200, duration_doubt=8, onsets_displaced=4,
                        tempo_events=6)
    winner, reason = choose([short, repeat], rules=rules)
    assert (winner["ID"], reason) == (2, "named_source")


def check_a_worse_per_note_rate_loses_however_short_the_encoding() -> None:
    """The other half of the ratio: fewer doubtful notes in absolute terms must not
    win when the RATE is worse. This is the test that fails if `ratio` is dropped."""
    rules = load_rules(_RULES)
    dense_but_clean = _candidate(ID=1, source=1, path="a.mid", notes=1000,
                                 duration_doubt=10)          # 1%
    short_and_dirty = _candidate(ID=2, source=2, path="b.mid", notes=20,
                                 duration_doubt=5)           # 25%
    winner, reason = choose([short_and_dirty, dense_but_clean], rules=rules)
    assert (winner["ID"], reason) == (1, "quantise_quality")


def check_a_ranked_key_naming_an_unknown_column_is_refused(tmp_path) -> None:
    """REJECT: such a key sorts every candidate equal and vanishes without a word."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: quantise_quality\n    kind: ranked\n"
                     "    keys:\n      - {column: tick_hi, order: desc}\n")
    with pytest.raises(AssertionError, match="raw count|not a column"):
        load_rules(path)


def check_named_source_breaks_a_quality_tie() -> None:
    rules = load_rules(_RULES)
    bare = _candidate(ID=1, source=1, path="/x/bwv0846_01.mid")
    named = _candidate(ID=2, source=2, path="/x/Prelude in C, BWV846.mid")
    winner, reason = choose([bare, named], rules=rules)
    assert (winner["ID"], reason) == (2, "named_source")


def check_only_encoding_names_its_reason() -> None:
    rules = load_rules(_RULES)
    winner, reason = choose([_candidate()], rules=rules)
    assert (winner["ID"], reason) == (1, "only_encoding")


def _two_source_movement(conn, tmp_path) -> tuple[int, int, str]:
    """A movement with two real encodings, on two real sources."""
    path = conn.execute("SELECT path FROM tSource").fetchone()[0]
    second = make_file(str(tmp_path / "rival.mid"), tracks=[[on(60), off(60, t=480)]])
    derivation = conn.execute("SELECT MIN(ID) FROM tDerivation").fetchone()[0]
    load_file(conn, path=second, derivation=int(derivation), imported=RAN_AT)
    movement = _movement(conn)
    first = _encode(conn, movement=movement, source=1, notes=1)
    _encode(conn, movement=movement, source=2, notes=1)
    return movement, first, path


def check_operator_pin_beats_quality_and_survives_a_rerun(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    movement, pinned, path = _two_source_movement(conn, tmp_path)
    assert movement > 0
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    pins = str(tmp_path / "pins.yaml")
    with open(pins, "w", encoding="utf-8") as handle:
        # single-quoted: a Windows path's backslashes are literal, not escapes
        handle.write(f"pins:\n  - movement: 'BWV/846//1'\n    source: '{path}'\n")
    report = select_canonical(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT)
    assert report.pinned == 1
    assert conn.execute(
        "SELECT ID, canonical_reason FROM tEncoding WHERE is_canonical = 1"
    ).fetchone() == (pinned, "operator")
    # S10.5: a RECOMPUTATION over the unchanged pins file never moves the pin, even
    # with --adopt, and never leaves a second canonical behind.
    select_canonical(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT,
                     adopt=True)
    assert conn.execute(
        "SELECT ID, canonical_reason FROM tEncoding WHERE is_canonical = 1"
    ).fetchall() == [(pinned, "operator")]


def check_removing_a_pin_from_the_file_releases_the_movement(tmp_path) -> None:
    """The pins FILE is the declaration: setting a pin must be reversible, and the
    release must leave exactly one canonical, not two."""
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    movement, pinned, path = _two_source_movement(conn, tmp_path)
    assert movement > 0
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    pins = str(tmp_path / "pins.yaml")
    with open(pins, "w", encoding="utf-8") as handle:
        handle.write(f"pins:\n  - movement: 'BWV/846//1'\n    source: '{path}'\n")
    select_canonical(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT)
    released = select_canonical(conn, rules_path=_RULES, pins_path=_PINS,
                                ran_at=RAN_AT, adopt=True)
    assert released.pinned == 0
    rows = conn.execute(
        "SELECT ID, canonical_reason FROM tEncoding WHERE is_canonical = 1"
    ).fetchall()
    assert len(rows) == 1 and rows[0][1] != "operator"


def check_a_pin_naming_a_junk_encoding_fails_loudly(tmp_path) -> None:
    """REJECT: S10.3 makes the non-junk gate unconditional, so a pin that certify
    would reject must fail HERE, naming the conflict -- not produce a build that
    dies in the gate, and not quietly weaken the gate."""
    conn = load_fixture(tmp_path, tracks=[_percussion_track(20, 20)], ppq=_PPQ)
    movement, junk, path = _two_source_movement(conn, tmp_path)
    assert movement > 0
    conn.execute("UPDATE tEncoding SET notes = 40 WHERE ID = ?", (junk,))
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    assert conn.execute("SELECT is_junk FROM tEncoding WHERE ID = ?",
                        (junk,)).fetchone()[0] == 1
    pins = str(tmp_path / "pins.yaml")
    with open(pins, "w", encoding="utf-8") as handle:
        handle.write(f"pins:\n  - movement: 'BWV/846//1'\n    source: '{path}'\n")
    with pytest.raises(AssertionError, match="whose encoding is JUNK"):
        select_canonical(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT)


def check_a_pin_naming_no_encoding_fails_loudly(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    movement = _movement(conn)
    _encode(conn, movement=movement, source=1, notes=1)
    measure_quality(conn, ran_at=RAN_AT)
    pins = str(tmp_path / "pins.yaml")
    with open(pins, "w", encoding="ascii") as handle:
        handle.write('pins:\n  - movement: "BWV/846//1"\n    source: "absent.mid"\n')
    with pytest.raises(AssertionError, match="not an encoding"):
        select_canonical(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT)


def check_a_changed_winner_is_reported_not_swapped(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    movement, stale, _ = _two_source_movement(conn, tmp_path)
    assert movement > 0
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    select_canonical(conn, rules_path=_RULES, pins_path=_PINS, ran_at=RAN_AT)
    conn.execute("UPDATE tEncoding SET grid_class = 'flagged', onsets_displaced = 9 "
                 "WHERE ID = ?", (stale,))
    report = select_canonical(conn, rules_path=_RULES, pins_path=_PINS,
                              ran_at=RAN_AT)
    assert len(report.would_change) == 1 and "would pick" in report.would_change[0]
    assert conn.execute(
        "SELECT ID FROM tEncoding WHERE is_canonical = 1").fetchone() == (stale,)
    adopted = select_canonical(conn, rules_path=_RULES, pins_path=_PINS,
                               ran_at=RAN_AT, adopt=True)
    assert not adopted.would_change
    assert conn.execute(
        "SELECT ID FROM tEncoding WHERE is_canonical = 1").fetchone() != (stale,)


def check_a_junk_encoding_never_wins_beside_a_clean_sibling(tmp_path) -> None:
    """S5/S10.3: the clean encoding wins even when the junk one is otherwise fine."""
    conn = load_fixture(tmp_path, tracks=[_percussion_track(20, 20)], ppq=_PPQ)
    movement, dirty, _ = _two_source_movement(conn, tmp_path)
    conn.execute("UPDATE tEncoding SET notes = 40 WHERE ID = ?", (dirty,))
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    assert conn.execute("SELECT is_junk FROM tEncoding WHERE ID = ?",
                        (dirty,)).fetchone()[0] == 1
    select_canonical(conn, rules_path=_RULES, pins_path=_PINS, ran_at=RAN_AT)
    chosen = conn.execute(
        "SELECT ID FROM tEncoding WHERE is_canonical = 1").fetchall()
    assert [r[0] for r in chosen] != [dirty] and len(chosen) == 1
