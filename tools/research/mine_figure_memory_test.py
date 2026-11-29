"""Figure memory M1.0's shared infrastructure (figure_memory.md sec 2.1): the registration, the corpus reader,
the actuators family and the CLI -- each shown REFUSING what it must refuse (E007).

No corpus: the reader and the family run against an in-memory SQLite carrying only the columns they query, with
hand-built movements whose faults are known. The registration fixtures are the COMMITTED file, mutated.
"""
from __future__ import annotations

import sqlite3
import sys
import uuid
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_corpus as fc            # noqa: E402
import figure_memory_registration as fr      # noqa: E402
import mine_figure_memory as mf              # noqa: E402
import nvoice_corpus as nc                   # noqa: E402
from figure_memory_item import Corpus, ItemCheck, ItemResult   # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
_SCHEMA = """
CREATE TABLE vMovement (ID INTEGER, catalog TEXT, catalog_number TEXT, ordinal INTEGER);
CREATE TABLE tFile (ID INTEGER PRIMARY KEY, ppq INTEGER);
CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, file INTEGER, time_num INTEGER, time_den INTEGER, genre TEXT);
CREATE TABLE tMovementMetre (movement INTEGER, at_tick INTEGER, num INTEGER, den INTEGER);
CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INTEGER, ordinal INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INTEGER, midiNote INTEGER, onset_tick INTEGER,
                    release_tick INTEGER, Offset REAL, bar INTEGER, Duration REAL, durationDoubt INTEGER);
CREATE TABLE tNoteJunk (note INTEGER);
"""
PILOT = nc.population("m1_pilot").members


def _db(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(_SCHEMA)
    return conn


def _add(conn: sqlite3.Connection, mid: int, key: nc.MovementKey, actuators: list[list[tuple[float, int]]], *,
         metre_rows: int = 0, bar_shift: int = 0) -> None:
    """One 4/4 movement: each actuator a list of (onset in whole notes, midi), a sixteenth long each.
    `bar_shift` stores every note one bar off, what a rotated bar clock looks like."""
    conn.execute("INSERT INTO vMovement VALUES (?, ?, ?, ?)", (mid, key.catalog, key.number, key.ordinal))
    conn.execute("INSERT INTO tFile VALUES (?, ?)", (mid, _PPQ))
    conn.execute("INSERT INTO tMovement VALUES (?, ?, 4, 4, 'prelude')", (mid, mid))
    for i in range(metre_rows):
        conn.execute("INSERT INTO tMovementMetre VALUES (?, ?, 3, 4)", (mid, (i + 1) * _WHOLE))
    for ordinal, notes in enumerate(actuators, start=1):
        actuator = mid * 100 + ordinal
        conn.execute("INSERT INTO tActuator VALUES (?, ?, ?)", (actuator, mid, ordinal))
        for onset, midi in notes:
            tick = round(onset * _WHOLE)
            conn.execute("INSERT INTO tNote (actuator, midiNote, onset_tick, release_tick, Offset, bar, Duration, "
                         "durationDoubt) VALUES (?, ?, ?, ?, ?, ?, 0.0625, 0)",
                         (actuator, midi, tick, tick + _WHOLE // 16, onset, int(onset) + 1 + bar_shift))


def _two_hands() -> list[list[tuple[float, int]]]:
    return [[(i / 8, 72 + i % 3) for i in range(16)], [(i / 2, 48) for i in range(4)]]


def _pilot_db(*, skip: nc.MovementKey | None = None) -> sqlite3.Connection:
    """Every m1_pilot member (bar `skip`) as a clean two-hand movement; a test then spoils one."""
    conn = _db()
    for mid, key in enumerate(PILOT, start=1):
        _add(conn, mid, key, _two_hands())
    if skip is not None:
        conn.execute("DELETE FROM vMovement WHERE catalog_number = ?", (skip.number,))
    return conn


# ---- the registration ---------------------------------------------------------------------------------------

def _registration() -> dict:
    return yaml.safe_load((fr.HOME / "preregistration.yaml").read_text(encoding="utf-8"))


def check_the_committed_registration_reads_whole() -> None:
    reg = fr.read()
    assert list(reg.items) == [s.name for s in mf.ITEMS] and len(reg.sha256) == 64
    assert reg.refusals["m1_carry"] == {fc.REFUSE_METRE_CHANGE}     # CARRY reads double stops as the pilot does
    assert reg.populations("f1_carry") == {"reproduce": "m1_pilot", "read": "m1_carry"}


def check_a_registration_with_an_extra_or_missing_key_is_refused(tmp_path: Path) -> None:
    mutations = (
        lambda d: d.update(bands={}),                                         # an extra top-level key
        lambda d: d.pop("refusals"),                                          # a missing one
        lambda d: d["items"]["f4_weak_attacks"]["prior"].update(bars_plus=1),  # an extra key in a block
        lambda d: d["items"]["f4_weak_attacks"]["prior"].pop("held"),         # a missing one
        lambda d: d["items"].pop("f8_rub"),                                   # an item missing
        lambda d: d["items"].update(f9_extra={"populations": {"read": "prel2fig"}}),
        lambda d: d["items"]["f1_carry"]["prior"]["rows"][0].pop("pattern"),  # a prior row missing a statistic
        lambda d: d["items"]["f1_carry"]["prior"]["rows"].pop(),              # a pilot member with no row
        lambda d: d["items"]["f7_echo"]["prior"].update(band=[0.1, 0.2]),     # a band M1.0 does not register
        lambda d: d["items"]["f7_echo"]["prior"].update(value=1.39),          # a share outside [0, 1]
        lambda d: d["items"]["f3_hand_carry"]["decision_rule"].update(stands_iff="own_below_half"),
        lambda d: d["items"]["f1_carry"]["regime_rule"].update(unclassified_margin=0.3),   # margin past the threshold
        lambda d: d["refusals"].update(m1_pilot=["metre_change", "hunch"]),   # a refusal the reader lacks
        lambda d: d["refusals"].update(inv2fig=["metre_change"]),             # registered, never read
        lambda d: d["refusals"].pop("accepted_2v_preludes"),                  # read, never registered
        lambda d: d["items"]["f6_voicing"]["populations"].update(read="no_such_population"),
        lambda d: d.update(version=2),
    )
    for mutate in mutations:
        raw = _registration()
        mutate(raw)
        (tmp_path / "preregistration.yaml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
        with pytest.raises(AssertionError):
            fr.read(tmp_path)


# ---- the reader ---------------------------------------------------------------------------------------------

def check_a_population_member_absent_from_the_corpus_stops_the_read() -> None:
    missing = PILOT[-1]
    with pytest.raises(AssertionError, match=missing.label):
        fc.read_population(_pilot_db(skip=missing), "m1_pilot", refuse={fc.REFUSE_METRE_CHANGE})


def check_a_metre_change_is_refused_and_counted() -> None:
    conn = _pilot_db(skip=PILOT[2])
    _add(conn, 99, PILOT[2], _two_hands(), metre_rows=2)
    read = fc.read_population(conn, "m1_pilot", refuse={fc.REFUSE_METRE_CHANGE})
    counts = read.counts()
    assert counts["members"] == len(PILOT) and counts["read"] == len(PILOT) - 1
    assert counts["refused"] == [{"movement": PILOT[2].as_triple(), "reasons": ["metre_change: 2 tMovementMetre row(s)"]}]
    with pytest.raises(AssertionError, match="tMovementMetre"):
        fc.read_population(conn, "m1_pilot", refuse=())    # never read in bars at one length unregistered


def check_a_double_stopping_actuator_is_refused_and_counted() -> None:
    conn = _pilot_db(skip=PILOT[4])
    hands = _two_hands()
    hands[1].append((0.0, 55))                            # the lower hand strikes two notes at the downbeat
    _add(conn, 99, PILOT[4], hands)
    read = fc.read_population(conn, "m1_pilot", refuse={fc.REFUSE_METRE_CHANGE, fc.REFUSE_DOUBLE_STOP})
    assert [r.key for r in read.refused] == [PILOT[4]] and len(read.movements) == len(PILOT) - 1
    assert read.refused[0].reasons == ("double_stop: actuator 2 strikes 1 onset(s) doubled, widest 2",)
    kept = fc.read_population(conn, "m1_pilot", refuse={fc.REFUSE_METRE_CHANGE})
    doubled = next(m for m in kept.movements if m.key == PILOT[4])
    assert not kept.refused and [(a.double_stops, a.widest) for a in doubled.actuators] == [(0, 1), (1, 2)]


def check_an_unimplemented_refusal_is_refused() -> None:
    with pytest.raises(AssertionError, match="not implemented"):
        fc.read_population(_pilot_db(), "m1_pilot", refuse={"hunch"})


def check_a_note_outside_its_stored_bar_stops_the_read() -> None:
    conn = _db()
    _add(conn, 1, PILOT[0], _two_hands(), bar_shift=1)
    with pytest.raises(AssertionError, match="bar clocks disagree"):
        fc.read_movement(conn, PILOT[0], refuse=())


def check_the_reader_reads_positions_in_whole_notes_and_bars() -> None:
    conn = _db()
    _add(conn, 1, PILOT[0], [[(0.0, 60), (1.25, 62)], [(0.5, 48)]])
    m = fc.read_movement(conn, PILOT[0], refuse=())
    assert isinstance(m, fc.FmMovement) and m.metre == (4, 4) and m.bar_len == 1.0 and m.n_bars == 2
    assert [(n.actuator, n.bar, n.in_bar, n.midi) for n in m.notes] == [(1, 1, 0.0, 60), (2, 1, 0.5, 48), (1, 2, 0.25, 62)]
    assert m.notes[0].gate == 1 / 16 and m.notes[0].duration == 0.0625 and not m.notes[0].duration_doubt


# ---- the actuators family (the population schema's must-reject) ---------------------------------------------

def check_the_actuators_family_refuses_an_unlisted_actuator_count() -> None:
    conn = _db()
    three = [[(0.0, 72)], [(0.0, 60)], [(0.0, 48)]]
    _add(conn, 1, PILOT[0], three)
    verdict, piece = nc.select_actuators(conn, PILOT[0], (2, 4))
    assert piece is None and not verdict.accepted and verdict.reasons == ("3 actuators, not one of [2, 4]",)
    assert nc.select_actuators(conn, PILOT[0], (2, 3, 4))[0].accepted
    pilot = nc.population("m1_pilot")
    lone = nc.subset(pilot, [PILOT[0]], name="lone", design_bars=None, cite="fixture")
    assert nc.judge(conn, PILOT[0], lone)[0].accepted
    five = _db()
    _add(five, 1, PILOT[0], three + [[(0.0, 36)], [(0.0, 24)]])
    assert nc.judge(five, PILOT[0], lone)[0].reasons == ("5 actuators, not one of [2, 3, 4]",)


def check_the_actuators_family_refuses_a_refused_source_and_an_unbarred_movement() -> None:
    conn = _db()
    cello = nc.MovementKey("BWV", "1007", 1)
    _add(conn, 1, cello, _two_hands())
    assert "solo string source" in nc.select_actuators(conn, cello, (2,))[0].reasons
    conn.execute("UPDATE tNote SET bar = NULL WHERE ID = 1")
    assert nc.REASON_UNBARRED in nc.select_actuators(conn, cello, (2,))[0].reasons


def check_an_actuators_population_assembles_no_piece() -> None:
    with pytest.raises(AssertionError, match="figure_memory_corpus"):
        nc.load_population(_pilot_db(), nc.population("m1_pilot"))


def check_the_m1_populations_are_the_sets_the_design_names() -> None:
    """m1_pilot is the pilot probe's 11 works; m1_carry is motion_preludes U prel2fig U fig13 U lute, ordinal 1."""
    assert {k.number for k in PILOT} == set("846 847 850 851 855 872 999 939 940 941 942".split())
    union = {nc.MovementKey("BWV", n, 1) for n in nc.numbers_of("motion_preludes")}
    union |= {k for name in ("prel2fig", "fig13", "lute") for k in nc.population(name).members}
    assert set(nc.population("m1_carry").members) == union and len(union) == 41
    assert all(k.ordinal == 1 for k in (*PILOT, *union))


# ---- the item contract and the CLI --------------------------------------------------------------------------

def check_an_item_result_is_held_to_its_shape() -> None:
    ok = ItemCheck(label="x", ok=True, detail="d", stop=False)
    ItemResult(name="f1_carry", artefact={"summary": {}, "rows": []}, checks=(ok,))
    for bad in ({"name": ""}, {"artefact": {"summary": {}, "rows": [], "extra": 1}}, {"artefact": {"rows": []}},
                {"artefact": {"rows": [], "summary": {}}}, {"artefact": {"summary": [], "rows": []}},
                {"artefact": {"summary": {}, "rows": [1]}}, {"checks": [ok]}, {"checks": ("x",)}):
        fields = {"name": "f1_carry", "artefact": {"summary": {}, "rows": []}, "checks": (ok,), **bad}
        with pytest.raises(AssertionError):
            ItemResult(**fields)


def check_the_cli_refuses_an_unknown_item() -> None:
    assert mf.selected(None) == mf.ITEMS and [s.name for s in mf.selected(["f4_weak_attacks", "f1_carry"])] == [
        "f1_carry", "f4_weak_attacks"]
    for bad in (["f9_nope"], ["f1_carry", "f1_carry"], ["F1_carry"]):
        with pytest.raises(AssertionError, match="--items"):
            mf.selected(bad)
    with pytest.raises(AssertionError, match="--items"):
        mf.main(["--db", "unused.db", "--items", "f9_nope"])


def check_a_partial_run_cannot_stage_into_the_home() -> None:
    with pytest.raises(AssertionError, match="partial run"):
        mf.main(["--db", "unused.db", "--items", "f1_carry"])


def check_an_item_module_is_held_to_the_contract(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mf, "TOOLS", tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    bodies = {"fm_no_definitions": "def measure(*, corpus, registration): pass\n",
              "fm_empty_definitions": "DEFINITIONS = {}\ndef measure(*, corpus, registration): pass\n",
              "fm_no_measure": "DEFINITIONS = {'x': 'y.py:1'}\n"}
    for module, body in bodies.items():
        (tmp_path / f"{module}.py").write_text(body, encoding="utf-8")
    for module in (*bodies, "fm_not_written"):
        with pytest.raises(AssertionError):
            mf.load(mf.ItemSpec("f1_carry", module, "carry.yaml"))


def check_a_failed_reproduction_stops_the_run_and_writes_nothing(tmp_path: Path,
                                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    module = f"fm_stop_{uuid.uuid4().hex}"
    (tmp_path / f"{module}.py").write_text(
        "from figure_memory_item import ItemCheck, ItemResult\n"
        "DEFINITIONS = {'fixture': 'tools/research/mine_figure_memory_test.py'}\n"
        "def measure(*, corpus, registration):\n"
        "    corpus.population(registration['populations']['reproduce'])\n"
        "    return ItemResult(name='f1_carry', artefact={'summary': {}, 'rows': []},\n"
        "                      checks=(ItemCheck(label='pilot', ok=False, detail='fixture mismatch', stop=True),))\n",
        encoding="utf-8")
    monkeypatch.setattr(mf, "TOOLS", tmp_path)
    monkeypatch.setattr(mf, "ITEMS", (mf.ItemSpec("f1_carry", module, "carry.yaml"),))
    monkeypatch.syspath_prepend(str(tmp_path))
    db = tmp_path / "fixture.db"
    conn = _db(str(db))
    for mid, key in enumerate(PILOT, start=1):
        _add(conn, mid, key, _two_hands())
    conn.commit()
    conn.close()
    out = mf.REPO / "output" / "nvoice_parts" / "m1" / "m1_0" / f"test_stop_{uuid.uuid4().hex}"
    assert mf.main(["--db", str(db), "--out", str(out), "--items", "f1_carry"]) == 2
    assert not out.exists(), "a failed reproduction writes nothing"


def check_the_corpus_handle_reads_only_registered_populations() -> None:
    corpus = Corpus(conn=_pilot_db(), db_path=":memory:", refusals={"m1_pilot": frozenset({fc.REFUSE_METRE_CHANGE})})
    assert corpus.population("m1_pilot") is corpus.population("m1_pilot")     # read once
    with pytest.raises(AssertionError, match="registers no refusals"):
        corpus.population("prel2fig")
