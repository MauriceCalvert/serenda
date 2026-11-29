# lawcheck: M008 analysis tool -- M3.0's per-movement corpus read: one flat record per movement, each field one read
"""metric_regions_read -- the ONE movement read M3.0's items share (output/nvoice_parts/m3/design.md S2).

A movement is read along the checker's own instruments, never a re-implementation:
  * the notes and metre through `analysis.proof.corpus_check` (`movement_notes`, its ornament-signed streams), after
    its two gates -- `simultaneity_refusal` (a double stop, BWV 779) and `movement_metre_refusal` (a metre change or a
    denominator `check_piece` cannot take, BWV 801's 9/16) -- so a refused movement never reaches `check_piece`;
  * the metric CLASS through `metric_members` (the class's one home), every voice pair once, higher voice first; the
    KIND through `check_movement`, asserted to be exactly the class's unreported members by (t2, voices);
  * the harmonic-root sequence RUNS computed live, `parse(decorate(...))` then `sequence_runs(..., min_bars=
    SEQ_MIN_BARS)` -- `detect_slice.analyse_piece`'s own steps (the committed `sequence_spans.yaml` is stale-stamped
    and never read). A run's unit is one bar; a JOINT is a barline strictly inside a run;
  * the statement WINDOWS off the raw `tTheme` rows whose role is an entry role, each [off_lo, off_hi) with its
    actuator mapped by `corpus_check.voice_of` (the checker's voice), `exact` taken from `entries_from_rows` keyed by
    off_lo -- a same-offset merge keeps BOTH windows; the countersubject rows likewise;
  * the key areas (`tKeyArea`, which tile every movement) as serenda keys, for F4's diatonic reading.
Positions are whole notes from the movement's notated start; bars are 1-based.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from analysis.device.decorated_read import parse
from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.device_probe import decorate, piece_key
from analysis.form.beat_grid import as_fraction
from analysis.form.entry_population import POPULATION_ROLES, entries_from_rows
from analysis.proof.corpus_check import (
    check_movement, movement_metre_refusal, movement_notes, simultaneity_refusal, voice_of,
)
from checker.piece_checker_beat_octaves import METRIC_KIND, metric_members
from checker.piece_checker_faults import MetricMember
from common.domain import Note
from theory.metre import bar_length

_THEME_SQL = "SELECT off_lo, off_hi, actuator, role, confidence FROM tTheme WHERE movement = ? ORDER BY off_lo"
_BARS_SQL = "SELECT MAX(n.bar) FROM tNote n JOIN tActuator a ON a.ID = n.actuator WHERE a.movement = ?"
_AREA_SQL = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"
COUNTERSUBJECT_ROLE = "countersubject"


@dataclass(frozen=True)
class Window:
    """One statement (or countersubject) window [lo, hi) sounded by `voice`; `exact` per `entries_from_rows`."""
    lo: Fraction
    hi: Fraction
    voice: int
    exact: bool


@dataclass(frozen=True)
class MovementRead:
    work: str
    metre: tuple[int, int]
    bar: Fraction                                   # the bar length, whole notes
    n_bars: int                                     # movement_bars: MAX(tNote.bar), the actuators family's measure
    by_voice: dict[int, list[Note]]                 # voice -> notes in onset order
    members: tuple[MetricMember, ...]               # the CLASS, every pair, time order within a pair
    kind: int                                       # check_movement's metric_parallels count
    runs: tuple[tuple[int, int, int], ...]          # (first bar, length, step)
    joints: tuple[Fraction, ...]                    # barlines strictly inside a run
    statements: tuple[Window, ...]                  # entry-role windows (both of a merge)
    countersubjects: tuple[Window, ...]
    areas: tuple[tuple[int, int, str], ...]         # (bar_lo, bar_hi, serenda key)


def serenda_key(corpus_key: str) -> str:
    """`A minor` -> `Am`, `A# major` -> `A#` (as `tools/research/mine_entry_seam.py` spells it)."""
    tonic, mode = corpus_key.split()
    assert mode in ("major", "minor"), f"corpus key {corpus_key!r} names no mode"
    return tonic + ("m" if mode == "minor" else "")


def refusal(conn: sqlite3.Connection, movement: int) -> str:
    """Why the checker cannot read this movement (a double stop, a metre), or ''."""
    return simultaneity_refusal(conn, movement) or movement_metre_refusal(conn, movement)


def class_members(by_voice: dict[int, list[Note]], metre: tuple[int, int]) -> tuple[MetricMember, ...]:
    """The metric class over every voice pair once, higher voice (lower index) first."""
    return tuple(m for va, vb in combinations(sorted(by_voice), 2)
                 for m in metric_members(by_voice[va], by_voice[vb], metre=metre, va=va, vb=vb))


def _class_and_kind(conn: sqlite3.Connection, movement: int, by_voice: dict[int, list[Note]],
                    metre: tuple[int, int], work: str) -> tuple[tuple[MetricMember, ...], int]:
    """The class over every pair, and the kind, asserted to be the class's unreported members (one walk)."""
    members: tuple[MetricMember, ...] = class_members(by_voice, metre)
    kind = [f for f in check_movement(conn, movement) if f.kind == METRIC_KIND]
    unreported = sorted((m.t2, (m.va, m.vb)) for m in members if not m.reported)
    assert unreported == sorted((f.onset, f.voices) for f in kind), (
        f"{work}: check_movement's {len(kind)} metric_parallels faults are not the class's {len(unreported)} "
        f"unreported members -- the class has two homes; re-read piece_checker_beat_octaves.metric_members")
    return members, len(kind)


def _runs(conn: sqlite3.Connection, movement: int) -> tuple[tuple[int, int, int], ...]:
    tonic, mode = piece_key(conn, movement)
    piece = parse(decorate(conn, movement, tonic, mode))
    return flat_runs(sequence_runs(piece, body_bars(piece), min_bars=SEQ_MIN_BARS))


def _windows(conn: sqlite3.Connection, movement: int, *, runs: tuple[tuple[int, int, int], ...], bar: Fraction,
             work: str) -> tuple[tuple[Window, ...], tuple[Window, ...]]:
    rows = conn.execute(_THEME_SQL, (movement,)).fetchall()
    voice: dict[int, int] = voice_of(conn, movement)
    unknown = sorted({a for _lo, _hi, a, role, _c in rows if (role in POPULATION_ROLES or role == COUNTERSUBJECT_ROLE)
                      and a not in voice})
    assert not unknown, f"{work}: tTheme names actuators {unknown} that carry no note -- a corpus fault"
    exact: dict[Fraction, bool] = {e.off_lo: e.exact for e in entries_from_rows(
        rows=[(lo, a, role, c) for lo, _hi, a, role, c in rows if role in POPULATION_ROLES], runs=runs,
        bar_length=bar)}
    statements = tuple(Window(as_fraction(lo), as_fraction(hi), voice[a], exact[as_fraction(lo)])
                       for lo, hi, a, role, _c in rows if role in POPULATION_ROLES)
    counters = tuple(Window(as_fraction(lo), as_fraction(hi), voice[a], False)
                     for lo, hi, a, role, _c in rows if role == COUNTERSUBJECT_ROLE)
    assert all(w.lo < w.hi for w in statements + counters), f"{work}: a tTheme window with off_hi <= off_lo"
    return statements, counters


def read_movement(conn: sqlite3.Connection, movement: int, *, work: str) -> MovementRead:
    """One movement the checker can read (the caller partitions on `refusal` first)."""
    notes, metre = movement_notes(conn, movement)
    bar: Fraction = bar_length(metre=metre)
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    by_voice = {v: sorted(ns, key=lambda n: n.onset) for v, ns in by_voice.items()}
    members, kind = _class_and_kind(conn, movement, by_voice, metre, work)
    runs = _runs(conn, movement)
    joints = tuple(sorted({(b - 1) * bar for first, length, _s in runs for b in range(first + 1, first + length)}))
    statements, counters = _windows(conn, movement, runs=runs, bar=bar, work=work)
    n_bars: int = int(conn.execute(_BARS_SQL, (movement,)).fetchone()[0])
    areas = tuple((lo, hi, serenda_key(k)) for lo, hi, k in conn.execute(_AREA_SQL, (movement,)))
    return MovementRead(work=work, metre=metre, bar=bar, n_bars=n_bars, by_voice=by_voice, members=members,
                        kind=kind, runs=runs, joints=joints, statements=statements, countersubjects=counters,
                        areas=areas)
