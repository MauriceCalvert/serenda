"""The LINES family: distinct lines after the doubling merge, then the trust gate.

`voices` is the POPULATION's own count, never a constant. `LINES4_VOICES = 4` used to be handed
`pop.voices` and ignore it, so a population declared at any other count was silently censused at four
-- which is the single thing that stopped this census generalising past N=4.

The whole scope is censused at once and the live line count is recorded as a REFUSAL, so every scope
member stays a candidate and says why it was refused.
"""
from __future__ import annotations

import sqlite3
from typing import Sequence

from analysis.io.selection import Slice, select_movements
from nvoice_bar_clock import REASON_UNBARRED, assert_bar_clock, metre_change_reason
from nvoice_line_census import _census_notes, _collapse, census_trust
from nvoice_line_merge import _Line, _lines
from nvoice_movement_key import MovementKey, key_of, resolve
from nvoice_piece import NVoicePiece, _assemble
from nvoice_selection_sets import BASE_GENRE_SLICE, BASE_LINES_SCOPE, Base
from nvoice_stream_read import _meta, read_actuators, stream_of
from nvoice_voice_bar import Stream
from nvoice_verdict import Verdict, _verdict
from nvoice_settings import EPS, FAMILY_LINES, LINES


_LINES_SCOPE_SQL = (
    "SELECT v.ID FROM vMovement v JOIN tWork w ON w.ID = v.work WHERE v.section IN ({sections}) "
    "OR COALESCE(w.scoring, '') IN ({scorings}) OR (v.genre = ? AND v.actuators <= ?) "
    "ORDER BY v.catalog, v.catalog_number, v.ordinal, v.ID")
_SOUNDING_ACTUATORS_SQL = (
    "SELECT COUNT(DISTINCT a.ID) FROM tActuator a JOIN tNote n ON n.actuator = a.ID "
    "WHERE a.movement = ? AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID)")
LINE_LIVE_NOTES_MIN = LINES.gate("line_live_notes_min")
LINE_LIVE_SHARE = LINES.gate("line_live_share")
LINE_CHORD_MAX = LINES.gate("line_chord_max")
LINE_OVERLAP_MAX = LINES.gate("line_overlap_max")
TRUST_STABILITY_MIN = LINES.gate("trust_stability_min")
TRUST_CROSSING_MAX = LINES.gate("trust_crossing_max")
TRUST_FULL_BARS_MIN = LINES.gate("trust_full_bars_min")


def _lines_reason(conn: sqlite3.Connection, movement_id: int, live: Sequence[_Line], voices: int) -> str | None:
    change = metre_change_reason(conn, movement_id)
    if change is not None:
        return change
    if len(live) != voices:
        return f"{len(live)} live distinct lines"
    poly = [f"median {l.median:.0f} chord {l.chord:.3f} overlap {l.over:.3f}" for l in live
            if l.chord > LINE_CHORD_MAX + EPS or l.over > LINE_OVERLAP_MAX + EPS]
    return f"polyphonic line(s): {poly}" if poly else None

def select_lines(conn: sqlite3.Connection, key: MovementKey, voices: int) -> tuple[Verdict, NVoicePiece | None]:
    """LINES family: the census reading, then the trust gate. The piece is returned only when trusted.

    `voices` is the population's own count, never a constant: the old `LINES4_VOICES = 4` was handed
    `pop.voices` and ignored it, so a population declaring any other count was silently censused at four.
    """
    movement_id = resolve(conn, [key])[key]
    num, den, ppq, genre = _meta(conn, movement_id)
    actuators = [(o, rows) for o, rows in read_actuators(conn, movement_id) if rows]
    bars = [r.bar for _, rows in actuators for r in rows if r.bar is not None]
    metre = f"{num}/{den}"
    if not bars or num is None:
        return _verdict(key, movement_id, FAMILY_LINES, 0, metre, genre, [REASON_UNBARRED]), None
    lines = _lines(actuators, ppq, max(bars))
    total = sum(len(l.rows) for l in lines)
    live = sorted((l for l in lines if len(l.rows) >= max(LINE_LIVE_NOTES_MIN, LINE_LIVE_SHARE * total)),
                  key=lambda l: -l.median)
    reason = _lines_reason(conn, movement_id, live, voices)
    if reason is not None:
        return _verdict(key, movement_id, FAMILY_LINES, len(live), metre, genre, [reason]), None
    collapsed = [_collapse(l) for l in live]
    full, stability, one, crossing = census_trust([_census_notes(seq, ppq) for seq in collapsed], num / den)
    reasons = ([f"rank-unstable {[round(s, 2) for s in stability]}"] if min(stability) < TRUST_STABILITY_MIN else [])
    reasons += [f"slice crossing {crossing:.2f}"] if crossing > TRUST_CROSSING_MAX else []
    reasons += [f"{full} full bars"] if full < TRUST_FULL_BARS_MIN else []
    stats = {"census_full_bars": full, "one_runner_share": one}
    if reasons:
        return _verdict(key, movement_id, FAMILY_LINES, len(live), metre, genre, reasons, **stats), None
    assert_bar_clock(key, [r for seq in collapsed for r in seq], num / den)
    read = [stream_of(l.source, seq, ppq) for l, seq in zip(live, collapsed)]
    streams = [Stream(source=l.source, notes=s.notes, onsets=s.onsets, chord_share=l.chord, overlap_share=l.over,
                      copies=l.copies) for l, s in zip(live, read)]
    piece, _, _ = _assemble(key, movement_id, FAMILY_LINES, (num, den), streams)
    return _verdict(key, movement_id, FAMILY_LINES, len(live), metre, genre, [], n_bars=piece.n_bars, **stats), piece



def slice_base(conn: sqlite3.Connection, base: Base) -> tuple[MovementKey, ...]:
    """A catalogue genre slice as keys (analysis.io.selection, re-resolved against the live corpus)."""
    assert base.kind == BASE_GENRE_SLICE, f"base {base.name}: slice_base reads a {BASE_GENRE_SLICE}, not {base.kind}"
    ids = select_movements(conn, Slice(name=base.slice_name, genre=base.corpus_genre,
                                       max_actuators=base.max_actuators))
    return tuple(key_of(conn, mid) for mid in ids)

def lines_base(conn: sqlite3.Connection, base: Base) -> tuple[MovementKey, ...]:
    """The census scope a `lines_scope` base declares: its catalogue sections or scorings, or its
    actuator-bounded genre slice, with at least `min_sounding_actuators` sounding actuators."""
    assert base.kind == BASE_LINES_SCOPE, f"base {base.name}: lines_base reads a {BASE_LINES_SCOPE}, not {base.kind}"
    sql = _LINES_SCOPE_SQL.format(sections=",".join("?" * len(base.sections)),
                                  scorings=",".join("?" * len(base.scorings)))
    params = (*base.sections, *base.scorings, base.corpus_genre, base.max_actuators)
    ids = [int(r[0]) for r in conn.execute(sql, params)]
    sounding_ = [mid for mid in ids
                 if int(conn.execute(_SOUNDING_ACTUATORS_SQL, (mid,)).fetchone()[0]) >= base.min_sounding_actuators]
    return tuple(key_of(conn, mid) for mid in sounding_)

def base_keys(conn: sqlite3.Connection, base: Base) -> tuple[MovementKey, ...]:
    """Either base kind, by its own declaration."""
    return slice_base(conn, base) if base.kind == BASE_GENRE_SLICE else lines_base(conn, base)







