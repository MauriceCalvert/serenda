# lawcheck: M008 analysis tool -- M3.0's CLI: reads the registration whole, measures F1-F4 over three slices, stops on a failed reproduction, stages one artefact per item and the provenance last
"""mine_metric_regions -- M3.0, Bach by region (output/nvoice_parts/m3/design.md S2).

    .venv\\Scripts\\python.exe tools\\research\\mine_metric_regions.py --db D:\\projects\\serenda\\corpus\\canonical.db

  1. The registration (`data/mined/nvoice/metric_regions/preregistration.yaml`) is read FIRST and WHOLE: a key, a
     type, a population or a refusal reason the code does not implement stops the run before the corpus opens.
  2. canonical.db is opened READ-ONLY; each slice's population (`data/selection/populations.yaml`, never listed in
     code) is resolved by catalogue, and each movement is partitioned on the checker's refusals (a double stop, a
     metre `check_piece` cannot take) BEFORE anything reads it -- a refused movement is named, never dropped silently.
  3. F1 (the class and the kind by region), F2 (inside statements, a count), F3 (the STOP reproduction: class AND
     kind per work, and the refusals) and F4 (per Bach joint, and the decision table T1-T3) are measured.
  4. A failed STOP (any F3 cell) prints every miss, writes NOTHING and exits 2.
  5. One `{summary, rows}` YAML per item, then `provenance.json` LAST (the corpus stamp, the populations as
     catalogue triples, the registration's sha256, `nvoice_code_state.code_state`, the definitions and their sources).
"""
from __future__ import annotations

import argparse
import sys
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Sequence

import yaml

from analysis.io.corpus_reader import open_ro
from analysis.proof.corpus_check import simultaneity_refusal
from corpus.tools.canonical.canonical_inputs import text_digest_of

import metric_regions_items as it
import nvoice_preregistration as pre
from metric_regions_read import MovementRead, read_movement, refusal
from nvoice_code_state import REPO, code_state
from nvoice_movement_key import resolve
from nvoice_provenance import staged_dir, write_provenance
from nvoice_settings import PROVENANCE_FILE, population

TOOL = "tools/research/mine_metric_regions.py"
TOPIC = "metric_regions"
HOME = staged_dir(TOPIC)
SLICES = ("inventions", "duetti", "sinfonias")
REFUSAL_REASONS = ("double_stop", "metre")
KEYS = ("schema", "version", "source", "populations", "f2_expectation", "f3_reproduce", "f4_table")
ARTEFACTS = {"f1": "regions.yaml", "f2": "statements.yaml", "f3": "reproduction.yaml", "f4": "joints.yaml"}
DEFINITIONS: dict[str, str] = {
    "class and kind": "src/checker/piece_checker_beat_octaves.py (metric_members, MetricMember.reported)",
    "kind cross-check": "src/analysis/proof/corpus_check.py (check_movement)",
    "refusals": "src/analysis/proof/corpus_check.py (simultaneity_refusal, movement_metre_refusal)",
    "runs and joints": "src/analysis/device/detect_seq_runs.py (sequence_runs at SEQ_MIN_BARS, live)",
    "statement windows": "src/analysis/form/entry_population.py (POPULATION_ROLES, entries_from_rows: exact)",
    "voice of an actuator": "src/analysis/proof/corpus_check.py (voice_of)",
    "regions, extents, F2, F4": "tools/research/metric_regions_items.py",
    "diatonic position": "src/theory/grid_harmony.py (degree_of_pc, natural_scale_pcs) in the bar's tKeyArea key",
}


def registration(directory: Path = HOME) -> dict[str, object]:
    """The registration, read whole and checked against what this tool implements."""
    where = str(directory / pre.REGISTRATION_FILE)
    body = pre.read(directory, schema=TOPIC, version=1, keys=KEYS)
    pops = pre.mapping(body, "populations", where=where)
    assert sorted(pops) == sorted(SLICES), f"{where}: populations name the slices {SLICES}, got {sorted(pops)}"
    for name in pops.values():
        population(str(name))                        # an undeclared population throws, naming populations.yaml
    pre.exact(body["f2_expectation"], ("inside_all_at_most", "inside_exact", "inside_exact_works", "as_written"),
              where=f"{where}: f2_expectation")
    f3 = pre.exact(body["f3_reproduce"], (*SLICES, "refused"), where=f"{where}: f3_reproduce")
    for name in SLICES:
        assert isinstance(f3[name], list) and all(isinstance(r, list) and len(r) == 3 and isinstance(r[0], str)
                                                  and all(isinstance(x, int) for x in r[1:]) for r in f3[name]), (
            f"{where}: f3_reproduce.{name} is a list of [number, class, kind]")
    assert all(isinstance(r, list) and len(r) == 2 and r[1] in REFUSAL_REASONS for r in f3["refused"]), (
        f"{where}: f3_reproduce.refused is a list of [number, reason], reason one of {REFUSAL_REASONS}")
    f4 = pre.exact(body["f4_table"], ("reads_at_least", "converse_at_most", "T1_link", "T2_head_perfect", "T3_swap"),
                   where=f"{where}: f4_table")
    assert all(isinstance(f4[k], list) and len(f4[k]) == 2 for k in ("reads_at_least", "converse_at_most")), (
        f"{where}: a band is [numerator, denominator]")
    return body


def read_slices(conn, pops: Mapping[str, str]) -> tuple[dict[str, list[MovementRead]], list[list[str]]]:
    reads: dict[str, list[MovementRead]] = {}
    refused: list[list[str]] = []
    for name in SLICES:
        members = population(pops[name]).members
        ids = resolve(conn, list(members))
        reads[name] = []
        for key in members:
            why = refusal(conn, ids[key])
            if why:
                reason = "double_stop" if simultaneity_refusal(conn, ids[key]) else "metre"
                refused.append([key.number, reason, why])
                continue
            reads[name].append(read_movement(conn, ids[key], work=key.number))
    return reads, refused


def f3_checks(reads: Mapping[str, Sequence[MovementRead]], refused: Sequence[list[str]],
              f3: Mapping[str, object]) -> list[str]:
    """Every F3 miss, cell by cell (empty when the reproduction holds)."""
    misses: list[str] = []
    for name in SLICES:
        got = [[r.work, len(r.members), r.kind] for r in reads[name]]
        want = [list(row) for row in f3[name]]
        misses += [f"{name}: measured {g} registered {w}" for g, w in zip(got, want) if g != w]
        if len(got) != len(want):
            misses.append(f"{name}: measured {len(got)} movements, registered {len(want)}")
    if sorted(r[:2] for r in refused) != sorted(list(r) for r in f3["refused"]):
        misses.append(f"refused {[r[:2] for r in refused]}, registered {f3['refused']}")
    return misses


def items(reads: Mapping[str, Sequence[MovementRead]], refused: Sequence[list[str]], body: Mapping[str, object],
          misses: Sequence[str]) -> dict[str, dict[str, object]]:
    """Every artefact as {summary, rows}."""
    f1_rows = {n: [{"work": r.work, **it.f1_movement(r)} for r in reads[n]] for n in SLICES}
    f2_rows = {n: [{"work": r.work, **it.f2_movement(r)} for r in reads[n]] for n in SLICES}
    joints = {n: [it.f4_joint(r, j) for r in reads[n] for j in r.joints] for n in SLICES}
    band = {k: Fraction(*body["f4_table"][k]) for k in ("reads_at_least", "converse_at_most")}
    every = [row for n in SLICES for row in f1_rows[n]]
    exp = body["f2_expectation"]
    inside = {s: sum(row[s]["inside"] for n in SLICES for row in f2_rows[n]) for s in it.SERIES}
    exact_works = sorted({row["work"] for n in SLICES for row in f2_rows[n] if row["exact"]["inside"]})
    return {
        "f1": {"summary": {**{n: it.f1_table(f1_rows[n]) for n in SLICES}, "pooled": it.f1_table(every),
                           "caveats": CAVEATS}, "rows": f1_rows},
        "f2": {"summary": {"inside": inside, "exact_works": exact_works, "expectation": dict(exp),
                           "expectation_held": inside["all"] <= exp["inside_all_at_most"]
                           and inside["exact"] == exp["inside_exact"] and exact_works == exp["inside_exact_works"]},
               "rows": f2_rows},
        "f3": {"summary": {"reproduced": not misses, "class": {n: sum(len(r.members) for r in reads[n])
                                                               for n in SLICES},
                           "kind": {n: sum(r.kind for r in reads[n]) for n in SLICES},
                           "refused": [{"work": w, "reason": reason, "why": why} for w, reason, why in refused]},
               "rows": {n: [[r.work, len(r.members), r.kind] for r in reads[n]] for n in SLICES}},
        "f4": {"summary": {**{n: it.f4_table(joints[n], **band) for n in SLICES},
                           "pooled": it.f4_table([j for n in SLICES for j in joints[n]], **band),
                           "decision_table": {k: body["f4_table"][k] for k in ("T1_link", "T2_head_perfect",
                                                                                "T3_swap")},
                           "caveats": CAVEATS}, "rows": joints},
    }


CAVEATS = ["Runs are lower bounds and bar-level: half-bar and one-beat units, where our seams sit (C/1000 bars 19-20), "
           "are invisible to the detector.",
           "A run is a HARMONIC-ROOT run (adjacent bars whose folded diatonic root step is constant), not a melodic "
           "sequence.",
           "F4 gives candidate (c) no Bach evidence beyond critique1/probes/music_bwv779.py (the one-chord device).",
           "Context, never a target or a cost (2026-09-19)."]


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="M3.0, Bach by region (output/nvoice_parts/m3/design.md S2).")
    ap.add_argument("--db", required=True, help="canonical.db, opened read-only (main checkout: corpus\\canonical.db)")
    ap.add_argument("--out", type=Path, default=HOME, help="the staging folder (default data/mined/nvoice/metric_regions)")
    ns = ap.parse_args(argv)
    body = registration()                     # FIRST and whole
    out = ns.out.resolve()
    assert out.is_relative_to(REPO), f"--out {out}: stage inside the checkout {REPO}"
    conn = open_ro(ns.db)
    reads, refused = read_slices(conn, body["populations"])
    misses = f3_checks(reads, refused, body["f3_reproduce"])
    for miss in misses:
        print(f"FAIL STOP  f3: {miss}")
    if misses:
        print(f"STOPPED: {len(misses)} F3 cell(s) missed; nothing was written.", file=sys.stderr)
        return 2
    texts = {ARTEFACTS[k]: yaml.safe_dump(v, sort_keys=False, width=120) for k, v in
             items(reads, refused, body, misses).items()}
    out.mkdir(parents=True, exist_ok=True)
    (out / PROVENANCE_FILE).unlink(missing_ok=True)
    for name, text in texts.items():
        (out / name).write_text(text, encoding="utf-8")
    topic = out.relative_to(REPO).as_posix()
    write_provenance(out, conn=conn, db_path=ns.db, tool=TOOL,
                     populations={n: population(body["populations"][n]).members for n in SLICES},
                     extra={"registration": {"path": (HOME / pre.REGISTRATION_FILE).relative_to(REPO).as_posix(),
                                             "sha256": text_digest_of(path=str(HOME / pre.REGISTRATION_FILE))},
                            "code": code_state(code_roots=("src", "tools"), data_roots=("data",),
                                               data_exclude=(f"{topic}/",)),
                            "definitions": DEFINITIONS})
    print(f"staged {sorted(texts)} and {PROVENANCE_FILE} in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
