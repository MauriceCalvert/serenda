# lawcheck: M008 analysis tool
"""Harmony/close-window helpers for the register-frame mine (S0).

Everything the instruments need from the Tier-2 surfaces: the per-movement CLOSE WINDOW
(reused by M1 body-only and M5 gather), the harmonic windows (M3 bass-function line),
the arrival contexts (M3/M4), and the movement class (M2/M4 imitative-slice gate). The
close-window rule is `mine_close_shape.py`'s prevailing-harmony rule verbatim (sec 2,
#0283/2026-08-06) -- reimplemented here rather than imported, because that file is a CLI
script, not a library.

`require_current_interpret` must be called by the driver before any of this runs (the
current DB is interpret @3.0.0, which passes).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

from analysis.io.canonical_grid import MovementGrid, movement_grid
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.interpret_chords import chord_pcs
from corpus.tools.canonical.quantise_rebar import bar_and_beat

_TONIC = "tonic"

# --- movement grid + metre ----------------------------------------------------

def grid_of(conn: sqlite3.Connection, movement_id: int) -> MovementGrid:
    """The movement's bar grid (asserts a usable metre; caller pre-filters barrable)."""
    return movement_grid(conn, movement_id)


def _bar_of(onset: float, grid: MovementGrid) -> int:
    """Bar of a whole-note harmony/cadence onset -- same axis as `Row.offset`."""
    return bar_and_beat(offset=Fraction(str(onset)), metre=grid.metre)[0]


# --- close window (mine_close_shape prevailing-harmony rule) -------------------

_FINAL_SQL = ("SELECT bar, onset FROM tCadence "
              "WHERE movement = ? AND is_final = 1 "
              "AND type IS NOT NULL AND type != '' AND type != 'unknown'")
_HARMONY_FN_SQL = "SELECT onset, span, function FROM tHarmony WHERE movement = ?"


def final_cadence(conn: sqlite3.Connection, movement_id: int) -> tuple[int, float] | None:
    """(final cadence bar, its whole-note onset), or None if the final type is unknown."""
    row = conn.execute(_FINAL_SQL, (movement_id,)).fetchone()
    return None if row is None else (int(row[0]), float(row[1]))


def tonic_bars(conn: sqlite3.Connection, movement_id: int,
               grid: MovementGrid) -> dict[int, bool]:
    """bar -> (prevailing function is tonic). Span -> the bar it STARTS in; tie -> tonic."""
    weights: dict[int, dict[str, float]] = {}
    for onset, span, function in conn.execute(_HARMONY_FN_SQL, (movement_id,)):
        bar = _bar_of(float(onset), grid)
        per = weights.setdefault(bar, {})
        per[str(function)] = per.get(str(function), 0.0) + float(span)
    return {bar: max(per.items(), key=lambda kv: (kv[1], kv[0] == _TONIC))[0] == _TONIC
            for bar, per in weights.items()}


def close_bars(conn: sqlite3.Connection, movement_id: int,
               grid: MovementGrid) -> set[int]:
    """The close window bar set: the terminal run of non-tonic bars before the final
    cadence bar. Empty when there is no known final cadence or the run is zero. A bar with
    NO harmony halts the run (it did not 'leave home')."""
    fc = final_cadence(conn, movement_id)
    if fc is None:
        return set()
    final_bar, _ = fc
    tb = tonic_bars(conn, movement_id, grid)
    out: set[int] = set()
    bar = final_bar - 1
    while bar >= 1 and tb.get(bar) is False:
        out.add(bar)
        bar -= 1
    return out


# --- harmonic windows (M3) ----------------------------------------------------

@dataclass(frozen=True)
class HRow:
    onset: float
    span: float
    root_pc: int | None
    quality: str
    bass_pc: int | None
    function: str
    local_key: str
    bar: int


_HARMONY_FULL_SQL = ("SELECT onset, span, root_pc, quality, bass_pc, function, local_key "
                     "FROM tHarmony WHERE movement = ? ORDER BY onset")


_ROOT_SPAN_SQL = ("SELECT onset, span, root_pc FROM tHarmony "
                  "WHERE movement = ? AND root_pc IS NOT NULL")


def prevailing_root_by_bar(conn: sqlite3.Connection, movement_id: int,
                           grid: MovementGrid) -> dict[int, int]:
    """bar -> the chord root (pc) holding the most span in the bar. The register-free
    harmonic-motion signal M4 needs to tell a real sequence (melody AND harmony transpose
    together) from static-harmony figuration (melody repeats, harmony stays)."""
    weights: dict[int, dict[int, float]] = {}
    for onset, span, root_pc in conn.execute(_ROOT_SPAN_SQL, (movement_id,)):
        bar = _bar_of(float(onset), grid)
        per = weights.setdefault(bar, {})
        per[int(root_pc)] = per.get(int(root_pc), 0.0) + float(span)
    return {bar: max(per.items(), key=lambda kv: (kv[1], -kv[0]))[0]
            for bar, per in weights.items()}


def harmony_rows(conn: sqlite3.Connection, movement_id: int,
                 grid: MovementGrid) -> list[HRow]:
    """All harmonic windows, bar-stamped. `root_pc`/`bass_pc` are None where withheld."""
    out: list[HRow] = []
    for onset, span, root_pc, quality, bass_pc, function, local_key in conn.execute(
            _HARMONY_FULL_SQL, (movement_id,)):
        out.append(HRow(
            onset=float(onset), span=float(span),
            root_pc=None if root_pc is None else int(root_pc), quality=str(quality or ""),
            bass_pc=None if bass_pc is None else int(bass_pc), function=str(function or ""),
            local_key=str(local_key or ""), bar=_bar_of(float(onset), grid)))
    return out


def chord_member(root_pc: int, quality: str, bass_pc: int) -> str:
    """Classify a sounding bass pc against a chord: root | third | fifth | seventh | other.

    `other` = a bass pc that is not a chord tone (a passing tone) -- kept distinct rather
    than folded into 'seventh' the way `interpret_chords.inversion` does (which assumes the
    bass IS a member). Membership is by ABSOLUTE pc; position by interval from the root."""
    if bass_pc not in chord_pcs(root_pc, quality):
        return "other"
    iv = (bass_pc - root_pc) % 12
    if iv == 0:
        return "root"
    if iv in (3, 4):
        return "third"
    if iv in (6, 7, 8):
        return "fifth"
    return "seventh"


# --- arrival contexts (M3 / M4) ----------------------------------------------

_CADENCE_SQL = ("SELECT bar FROM tCadence WHERE movement = ? "
                "AND type IS NOT NULL AND type != '' AND type != 'unknown' ORDER BY bar")
_KEYAREA_SQL = "SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"
_CLASS_SQL = "SELECT form_type, idiom, texture FROM tMovementClass WHERE movement = ?"


def cadence_bars(conn: sqlite3.Connection, movement_id: int) -> list[int]:
    """All recognised cadence bars (interior + final)."""
    return [int(r[0]) for r in conn.execute(_CADENCE_SQL, (movement_id,))]


_CADENCE_ONSET_SQL = ("SELECT onset FROM tCadence WHERE movement = ? "
                      "AND type IS NOT NULL AND type != '' AND type != 'unknown' ORDER BY onset")


def cadence_onsets(conn: sqlite3.Connection, movement_id: int) -> list[float]:
    """The whole-note arrival onset of each recognised cadence (the arrival MOMENT)."""
    return [float(r[0]) for r in conn.execute(_CADENCE_ONSET_SQL, (movement_id,))]


def key_area_starts(conn: sqlite3.Connection, movement_id: int) -> list[int]:
    """Each key area's first bar (a key-arrival)."""
    return [int(r[0]) for r in conn.execute(_KEYAREA_SQL, (movement_id,))]


def arrival_bars(conn: sqlite3.Connection, movement_id: int) -> set[int]:
    """Arrival contexts: piece start (bar 1), cadence bars, key-area starts.

    Post-sequence landings are NOT included here (they need sequence detection, M4's
    subject) -- a documented omission, not a silent one."""
    out = {1}
    out.update(cadence_bars(conn, movement_id))
    out.update(key_area_starts(conn, movement_id))
    return out


@dataclass(frozen=True)
class MovementClass:
    form_type: str
    idiom: str
    texture: str


def movement_class(conn: sqlite3.Connection, movement_id: int) -> MovementClass:
    """Form/idiom/texture, or empty strings if unclassified."""
    row = conn.execute(_CLASS_SQL, (movement_id,)).fetchone()
    if row is None:
        return MovementClass(form_type="", idiom="", texture="")
    return MovementClass(form_type=str(row[0] or ""), idiom=str(row[1] or ""),
                         texture=str(row[2] or ""))


def local_key_tonic_mode(local_key: str) -> tuple[int, str] | None:
    """('F# minor') -> (6, 'minor'); None if unparseable. Split on the LAST space (sec 7)."""
    local_key = local_key.strip()
    if " " not in local_key:
        return None
    name, mode = local_key.rsplit(" ", 1)
    if mode not in ("major", "minor"):
        return None
    return name_to_pc(name), mode
