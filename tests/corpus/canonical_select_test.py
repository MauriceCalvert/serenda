"""Phases 5-6 -- the quality vector and the declarative selection engine.

Two rejects carry the most weight. S14: a rule keying on a raw count is refused at
LOAD, because an encoding with a written-out repeat must not read as richer. S10.5: an
operator pin survives recomputation -- the whole point of a hand-pinned choice.

RE-KEYED ONTO THE ENTITY MODEL. The verdict is `tMovement.preferred` +
`preference_reason` (E14); `tEncoding.is_canonical` is gone with the table. The set the
verdict ranges over is the QUERY `(tFile.work, tMovement.ordinal)` (E18), never a stored
fusion -- which is why a competition here is built as TWO FILES of one work rather than
two encodings of one movement. Quality is computed by `movement_quality.measure_quality`
and passed in, never stored: E14 kept the verdict and dropped the workings.
"""
from __future__ import annotations

import os

import pytest

from canonical_fixture import (RAN_AT, fresh_db, load_into, make_file, off, on,
                               prefer_all)
from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_select import select_preferred
from corpus.tools.canonical.movement_quality import measure_quality
from corpus.tools.canonical.selection_engine import choose, load_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "selection_rules.yaml"))
_PPQ = 480


def _percussion_track(count: int, clean: int):
    track = []
    for i in range(clean):
        track += [on(60 + (i % 12), t=0 if i else 0), off(60 + (i % 12), t=120)]
    for _ in range(count):
        track += [on(36, ch=9), off(36, t=120, ch=9)]
    return track


def _measured(tmp_path, *, tracks, ppq: int = _PPQ, name: str = "bwv0846_01.mid"):
    """Load one file through the merged pass, quantise it, and measure its movement."""
    path = make_file(str(tmp_path / name), tracks=tracks, ppq=ppq)
    conn = load_into(fresh_db(), path, number="846", title="Prelude")
    quantise_all(conn, ran_at=RAN_AT)
    return conn, measure_quality(conn)


# --- the quality vector ------------------------------------------------------------

def check_is_junk_flips_only_above_the_budget(tmp_path) -> None:
    """REJECT: exactly JUNK_MAX is NOT junk -- the gate is strictly greater."""
    conn, quality = _measured(tmp_path, tracks=[_percussion_track(2, 98)])
    vector = quality[1]
    assert (vector.junk_notes, vector.notes) == (2, 100)
    assert vector.junk_notes / vector.notes == JUNK_MAX and vector.is_junk == 0


def check_release_doubt_never_counts_toward_junk(tmp_path) -> None:
    """S10.9's reject: a real note read imperfectly is not a note that should not
    sound."""
    conn, quality = _measured(tmp_path, tracks=[[on(60), on(60, t=240), off(60, t=240)]])
    assert (quality[1].junk_notes, quality[1].is_junk) == (0, 0)
    assert conn.execute("SELECT COUNT(*) FROM tNoteReleaseDoubt").fetchone()[0] == 1


def check_grid_class_flags_an_off_grid_onset(tmp_path) -> None:
    # ppq 1024: one tick is 1/4096 of a whole note, which neither grid represents,
    # so an odd tick is genuinely off-grid (at ppq 480 nothing can be).
    _conn, quality = _measured(tmp_path, ppq=1024, tracks=[[
        on(60), off(60, t=1024), on(62, t=1), off(62, t=100)]])
    assert (quality[1].grid_class, quality[1].onsets_displaced) == ("flagged", 1)


def check_grid_class_is_coarse_when_every_onset_is_binary(tmp_path) -> None:
    _conn, quality = _measured(tmp_path, tracks=[[
        on(60), off(60, t=480), on(62), off(62, t=240)]])
    assert (quality[1].grid_class, quality[1].onsets_displaced) == ("coarse", 0)


# --- the rules file ----------------------------------------------------------------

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


def check_a_ranked_key_naming_an_unknown_column_is_refused(tmp_path) -> None:
    """REJECT: such a key sorts every candidate equal and vanishes without a word."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: quantise_quality\n    kind: ranked\n"
                     "    keys:\n      - {column: tick_hi, order: desc}\n")
    with pytest.raises(AssertionError, match="raw count|not a column"):
        load_rules(path)


# --- the engine, on hand-built candidates ------------------------------------------
#
# `_candidate` mirrors canonical_select._QUALITY plus the bookkeeping keys the writer
# adds. `is_canonical`/`canonical_reason` became `preferred`/`preference_reason` with
# E14, and `tracks`/`tempo_events` are gone entirely -- transport (E5) and tempo (E13).

def _candidate(**kwargs) -> dict:
    base = dict(ID=1, file=1, path="x.mid", notes=100, actuators=1,
                grid_class="coarse", onsets_displaced=0, duration_doubt=0,
                metre_reliable=1, onset_dispersion=0.0, nonbinary_durations=0,
                is_junk=0, preferred=0, preference_reason=None, pinned=False)
    base.update(kwargs)
    return base


def check_quality_ranking_prefers_the_cleaner_encoding() -> None:
    rules = load_rules(_RULES)
    clean = _candidate(ID=1, file=1, path="a.mid")
    dirty = _candidate(ID=2, file=2, path="b.mid", grid_class="flagged",
                       onsets_displaced=40)
    winner, reason = choose([dirty, clean], rules=rules)
    assert (winner["ID"], reason) == (1, "quantise_quality")


def check_a_written_out_repeat_does_not_win_on_length() -> None:
    """S14, made falsifiable: the same music written out twice has twice the notes
    AND twice the doubtful ones. Per note the two are identical, so the ratio must
    tie and a later rule must decide -- a RAW count key would hand it to the longer
    one. The named_source rule settles it here, proving the counts did not."""
    rules = load_rules(_RULES)
    short = _candidate(ID=1, file=1, path="/x/bwv0846_01.mid", notes=100,
                       duration_doubt=4, onsets_displaced=2)
    repeat = _candidate(ID=2, file=2, path="/x/Prelude in C, BWV846.mid",
                        notes=200, duration_doubt=8, onsets_displaced=4)
    winner, reason = choose([short, repeat], rules=rules)
    assert (winner["ID"], reason) == (2, "named_source")


def check_a_worse_per_note_rate_loses_however_short_the_encoding() -> None:
    """The other half of the ratio: fewer doubtful notes in absolute terms must not
    win when the RATE is worse. This is the test that fails if `ratio` is dropped."""
    rules = load_rules(_RULES)
    dense_but_clean = _candidate(ID=1, file=1, path="a.mid", notes=1000,
                                 duration_doubt=10)          # 1%
    short_and_dirty = _candidate(ID=2, file=2, path="b.mid", notes=20,
                                 duration_doubt=5)           # 25%
    winner, reason = choose([short_and_dirty, dense_but_clean], rules=rules)
    assert (winner["ID"], reason) == (1, "quantise_quality")


def check_named_source_breaks_a_quality_tie() -> None:
    rules = load_rules(_RULES)
    bare = _candidate(ID=1, file=1, path="/x/bwv0846_01.mid")
    named = _candidate(ID=2, file=2, path="/x/Prelude in C, BWV846.mid")
    winner, reason = choose([bare, named], rules=rules)
    assert (winner["ID"], reason) == (2, "named_source")


def check_only_file_names_its_reason() -> None:
    """A competition set of one still records WHY it was preferred.

    `only_encoding` became `only_file` with E2: there is no encoding entity, and the set
    has one member because the work has one file carrying that ordinal."""
    rules = load_rules(_RULES)
    winner, reason = choose([_candidate()], rules=rules)
    assert (winner["ID"], reason) == (1, "only_file")


# --- selection over a real two-file competition set ---------------------------------

def _two_file_work(tmp_path) -> tuple:
    """One work, ONE ordinal, TWO files -- E18's competition set, built as the model
    builds it. The bwv-style name and the named-collection name are the two families the
    `named_source` tiebreak distinguishes."""
    bare = make_file(str(tmp_path / "bwv0846_01.mid"),
                     tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    rival = make_file(str(tmp_path / "Prelude in C, BWV846.mid"),
                      tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    conn = load_into(fresh_db(), bare, number="846", title="Prelude")
    _second_file(conn, rival)
    quantise_all(conn, ran_at=RAN_AT)
    return conn, bare, rival


def _second_file(conn, path: str) -> None:
    """Load a second file of the SAME work into an already-populated connection."""
    from corpus.tools.canonical.file_plan import plan_file
    from corpus.tools.canonical.file_writer import write_file
    from corpus.tools.canonical.midi_load.source_reader import read_source
    from corpus.tools.canonical.source_names import SourceName
    from canonical_fixture import _INSTRUMENTS, _RULES as _MOVEMENT_RULES
    derivation = conn.execute("SELECT MIN(ID) FROM tDerivation").fetchone()[0]
    roster = {name: int(i) for i, name in conn.execute(
        "SELECT ID, name FROM tInstrument")}
    parse = read_source(path=path)
    name = SourceName(path=path, catalog="BWV", number="846", letter="", ordinal=1,
                      authority="filename", confidence=1.0, title="", shift_group="")
    plan = plan_file(parse=parse, name=name, work_id=1, catalog_number="846",
                     rules=_MOVEMENT_RULES, instruments=_INSTRUMENTS,
                     catalogue_movements={}, source_family="named")
    write_file(conn, plan=plan, sha256=parse.sha256, ppq=parse.ppq,
               midi_format=parse.midi_format, imported=RAN_AT,
               derivation=int(derivation), instruments=roster)


def _pins(tmp_path, *, path: str | None) -> str:
    out = str(tmp_path / "pins.yaml")
    with open(out, "w", encoding="utf-8") as handle:
        # single-quoted: a Windows path's backslashes are literal, not escapes
        handle.write("pins: []\n" if path is None else
                     f"pins:\n  - movement: 'BWV/846/1'\n    source: '{path}'\n")
    return out


def check_exactly_one_movement_of_the_set_is_preferred(tmp_path) -> None:
    """E18's gate in the writer rather than in certify: two readings of one (work,
    ordinal) compete, and exactly one wins."""
    conn, _bare, _rival = _two_file_work(tmp_path)
    select_preferred(conn, rules_path=_RULES, pins_path=_pins(tmp_path, path=None),
                     ran_at=RAN_AT, quality=measure_quality(conn))
    assert conn.execute(
        "SELECT COUNT(*) FROM tMovement WHERE preferred = 1").fetchone()[0] == 1


def check_operator_pin_beats_quality_and_survives_a_rerun(tmp_path) -> None:
    """S10.5: a RECOMPUTATION over the unchanged pins file never moves the pin, even
    with --adopt, and never leaves a second preferred movement behind."""
    conn, bare, _rival = _two_file_work(tmp_path)
    pins = _pins(tmp_path, path=bare)
    report = select_preferred(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT,
                              quality=measure_quality(conn))
    assert report.pinned == 1
    pinned = conn.execute(
        "SELECT m.ID FROM tMovement m JOIN tFile f ON f.ID = m.file "
        "WHERE f.path = ?", (bare,)).fetchone()[0]
    assert conn.execute(
        "SELECT ID, preference_reason FROM tMovement WHERE preferred = 1"
    ).fetchall() == [(pinned, "operator")]
    select_preferred(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT,
                     quality=measure_quality(conn), adopt=True)
    assert conn.execute(
        "SELECT ID, preference_reason FROM tMovement WHERE preferred = 1"
    ).fetchall() == [(pinned, "operator")]


def check_a_pin_naming_no_file_fails_loudly(tmp_path) -> None:
    """REJECT: a pin that selects nothing. Silently ignoring it would let a hand-made
    operator decision evaporate at the next rebuild without a word."""
    conn, _bare, _rival = _two_file_work(tmp_path)
    pins = _pins(tmp_path, path=str(tmp_path / "nonesuch.mid"))
    with pytest.raises(AssertionError, match="not a file holding that movement"):
        select_preferred(conn, rules_path=_RULES, pins_path=pins, ran_at=RAN_AT,
                         quality=measure_quality(conn))


def check_a_changed_winner_is_reported_not_swapped(tmp_path) -> None:
    """Selection never silently re-points a movement a previous run settled: without
    `--adopt` the disagreement is REPORTED, so a rebuild cannot quietly move the corpus
    under a consumer that pinned an id."""
    conn, _bare, rival = _two_file_work(tmp_path)
    prefer_all(conn)                       # both movements preferred: a stale state
    conn.execute("UPDATE tMovement SET preferred = 0, preference_reason = NULL "
                 "WHERE file = (SELECT ID FROM tFile WHERE path = ?)", (rival,))
    report = select_preferred(conn, rules_path=_RULES,
                              pins_path=_pins(tmp_path, path=None), ran_at=RAN_AT,
                              quality=measure_quality(conn))
    assert report.would_change, "a moved winner was applied instead of reported"
    assert conn.execute(
        "SELECT preference_reason FROM tMovement WHERE preferred = 1"
    ).fetchone()[0] == "only_file"
