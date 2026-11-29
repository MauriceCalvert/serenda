# lawcheck: M008 analysis tool -- figure memory M1.0's CLI: reads the registration whole, runs each item module's measure over the corpus, stops on a failed reproduction, stages one artefact per item and the provenance last
"""mine_figure_memory -- figure memory M1.0, one miner run over the corpus (docs/Tier3_Design/figure_memory.md sec 2.1).

    .venv\\Scripts\\python.exe tools\\research\\mine_figure_memory.py --db D:\\projects\\serenda\\corpus\\canonical.db
    .venv\\Scripts\\python.exe tools\\research\\mine_figure_memory.py --db D:\\projects\\serenda\\corpus\\canonical.db
        --items f1_carry --out output\\nvoice_parts\\m1\\m1_0\\trial

  1. The registration (`data/mined/nvoice/figure_memory/preregistration.yaml`) is read FIRST and WHOLE
     (`figure_memory_registration.read`): a key, type, population or refusal the code does not implement stops
     the run before the corpus is opened.
  2. The requested items (`--items`, default all eight, `ITEMS`) are refused if unknown, and each one's module is
     loaded and held to the contract (`figure_memory_item`: `DEFINITIONS` and `measure`).
  3. canonical.db is opened READ-ONLY and each item's `measure` runs, reading named populations through one
     `Corpus` handle (each population once, under its registered refusals).
  4. A failed STOP check (a reproduction: F1 on the pilot, F4 on the archive) stops the run: every failure is
     printed, NOTHING is written, and the exit code is 2.
  5. Every artefact is rendered to text first, then written: the old provenance removed, one `{summary, rows}`
     YAML per item, and `provenance.json` LAST (the corpus stamp, each population read as catalogue triples with
     its refusals, the registration's sha256, `nvoice_code_state.code_state`, each item's definitions with their
     source files, and every check).
  A partial run (`--items` naming fewer than eight) cannot stage into the home folder, whose provenance would
  then pin artefacts this run did not write: send it to a trial folder with `--out`.

M1.0 measures Bach only; an item's "ours" side is the M1.1 reporter's, through the same module (sec 2.1 "Ours").
"""
from __future__ import annotations

import argparse
import importlib
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Mapping, Sequence

import yaml

from analysis.io.corpus_reader import open_ro

import figure_memory_registration as fr
import nvoice_preregistration as pre
from figure_memory_item import Corpus, ItemResult
from nvoice_code_state import REPO, code_state
from nvoice_provenance import write_provenance
from nvoice_settings import PROVENANCE_FILE, population

TOOL = "tools/research/mine_figure_memory.py"
TOOLS = Path(__file__).resolve().parent


@dataclass(frozen=True)
class ItemSpec:
    name: str        # the registration's item key
    module: str      # tools/<module>.py, the item's writer's module
    artefact: str    # the YAML it stages under --out


ITEMS: tuple[ItemSpec, ...] = (
    ItemSpec("f1_carry", "figure_memory_f1_carry", "carry.yaml"),
    ItemSpec("f2_opening", "figure_memory_f2_opening", "opening.yaml"),
    ItemSpec("f3_hand_carry", "figure_memory_f3_hand_carry", "hand_carry.yaml"),
    ItemSpec("f4_weak_attacks", "figure_memory_f4_weak_attacks", "weak_attacks.yaml"),
    ItemSpec("f5_perfect_family", "figure_memory_f5_perfect_family", "perfect_family.yaml"),
    ItemSpec("f6_voicing", "figure_memory_f6_voicing", "voicing.yaml"),
    ItemSpec("f7_echo", "figure_memory_f7_echo", "echo.yaml"),
    ItemSpec("f8_rub", "figure_memory_f8_rub", "rub.yaml"),
)
assert [i.name for i in ITEMS] == list(fr.SPEC), "ITEMS and the registration's SPEC name the same items, in order"
assert len({i.artefact for i in ITEMS} | {pre.REGISTRATION_FILE, PROVENANCE_FILE}) == len(ITEMS) + 2, (
    "an item's artefact may not collide with another's, the registration or the provenance")


def selected(names: Sequence[str] | None) -> tuple[ItemSpec, ...]:
    """The requested items in table order; None is all eight. An unknown or repeated name is refused."""
    if names is None:
        return ITEMS
    known = {i.name: i for i in ITEMS}
    unknown = [n for n in names if n not in known]
    assert not unknown and len(set(names)) == len(names), (
        f"--items: {unknown or list(names)} -- name each item once, out of {list(known)}")
    return tuple(i for i in ITEMS if i.name in names)


def load(spec: ItemSpec) -> ModuleType:
    """The item's module, held to the contract (`figure_memory_item` module docstring)."""
    path = TOOLS / f"{spec.module}.py"
    assert path.is_file(), (
        f"item {spec.name}: {path} is not written yet. Write it (output/nvoice_parts/m1/m1_0/INTERFACE.md), or run "
        f"the written items only with --items ... --out <a trial folder>")
    module = importlib.import_module(spec.module)
    definitions = getattr(module, "DEFINITIONS", None)
    assert isinstance(definitions, dict) and definitions and all(
        isinstance(k, str) and k and isinstance(v, str) and v for k, v in definitions.items()), (
        f"{path}: DEFINITIONS must map each statistic to its source file (non-empty text both sides)")
    assert callable(getattr(module, "measure", None)), f"{path}: no measure(*, corpus, registration) -> ItemResult"
    return module


def measured(specs: Sequence[ItemSpec], modules: Mapping[str, ModuleType], corpus: Corpus,
             reg: fr.Registration) -> dict[str, ItemResult]:
    out: dict[str, ItemResult] = {}
    for spec in specs:
        result = modules[spec.name].measure(corpus=corpus, registration=reg.items[spec.name])
        assert isinstance(result, ItemResult) and result.name == spec.name, (
            f"item {spec.name}: measure returned {type(result).__name__} named "
            f"{getattr(result, 'name', None)!r}; it returns ItemResult(name={spec.name!r}, ...)")
        out[spec.name] = result
    return out


def failed_stops(results: Mapping[str, ItemResult]) -> list[str]:
    return [f"{name}: {c.label}: {c.detail}" for name, r in results.items() for c in r.checks if c.stop and not c.ok]


def rendered(specs: Sequence[ItemSpec], results: Mapping[str, ItemResult]) -> dict[str, str]:
    """Every artefact as YAML text, computed WHOLE before a byte is written (a value YAML cannot hold stops here)."""
    return {s.artefact: yaml.safe_dump(dict(results[s.name].artefact), sort_keys=False, width=120) for s in specs}


def record(specs: Sequence[ItemSpec], modules: Mapping[str, ModuleType], results: Mapping[str, ItemResult],
           corpus: Corpus, reg: fr.Registration, out: Path) -> dict[str, object]:
    """provenance.json's fields beyond `write_provenance`'s corpus stamp and populations."""
    topic = out.resolve().relative_to(REPO).as_posix()
    return {
        "registration": {"path": reg.path.resolve().relative_to(REPO).as_posix(), "sha256": reg.sha256},
        "refusals": {name: read.counts() for name, read in corpus.read.items()},
        "code": code_state(code_roots=("src", "tools"), data_roots=("data",), data_exclude=(f"{topic}/",)),
        "items": {s.name: {"module": f"tools/{s.module}.py", "artefact": s.artefact,
                           "definitions": dict(modules[s.name].DEFINITIONS),
                           "checks": [{"label": c.label, "ok": c.ok, "stop": c.stop, "detail": c.detail}
                                      for c in results[s.name].checks]} for s in specs},
    }


def stage(out: Path, texts: Mapping[str, str], corpus: Corpus, extra: Mapping[str, object]) -> None:
    """Write one run whole: the old provenance first, each artefact next, provenance.json LAST."""
    out.mkdir(parents=True, exist_ok=True)
    (out / PROVENANCE_FILE).unlink(missing_ok=True)
    for name, text in texts.items():
        (out / name).write_text(text, encoding="utf-8")
    write_provenance(out, conn=corpus.conn, db_path=corpus.db_path, tool=TOOL,
                     populations={name: population(name).members for name in corpus.read}, extra=extra)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Figure memory M1.0 (figure_memory.md sec 2.1): one miner run.")
    ap.add_argument("--db", required=True, help="canonical.db, opened read-only (main checkout: corpus\\canonical.db)")
    ap.add_argument("--out", type=Path, default=fr.HOME, help="the staging folder (default data/mined/nvoice/figure_memory)")
    ap.add_argument("--items", nargs="+", default=None, help=f"items to run (default all): {[i.name for i in ITEMS]}")
    ns = ap.parse_args(argv)
    reg = fr.read()   # FIRST and whole: a registration the code does not implement stops here
    specs = selected(ns.items)
    out = ns.out.resolve()
    assert out.is_relative_to(REPO), f"--out {out}: stage inside the checkout {REPO} (a trial under output\\)"
    assert len(specs) == len(ITEMS) or out != fr.HOME.resolve(), (
        f"--items {[s.name for s in specs]} is a partial run: its provenance would pin artefacts it did not write "
        f"in {fr.HOME}. Send it to a trial folder with --out")
    modules = {s.name: load(s) for s in specs}
    corpus = Corpus(conn=open_ro(ns.db), db_path=ns.db, refusals=reg.refusals)
    results = measured(specs, modules, corpus, reg)
    for name, result in results.items():
        for c in result.checks:
            print(f"{'ok' if c.ok else 'FAIL':>4}{' STOP' if c.stop else ''}  {name}: {c.label}: {c.detail}")
    stops = failed_stops(results)
    if stops:
        print(f"STOPPED: {len(stops)} reproduction check(s) failed; nothing was written.", file=sys.stderr)
        return 2
    stage(out, rendered(specs, results), corpus, record(specs, modules, results, corpus, reg, out))
    print(f"staged {[s.artefact for s in specs]} and {PROVENANCE_FILE} in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
