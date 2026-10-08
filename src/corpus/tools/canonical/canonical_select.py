"""`tMovement.preferred`, with a stored reason.

The verdict moved from the encoding to the movement (E14), and the set it ranges over
moved from a stored fusion to a QUERY: two movements of one work sharing an ordinal are
the same music (E18). Nothing is fused, so nothing can be fused wrongly -- which is what
finding 0217 was.

It cannot be cheapened to a per-file rule. Of the movements that exist in more than one
file, the `bwv*` family wins 238 and the named family 125, so "always trust collection X"
would be wrong 31% of the time: quality varies movement by movement inside both.

A candidate a SEGMENTATION WITNESS bars (`segmentation_witness`) leaves its set the way a junk one
does. It is one piece of music with another source family's movement at a different ordinal,
which is E18's premise failing, and the coarser segmentation's reading is not this movement's.

Two rules govern the write and both are about not lying later. An `operator` pin is
never recomputed -- the pass reads it, keeps it, and counts it. And a selection that
WOULD change under a newer version is REPORTED, not swapped: improving the quality
vector must not silently alter which music the corpus presents.

`adopt` -- accepting the new winners rather than reporting them -- has NO ENTRY POINT
today (finding 0222). `canonical_reselect.py` was the tool that set it and it is deleted;
the only caller left is `canonical_build`, which builds from scratch over an empty schema,
so no candidate can carry a previous `preferred` and `would_change` is always empty there.
The parameter and its branch survive as the report-don't-swap MECHANISM, exercised only by
`canonical_select_test.py`, which plants a stored winner a build cannot produce. Wiring an
over-an-existing-corpus re-selection back up is what would make it reachable again.
"""
from __future__ import annotations

import logging
import os
import sqlite3
from dataclasses import dataclass

import yaml

from corpus.tools.canonical.canonical_constants import (SUBSTANTIAL_SHARE_MIN,
                                                        UNATTESTED_ORDINAL)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.movement_quality import MovementQuality
from corpus.tools.canonical.segmentation_witness import barred_movements
from corpus.tools.canonical.selection_engine import choose, load_rules

logger = logging.getLogger("canonical_select")

SELECT_PASS = "select"
SELECT_VERSION = "2.2.0"          # 2.x: the verdict is on tMovement (E14/E18); 2.1: segmentation witnesses barred; 2.2: score_source
PIN_PASS = "pin"
PIN_REASON = "operator"

# MUST stay identical to selection_engine.RANKABLE plus the bookkeeping keys. The
# engine's load-time assert promises a ranked key names "a column the selector reads";
# a key admitted by RANKABLE but absent HERE would compare every candidate equal and
# vanish without a word -- the exact failure that assert exists to prevent.
_QUALITY = ("notes", "actuators", "grid_class", "onsets_displaced", "duration_doubt",
            "metre_reliable", "onset_dispersion", "nonbinary_durations", "is_junk")
# ...plus `ordinal_stated` and `substantial`, projected in `_candidates` rather than taken
# from the quality vector, because both are facts about the movement's IDENTITY and not
# about how well it was typeset. `substantial` is the only one that cannot be computed
# from the candidate alone: it is a comparison WITHIN the set, so it is filled after the
# roster is built (#0253/#0254).


@dataclass(frozen=True)
class SelectReport:
    derivation: int
    selected: int
    would_change: tuple[str, ...]
    pinned: int


def select_preferred(conn: sqlite3.Connection, *, rules_path: str, pins_path: str,
                     ran_at: str, quality: dict[int, MovementQuality],
                     adopt: bool = False) -> SelectReport:
    rules = load_rules(rules_path)
    pins = _load_pins(pins_path)
    derivation = mint_derivation(conn, pass_name=SELECT_PASS,
                                 version=SELECT_VERSION, ran_at=ran_at)
    mint_derivation(conn, pass_name=PIN_PASS, version=SELECT_VERSION, ran_at=ran_at)
    selected, pinned = 0, 0
    would_change: list[str] = []
    barred = barred_movements(conn)
    for movement, why in sorted(barred.items()):
        logger.info("select: movement %d barred -- %s", movement, why)
    for key, members in _competition_sets(conn).items():
        candidates = _candidates(conn, members=members, pins=pins, key=key,
                                 quality=quality, barred=barred)
        if not candidates:
            continue
        held = next((c for c in candidates if c["pinned"]), None)
        winner, reason = (held, PIN_REASON) if held else choose(candidates, rules=rules)
        previous = [c for c in candidates if c["preferred"]]
        if previous and previous[0]["ID"] != winner["ID"] and not adopt:
            would_change.append(
                f"{key}: keeps {previous[0]['path']} (stored "
                f"{previous[0]['preference_reason']}); this run would pick "
                f"{winner['path']} ({reason})")
            continue
        _write_winner(conn, members=members, winner=winner, reason=reason)
        pinned += int(reason == PIN_REASON)
        selected += 1
    logger.info("select: %d preferred (%d pinned), %d would change",
                selected, pinned, len(would_change))
    return SelectReport(derivation=derivation, selected=selected,
                        would_change=tuple(would_change), pinned=pinned)


def _load_pins(path: str) -> dict[str, str]:
    assert os.path.isfile(path), f"operator pins not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and "pins" in raw, (
        f"{path}: expected a mapping with a 'pins' key (an empty list is fine)")
    return {str(e["movement"]): str(e["source"]) for e in raw["pins"] or []}


def _competition_sets(conn: sqlite3.Connection) -> dict[str, list[tuple[int, str]]]:
    """(work, ordinal) -> the movements claiming it. E18's query, and the whole of it."""
    sets: dict[str, list[tuple[int, str]]] = {}
    for movement, catalog, number, ordinal, path in conn.execute(
            "SELECT m.ID, w.catalog, w.catalog_number, m.ordinal, f.path "
            "FROM tMovement m JOIN tFile f ON f.ID = m.file "
            "JOIN tWork w ON w.ID = f.work ORDER BY m.ID"):
        sets.setdefault(f"{catalog}/{number}/{ordinal}", []).append(
            (int(movement), str(path)))
    return sets


def _candidates(conn: sqlite3.Connection, *, members: list[tuple[int, str]],
                pins: dict[str, str], key: str,
                quality: dict[int, MovementQuality], barred: dict[int, str]) -> list[dict]:
    pinned_path = pins.get(key)
    candidates: list[dict] = []
    for movement_id, path in members:
        vector = quality.get(movement_id)
        assert vector is not None, (
            f"movement {movement_id} has no quality vector -- measure_quality runs over "
            f"every movement, so a gap means selection ran against a stale measurement.")
        stored = conn.execute(
            "SELECT preferred, preference_reason, file, ordinal_authority "
            "FROM tMovement WHERE ID = ?", (movement_id,)).fetchone()
        row = {name: getattr(vector, name) for name in _QUALITY}
        row.update(ID=movement_id, path=path, file=int(stored[2]),
                   preferred=int(stored[0]), preference_reason=stored[1],
                   # IDENTITY, not quality (finding 0239): 1 where some source STATED this
                   # movement's position, 0 where the loader ASSUMED it because the file
                   # yielded one window. The two stated authorities rank EQUAL -- a filename
                   # and a MIDI marker both make a checkable claim, and nothing measured says
                   # one is better -- so this is a boolean rather than an order over the
                   # roster, which would assert a ranking there is no evidence for.
                   ordinal_stated=int(stored[3] != UNATTESTED_ORDINAL),
                   pinned=pinned_path is not None
                   and os.path.normcase(path) == os.path.normcase(pinned_path))
        candidates.append(row)
    assert pinned_path is None or any(c["pinned"] for c in candidates), (
        f"operator pin for {key} names {pinned_path!r}, which is not a file holding that "
        f"movement -- fix the pin or the path; a pin may not select nothing.")
    assert pinned_path is None or any(c["pinned"] and not c["is_junk"]
                                      for c in candidates), (
        f"operator pin for {key} names {pinned_path!r}, whose movement is JUNK "
        f"(junk_notes/notes > JUNK_MAX). The preferred movement must be non-junk, so "
        f"certify would reject this build. Pin a clean file, or take the junk criterion "
        f"to the operator -- do not weaken the gate here.")
    clean = [c for c in candidates if not c["is_junk"]]
    eligible = [c for c in clean if c["ID"] not in barred]
    assert eligible or not clean, (
        f"{key}: every clean candidate is barred by a segmentation witness "
        f"({'; '.join(barred[c['ID']] for c in clean)}), so no reading of this movement may be "
        f"preferred. Pin one in operator_pins.yaml, or exclude the coarser family's file.")
    assert not any(c["pinned"] and c["ID"] in barred for c in candidates), (
        f"operator pin for {key} names a movement a segmentation witness bars: "
        f"{'; '.join(barred[c['ID']] for c in candidates if c['ID'] in barred)}")
    return _with_substance(eligible)


def _with_substance(candidates: list[dict]) -> list[dict]:
    """Fill each candidate's `substantial` flag -- the within-set identity fact (#0253).

    Measured AFTER the junk filter, so a junk candidate holding the most notes cannot
    make every clean sibling read as a fragment. The largest candidate always passes by
    construction, so the rule can never empty a set.
    """
    largest = max((int(c["notes"]) for c in candidates), default=0)
    floor = largest * SUBSTANTIAL_SHARE_MIN
    return [dict(c, substantial=int(int(c["notes"]) >= floor)) for c in candidates]


def _write_winner(conn: sqlite3.Connection, *, members: list[tuple[int, str]],
                  winner: dict, reason: str) -> None:
    """Clear every other movement of the set, then mark the winner.

    The clear is UNCONDITIONAL, including over a stale `operator` row. Exempting pins
    here would leave TWO preferred movements in one set whenever a pin is moved or
    removed -- a violation written by the very code meant to honour the pin. Immunity
    lives in the SELECTION (a pin always wins its set), not in the write.
    """
    losers = [m for m, _ in members if m != winner["ID"]]
    conn.executemany(
        "UPDATE tMovement SET preferred = 0, preference_reason = NULL WHERE ID = ?",
        [(m,) for m in losers])
    conn.execute(
        "UPDATE tMovement SET preferred = 1, preference_reason = ? WHERE ID = ?",
        (reason, winner["ID"]))
