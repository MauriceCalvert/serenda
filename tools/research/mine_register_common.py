# lawcheck: M008 analysis tool
"""Shared corpus-reading helpers for the register-frame mine (S0, register_authority
campaign). Populations, the strict-2-voice reading, voice-ROLE assignment by median
pitch, and the per-bar sounding centre -- the space the frame's homes live in.

Read `docs/Tier3_Design/planner_authority_measurements.md` sec 11.0 (the pre-registered
shared conventions) and the register-authority spec sec 3 before touching this.

Conventions honoured (sec 11.0, sec 7 traps):
  * population base = `vMovement` (preferred baked in) WHERE actuators = 2, deduped on
    (catalog, catalog_number, ordinal, movement_title) so a suite is not collapsed;
  * voice ROLE = upper/lower by per-movement MEDIAN sounding MIDI, NEVER tActuator.ordinal
    (ordinal is anti-correlated with register in 94.6% of two-actuator movements);
  * per-bar sounding centre = mean MIDI over a voice's note ONSETS in the bar, onset-
    unweighted (Duration is NULL 14.4% and truncated on held polyphony);
  * bars are movement-relative, derived through the canonical grid (never the rotated
    stored columns); the loader refuses an unbarred movement, so the driver PARTITIONS the
    slice with `analysis.io.barring.partition_barrable` and reports the loss.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from statistics import mean, median
from typing import Callable, Sequence

from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_reader import Row, open_ro, voices
from analysis.io.selection_source import solo_string_clause

import texture_grammar_stats as st

__all__ = [
    "open_ro", "Row", "TwoVoice", "strict_two_voice", "dedup_movements",
    "two_voice", "per_bar_centres", "per_bar_ceiling", "roles_by", "quantiles",
]

# --- population ---------------------------------------------------------------

# `{source}` is `selection_source.solo_string_clause`: this query is a SECOND selection
# authority beside `analysis.io.selection`, so it has to answer the solo-string question the
# same way or a keyboard register frame quietly gains six unaccompanied cello preludes --
# they are two-actuator movements of effective genre `prelude` and nothing else here stops
# them (operator ruling 2026-09-21, #0523). The clause is IMPORTED rather than restated for
# exactly the reason the finding gives: a second spelling is a second authority.
_STRICT_2V_SQL = """
    SELECT ID, catalog, catalog_number, ordinal, movement_title, genre, work_genre, notes
    FROM vMovement WHERE actuators = 2 AND {source}
    ORDER BY catalog, catalog_number, ordinal, ID
"""


@dataclass(frozen=True)
class MovementRef:
    movement_id: int
    catalog: str
    catalog_number: str
    ordinal: int
    title: str
    genre: str
    work_genre: str
    notes: int

    @property
    def work(self) -> str:
        return f"{self.catalog} {self.catalog_number}".strip()

    @property
    def effective_genre(self) -> str:
        """COALESCE(NULLIF(genre,''), work_genre) -- sec 7's genre resolution, so a movement
        with an empty movement-genre but a genre-bearing WORK (a fugue, a prelude) is not
        dropped from its slice."""
        return self.genre or self.work_genre


def strict_two_voice(conn: sqlite3.Connection) -> list[MovementRef]:
    """Preferred strict-2-voice movement refs, deduped on (catalog, number, ordinal, title),
    solo-string sources refused.

    Work-alone keying collapses a suite to one movement (sec 7); the dedup key includes the
    ordinal and the movement title so distinct movements of one work survive.
    """
    clause, params = solo_string_clause(conn, slice_name="strict_two_voice")
    seen: set[tuple[str, str, int, str]] = set()
    out: list[MovementRef] = []
    for mid, cat, num, ordv, title, genre, wgenre, notes in conn.execute(
            _STRICT_2V_SQL.format(source=clause), params):
        key = (str(cat or ""), str(num or ""), int(ordv or 0), str(title or ""))
        if key in seen:
            continue
        seen.add(key)
        out.append(MovementRef(
            movement_id=int(mid), catalog=str(cat or ""), catalog_number=str(num or ""),
            ordinal=int(ordv or 0), title=str(title or ""), genre=str(genre or ""),
            work_genre=str(wgenre or ""), notes=int(notes or 0)))
    return out


def dedup_movements(refs: Sequence[MovementRef]) -> list[MovementRef]:
    """Idempotent dedup on the same key -- for a caller that filtered `strict_two_voice`."""
    seen: set[tuple[str, str, int, str]] = set()
    out: list[MovementRef] = []
    for r in refs:
        key = (r.catalog, r.catalog_number, r.ordinal, r.title)
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


# --- the strict-2-voice reading ----------------------------------------------

@dataclass(frozen=True)
class TwoVoice:
    """One movement's two streams, role-assigned, plus its bar span."""
    movement_id: int
    upper: list[Row]        # sorted by (offset, -midi) -- analysis.io.corpus_reader.voices
    lower: list[Row]
    total_bars: int
    role_disagrees: bool    # median vs mean assignment disagree (the sec 11.0 caveat count)


def two_voice(conn: sqlite3.Connection, movement_id: int) -> TwoVoice:
    """Load a strict-2-voice movement and split into upper/lower by median pitch.

    Caller must pre-filter to barrable movements: `load_movement` refuses an unbarred one.
    """
    piece = load_movement(conn, movement_id)
    vs = voices(piece.rows)
    assert len(vs) == 2, (
        f"movement {movement_id}: expected exactly 2 actuator streams for the strict-2-voice "
        f"slice, found {len(vs)}. Was it selected by `actuators = 2`?")
    a, b = list(vs.values())
    upper, lower = roles_by(a, b, median)
    upper_mean, lower_mean = roles_by(a, b, mean)
    total_bars = max(r.bar for r in piece.rows)
    return TwoVoice(
        movement_id=movement_id, upper=upper, lower=lower, total_bars=total_bars,
        role_disagrees=(upper is not upper_mean))


def roles_by(a: list[Row], b: list[Row],
             stat: Callable[[list[int]], float]) -> tuple[list[Row], list[Row]]:
    """(upper, lower) by a pitch statistic; ties keep `a` upper (deterministic)."""
    va, vb = stat([r.midi for r in a]), stat([r.midi for r in b])
    return (a, b) if va >= vb else (b, a)


def per_bar_centres(rows: list[Row]) -> dict[int, float]:
    """bar -> mean MIDI over the voice's onsets in that bar (onset-unweighted, sec 11.0).

    A bar with no onset for this voice is absent (never forward-filled). This is the
    HOME/opening/gap/shift space (a centre); the apex/shape space is the CEILING below."""
    buckets: dict[int, list[int]] = {}
    for r in rows:
        buckets.setdefault(r.bar, []).append(r.midi)
    return {bar: mean(ms) for bar, ms in buckets.items()}


def per_bar_ceiling(rows: list[Row]) -> dict[int, int]:
    """bar -> highest MIDI the voice sounds in that bar (the register ceiling).

    The apex/shape measurement tracks where the highest NOTE reaches (design sec 4.1 -- 'where
    the single highest note falls'), NOT the bar's mean centre, which smooths peaks away."""
    buckets: dict[int, int] = {}
    for r in rows:
        prev = buckets.get(r.bar)
        buckets[r.bar] = r.midi if prev is None else max(prev, r.midi)
    return buckets


# --- small stats --------------------------------------------------------------

def quantiles(values: Sequence[float], ps: Sequence[float]) -> list[float]:
    """Linear-interpolated quantiles at fractions `ps`, UNROUNDED (empty -> nan list).

    ONE implementation (#0524): the arithmetic is `texture_grammar_stats.quantiles`, which every S0 table is
    already written with, and this is the M-tool CONTRACT over it -- unrounded, because the M1/M4/M5 rows of
    `data/mined/preludes/register_frame.yaml` were measured that way and each caller rounds at its own place.

    THE EMPTY CASE IS THE ONE THING THE TWO CONTRACTS DISAGREED ON, and the nan list is kept DELIBERATELY
    rather than unified to the shared `None`. It is the weaker answer -- a nan propagates where a None would
    stop -- but four M-tool callers already branch on their own emptiness (`... if values else [nan] * 3`)
    and the unguarded ones would begin asserting where they now emit nan, which MOVES numbers in
    `data/mined/preludes/`. That is a measurement change, not a tidy-up; make it when that slice is next
    re-staged, and it is the last difference left between the two.
    """
    got = st.quantiles(values, ps, places=None)
    return [float("nan")] * len(ps) if got is None else got
