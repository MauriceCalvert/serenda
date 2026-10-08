"""Read what `canonical.db` holds for one Bach work: notes and the derived tonal layers, per movement.

The other half of `dcml_agreement_cli`. Only PREFERRED movements are read (CLAUDE.md: which to
read is `tMovement.preferred`), notes off `vNoteStrict` with junk excluded, and the derived layers
straight from their tables: `tHarmony` (onset/span in whole notes from the movement's start, like
`Offset`), `tCadence` (onset likewise), `tKeyArea` (bar-keyed, so a time is turned into a bar
through `bar_and_beat` over the movement's own metre map -- the SAME authority that wrote
`tNote.bar`, A007). A movement whose metre map is unusable carries no derived layer at all (the
withholding cascade of `interpret_tonal`); it is returned with empty layers, so the report can
count it rather than lose it.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, replace
from fractions import Fraction

from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.decorate_rows import movement_metre
from corpus.tools.canonical.interpret_keyarea_detect import inferred_key_areas
from corpus.tools.canonical.quantise_rebar import MetreMap, bar_and_beat
from dcml_key_spell import Key

_GRID = 3840                    # whole-note denominator a stored float offset is snapped to

_MOVEMENTS_SQL = """SELECT m.ID, m.ordinal, m.title FROM tMovement m
    JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    WHERE w.catalog = ? AND w.catalog_number = ? AND m.preferred = 1 ORDER BY m.ordinal"""
_NOTES_SQL = ("SELECT Offset, midiNote FROM vNoteStrict WHERE movement = ? AND junk_reason IS NULL "
              "ORDER BY Offset, midiNote")
_SPANS_SQL = ("SELECT onset, span, root_pc, bass_pc, quality, confidence FROM tHarmony "
              "WHERE movement = ? ORDER BY onset")
_AREAS_SQL = "SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"
_CADENCES_SQL = "SELECT onset, type FROM tCadence WHERE movement = ? ORDER BY onset"


@dataclass(frozen=True)
class OurSpan:
    lo: Fraction
    hi: Fraction
    root_pc: int
    bass_pc: int
    quality: str
    confidence: float


@dataclass(frozen=True)
class OurMovement:
    movement: int
    ordinal: int
    title: str
    metre: MetreMap
    notes: tuple[tuple[Fraction, int], ...]
    spans: tuple[OurSpan, ...]
    key_areas: tuple[tuple[int, int, Key], ...]          # (bar_lo, bar_hi, key), inclusive
    cadences: tuple[tuple[Fraction, str], ...]


def open_corpus(path: str) -> sqlite3.Connection:
    """`canonical.db`, read-only: the agreement tool never writes it."""
    return sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)


def preferred_movements(conn: sqlite3.Connection, catalog: str, number: str) -> list[OurMovement]:
    return [_movement(conn, mid, ordinal, title)
            for mid, ordinal, title in conn.execute(_MOVEMENTS_SQL, (catalog, number)).fetchall()]


def with_inferred_keys(conn: sqlite3.Connection, ours: OurMovement) -> OurMovement:
    """`ours` with its key areas re-read by the DETECTOR, not from `tKeyArea` (dcml_programme.md S4).

    A movement whose stored areas are transcribed from the experts (method `dcml`) agrees with them
    by construction; this measures the inference on its notes instead, through the build's own path
    (`interpret_keyarea_detect.inferred_key_areas`), so a rule change is judged without a rebuild."""
    areas = tuple((a.bar_lo, a.bar_hi, (name_to_pc(a.key.split()[0]), a.mode == "minor"))
                  for a in inferred_key_areas(conn, ours.movement))
    return replace(ours, key_areas=areas)


def key_at(ours: OurMovement, at: Fraction) -> Key | None:
    """The key area in force at `at` whole notes, or None (no metre, or no area holds the bar)."""
    if not ours.metre.usable or at < 0:
        return None
    bar, _beat = bar_and_beat(offset=at, metre=ours.metre)
    return next((key for lo, hi, key in ours.key_areas if lo <= bar <= hi), None)


def _movement(conn: sqlite3.Connection, mid: int, ordinal: int, title: str) -> OurMovement:
    spans = tuple(OurSpan(lo=_snap(on), hi=_snap(on + span), root_pc=root, bass_pc=bass,
                          quality=quality, confidence=conf)
                  for on, span, root, bass, quality, conf in conn.execute(_SPANS_SQL, (mid,)))
    areas = tuple((lo, hi, (name_to_pc(key.split()[0]), mode == "minor"))
                  for lo, hi, key, mode in conn.execute(_AREAS_SQL, (mid,)))
    return OurMovement(
        movement=mid, ordinal=ordinal, title=title, metre=movement_metre(conn, mid),
        notes=tuple((_snap(t), int(p)) for t, p in conn.execute(_NOTES_SQL, (mid,))),
        spans=spans, key_areas=areas,
        cadences=tuple((_snap(t), kind) for t, kind in conn.execute(_CADENCES_SQL, (mid,))))


def _snap(value: float) -> Fraction:
    return Fraction(value).limit_denominator(_GRID)
