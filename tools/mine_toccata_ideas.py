# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements written as
# one artefact; cutting it at a statement count would scatter them away from the artefact.

"""Mine the toccata fugues' ideas into the rules the toccata subject composer draws (src/paired_ideas).

    .venv\\Scripts\\python.exe tools\\mine_toccata_ideas.py [--db ...]
        [--out data/mined/manualiter_toccata/fugue_ideas.yaml]

Every value is read off `canonical.db` through the study tools, never typed in (R10: study -> rules -> compose;
the composer reads this file, never a Bach piece). Sources: the idea cuts of
docs/Tier3_Design/toccata/toccata_fragments.md S6.2 (`toccata_variation._IDEAS`) and the variation measurement of
the same doc (`toccata_variation`). Sections written:

  heads       per fugue, the subject cut (S): metre, where it starts in its bar, its first and last DEGREE in the
              movement's key, its inter-onset values (whole notes) and its DIATONIC intervals.
  cells       every idea that is a SEQUENCE: the shortest cell whose rhythm and diatonic intervals repeat at least
              twice in a row from the idea's start, its statements and the diatonic step between them.
  sizes       for each semitone class the variation counts in (R S 3 5 W), the diatonic sizes it was seen as.
  variation   the restatement counts pooled over the non-uniform ideas (toccata_fragments.md S6.4): windows by kind,
              steps kept, leaps changed, the unsigned class -> class changes, direction flips, and how often the
              first and the last inter-onset value change.
  countersubject  per fugue, LOCKED (the countersubject, exact or a variant, against at least half the middle
              entries) or NOT_KEPT (`toccata_countersubject.kept_policies`), and the locked count over the fugues
              (toccata_implement.md S4c item 3).
  entry_pairs per fugue and pooled, (middle entries followed at once by an entry in the same key, middle entries)
              (`toccata_entry_pairs.pairs`; S4c item 7).
  key_changes (key changes coming out of an episode, key changes) (`toccata_keys.episode_changes`; S4c item 4).

Exit code 0 always: a measurement written to a file.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_provenance import stamp_of, to_json
from toccata_fragments import _MOVEMENT_SQL, Entry, _lines, _notes, _step_class
from toccata_ideas import Template, _chosen, _cut, _sign
from toccata_countersubject import LOCKED, kept_policies
from toccata_entry_pairs import pairs as entry_pairs
from toccata_keys import _SECTION_HOME, episode_changes
from toccata_t1_study import _DB
from toccata_variation import _IDEAS, _resemblances

_OCTAVE: int = 12
_DEGREES: int = 7
_LETTER_PC: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL: dict[str, int] = {"\u266f": 1, "#": 1, "\u266d": -1, "b": -1}
# Pitch class above the tonic -> degree; minor admits the raised sixth and seventh as their degrees.
_DEGREE_OF: dict[str, dict[int, int]] = {
    "major": {0: 1, 2: 2, 4: 3, 5: 4, 7: 5, 9: 6, 11: 7},
    "minor": {0: 1, 2: 2, 3: 3, 5: 4, 7: 5, 8: 6, 9: 6, 10: 7, 11: 7},
}
_CLASS_NAMES: tuple[str, ...] = ("R", "S", "3", "5", "W")
_BEAT_GRAIN: int = 96       # a beat position is read to a 96th of a beat: the grid's float carries triplets
_KEY_SQL: str = "SELECT key, time_num, time_den FROM vMovement WHERE ID = ?"


def _key(text: str) -> tuple[int, str]:
    """'F\u266f minor' as (tonic pitch class, mode)."""
    name, _, mode = text.partition(" ")
    assert mode in _DEGREE_OF and name[0] in _LETTER_PC, f"key {text!r}: expected '<letter>[\u266f|\u266d] major|minor'"
    return (_LETTER_PC[name[0]] + sum(_ACCIDENTAL[c] for c in name[1:])) % _OCTAVE, mode


def _level(pitch: int, tonic: int, mode: str) -> int | None:
    """The diatonic level of a MIDI pitch (7 per octave, the tonic at a multiple of 7), None when chromatic."""
    rel: int = pitch - tonic
    degree: int | None = _DEGREE_OF[mode].get(rel % _OCTAVE)
    return None if degree is None else _DEGREES * (rel // _OCTAVE) + degree - 1


def _levels(entries: list[Entry], tonic: int, mode: str) -> list[int] | None:
    levels: list[int | None] = [_level(e.pitch, tonic, mode) for e in entries]
    return None if any(lv is None for lv in levels) else [int(lv) for lv in levels]


def _iois(entries: list[Entry], ppq: int) -> list[Fraction]:
    whole: int = ppq * 4
    return [Fraction(b.tick - a.tick, whole) for a, b in zip(entries, entries[1:])]


def _head(entries: list[Entry], grid: MovementGrid, ppq: int, tonic: int, mode: str, metre: str) -> dict:
    levels: list[int] | None = _levels(entries, tonic, mode)
    assert levels is not None, "a subject head with a chromatic note: the composer's diatonic model cannot hold it"
    beat: Fraction = Fraction(grid.bar_beat(onset_tick=entries[0].tick)[1]).limit_denominator(_BEAT_GRAIN)
    return {"metre": metre, "start_in_bar": str((beat - 1) / 4),
            "first_degree": levels[0] % _DEGREES + 1, "last_degree": levels[-1] % _DEGREES + 1,
            "values": [str(v) for v in _iois(entries, ppq)],
            "intervals": [b - a for a, b in zip(levels, levels[1:])]}


def _cell(levels: list[int], values: list[Fraction]) -> dict | None:
    """The shortest cell stated at least twice in a row from the start, rhythm and diatonic intervals equal."""
    steps: list[int] = [b - a for a, b in zip(levels, levels[1:])]
    for p in range(2, len(values) // 2 + 1):
        k: int = 1
        while ((k + 1) * p <= len(values) and values[k * p:(k + 1) * p] == values[:p]
               and steps[k * p:k * p + p - 1] == steps[:p - 1]):
            k += 1
        if k >= 2:
            rest: int = k * p
            return {"values": [str(v) for v in values[:p]], "intervals": steps[:p - 1], "statements": k,
                    "steps": [levels[(i + 1) * p] - levels[i * p] for i in range(k - 1)],
                    "tail": {"values": [str(v) for v in values[rest:]], "intervals": steps[rest:],
                             "last_degree": levels[-1] % _DEGREES + 1}}
    return None


def _restated(line: list[Entry], entries: list[Entry], ppq: int) -> str | None:
    """The distance (whole notes) to a second statement of the head starting on the very next strike of its line,
    its rhythm and its semitone intervals equal; None when the head is not restated at once."""
    first: int = line.index(entries[0])
    n: int = len(entries)
    again: list[Entry] = line[first + n:first + 2 * n]
    if len(again) < n:
        return None
    shape = (lambda es: ([b.tick - a.tick for a, b in zip(es, es[1:])], [b.pitch - a.pitch for a, b in zip(es, es[1:])]))
    return str(Fraction(again[0].tick - entries[0].tick, ppq * 4)) if shape(again) == shape(entries) else None




def _variation(rows: list[tuple[Template, list]]) -> dict:
    """The pooled restatement counts over the non-uniform ideas' resemblances (toccata_variation's windows)."""
    kinds: Counter = Counter()
    keep = [0, 0]
    leap = [0, 0]
    changes: Counter = Counter()
    flips: int = 0
    edge: Counter = Counter()
    for t, windows in rows:
        for w in windows:
            kinds[w.kind] += 1
            edge["first"] += int(w.iois[0] != t.rhythm[0])
            edge["last"] += int(w.iois[-1] != t.rhythm[-1])
            edge["inner"] += sum(1 for a, b in zip(t.rhythm[1:-1], w.iois[1:-1]) if a != b)
            edge["inner_values"] += len(t.rhythm) - 2
            if w.kind != "PITCH-VARIED":
                continue
            for a, b in zip(t.classes, w.played):
                is_step: bool = abs(a) == 1
                keep[0] += int(is_step and a == b)
                keep[1] += int(is_step)
                leap[0] += int(abs(a) >= 2 and a != b)
                leap[1] += int(abs(a) >= 2)
                if a != b:
                    changes[f"{_CLASS_NAMES[abs(a)]}>{_CLASS_NAMES[abs(b)]}"] += 1
                    flips += int(_sign(a) * _sign(b) < 0)
    return {"windows": dict(kinds), "steps_kept": keep, "leaps_changed": leap,
            "changes": dict(changes.most_common()), "direction_flips": [flips, sum(changes.values())],
            "first_value_changed": [edge["first"], sum(kinds.values())],
            "last_value_changed": [edge["last"], sum(kinds.values())],
            "inner_values_changed": [edge["inner"], edge["inner_values"]]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("data/mined/manualiter_toccata/fugue_ideas.yaml"))
    parser.add_argument("--db", type=Path, default=_DB)
    args = parser.parse_args()
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    heads: dict[str, dict] = {}
    cells: dict[str, dict] = {}
    sizes: dict[str, Counter] = {c: Counter() for c in _CLASS_NAMES}
    variation_rows: list[tuple[Template, list]] = []
    for key, (last_bar, ideas) in _IDEAS.items():
        bwv, ordinal = key.split("/")
        movement, _, _, ppq = [r for r in db.execute(_MOVEMENT_SQL, (bwv,)) if r[1] == int(ordinal)][0]
        key_text, num, den = db.execute(_KEY_SQL, (movement,)).fetchone()
        # A fugue whose own key is not its work's (toccata_keys.md: 915/2 is in B-flat major): read in its own key.
        key_text = _SECTION_HOME.get((bwv, int(ordinal), 1), key_text)
        tonic, mode = _key(key_text)
        grid: MovementGrid = movement_grid(db, movement)
        top, bottom = _lines(_notes(db, movement, ppq))
        lines: dict[str, list[Entry]] = {"TOP": top, "BOTTOM": bottom}
        for letter, side, start, end in ideas:
            name: str = f"BWV {key} {letter}"
            entries: list[Entry] = _chosen(lines[side], grid, start=start, end=end, name=name)
            levels: list[int] | None = _levels(entries, tonic, mode)
            values: list[Fraction] = _iois(entries, ppq)
            for a, b, p, q in zip(entries, entries[1:], levels or [], (levels or [])[1:]):
                sizes[_CLASS_NAMES[abs(_step_class(b.pitch - a.pitch))]][abs(q - p)] += 1
            if letter == "S":
                heads[key] = _head(entries, grid, ppq, tonic, mode, f"{num}/{den}")
                heads[key]["restated_after"] = _restated(lines[side], entries, ppq)
            cell: dict | None = None if levels is None else _cell(levels, values)
            if cell is not None:
                cells[f"{key} {letter}"] = cell
            t: Template = _cut(lines[side], grid, start=start, end=end, ppq=ppq, name=name, letter=letter)
            if len(set(t.rhythm)) > 1:
                variation_rows.append((t, [w for n, ln in lines.items()
                                           for w in _resemblances(t, ln, n, grid, ppq, last_bar or 10 ** 6)]))
    policies: dict[str, str] = kept_policies(db)
    paired: dict[str, tuple[int, int]] = entry_pairs(db)
    doc = {"corpus_stamp": to_json(stamp_of(db, str(args.db))), "schema": "toccata_fugue_ideas",
           "slice": "toccata_fugues", "tool": "tools/mine_toccata_ideas.py",
           "source": "docs/Tier3_Design/toccata/toccata_fragments.md S6.2 (cuts) and S6.4 (variation)",
           "heads": heads, "cells": cells,
           "sizes": {c: dict(sorted(n.items())) for c, n in sizes.items()},
           "variation": _variation(variation_rows),
           "countersubject": {"fugues": policies,
                              "locked": [sum(1 for p in policies.values() if p == LOCKED), len(policies)]},
           "entry_pairs": {"fugues": {k: list(v) for k, v in paired.items()},
                           "paired": [sum(p for p, _m in paired.values()), sum(m for _p, m in paired.values())]},
           "key_changes": {"from_episode": list(episode_changes(db))}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")


if __name__ == "__main__":
    main()
