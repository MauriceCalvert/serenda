"""M1.0 item F4 (figure_memory.md sec 2.1): the two-voice surface, the slower voice's weak attacks, and the archive
reproduction -- each shown counting what it must count and REFUSING what it must refuse (E007).

No corpus: surfaces are hand-built movements whose every attack is worked out below, and the end-to-end run reads
an in-memory SQLite carrying every F4/F5 population member as one such movement (it cannot reproduce the archive,
so its reproduction checks must fail).
"""
from __future__ import annotations

import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f4_attacks as fa              # noqa: E402
import figure_memory_f4_surface as fs              # noqa: E402
import figure_memory_f4_weak_attacks as f4         # noqa: E402
import figure_memory_registration as fr            # noqa: E402
from figure_memory_corpus import FmActuator, FmMovement, FmNote   # noqa: E402
from figure_memory_item import Corpus              # noqa: E402
from nvoice_movement_key import MovementKey        # noqa: E402
from nvoice_settings import population             # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
E = Fraction(1, 8)
Q = Fraction(1, 4)
# Two 4/4 bars. The upper voice runs in eighths; the lower is SLOWER in both bars (4 and 5 onsets against 8).
#   bar 1: 1/4 lower 62 against 72, a minor seventh, HELD past the upper's 3/8, which steps to 71 (a sixth):
#          RESOLVED; 3/4 lower 60 against 67, PERFECT. 0 and 1/2 are strong.
#   bar 2: 5/4 lower 59 against 65, a tritone, HELD past 11/8, where the upper LEAPS to 69: NOT resolved;
#          7/4 lower 64 against 79 and 15/8 lower 62 against 77, IMPERFECT (15/8 off the beat). 1 and 3/2 are strong.
_UPPER = [72, 74, 72, 71, 72, 76, 67, 69, 72, 67, 65, 69, 72, 72, 79, 77]
HANDS: list[list[tuple[Fraction, Fraction, int]]] = [
    [(k * E, E, m) for k, m in enumerate(_UPPER)],
    [(0 * Q, Q, 48), (1 * Q, Q, 62), (2 * Q, Q, 60), (3 * Q, Q, 60),
     (4 * Q, Q, 48), (5 * Q, Q, 59), (6 * Q, Q, 60), (7 * Q, E, 64), (15 * E, E, 62)],
]
EXPECTED = {"all": {"weak": 5, "imperfect": 2, "perfect": 1, "dissonant": 2, "held": 2, "held_unresolved": 1},
            "at_weak_beat": {"weak": 4, "imperfect": 1, "perfect": 1, "dissonant": 2, "held": 2, "held_unresolved": 1}}


def movement(hands: list[list[tuple[Fraction, Fraction, int]]], metre: tuple[int, int] = (4, 4)) -> FmMovement:
    """A hand-built movement, one actuator per hand of (offset, duration, midi) in whole notes."""
    bar_len = Fraction(*metre)
    actuators = tuple(FmActuator(ordinal=o, double_stops=0, widest=1, notes=tuple(
        FmNote(actuator=o, onset_tick=int(off * _WHOLE), offset=float(off), bar=int(off // bar_len) + 1,
               in_bar=float(off % bar_len), midi=m, duration=float(d), duration_doubt=False, gate=float(d))
        for off, d, m in notes)) for o, notes in enumerate(hands, start=1))
    return FmMovement(key=MovementKey("BWV", "9999", 1), movement_id=1, metre=metre, bar_len=float(bar_len),
                      n_bars=max(n.bar for a in actuators for n in a.notes), actuators=actuators)


_SCHEMA = """
CREATE TABLE vMovement (ID INTEGER, catalog TEXT, catalog_number TEXT, ordinal INTEGER);
CREATE TABLE tFile (ID INTEGER PRIMARY KEY, ppq INTEGER);
CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, file INTEGER, time_num INTEGER, time_den INTEGER);
CREATE TABLE tMovementMetre (movement INTEGER);
CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INTEGER, ordinal INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INTEGER, midiNote INTEGER, onset_tick INTEGER,
                    release_tick INTEGER, Offset REAL, bar INTEGER, Duration REAL, durationDoubt INTEGER);
CREATE TABLE tNoteJunk (note INTEGER);
"""


def corpus_of(hands: list[list[tuple[Fraction, Fraction, int]]]) -> Corpus:
    """Every member of prel2fig and accepted_2v_preludes as the same 4/4 movement of `hands`, in memory."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    keys = dict.fromkeys(population("prel2fig").members + population("accepted_2v_preludes").members)
    for mid, key in enumerate(keys, start=1):
        conn.execute("INSERT INTO vMovement VALUES (?, ?, ?, ?)", (mid, key.catalog, key.number, key.ordinal))
        conn.execute("INSERT INTO tFile VALUES (?, ?)", (mid, _PPQ))
        conn.execute("INSERT INTO tMovement VALUES (?, ?, 4, 4)", (mid, mid))
        for ordinal, notes in enumerate(hands, start=1):
            conn.execute("INSERT INTO tActuator VALUES (?, ?, ?)", (mid * 10 + ordinal, mid, ordinal))
            conn.executemany(
                "INSERT INTO tNote (actuator, midiNote, onset_tick, release_tick, Offset, bar, Duration, durationDoubt) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
                [(mid * 10 + ordinal, m, int(o * _WHOLE), int((o + d) * _WHOLE), float(o), int(o) + 1, float(d))
                 for o, d, m in notes])
    return Corpus(conn=conn, db_path=":memory:", refusals=fr.read().refusals)


def _registration() -> dict:
    return fr.read().items[f4.NAME]


# ---- the surface --------------------------------------------------------------------------------------------

def check_the_upper_voice_is_the_higher_mean_pitch_whatever_the_actuator_order() -> None:
    s = fs.surface(movement(HANDS[::-1]))
    assert s.upper.mean_midi > s.lower.mean_midi and s.upper.onsets == [k * E for k in range(16)]
    assert s.bars == 2 and s.upper.top_at(Fraction(1, 16)) == 72 and s.lower.top_at(Fraction(2)) is None


def check_the_surface_refuses_anything_but_two_voices_of_different_mean_pitch() -> None:
    with pytest.raises(AssertionError, match="3 actuators"):
        fs.surface(movement(HANDS + [[(Fraction(0), Q, 36)]]))
    with pytest.raises(AssertionError, match="neither is the upper voice"):
        fs.surface(movement([[(Fraction(0), Q, 60)], [(Fraction(0), Q, 60)]]))
    with pytest.raises(AssertionError, match="no duration"):
        fs.Voice([fs.Row(Fraction(0), Fraction(0), 60)], label="zero")
    with pytest.raises(AssertionError, match="positive span"):
        fs.per_100_bars(1, Fraction(0))


# ---- the attacks --------------------------------------------------------------------------------------------

def check_the_weak_attacks_rank_hold_and_resolve_as_worked_out() -> None:
    assert fa.weak_tallies(fs.surface(movement(HANDS))) == EXPECTED
    assert fa.slower_by_bar(fs.surface(movement(HANDS))) == {0: 1, 1: 1}


def check_a_bar_where_the_voices_tie_names_no_slower_voice_and_no_attack() -> None:
    tied = [[(k * Q, Q, 72 + k) for k in range(4)], [(k * Q, Q, 50 + k) for k in range(4)]]
    s = fs.surface(movement(tied))
    assert fa.slower_by_bar(s) == {} and fa.attacks(s) == []


def check_an_attack_against_a_silent_faster_voice_is_no_attack() -> None:
    s = fs.surface(movement([[(Fraction(0), E, 72), (3 * Q, E, 72), (7 * E, E, 74)], [(Q, Q, 50)]]))
    assert fa.attack(s, 1, Q) is None and fa.attacks(s) == []


def check_a_dissonance_the_faster_voice_never_answers_is_not_held() -> None:
    s = fs.surface(movement([[(Fraction(0), E, 72), (E, Q + E, 73)], [(Fraction(0), E, 60), (Q, E, 62)]]))
    last = fa.attack(s, 1, Q)
    assert last is not None and last.rank == fa.DISSONANT and not last.held    # no faster onset after it
    assert fa.rank(7) == fa.PERFECT and fa.rank(9) == fa.IMPERFECT and fa.rank(5) == fa.DISSONANT


# ---- the reproduction and the item --------------------------------------------------------------------------

def _archive_summary(**over: int) -> dict:
    counts = {"weak": 2599, "dissonant": 640, "perfect": 419, "held": 384, "held_unresolved": 130, **over}
    bars = 716.0833333333334
    return {"bars": bars, "all": counts,
            "per_100_bars": {"all": {"held_unresolved": 100 * counts["held_unresolved"] / bars}}}


def check_the_archive_values_reproduce_at_the_priors_written_precision() -> None:
    checks = f4.reproduction(_archive_summary(), _registration()["prior"])
    assert len(checks) == 8 and all(c.ok and c.stop for c in checks)


def check_a_value_off_at_the_written_precision_fails_the_reproduction() -> None:
    for over in ({"weak": 2598}, {"perfect": 420}, {"held_unresolved": 131}, {"held": 383}):
        failed = [c for c in f4.reproduction(_archive_summary(**over), _registration()["prior"]) if not c.ok]
        assert failed and all(c.stop for c in failed), over


def check_a_prior_this_module_cannot_read_or_state_is_refused() -> None:
    prior = {**_registration()["prior"], "strong_attacks": 693}
    with pytest.raises(AssertionError, match="design edit"):
        f4.reproduction(_archive_summary(), prior)
    with pytest.raises(AssertionError, match="plain decimal"):
        f4.places(1e-07)
    with pytest.raises(AssertionError, match="a number"):
        f4.places(True)
    assert (f4.places(716), f4.places(0.246), f4.places(18.15)) == (0, 3, 2)


def check_a_prior_of_another_population_is_refused() -> None:
    reg = _registration()
    reg = {**reg, "prior": {**reg["prior"], "population": "accepted_2v_preludes"}}
    with pytest.raises(AssertionError, match="one population with itself"):
        f4.measure(corpus=corpus_of(HANDS), registration=reg)


def check_a_surface_that_is_not_the_archives_stops_the_run() -> None:
    result = f4.measure(corpus=corpus_of(HANDS), registration=_registration())
    summary, rows = result.artefact["summary"], result.artefact["rows"]
    assert len(rows) == 15 + 19 and rows[0]["all"] == EXPECTED["all"] and rows[0]["double_stops"] == [0, 0]
    assert summary["read"]["all"]["weak"] == 15 * 5 and summary["sensitivity"]["at_weak_beat"]["held"] == 19 * 2
    assert summary["read"]["read"]["read"] == 15 and summary["read"]["bars"] == 30.0
    assert any(c.stop and not c.ok for c in result.checks)
    yaml.safe_dump(dict(result.artefact))    # plain YAML types only
