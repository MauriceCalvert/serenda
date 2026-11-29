# lawcheck: M008 a measurement report: one flat function per block of the report, cut apart they scatter away from the report they build
"""The PART kinds' calibration on Bach, before any tier: `part_fusion` and `part_collision` over the census part map.

Design S5.4 (docs/Tier3_Design/nvoice_parts.md) sets no tier before Bach is measured, by the
`docs/Tier3_Design/checker_bach_calibration.md` method. The stated DEVIATION from that method: this runs the checker's
ruler CORE (`checker.part_slices`, `checker.part_fusion_ruler`, `checker.part_collision_ruler`) on the CENSUS CLOCK,
not `check_piece`, because `check_piece` takes one metre and 34 part-map movements change metre.

Input is the census's own, through its own reader chain: every movement of the reviewed part map
(`data/selection/part_map.yaml`) that the census's gate measures (`nvoice_parts_census.drifted` /
`movement_refusal`), built as a `PartsPiece`; for every DISTINCT-body pair the ruler sees the census `Stream` notes of
ALL mapped parts (never raw tNote rows) as exact Fraction images -- onset `Fraction(n.off)`, length
`Fraction(n.end - n.off)`, degree 1 as `corpus_check`'s placeholder -- on the census's bar lines. The beat per bar is
`theory.metre.beat_length` on each bar's own metre (what the checker enforces); where the census's `beat_of` reads a
bar differently (a 6/4-type metre), the movement is listed with its `part_collision` count under BOTH beats. The two
veto bounds come from a named shipped formation (`--bounds-from`), never literals; the definitions from
`data/formations/_pair_relations.yaml`.

Reported per formation class and, within it, per composer (Bach = canonical.db; each legacy DB is one composer), a
pooled row only BESIDE them: the BACH row is the calibration, the legacy rows evidence only (R3.6). Bars are the
census clock's, 1-based (index + 1), never `at()` or `tNote.bar`. Also: every attack rule 2 exempted, the
same-language check of the checker's fused bars against the census's own classification, and the HARD CHECK on
BWV 1039/2 bars 6-15, which the tool asserts.

  .venv\\Scripts\\python.exe tools\\research\\nvoice_part_kinds_calibration.py --corpus D:\\projects\\serenda\\corpus --bounds-from trio_3
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import sys
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Sequence

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.corpus_reader import open_ro
from checker.part_collision_attacks import joint_attacks
from checker.part_collision_ruler import CollisionReport, collision_report
from checker.part_fusion_ruler import fusion_hits
from checker.part_fusion_ruler import fusion_rows as checker_rows
from checker.part_slices import SliceTable, slice_table
from common.constants_formation import FORMATIONS_DIR, PAIR_RELATIONS_PATH
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_root import _ROOT
from common.constants_ticks import TICKS_PER_WHOLE
from common.domain import Note
from common.formation_load import load_formation
from common.pair_relations_load import PairRelations, assert_fusion_coupled, exact, load_pair_relations
from theory.metre import beat_length

from nvoice_code_state import code_state
from nvoice_formation import CensusParams
from nvoice_formation_load import load_formations
from nvoice_movement_key import MovementKey
from nvoice_part_map_load import PART_MAP_FILE, load_part_map
from nvoice_parts_address import CANONICAL_DB, PartsAddress
from nvoice_parts_census import drifted, movement_refusal
from nvoice_parts_fusion import fusion_rows as census_rows
from nvoice_parts_piece import PAIR_DISTINCT, PartsPiece, build_piece
from nvoice_parts_source import read_source
from nvoice_provenance import staged_dir
from nvoice_settings import ONSET_DECIMALS

TOPIC = "part_kinds_calibration"
POOLED = "pooled"
PER_BARS = 100
CORPUS_DEGREE = 1                  # corpus_check's placeholder degree: the ruler reads no degree
# The HARD CHECK (nvoice_parts.md S5.4's must-pass; the reference render he heard as "2 flutes, clearly"):
# census bars 6-15 of BWV 1039/2, whole notes [4.5, 12.0) on the census clock (census bar 1 = [0.75, 1.5) = corpus
# bar 2: bar 1 is a count-in where only the dropped realisation sounds).
HARD_ADDRESS = PartsAddress(CANONICAL_DB, MovementKey("BWV", "1039", 2), "")
HARD_BARS = (6, 15)
HARD_WINDOW = (Fraction(9, 2), Fraction(12))
HARD_DUMP = (Fraction(41, 4), Fraction(43, 4))    # the notes printed if it fails: whole notes 10.25-10.75


class _Plain(yaml.SafeDumper):
    """The safe dumper with every repeated value written out in full: the record carries no anchor to resolve."""

    def ignore_aliases(self, data: object) -> bool:
        return True


@dataclass(frozen=True)
class Bounds:
    formation: str
    source: str
    fusion_max_bars: int
    collision_max_beats: int


def _rel(path: Path) -> str:
    return path.resolve().relative_to(_ROOT).as_posix()


def bounds_from(name: str, relations: PairRelations) -> Bounds:
    """The two veto bounds of a shipped formation, loaded through `formation_load` (never a literal), coupled to
    the census's sustained fusion as the checker couples them."""
    formation = load_formation(name)
    assert_fusion_coupled(relations=relations, formation=formation)
    return Bounds(name, _rel(FORMATIONS_DIR / f"{name}.yaml"), formation.fusion_max_bars, formation.collision_max_beats)


TIME_GRID = (f"each census time (a float in whole notes) is read at its nearest tick of the {TICKS_PER_WHOLE}-per-whole "
             f"grid the checker's Note lives on (ticks step 1, 2026-10-08): exact for a file whose ticks per whole divide "
             f"{TICKS_PER_WHOLE}; at most half a tick off for one whose do not (ppq 384, 1024, 1440 ...), each such time "
             f"counted per movement as `off_tick_grid` (operator 2026-10-10, the N-voice re-stamp)")


def on_tick_grid(value: float) -> Fraction:
    """A census time (a float in whole notes, onsets grouped at ONSET_DECIMALS) at its nearest grid tick (TIME_GRID).

    `Fraction(value)` is the float's binary image, which `Note`'s tick grid refuses."""
    return Fraction(round(value * TICKS_PER_WHOLE), TICKS_PER_WHOLE)


def off_tick_grid(value: float) -> bool:
    """True iff the time was NOT already a grid tick at the census's resolution: TIME_GRID moved it."""
    return abs(float(on_tick_grid(value)) - value) > 10 ** -ONSET_DECIMALS


def src_notes(piece: PartsPiece) -> list[Note]:
    """Every mapped part's census `Stream` notes as tick-grid images (TIME_GRID): part i is voice i."""
    return [Note(pitch=n.pitch, onset=on_tick_grid(n.off), duration=on_tick_grid(n.end) - on_tick_grid(n.off),
                 voice=i, degree=CORPUS_DEGREE)
            for i, stream in enumerate(piece.streams) for n in stream.notes]


def off_grid_times(piece: PartsPiece) -> int:
    """How many of the movement's census times TIME_GRID moved onto the grid (an onset and an end per note)."""
    return sum(off_tick_grid(t) for stream in piece.streams for n in stream.notes for t in (n.off, n.end))


def distinct_pairs(piece: PartsPiece) -> list[tuple[int, int]]:
    return [(a, b) for a, b in itertools.combinations(range(len(piece.parts)), 2)
            if piece.topology(a, b) == PAIR_DISTINCT]


def _pair_name(piece: PartsPiece, pair: tuple[int, int]) -> str:
    return f"{piece.parts[pair[0]].name}~{piece.parts[pair[1]].name}"


def _collisions(piece: PartsPiece, report: CollisionReport) -> list[dict[str, object]]:
    return [{"pair": _pair_name(piece, h.pair), "bar": h.first_bar + 1, "start": float(h.start), "end": float(h.end),
             "pitches": list(h.pitches), "conditions": list(h.conditions), "run_attacks": h.run_attacks,
             "held_beats": float(h.held_beats)} for h in report.hits]


def _same_language(piece: PartsPiece, table: SliceTable, pairs: Sequence[tuple[int, int]], p: CensusParams,
                   relations: PairRelations) -> dict[str, object]:
    """The checker's per-bar class against the census's own, pair by pair (bars 1-based)."""
    agreeing, disagreements = 0, []
    for pair in pairs:
        ours, theirs = checker_rows(table, *pair, relations), census_rows(piece, *pair, p)
        rows = [{"pair": _pair_name(piece, pair), "bar": bar + 1, "checker": x, "census": y}
                for bar, (x, y) in enumerate(zip(ours, theirs)) if x != y]
        agreeing += not rows
        disagreements += rows
    return {"pairs": len(pairs), "agreeing": agreeing, "disagreements": disagreements}


def measure(piece: PartsPiece, cls: str, p: CensusParams, relations: PairRelations, bounds: Bounds) -> dict[str, object]:
    """One movement's record: its distinct pairs, both kinds' hits, rule 2's exemptions, the census-beat count where
    the two beats differ, and the same-language rows."""
    pairs = distinct_pairs(piece)
    table = slice_table(notes=src_notes(piece), bar_lines=tuple(Fraction(x) for x in piece.bar_lines))
    checker_beats = tuple(beat_length(metre=m) for m in piece.bar_metres)
    census_beats = tuple(Fraction(b) for b in piece.bar_beats)
    report = collision_report(table, pairs, relations, checker_beats, bounds.collision_max_beats)
    record: dict[str, object] = {
        "movement": piece.label, "composer": piece.composer, "class": cls, "bars": piece.n_bars,
        "off_tick_grid": off_grid_times(piece),
        "distinct_pairs": [_pair_name(piece, pair) for pair in pairs],
        "part_fusion": [{"pair": _pair_name(piece, h.pair), "bars": [h.first_bar + 1, h.last_bar + 1]}
                        for h in fusion_hits(table, pairs, relations, bounds.fusion_max_bars)],
        "part_collision": _collisions(piece, report),
        "rule2_exempted": [{"pair": _pair_name(piece, e.pair), "bar": e.bar + 1, "time": float(e.time),
                            "bass": piece.parts[e.voice].name, "pitches": [e.previous, e.arrival]}
                           for e in report.exempted],
        "same_language": _same_language(piece, table, pairs, p, relations)}
    if checker_beats != census_beats:
        other = collision_report(table, pairs, relations, census_beats, bounds.collision_max_beats)
        record["both_beats"] = {"metres": sorted({f"{n}/{d}" for n, d in piece.bar_metres}),
                                "part_collision_beat_length": len(report.hits),
                                "part_collision_census_beat_of": len(other.hits)}
    if piece.label == HARD_ADDRESS.label:
        record["hard_check"] = hard_check(piece, table, report, record, relations)
    return record


def _dump(piece: PartsPiece) -> str:
    lo, hi = HARD_DUMP
    return "; ".join(f"{part.name}: " + ", ".join(f"{n.pitch}@{n.off:g}-{n.end:.4f}" for n in stream.notes
                                                  if lo <= Fraction(n.off) <= hi)
                     for part, stream in zip(piece.parts, piece.streams))


def hard_check(piece: PartsPiece, table: SliceTable, report: CollisionReport, record: Mapping[str, object],
               relations: PairRelations) -> dict[str, object]:
    """BWV 1039/2 bars 6-15: neither kind may fire; report the trebles' unison joint attacks and every exempt one.
    A failure STOPS the run and prints every part's notes at whole notes 10.25-10.75."""
    lo, hi = HARD_WINDOW
    fused = [h for h in record["part_fusion"] if h["bars"][1] >= HARD_BARS[0] and h["bars"][0] <= HARD_BARS[1]]
    collided = [h for h in report.hits if h.start < hi and h.end > lo]
    assert not fused and not collided, (
        f"HARD CHECK FAILED on {piece.label} bars {HARD_BARS[0]}-{HARD_BARS[1]}: part_fusion {fused}, part_collision "
        f"{collided}. STOP: do not tune the definitions. Notes (pitch@onset-end): {_dump(piece)}")
    unisons = {_pair_name(piece, pair): [float(j.time) for j in joint_attacks(table.line(pair[0]), table.line(pair[1]),
                                                                              exact(relations.coincidence_tolerance))
                                         if j.unison and lo <= j.time < hi]
               for pair in distinct_pairs(piece)}
    return {"bars": list(HARD_BARS), "window_whole_notes": [float(lo), float(hi)], "part_fusion": 0, "part_collision": 0,
            "unison_joint_attacks": {k: v for k, v in unisons.items() if v},
            "exempt_by_rule_2": [{**e, "why": f"a bar line; the lowest voice ({e['bass']}) moves {e['pitches'][0]} -> "
                                               f"{e['pitches'][1]}, +{(e['pitches'][1] - e['pitches'][0]) % PIECE_OCTAVE_SEMITONES} mod 12"}
                                 for e in record["rule2_exempted"] if lo <= Fraction(e["time"]) < hi]}


def _hits(records: Sequence[Mapping[str, object]], kind: str) -> list[dict[str, object]]:
    return [{"movement": r["movement"], **h} for r in records for h in r[kind]]


def scope_block(records: Sequence[Mapping[str, object]], *, listed: bool = True) -> dict[str, object]:
    """One scope's row: movements, bars, both kinds (count, per 100 bars and, when *listed*, every hit) and rule 2's
    exemptions (every attack when *listed*). A pooled row is not listed: its hits are the composer rows' beside it."""
    bars = sum(r["bars"] for r in records)
    per = (lambda n: round(PER_BARS * n / bars, 3) if bars else None)
    fusion, collision, exempted = _hits(records, "part_fusion"), _hits(records, "part_collision"), \
        _hits(records, "rule2_exempted")
    return {"movements": len(records), "bars": bars, "distinct_pairs": sum(len(r["distinct_pairs"]) for r in records),
            "part_fusion": {"count": len(fusion), "per_100_bars": per(len(fusion)), **({"hits": fusion} if listed else {})},
            "part_collision": {"count": len(collision), "per_100_bars": per(len(collision)),
                               **({"hits": collision} if listed else {})},
            "rule2_exempted": {"count": len(exempted), **({"attacks": exempted} if listed else {})}}


def class_report(records: Sequence[Mapping[str, object]], listed: frozenset[str]) -> dict[str, object]:
    """Per class, per composer, a pooled row only beside two or more composers (never alone). Only a class in
    *listed* (`--listed`: the classes that calibrate a shipped formation) lists every hit and exemption; every
    other class gives its counts, which the tool reproduces in full on a re-run."""
    out: dict[str, object] = {}
    for cls in sorted({r["class"] for r in records}):
        mine = [r for r in records if r["class"] == cls]
        composers = sorted({r["composer"] for r in mine})
        scopes = {c: scope_block([r for r in mine if r["composer"] == c], listed=cls in listed) for c in composers}
        if len(composers) > 1:
            scopes[POOLED] = scope_block(mine, listed=False)
        out[cls] = scopes
    return out


def same_language_report(records: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Per composer: the pairs whose every bar agrees, and every disagreement with its bar."""
    out: dict[str, object] = {}
    for composer in sorted({r["composer"] for r in records}):
        mine = [r for r in records if r["composer"] == composer]
        out[composer] = {"pairs": sum(r["same_language"]["pairs"] for r in mine),
                         "agreeing": sum(r["same_language"]["agreeing"] for r in mine),
                         "disagreements": [{"movement": r["movement"], **d} for r in mine
                                           for d in r["same_language"]["disagreements"]]}
    return out


def run(corpus: Path, bounds_name: str) -> tuple[list[dict[str, object]], Bounds, PairRelations]:
    """Every measured movement with a distinct-body pair, read through the census's own gate."""
    formations, part_map, relations = load_formations(), load_part_map(PART_MAP_FILE), load_pair_relations()
    bounds = bounds_from(bounds_name, relations)
    membership = formations.membership()
    assert set(membership) == set(part_map), "part map and formations disagree; re-run the census's `propose` and review"
    conns = {db: open_ro(str(corpus / f"{db}.db")) for db in sorted({a.db for a in membership})}
    records, drift = [], []
    for address, (cls, member) in sorted(membership.items(), key=lambda kv: (kv[1][0].name, kv[0].db, kv[0].label)):
        entry, source = part_map[address], read_source(conns, address)
        if drifted(entry, source, cls, member, formations):
            drift.append(address.label)
            continue
        if movement_refusal(entry, source, formations.params):
            continue
        piece = build_piece(entry, source.rows(), source.ppq, source.metre, source.metre_changes, source.composer,
                            cls.topology)
        if distinct_pairs(piece):
            records.append(measure(piece, cls.name, formations.params, relations, bounds))
    assert not drift, f"{len(drift)} `review: auto` entries drifted ({drift[:6]}): re-run the census's `propose`"
    assert any("hard_check" in r for r in records), f"the hard check's movement {HARD_ADDRESS.label} was not measured"
    return records, bounds, relations


def payload(corpus: Path, records: Sequence[Mapping[str, object]], bounds: Bounds,
            relations: PairRelations, listed: frozenset[str]) -> dict[str, object]:
    formations = load_formations()
    unknown = sorted(listed - set(formations.classes))
    assert not unknown, f"--listed names no formation class: {unknown}; the classes are {sorted(formations.classes)}"
    dbs = sorted({a.db for a in formations.membership()})
    classes = class_report(records, listed)
    return {"schema": "nvoice_part_kinds_calibration/1",
            "definitions": ["docs/Tier3_Design/nvoice_parts.md S5.3-S5.4", "docs/Tier4_Specs/nvoice_parts_census.md S2, S4"],
            "deviation": ("the checker's ruler CORE on the census clock, not check_piece: check_piece takes one metre "
                          "and 34 part-map movements change metre (checker_bach_calibration.md, the K9d head note)"),
            "time_grid": TIME_GRID,
            "off_tick_grid": {str(r["movement"]): r["off_tick_grid"] for r in records if r["off_tick_grid"]},
            "provenance": {"code": code_state(code_roots=("src", "tools"), data_roots=("data",),
                                              data_exclude=(f"data/mined/nvoice/{TOPIC}/",)),
                           "corpus": str(corpus),
                           "dbs": {db: to_json(stamp_of(open_ro(str(corpus / f"{db}.db")), str(corpus / f"{db}.db")))
                                   for db in dbs},
                           "part_map_sha256": hashlib.sha256(PART_MAP_FILE.read_bytes()).hexdigest(),
                           "pair_relations": {"source": _rel(PAIR_RELATIONS_PATH), **asdict(relations)},
                           "bounds": asdict(bounds)},
            "hard_check": next(r["hard_check"] for r in records if "hard_check" in r),
            "same_language": same_language_report(records),
            "both_beats": [{"movement": r["movement"], "class": r["class"], "composer": r["composer"], **r["both_beats"]}
                           for r in records if "both_beats" in r],
            "listed_classes": sorted(listed),
            "classes": classes,
            "classes_without_a_distinct_pair": sorted(set(formations.classes) - set(classes))}


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Calibrate part_fusion / part_collision on the census part map.")
    ap.add_argument("--corpus", required=True, help="the MAIN checkout's corpus folder (the DBs are gitignored)")
    ap.add_argument("--bounds-from", required=True, help="the shipped formation whose veto bounds are applied")
    ap.add_argument("--listed", required=True,
                    help="comma-separated formation classes whose rows list every hit and rule-2 exemption (the "
                         "classes that calibrate a shipped formation); every other row gives counts")
    ns = ap.parse_args(argv)
    listed = frozenset(c for c in ns.listed.split(",") if c)
    assert listed, "--listed names at least one formation class (e.g. trio_sonata,obbligato)"
    corpus = Path(ns.corpus)
    records, bounds, relations = run(corpus, ns.bounds_from)
    out = staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "calibration.yaml"
    data = payload(corpus, records, bounds, relations, listed)
    path.write_text(yaml.dump(data, Dumper=_Plain, sort_keys=False, width=120, allow_unicode=False,
                              default_flow_style=None), encoding="utf-8")
    for cls, scopes in data["classes"].items():
        for scope, block in scopes.items():
            print(f"{cls:18} {scope:22} movements {block['movements']:3} bars {block['bars']:5}  fusion "
                  f"{block['part_fusion']['count']:3} ({block['part_fusion']['per_100_bars']})  collision "
                  f"{block['part_collision']['count']:3} ({block['part_collision']['per_100_bars']})  rule-2 "
                  f"{block['rule2_exempted']['count']}")
    print(f"-> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
