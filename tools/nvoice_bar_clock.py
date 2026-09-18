"""The TWO bar clocks, checked against each other: this geometry's bar index, and `tNote.bar`.

A staged run's device-label bars and a table's bar index must not silently name different bars, so the
bar index is checked note by note for every movement either family assembles -- the ANACRUSIS check
sec 3.5 recorded as unmade.

A metre change is refused on the RELATION (`tMovementMetre`), never detected from the clocks: every
disagreeing movement changes metre, but the converse fails, so a clock check is a CONSEQUENCE test.
One bar length cannot bar a movement that changes metre mid-piece, and reading one at a single bar
length is how BWV 1011.1's shares were staged wrong.
"""
from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass
from typing import Sequence

from analysis.io.canonical_grid import anacrusis as movement_anacrusis
from nvoice_movement_key import MovementKey, resolve
from nvoice_population import Population
from nvoice_stream_read import TickNote, _meta, read_actuators
from nvoice_settings import EPS, ONSET_DECIMALS


REASON_UNBARRED = "unbarred / no metre"    # one spelling of "this movement has no bar clock", both families

_METRE_CHANGE_SQL = "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?"
_CORPUS_METRED_SQL = "SELECT COUNT(*) FROM vMovement WHERE time_num IS NOT NULL"
_CORPUS_CHANGING_SQL = ("SELECT COUNT(*) FROM vMovement v WHERE v.time_num IS NOT NULL AND EXISTS "
                        "(SELECT 1 FROM tMovementMetre m WHERE m.movement = v.ID)")
_CORPUS_OTHER_METRE_SQL = ("SELECT COUNT(*) FROM vMovement v WHERE v.time_num IS NOT NULL AND EXISTS "
                           "(SELECT 1 FROM tMovementMetre m WHERE m.movement = v.ID "
                           "AND (m.num <> v.time_num OR m.den <> v.time_den))")
_CORPUS_UNBARRED_SQL = "SELECT COUNT(*) FROM vMovement WHERE time_num IS NULL"
_CORPUS_UNBARRED_WITH_METRE_SQL = ("SELECT COUNT(*) FROM vMovement v WHERE v.time_num IS NULL AND EXISTS "
                                   "(SELECT 1 FROM tMovementMetre m WHERE m.movement = v.ID)")
# The whole-corpus bar-clock comparison as ONE pass: the same floor(Offset / bar_len) + 1 as `bar_clock_faults`,
# over the same NOTES as `read_actuators` (`_NOTE_SQL`'s tNoteJunk exclusion, repeated here), written in SQL so
# the staged number is re-derived on every run rather than quoted. The junk exclusion is not cosmetic: without
# it this pass and `bar_clock_faults` could part on a rebuild that junks a note in a movement nothing else
# rotates. It does not part today -- 54 junk notes sit in the 1272 metred preferred movements, 3 of them in a
# different bar than this geometry's, and both (BWV 106.1, 667.1) already disagree on 17 and 415 non-junk notes,
# so `bar_clocks_disagree` is 51 under either reading (measured 2026-09-18, the run that added the exclusion).
_CORPUS_DISAGREEING_SQL = (
    "SELECT COUNT(*) FROM (SELECT DISTINCT a.movement FROM tNote t JOIN tActuator a ON a.ID = t.actuator "
    "JOIN vMovement v ON v.ID = a.movement WHERE v.time_num IS NOT NULL AND t.bar IS NOT NULL "
    "AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = t.ID) "
    "AND t.bar <> CAST(t.Offset * v.time_den / v.time_num + ? AS INT) + 1{changing})")
_CHANGING_CLAUSE = " AND EXISTS (SELECT 1 FROM tMovementMetre mm WHERE mm.movement = a.movement)"


def metre_change_reason(conn: sqlite3.Connection, movement_id: int) -> str | None:
    """The refusal both families owe a mid-movement metre change: one bar length cannot bar such a movement."""
    changes = int(conn.execute(_METRE_CHANGE_SQL, (movement_id,)).fetchone()[0])
    return f"metre changes ({changes})" if changes else None

def bar_clock_faults(rows: Sequence[TickNote], bar_len: float) -> list[TickNote]:
    """Notes whose stored 1-based `tNote.bar` is not the bar this geometry puts them in (bar index + 1)."""
    assert bar_len > 0, f"bar_clock_faults: bar length {bar_len} has no length"
    return [r for r in rows if r.bar is not None and r.bar != int(math.floor(r.offset / bar_len + EPS)) + 1]

def assert_bar_clock(key: MovementKey, rows: Sequence[TickNote], bar_len: float) -> None:
    """Hard stop when the corpus's bar numbers and this geometry's bar index name different bars."""
    assert rows and all(r.bar is not None for r in rows), (
        f"{key.label}: a note carries no bar number, so the corpus could not bar the movement and the two bar "
        f"clocks cannot be compared. Refuse it ({REASON_UNBARRED}) instead of assembling it")
    faults = bar_clock_faults(rows, bar_len)
    assert not faults, (
        f"{key.label}: {len(faults)} of {len(rows)} notes are stored in a different bar than this geometry's "
        f"floor(Offset / {bar_len}) puts them in (first: Offset {faults[0].offset} stored bar {faults[0].bar}). "
        f"The corpus anchors bar and Offset on the same tMovement.origin_tick, so one of the two clocks is "
        f"rotated -- an anacrusis the load consumed differently, or a metre this geometry cannot bar. Do not "
        f"re-index the labels: read the movement's grid (analysis.io.canonical_grid) and fix it at source")

@dataclass(frozen=True)
class BarClock:
    """One movement's two bar clocks compared, with the anacrusis that could have rotated one of them."""
    key: MovementKey
    metre: str
    anacrusis: float       # whole notes into bar 1 at which the first note sounds; 0 = on the downbeat
    notes: int
    disagreeing: int

def bar_clock(conn: sqlite3.Connection, key: MovementKey) -> BarClock:
    """Compare the corpus's stored bar numbers with this geometry's, and read the movement's own anacrusis."""
    movement_id = resolve(conn, [key])[key]
    num, den, _ppq, _genre = _meta(conn, movement_id)
    assert num is not None and den is not None, (
        f"{key.label}: the corpus states no metre, so it has no bar clock to agree with ({REASON_UNBARRED})")
    rows = [r for _, actuator_rows in read_actuators(conn, movement_id) for r in actuator_rows]
    return BarClock(key=key, metre=f"{num}/{den}", anacrusis=float(movement_anacrusis(conn, movement_id)),
                    notes=len(rows), disagreeing=len(bar_clock_faults(rows, num / den)))









def _count(conn: sqlite3.Connection, sql: str, params: Sequence[object] = ()) -> int:
    return int(conn.execute(sql, tuple(params)).fetchone()[0])

def members_that_change_metre(conn: sqlite3.Connection,
                              populations: Sequence[Population]) -> dict[str, list[str]]:
    """Per population, the pinned members carrying a tMovementMetre row -- the RELATION both families refuse on.

    One spelling of that test for every caller: `metre_change_census` runs it over the populations this module
    pins, and `mine_b3_change_beat` runs it over `accepted_2v_preludes`, the pinned population it defines and
    this module does not hold. A population whose list is empty is barred at one bar length truthfully."""
    assert populations, "members_that_change_metre: name at least one population"
    return {p.name: sorted(k.label for k, mid in resolve(conn, list(p.members)).items()
                           if _count(conn, _METRE_CHANGE_SQL, (mid,))) for p in populations}

def metre_change_census(conn: sqlite3.Connection, populations: Sequence[Population]) -> dict[str, object]:
    """Which movements change metre, and whether the bar clock would have found them. Re-derived, never quoted.

    The audit this answers: every S0 tool bars a movement through `NVoicePiece.bar_len`, which exists only for a
    movement `select_streams` / `select_lines` accepted, and both refuse a metre change on the RELATION before
    assembling. This states the size of what they refuse, and shows why the relation is the test: a bar-clock
    disagreement misses the metre changes that happen not to rotate the stored bars."""
    metred = _count(conn, _CORPUS_METRED_SQL)
    changing = _count(conn, _CORPUS_CHANGING_SQL)
    disagreeing = _count(conn, _CORPUS_DISAGREEING_SQL.format(changing=""), (EPS,))
    disagreeing_and_changing = _count(conn, _CORPUS_DISAGREEING_SQL.format(changing=_CHANGING_CLAUSE), (EPS,))
    return {
        "metred_preferred_movements": metred,
        "with_a_tMovementMetre_row": changing,
        "naming_a_metre_tMovement_does_not": _count(conn, _CORPUS_OTHER_METRE_SQL),
        "bar_clocks_disagree": disagreeing,
        "bar_clocks_disagree_and_metre_changes": disagreeing_and_changing,
        "change_metre_yet_bar_clocks_agree": changing - disagreeing_and_changing,
        "unbarred_preferred_movements": _count(conn, _CORPUS_UNBARRED_SQL),
        "unbarred_yet_carrying_a_tMovementMetre_row": _count(conn, _CORPUS_UNBARRED_WITH_METRE_SQL),
        "populations_censused_here": [p.name for p in populations],
        "pinned_members_that_change_metre": members_that_change_metre(conn, populations),
        "reading": (
            "Every disagreeing movement changes metre, and no movement without a tMovementMetre row disagrees; "
            "but the converse fails, so a bar-clock check is a CONSEQUENCE test, never a detector. "
            "`metre_change_reason` (the relation) is what both families refuse on, and `assert_bar_clock` is the "
            "hard stop for anything left. No pinned member of the populations censused here changes metre "
            "(every list above is empty), so no staged S0 table is barred at a bar length its movement does not "
            "keep. EVERY pinned population is censused here: `accepted_2v_preludes` used to be defined inside "
            "mine_b3_change_beat and so escaped this census entirely; it is now declared in "
            "`data/selection/populations.yaml` like the other eleven, and its BWV 893.1 changes no metre -- the "
            "conclusion that stood unmeasured is now measured. UNBARRED IS A DIFFERENT REFUSAL, and "
            "counting the two together overstated this one: a movement whose tMovement states no metre is "
            "refused before `metre_change_reason` is ever asked, and it may well carry tMovementMetre rows -- "
            "`unbarred_yet_carrying_a_tMovementMetre_row` of `unbarred_preferred_movements` do. So of the "
            "movements the BASES reach and refuse, by name in each population's `not_selected` rows: BWV 1011.1 "
            "is the only METRE CHANGE in the preludes slice (STREAMS), and the LINES scope holds FIVE -- BWV "
            "526.2, 599.1, 661.1, 769.1 and 915.1 (three changes) -- beside FOUR refused UNBARRED, of which "
            "601.1, 602.1 and 603.1 do carry a metre row and 536.2 carries none."),
    }

def bar_clock_report(conn: sqlite3.Connection, populations: Sequence[Population]) -> dict[str, object]:
    """Every pinned member's two bar clocks, with the upbeat movements NAMED: sec 3.5's unmade check, made."""
    clocks = [bar_clock(conn, key) for key in sorted({k for p in populations for k in p.members})]
    upbeat = [c for c in clocks if c.anacrusis > EPS]
    return {
        "movements": len(clocks), "notes": sum(c.notes for c in clocks),
        "disagreeing_notes": sum(c.disagreeing for c in clocks),
        "members_with_an_anacrusis": [{"movement": c.key.as_triple(), "metre": c.metre,
                                       "anacrusis_whole_notes": round(c.anacrusis, ONSET_DECIMALS)} for c in upbeat],
        "metre_changes": metre_change_census(conn, populations),
        "reading": (
            "The pipeline's device-label bars and this module's bar index are the same clock, and this is the "
            "check sec 3.5 recorded as unmade. The pipeline bars a note through canonical_grid's DERIVED grid "
            "(origin_tick + the per-change MetreMap) and counts a piece's bars as MAX(tNote.bar) "
            "(device_bars.total_bars); certify holds that derived grid equal to the stored tNote.bar column on "
            "every metred movement, so comparing the stored column with floor(Offset / bar_len) compares the "
            "pipeline's clock with this geometry's. An ANACRUSIS cannot rotate either: both tNote.bar and "
            "tNote.Offset are anchored on the same tMovement.origin_tick, the NOTATED start (#0225), and a "
            "numerator-1 anacrusis marker never enters the corpus to be read as a metre (tMovement and "
            "tMovementMetre both CHECK num > 1), so an upbeat sits inside bar 1 of both clocks. NEGATIVE RESULT "
            "over the whole corpus (2026-09-17): 51 of 1272 metred preferred movements disagree, and every one "
            "of the 51 changes metre mid-movement -- 0 of the 1189 carrying no tMovementMetre row disagree, "
            "anacrusis or not. The converse does NOT hold: 83 of the 1272 carry a tMovementMetre row (75 of "
            "them naming a metre tMovement does not), so 32 movements change metre and still agree note for "
            "note. A bar-clock disagreement is therefore a CONSEQUENCE of a metre change, never a detector of "
            "one. A single bar length is wrong by construction on a metre change (#0204), so both families "
            "refuse one outright on the RELATION (metre_change_reason) instead of barring it, and "
            "select_streams / select_lines assert the agreement note by note for every movement they "
            "assemble."),
    }
