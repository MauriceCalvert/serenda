"""The key areas the corpus's detector reads (Tier 2, T1): window areas, confirmed (dcml_programme.md S4).

`interpret_keyarea.window_areas` coalesces the profile window's per-bar keys. Measured against the
DCML experts that over-segments 3-6 fold (13.9 areas per suite movement against their 3.5; 38-43%
lasting one bar) and drifts to the dominant inside stable keys: a window over a dominant
prolongation reads the dominant with no new accidental at all. So an area is KEPT only if it
sounds its key and lasts two bars; anything else is a tonicisation folded into the key in force.
`key_areas` is that detector -- the one `tKeyArea` is built with and every reader that wants the
corpus's reading runs (A007) -- and `detected_areas` anchors its opening to the home key.
"""
from __future__ import annotations

import dataclasses
import sqlite3

from corpus.tools.canonical import interpret_read
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyarea import (KeyArea, anchor_home, bar_weights,
                                                      window_areas)
from corpus.tools.canonical.interpret_keyprofiles import key_name

# A change of key is a modulation only if the new area SOUNDS it: the pitch classes its key adds
# over the key in force carry at least this share of the area's note duration -- or, where it adds
# none (a minor key's relative major), the old key's own fall below it. Chosen on the suites
# (flat from 2% to 8%), held out on the solo works and Scarlatti.
_NEW_KEY_SHARE = 0.03
# An area shorter than this many bars is a tonicisation inside the key around it (3 costs the
# suites' modulated stretches a point; measured, dcml_programme.md S4).
_MIN_AREA_BARS = 2
# A key's notes: a minor key sounds its raised sixth and seventh without leaving it.
_KEY_NOTES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 9, 10, 11)}
_PITCH_CLASSES = 12


def key_areas(notes: list[DecoNote]) -> list[KeyArea]:
    """The detector's key areas: the window's, each confirmed by what it sounds, two bars or more."""
    return absorb_short(confirm(window_areas(notes), bar_weights(notes)))


def detected_areas(rows: list[DecoNote], home: tuple[int, str] | None) -> list[KeyArea]:
    """`key_areas`, the opening anchored to the home key where the catalogue states one."""
    detected = key_areas(rows)
    if home is None:
        return detected
    tonic, mode = home
    return anchor_home(detected, tonic, mode, key_name(tonic, mode))


def inferred_key_areas(conn: sqlite3.Connection, movement: int) -> list[KeyArea]:
    """The key areas the DETECTOR reads for one movement, whatever labels it carries.

    The build's own path for an unlabelled movement, exposed so a benchmark can measure the
    inference on a movement whose stored areas are transcribed (`dcml_agreement --keys
    inferred`) -- one authority for both (A007). [] with no bars."""
    rows = interpret_read.notes(conn, movement)
    if interpret_read.bar_range(rows) is None:
        return []
    return detected_areas(rows, home_key(conn, movement))


def confirm(areas: list[KeyArea], weights: dict[int, list[float]]) -> list[KeyArea]:
    """Fold into the key in force every area that does not sound its own key.

    Walks in order against the area last ACCEPTED, so a run of unconfirmed areas folds whole and
    a confirmed one is judged against the key really in force before it."""
    if not areas:
        return areas
    kept = [areas[0]]
    for area in areas[1:]:
        held = kept[-1]
        if area.key == held.key or not _sounds_its_key(held, area, weights):
            kept[-1] = dataclasses.replace(held, bar_hi=area.bar_hi)
            continue
        kept.append(area)
    return kept


def absorb_short(areas: list[KeyArea]) -> list[KeyArea]:
    """Fold every non-opening area shorter than `_MIN_AREA_BARS` into the area before it."""
    if not areas:
        return areas
    kept = [areas[0]]
    for area in areas[1:]:
        held = kept[-1]
        if area.key == held.key or area.bar_hi - area.bar_lo + 1 < _MIN_AREA_BARS:
            kept[-1] = dataclasses.replace(held, bar_hi=area.bar_hi)
            continue
        kept.append(area)
    return kept


def _sounds_its_key(held: KeyArea, area: KeyArea, weights: dict[int, list[float]]) -> bool:
    share = _shares(area, weights)
    added = _notes(area) - _notes(held)
    if added:
        return sum(share[pc] for pc in added) >= _NEW_KEY_SHARE
    return sum(share[pc] for pc in _notes(held) - _notes(area)) < _NEW_KEY_SHARE


def _shares(area: KeyArea, weights: dict[int, list[float]]) -> list[float]:
    """Each pitch class's share of the area's note duration (all 0 for a silent area)."""
    total = [0.0] * _PITCH_CLASSES
    for bar in range(area.bar_lo, area.bar_hi + 1):
        vec = weights.get(bar)
        if vec is None:
            continue
        for pc in range(_PITCH_CLASSES):
            total[pc] += vec[pc]
    whole = sum(total)
    return [w / whole if whole else 0.0 for w in total]


def _notes(area: KeyArea) -> set[int]:
    tonic = name_to_pc(area.key.split()[0])
    return {(tonic + step) % _PITCH_CLASSES  # lawcheck: L028 a pitch class plus a scale step, wrapped
            for step in _KEY_NOTES[area.mode]}
