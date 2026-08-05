"""CLI entry for ``analysis.workflow_args`` (A010: src/ is library code, entries live here).

Checks that a slice folder can still be handed to a workflow, and prints the two-key
launch value to use:

    python tools/analysis/workflow_args_cli.py --slice-dir data/mined/preludes

A workflow is launched with the ADDRESS of a slice, not its bytes (#0276), which means the
launch itself can no longer detect a folder that has drifted -- there is nothing in the
call to be wrong. This is where that detection went: run it before launching, and a
truncated payload, a feature row missing the field the key anchor tests, or a roster naming
a movement whose digest was never written all fail HERE, naming the file and the fix,
rather than becoming a confident analysis of the wrong movements.
"""

from __future__ import annotations
import argparse
import json
import os

from analysis.workflow_args import load_args

# `data/mined/<slice>` -> the checkout that holds it: three segments up.
_HOPS = 3


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Validate a mined slice folder and print its workflow launch args.")
    ap.add_argument("--slice-dir", required=True,
                    help="the slice's data home, e.g. data/mined/preludes")
    args = ap.parse_args()
    folder = os.path.abspath(args.slice_dir)
    assert os.path.isdir(folder), (
        f"{folder} is not a directory. A slice's data home is data/mined/<slice>, written "
        f"whole by tools\\analyse.cmd --name <slice>.")
    payload = load_args(folder)
    repo_root = folder
    for _ in range(_HOPS):
        repo_root = os.path.dirname(repo_root)
    name = os.path.basename(folder)
    assert payload["workset"] == name, (
        f"{folder}: args.json calls this slice {payload['workset']!r} but it sits in a "
        f"folder called {name!r}. A workflow is launched with the folder name, so the two "
        f"must agree -- the folder was renamed, or copied from another slice.")
    print(f"{name}: {len(payload['nums'])} movements, corpus {payload['db']} -- args.json OK")
    # Forward slashes: the consumer is a JS script that joins this with `/`, and Windows
    # accepts either separator. Printing the native form would hand a workflow a path with
    # both, which reads as a mistake even where it works.
    print(json.dumps({"repo_root": repo_root.replace(os.sep, "/"), "slice": name}))


if __name__ == "__main__":
    main()
