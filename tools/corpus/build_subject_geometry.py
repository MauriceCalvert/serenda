"""End-to-end: rebuild the corpus-derived counterpoint duration model in one command.

The chain (each step's own CLI, run in order with this checkout's interpreter):

    corpus/samples/<composer>/*.note      (per-piece openings; from build_samples, DB-gated)
      -> build_subjects_cli.py            -> corpus/subjects/<composer>/*.note+.mid  (subject + bass, C/Am)
      -> analyse_subject_geometry.py      -> data/counterpoint/subject_geometry.yaml  (MEASURED geometry)
      => the counterpoint solver loads its per-voice note-value mixes
         (duration_window.CORPUS_/CS_NOTE_VALUE_SHARE) from that YAML -- one source of truth.

Run from the MAIN checkout: corpus/ (samples, subjects, DBs) is main-checkout-only (gitignored),
so an external worktree has no source samples to read.

    PYTHONPATH=src .venv\\Scripts\\python.exe tools\\corpus\\build_subject_geometry.py
    ...\\python.exe tools\\corpus\\build_subject_geometry.py --rebuild-samples   # also redo corpus/samples

`--rebuild-samples` regenerates corpus/samples from the corpus DB first (build_samples; needs
the DBs and refuses to regenerate the frozen bach openings) -- off by default, since the
openings are a stable input.
"""

import argparse
import logging
import os
import subprocess
import sys
from pathlib import Path

logger: logging.Logger = logging.getLogger("build_subject_geometry")

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parents[1]          # tools/corpus -> tools -> repo root
_SRC = _REPO / "src"


def _run(script: str, *args: str) -> None:
    """Run a sibling entry-point script with this interpreter and PYTHONPATH=src."""
    env = dict(os.environ, PYTHONPATH=str(_SRC))
    cmd = [sys.executable, str(_HERE / script), *args]
    logger.info("run: %s", " ".join(cmd[1:]))
    subprocess.run(cmd, check=True, env=env, cwd=str(_REPO))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Extract subjects+bass and measure their geometry into the YAML the "
                    "counterpoint solver loads its note-value mixes from.")
    parser.add_argument("--rebuild-samples", action="store_true",
                        help="first regenerate corpus/samples from the corpus DB "
                             "(build_samples; needs the DBs; refuses the frozen bach openings)")
    args = parser.parse_args()
    if args.rebuild_samples:
        _run("build_samples_cli.py")
    _run("build_subjects_cli.py")
    _run("analyse_subject_geometry.py")
    logger.info("done: corpus/subjects rebuilt and data/counterpoint/subject_geometry.yaml "
                "written; the solver's per-voice note-value mixes load from it.")


if __name__ == "__main__":
    main()
