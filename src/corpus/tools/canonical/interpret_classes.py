"""T6: one classification row per movement -- form / idiom / texture (`tMovementClass`).

Replaces the retired `piececlass_build.py` + `piececlass_features.py`. The feature read and the
insert live together because the features exist only to be classified; splitting them was what let
`_shares` keep asking for voices 'S'/'A' after the voice surface was excised.

EVERY MOVEMENT GETS A ROW, including one whose upstream layers were withheld: the texture and
idiom axes are offset-based and survive a missing metre, and the form axis says so through its
confidence rather than through an absent row. A movement with no row would be indistinguishable
from a movement the pass never reached.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_class, interpret_form_scan, interpret_occasion,
                                    interpret_read)
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_class import Features
from corpus.tools.canonical.interpret_theme import ENTRY_ROLES

logger = logging.getLogger("interpret_classes")

CLASS_METHOD = "authored-heuristic"
_VERIFY_TAIL = 0.6      # overall confidence below which the row goes to the verify tail
_ENTRY_SHARE = 0.15     # an actuator holding this share of the thematic entries counts as carrying it
# The roles that ARE a restatement of the head, built from T5's vocabulary rather than listed
# again: `ritornello` is a refinement of `subject`, so a query naming only subject/answer would
# stop counting an entry the moment T5 labelled it a return (finding 0190).
_ENTRY_ROLE_SQL = ", ".join(f"'{role}'" for role in sorted(ENTRY_ROLES))
_INSERT = ("INSERT INTO tMovementClass (movement, form_type, form_conf, idiom, idiom_conf, "
           "texture, texture_conf, confidence, occasion, method, run_date) "
           "VALUES (?,?,?,?,?,?,?,?,?,?,?)")


def build_classes(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tMovementClass`; returns counts including the verify tail.

    No `catalogue_path`. The work genre now rides on `MovementRef` from `tWork.genre`
    (E16), so this pass reads no YAML: E11 makes the DB authoritative after the build, and
    a Tier-2 pass that re-opened the catalogue would be the standing join E11 abolished.
    """
    report = {"movements": 0, "verify_tail": 0, "no_occasion": 0}
    for ref in interpret_read.movements(conn):
        occasion = interpret_occasion.occasion(ref.movement_title, ref.work_genre)
        report["no_occasion"] += int(occasion is None)
        features = _features(conn, ref.movement, occasion)
        form, form_conf = interpret_class.classify_form(features)
        idiom, idiom_conf = interpret_class.classify_idiom(
            features.arp, features.scale, features.walk, features.leap, features.dur_dom,
            features.n_fig)
        texture, texture_conf = interpret_class.classify_texture(features)
        # overall = the MEAN of the three axis confidences (a summary); the per-axis values are
        # the actionable signal a consumer thresholds one axis at a time.
        overall = round((form_conf + idiom_conf + texture_conf) / 3, 3)
        conn.execute(_INSERT, (ref.movement, form, form_conf, idiom, idiom_conf, texture,
                               texture_conf, overall, occasion, CLASS_METHOD, run_date))
        report["movements"] += 1
        report["verify_tail"] += int(overall < _VERIFY_TAIL)
    conn.commit()
    logger.info("T6 classes: %s", report)
    return report


def _features(conn: sqlite3.Connection, movement: int, occasion: str | None) -> Features:
    rows = interpret_read.notes(conn, movement)
    streams = interpret_read.by_stream(rows)
    counts = sorted(len(ns) for ns in streams.values())
    entries, answers, carriers, returns = _theme(conn, movement)
    arp, scale, walk, leap, n_fig = _figure_shares(conn, movement, _melody_stream(streams))
    ostinato, bipartite = interpret_form_scan.scan(
        rows, interpret_read.lowest_stream(rows),
        [float(onset) for (onset,) in conn.execute(
            "SELECT off_lo FROM tTheme WHERE movement = ? AND role <> 'episode'", (movement,))])
    return Features(
        occasion=occasion, n_streams=len(counts),
        bal_act=(counts[0] / counts[-1]) if counts and counts[-1] else 0.0,
        bal_v=entries, ans_v=answers, dur_dom=_duration_dominance(conn, movement),
        ndens=_note_density(conn, movement), icad=_interior_cadences(conn, movement),
        home_return=_home_return(conn, movement),
        entries_all=carriers >= max(len(counts), 1), has_answer=answers >= 1,
        arp=arp, scale=scale, walk=walk, leap=leap, n_fig=n_fig,
        ostinato=ostinato, bipartite=bipartite, returns=returns)


def _melody_stream(streams: dict[int, list[DecoNote]]) -> int | None:
    """The melody-bearing actuator: the one with the highest mean pitch.

    Replaces the retired `for voice in ('S', 'A')` scan. There is no S/A label any more, and the
    figure profile is a statement about the melodic surface, so the upper line is the one to
    profile -- picked by mean pitch, the mirror of `interpret_read.lowest_stream`.
    """
    if not streams:
        return None
    return max(sorted(streams), key=lambda s: sum(n.midi for n in streams[s]) / len(streams[s]))


def _figure_shares(conn: sqlite3.Connection, movement: int,
                   actuator: int | None) -> tuple[float, float, float, float, int]:
    if actuator is None:
        return 0.0, 0.0, 0.0, 0.0, 0
    rows = conn.execute(
        "SELECT shape, COUNT(*) FROM tFigureShape WHERE movement = ? AND actuator = ? "
        "GROUP BY shape", (movement, actuator)).fetchall()
    total = sum(int(c) for _, c in rows)
    if not total:
        return 0.0, 0.0, 0.0, 0.0, 0
    share = {str(s): int(c) / total for s, c in rows}
    return (share.get("arpeggio", 0.0), share.get("scale", 0.0), share.get("walk", 0.0),
            share.get("leap", 0.0), total)


def _theme(conn: sqlite3.Connection, movement: int) -> tuple[int, int, int, int]:
    """(actuators holding >= 15% of the entries, actuators answering, actuators carrying
    anything, ritornello returns)."""
    per_stream: dict[int, int] = {}
    answering: set[int] = set()
    carrying: set[int] = set()
    returns = 0
    for actuator, role, count in conn.execute(
            f"SELECT actuator, role, COUNT(*) FROM tTheme WHERE movement = ? AND role IN "
            f"({_ENTRY_ROLE_SQL}) GROUP BY actuator, role", (movement,)):
        per_stream[int(actuator)] = per_stream.get(int(actuator), 0) + int(count)
        carrying.add(int(actuator))
        returns += int(count) if str(role) == "ritornello" else 0
        if str(role) == "answer":
            answering.add(int(actuator))
    total = sum(per_stream.values())
    balanced = sum(1 for c in per_stream.values() if total and c >= _ENTRY_SHARE * total)
    return balanced, len(answering), len(carrying), returns


def _duration_dominance(conn: sqlite3.Connection, movement: int) -> float:
    """The busiest actuator's dominant note-value fraction -- a running surface reads near 1."""
    per_stream: dict[int, list[int]] = {}
    for actuator, count in conn.execute(
            "SELECT actuator, count FROM tDurHist WHERE movement = ?", (movement,)):
        per_stream.setdefault(int(actuator), []).append(int(count))
    return max((max(cs) / sum(cs) for cs in per_stream.values() if sum(cs)), default=0.0)


def _note_density(conn: sqlite3.Connection, movement: int) -> float:
    row = conn.execute("SELECT note_density FROM tMovementMetric WHERE movement = ?",
                       (movement,)).fetchone()
    return float(row[0]) if row is not None and row[0] is not None else 0.0


def _interior_cadences(conn: sqlite3.Connection, movement: int) -> int:
    return int(conn.execute(
        "SELECT COUNT(*) FROM tCadence WHERE movement = ? AND is_final = 0",
        (movement,)).fetchone()[0])


def _home_return(conn: sqlite3.Connection, movement: int) -> bool:
    """Does the conclusion close in the key the exordium opened in?

    Compared by TONIC LETTER, which is what the retired version did -- deliberately loose, since
    exordium and conclusion labels may differ in mode ('G major' vs 'G minor') and a movement that
    ends in the parallel key has still returned home.
    """
    sections = dict(conn.execute("SELECT phase, kind FROM tSection WHERE movement = ?",
                                 (movement,)))
    exordium, conclusion = sections.get("exordium"), sections.get("conclusion")
    if not exordium or not conclusion:
        return False
    return exordium.split()[0][0] == conclusion.split()[0][0]
