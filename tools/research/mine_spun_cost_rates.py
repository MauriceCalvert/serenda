r"""mine_spun_cost_rates -- the Bach RATES the spun solve's soft terms are priced from (out of the rut, 2026-10-07).

    .venv\Scripts\python.exe tools\research\mine_spun_cost_rates.py [--db D:\projects\serenda\corpus\canonical.db]

The spun second voice's solve (`planner.spun_line_tiers`) prices every soft term in ONE unit, "one checker warning"
(workflow/todo.md, "Gather the generators' COST terms"; its guard: a weight is the unit or a corpus measurement, never
tuned by ear). A term that IS a checker warning costs the unit. A term the checker does not report -- a melodic
tritone, a repeated note, a reversal, an untreated dissonance -- is priced by how often BACH writes it against how
often he writes the unit's own kind, a parallel perfect: weight = unit x min(1, r(parallel_perfect) / r(term)). A
term Bach writes as often as a parallel fifth costs a whole warning; one he writes a hundred times as often costs a
hundredth.

The population is the checker's own calibration set (docs/Tier3_Design/checker_bach_calibration.md S1): the 2-part
inventions of the staged `inventions` slice that `check_piece` can read (a double-stop or a metre change is refused
and named). Every rate is per line NOTE, each voice read in turn as the second voice against the other, so a pair
event (a parallel) is charged once to each line, as the solve charges it to the line it prices. The definitions are
the solve's own predicates, read on two Bach lines (`DEFINITIONS` below, counted by `mine_spun_cost_lines`); the NCT
terms read the corpus's own note roles (`vNoteRole`), never a re-derived chord.

Writes `data/mined/inventions/spun_cost_rates.yaml`: per term its count, its opportunities and its rate, the unit's
rate, Bach's move sizes (`leap`: their counts and survival, which the one graded leap cost reads), the population and
the corpus stamp.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of
from analysis.io.mined_slice import slice_movements
from analysis.io.selection import default_corpus
from analysis.io.canonical_grid import movement_grid
from analysis.proof.corpus_check import (check_movement, movement_metre_refusal, movement_notes,
                                         simultaneity_refusal, voice_of)
from mine_spun_cost_lines import SIZE_CAP, Roles, line_counts

_ROOT: Path = Path(__file__).resolve().parents[2]
_OUT: Path = _ROOT / "data" / "mined" / "inventions" / "spun_cost_rates.yaml"
_SLICE: str = "inventions"
_FIRST_BWV, _LAST_BWV = 772, 786
_UNIT_KIND: str = "parallel_perfect"
_UNTREATED_ROLES: frozenset[str] = frozenset({"appoggiatura", "escape", "anticipation"})
_LONE_ROLES: frozenset[str] = frozenset({"neighbour", "escape", "anticipation"})
DEFINITIONS: dict[str, str] = {
    "repeat": "a move onto the previous note's pitch",
    "tritone": "a melodic augmented fourth / diminished fifth (|move| mod 12 == 6)",
    "persist": "a move reversing the previous move's direction (neither a repeat)",
    "contrary": "a move NOT contrary to the other voice's motion over the same span (it holds, or moves alike)",
    "diss": "a CHORD-role note dissonant at its attack against the other voice sounding (2nds, 4ths, tritone, 7ths): "
            "the solve prices `diss` on chord tones only (an NCT's dissonance is `sits`' and `shape`')",
    "perf": "a CHORD-role note perfect at its attack against the other voice (unison/octave, fifth)",
    "hidden": "a perfect vertical both voices ATTACK together, entered by similar motion, not a parallel perfect",
    "attack": "a dissonant vertical both voices attack together, neither note approached and left by step",
    "sits": "a note the corpus labels an untreated NCT (appoggiatura, escape, anticipation)",
    "shape": "a note the corpus labels a lone NCT that is no passing note (neighbour, escape, anticipation)",
    "rub": "a note held while the other voice sounds a pitch class a semitone off it (`semitone_rub_pcs`)",
    "clear": "a note inside the other voice's bar extreme by less than the ruled clearance (`clears_the_figure`)",
    "pdiss": "a PARALLEL dissonance: the same second / seventh / ninth class at the line's previous onset and at this "
             "one against the other voice's notes SOUNDING there, both voices moving (arch Bb_1021 b30's strand)",
    "seesaw": "a ROCKING note: a return after a return (see-saw x-y-x-y) or two back (pivot x-y-x-z-x), `rock_step`",
}


_ROLE_SQL: str = ("SELECT n.onset_tick, n.actuator, n.midiNote, r.role FROM tNote n "
                  "JOIN tNoteRole r ON r.note_id = n.ID JOIN tActuator a ON n.actuator = a.ID WHERE a.movement = ?")
# The share of notes the role join must find (collapsed ornaments have no role row of their own).
_ROLE_MATCH: float = 0.9


def _note_roles(conn: sqlite3.Connection, movement: int) -> Roles:
    """(voice, onset, MIDI) -> the corpus's role of that note (`tNoteRole`), on `movement_notes`' own onset clock."""
    grid = movement_grid(conn, movement)
    voice = voice_of(conn, movement)
    return {(voice[int(act)], grid.offset(onset_tick=int(tick)), int(midi)): role
            for tick, act, midi, role in conn.execute(_ROLE_SQL, (movement,))}


def _roles(conn: sqlite3.Connection, movement: int) -> Counter[str]:
    return Counter(dict(conn.execute("SELECT role, count(*) FROM vNoteRole WHERE movement = ? GROUP BY role",
                                     (movement,)).fetchall()))


def _movement(conn: sqlite3.Connection, movement: int) -> Counter[str] | str:
    """One movement's counts over both its lines, or why it is refused (a double-stop, a metre change, not two
    voices)."""
    why = simultaneity_refusal(conn, movement) or movement_metre_refusal(conn, movement)
    if why:
        return why
    notes, metre = movement_notes(conn, movement)
    bar = Fraction(metre[0], metre[1])
    voices = sorted({n.voice for n in notes})
    if len(voices) != 2:
        return f"{len(voices)} voices, not two"
    lines = [sorted((n for n in notes if n.voice == v), key=lambda n: n.onset) for v in voices]
    roles = _note_roles(conn, movement)
    total: Counter[str] = Counter()
    total["n_role_read"] += sum((n.voice, n.onset, n.pitch) in roles for n in notes)
    total.update(line_counts(lines[0], lines[1], bar, roles))
    total.update(line_counts(lines[1], lines[0], bar, roles))
    total["n_notes"] += len(notes)
    total[_UNIT_KIND] += 2 * sum(f.kind == _UNIT_KIND for f in check_movement(conn, movement))
    labelled = _roles(conn, movement)
    total["n_roled"] += sum(labelled.values())
    total["sits"] += sum(labelled[r] for r in _UNTREATED_ROLES)
    total["shape"] += sum(labelled[r] for r in _LONE_ROLES)
    return total


def _tables(total: Counter[str]) -> tuple[dict, dict, dict]:
    """(the unit, every term's rate, the leap table) from the population's counts."""
    by_note = ("diss", "perf", "hidden", "attack", "sits", "shape", "rub", "clear")
    per = {"n_moves": [t for t in DEFINITIONS if t not in by_note],
           "n_vertical": ["hidden", "attack"], "n_chord_vertical": ["diss", "perf"], "n_roled": ["sits", "shape"],
           "n_barred": ["rub", "clear"]}
    rates = {term: {"count": total[term], "opportunities": total[base], "per": base,
                    "rate": round(total[term] / total[base], 6), "definition": DEFINITIONS[term]}
             for base, terms in per.items() for term in terms}
    sizes = {s: total[f"size_{s}"] for s in range(SIZE_CAP + 1)}
    leap = {"definition": "a move's diatonic size (semitones x 7/12, rounded); `survival[s]` the share of moves of s "
                          f"or more (the last row, {SIZE_CAP}, every larger move)",
            "counts": sizes, "opportunities": total["n_moves"],
            "survival": {s: round(sum(c for k, c in sizes.items() if k >= s) / total["n_moves"], 6)
                         for s in range(SIZE_CAP + 1)}}
    unit = {"kind": _UNIT_KIND, "count": total[_UNIT_KIND], "opportunities": total["n_moves"], "per": "n_moves",
            "rate": round(total[_UNIT_KIND] / total["n_moves"], 6),
            "definition": "check_piece's parallel_perfect faults, charged once to each of the pair's two lines"}
    return unit, rates, leap


def mine(db: str) -> dict:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works = {m: w for m, w in slice_movements(conn=conn, db=db, slice_name=_SLICE).items()
             if _FIRST_BWV <= int(w.split()[1]) <= _LAST_BWV}
    total: Counter[str] = Counter()
    used: list[str] = []
    refused: dict[str, str] = {}
    for movement, work in sorted(works.items(), key=lambda kv: kv[1]):
        got = _movement(conn, movement)
        if isinstance(got, str):
            refused[work] = got
            continue
        total.update(got)
        used.append(work)
    assert used, f"no movement of BWV {_FIRST_BWV}-{_LAST_BWV} in the {_SLICE!r} slice is readable: {refused}"
    assert total["n_role_read"] >= _ROLE_MATCH * total["n_notes"], (
        f"only {total['n_role_read']} of {total['n_notes']} notes found their corpus role on (voice, onset, pitch): "
        f"the join reads another clock than movement_notes' -- fix the join, never the threshold")
    unit, rates, leap = _tables(total)
    return {"schema": "spun_cost_rates/1", "tool": "tools/research/mine_spun_cost_rates.py",
            "population": {"slice": _SLICE, "bwv": [_FIRST_BWV, _LAST_BWV], "movements": used, "refused": refused},
            "corpus": stamp_of(conn, db).derivations, "unit": unit, "terms": rates, "leap": leap}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(Path(default_corpus()) / "canonical.db"))
    ap.add_argument("--out", type=Path, default=_OUT)
    ns = ap.parse_args()
    got = mine(ns.db)
    ns.out.write_text(yaml.safe_dump(got, sort_keys=False, allow_unicode=False), encoding="utf-8")
    print(f"{len(got['population']['movements'])} movements -> {ns.out}")
    for term, row in [("UNIT " + got["unit"]["kind"], got["unit"]), *got["terms"].items()]:
        print(f"  {term:28s} {row['count']:6d} / {row['opportunities']:6d}  {row['rate']:.5f}")
    print("  leap survival", got["leap"]["survival"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
