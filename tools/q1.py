r"""Q1(c): compose a confirming set in one tree, and diff two such composes byte for byte.

    .venv\Scripts\python.exe tools\q1.py compose <out_dir> <SET>[,<SET>...] [--tree <checkout>] [--performed]
    .venv\Scripts\python.exe tools\q1.py diff <before_dir> <after_dir>
    .venv\Scripts\python.exe tools\q1.py published <out_dir>

A stage that claims no note moves is confirmed by composing the same set in the tree BEFORE and the tree
AFTER it and diffing the two folders (`diff`): every file byte for byte, `.mxl` member by member, the
compose logs rooted and sorted. The sets are data (`data/selection/q1_sets.yaml`, M010). `--tree` names
the checkout that COMPOSES (its own `.venv` python and `tools/compose.py`, run from its root; default: the
checkout this file lives in), so a before/after pair is two runs with two `--tree`s.

The items run CONCURRENTLY under a budget of compose workers (`--budget`, default the hardwired 16; `q1_compose`).
Every item runs under `q1_guard`: one that hangs is killed with every process it started, and a run in which one
hung, crashed or ran out of memory is INVALID (exit 1), its folder marked, and `diff` and `published` refuse it.
The whole compose run holds the MACHINE LOCK (`tools/machine_lock.py`): a second session's Q1 or other heavy job
waits for it, printing whom it waits for, instead of starving beside it.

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
import sys
from pathlib import Path
from typing import Sequence

from machine_lock import heavy_job
from q1_compose import DEFAULT_BUDGET, compose
from q1_diff import diff, published
from q1_sets import load_sets

HERE = Path(__file__).resolve().parents[1]


def _compose(ns: argparse.Namespace) -> int:
    """The whole compose run holds the machine lock (`machine_lock`): it queues behind another session's heavy job,
    and its items' `compose.py --workers N` run inside it without waiting."""
    with heavy_job(f"q1 compose {ns.sets} -> {ns.out_dir}"):
        return compose(ns.out_dir, ns.sets, ns.tree.resolve(), load_sets(), performed=ns.performed, budget=ns.budget)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("compose", help="compose sets into out_dir")
    c.add_argument("out_dir", type=Path)
    c.add_argument("sets", help="SET[,SET...] from data/selection/q1_sets.yaml")
    c.add_argument("--tree", type=Path, default=HERE, help="the checkout that composes (default: this one)")
    c.add_argument("--performed", action="store_true",
                   help="compose without --mechanical: the humanised .human.mid and its embedded mix plan")
    c.add_argument("--budget", type=int, default=DEFAULT_BUDGET,
                   help=f"compose workers run at once (default {DEFAULT_BUDGET}, the operator's hardwired count)")
    c.set_defaults(run=_compose)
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
