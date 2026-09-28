r"""Q1(c): compose a confirming set in one tree, and diff two such composes byte for byte.

    .venv\Scripts\python.exe tools\q1.py compose <out_dir> <SET>[,<SET>...] [--tree <checkout>] [--performed]
    .venv\Scripts\python.exe tools\q1.py diff <before_dir> <after_dir>
    .venv\Scripts\python.exe tools\q1.py published <out_dir>

A stage that claims no note moves is confirmed by composing the same set in the tree BEFORE and the tree
AFTER it and diffing the two folders (`diff`): every file byte for byte, `.mxl` member by member, the
compose logs rooted and sorted. The sets are data (`data/selection/q1_sets.yaml`, M010). `--tree` names
the checkout that COMPOSES (its own `.venv` python and `tools/compose.py`, run from its root; default: the
checkout this file lives in), so a before/after pair is two runs with two `--tree`s.

Composes are `--mechanical` unless `--performed` is given: the PERFORMED pass composes without it, so each
piece's `.human.mid` -- which embeds the mix plan (pans, rides, the lead/duck timeline) -- is written and
compared too (`nvoice_parts.md` S10.0). Audio is never rendered.

A `briefs: published` set recomposes every bundle in the main checkout's `publish/` from its own
`.brief`. The projection (`publish_folder._brief_dict`) always runs in THIS file's tree, so both trees
compose from one input; it is written into each destination as `_input_brief.yaml`, which `diff` then
compares too. `published` reads each such compose's `.note` against its bundle's, the check
`publish_folder` makes at publish time and nothing makes after it: a published piece is a CHECK, not a
freeze, and a stage that moves one reports it. Nothing here publishes, renders or writes into `publish/`.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Mapping, Sequence

import publish_folder
from publisher._paths import PUBLISH_DIR
from q1_diff import LOG_PREFIX, diff, published
from q1_sets import SETS_FILE, load_sets

HERE = Path(__file__).resolve().parents[1]
BRIEF_INPUT = "_input_brief.yaml"
MAX_WORKERS = 8
ENV_CAPS = {k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}


def _run(tree: Path, cmd_tail: Sequence[str], dest: Path) -> None:
    python = tree / ".venv" / "Scripts" / "python.exe"
    assert python.is_file(), f"{tree} has no .venv python; a tree composes with its own interpreter"
    res = subprocess.run([str(python), str(tree / "tools" / "compose.py"), *cmd_tail, "--out", str(dest), "--no-pdf"],
                         cwd=tree, env={**os.environ, **ENV_CAPS}, capture_output=True, text=True)
    (dest / f"{LOG_PREFIX}stdout.txt").write_text(res.stdout, encoding="utf-8")
    (dest / f"{LOG_PREFIX}stderr.txt").write_text(res.stderr, encoding="utf-8")
    print(f"{dest.name}: exit {res.returncode}, files {len(list(dest.iterdir()))}")


def _mode(performed: bool) -> list[str]:
    """The compose's mode flags: `--mechanical` unless this is the performed pass (the humanised `.human.mid`)."""
    return [] if performed else ["--mechanical"]


def _compose_item(tree: Path, dest: Path, item: Mapping[str, object], performed: bool) -> None:
    seeds = [str(s) for s in item["seeds"]]
    tail = ["--genre", str(item["genre"]), "--workers", str(min(MAX_WORKERS, len(seeds)))]
    tail += ["--home-key", str(item["key"])] if "key" in item else []
    tail += ["--consort", str(item["consort"])] if "consort" in item else []
    _run(tree, tail + [x for s in seeds for x in ("--seed", s)] + _mode(performed), dest)


def _compose_bundle(tree: Path, dest: Path, bundle: Path, performed: bool) -> None:
    brief_path, _ = publish_folder._piece(bundle)
    brief, seed, bars = publish_folder._brief_dict(brief_path)
    (dest / BRIEF_INPUT).write_text(json.dumps(brief, sort_keys=True), encoding="utf-8")
    _run(tree, [str(dest / BRIEF_INPUT), "--seed", str(seed), "--workers", "1"]
         + (["--bars", str(bars)] if bars is not None else []) + _mode(performed), dest)


def compose(out_dir: Path, set_names: str, tree: Path, sets: Mapping[str, dict], *, performed: bool = False) -> None:
    for name in set_names.split(","):
        assert name in sets, f"no Q1 set {name!r}; the sets are {sorted(sets)} ({SETS_FILE})"
        body = sets[name]
        for item in body.get("composes", []):
            consort = f"_{item['consort']}" if "consort" in item else ""
            dest = out_dir / f"{name}_{item['genre']}{consort}_{item.get('key', 'drawn')}"
            dest.mkdir(parents=True, exist_ok=True)
            _compose_item(tree, dest, item, performed)
        for bundle in sorted(p for p in PUBLISH_DIR.iterdir() if p.is_dir()) if "briefs" in body else []:
            dest = out_dir / f"{name}_{bundle.name}"
            dest.mkdir(parents=True, exist_ok=True)
            _compose_bundle(tree, dest, bundle, performed)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("compose", help="compose sets into out_dir")
    c.add_argument("out_dir", type=Path)
    c.add_argument("sets", help="SET[,SET...] from data/selection/q1_sets.yaml")
    c.add_argument("--tree", type=Path, default=HERE, help="the checkout that composes (default: this one)")
    c.add_argument("--performed", action="store_true",
                   help="compose without --mechanical: the humanised .human.mid and its embedded mix plan")
    c.set_defaults(run=lambda ns: compose(ns.out_dir, ns.sets, ns.tree.resolve(), load_sets(),
                                          performed=ns.performed) or 0)
    d = sub.add_parser("diff", help="diff two composes of the same sets")
    d.add_argument("before", type=Path)
    d.add_argument("after", type=Path)
    d.set_defaults(run=lambda ns: diff(ns.before, ns.after))
    p = sub.add_parser("published", help="read a set-B compose against the published bundles")
    p.add_argument("out_dir", type=Path)
    p.set_defaults(run=lambda ns: published(ns.out_dir))
    ns = ap.parse_args(argv)
    # A diff prints output lines (a trace's sharp and flat glyphs); a Windows console's code page cannot encode
    # them, so escape what it cannot print rather than crash mid-report.
    sys.stdout.reconfigure(errors="backslashreplace")
    return ns.run(ns)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
