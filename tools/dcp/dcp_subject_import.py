r"""Import a monophonic soprano subject from a `.mid` and derive its countersubject, answer and
(with --voices 3) its CS2 -- a CUSTOM subject a piece can be composed on later.

The DCP sweep COMPOSES a subject, freezes it, and solves a countersubject against it. This tool
replaces only the composing: it reads YOUR line out of a `.mid` into the same frozen subject, and
everything after is the sweep's own code -- the countersubject solve, the derived tonal/real
answer, the statement and answer-clean gates, the invertibility certification at the octave/tenth/
twelfth, the stretto measurement and the manifest. What you get back is a ranked shortlist of
COUNTERSUBJECTS for your subject, each rendered as a demo you can hear, each pinnable:

    .venv\Scripts\python.exe tools\compose.py --genre invention --subject-library imported --subject import_<name>_00

Both FRAME KINDS are written by default, because a genre picks which it draws: the invention
draws the LINE frame (countersubject constructed for its line), every other shipped genre the
INVERTIBLE one. --invertible narrows that to one.

The rows land in the IMPORTED library (data/counterpoint/imported/<frame>/), not the swept one.
That tree is PIN-ONLY -- no blind seed draw reads it -- and it ACCUMULATES, so importing a second
subject does not erase the first; re-importing the same NAME replaces its own rows and nothing else.

What the `.mid` must be (each refusal names its own fix):

  * ONE unaccompanied line, on one channel, with no overlapping notes;
  * starting on the downbeat (no anacrusis), every onset on the 1/16 grid, filling whole bars;
  * opening on degree 1 or 5 of --key, and closing on a chord tone of its frame's final slot;
  * spanning no more than a twelfth (the solver's register-neutral domain is built from that).

Everything ELSE counterpoint.gesture_legal checks -- the six-note floor, two note values before the
close, no augmented second, no four-note oscillation -- is the COMPOSER's accept/reject, not yours:
those are REPORTED and not enforced (operator ruling 2026-09-19).

A note on expectations: a PRIZE (invertible at the tenth and twelfth, self- AND mirror-strettable)
turns up in about 0.04% of swept pairs, so your subject will almost certainly list as `ordinary`.
That is not a failure -- a certified countersubject and a clean answer are what a piece needs.

The source .mid must live UNDER THE REPOSITORY, in
`data/counterpoint/imported/_sources/`. Copy it there first -- an out-of-repo path is
refused. The row this writes records its source's path and sha256 in the frame's
`provenance.json`, and a path the repository does not keep cannot be resolved later, which
is how the four `scarborough` frames became unreproducible: they name a 4/4 source that no
longer exists anywhere in the tree.

Usage (PowerShell, from the checkout root, with the checkout's own venv python):
    .venv\Scripts\python.exe tools\dcp\dcp_subject_import.py --midi data\counterpoint\imported\_sources\mine.mid --key C --name mine
    .venv\Scripts\python.exe tools\dcp\dcp_subject_import.py --midi data\counterpoint\imported\_sources\mine.mid --key Am --name mine --voices 3
"""
import sys
import argparse
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

# The BLAS cap goes in before the engine (numpy/OpenBLAS) loads, exactly as the sibling sweep
# tools do; setdefault so an operator override wins.
cap_blas_threads()

from q1_compose import DEFAULT_BUDGET
from subject_generator.subject_dcp_import_run import run_import


def _metre(text: str) -> tuple[int, int]:
    parts: list[str] = text.split("/")
    assert len(parts) == 2 and all(p.isdigit() and int(p) > 0 for p in parts), (
        f"--metre must be N/D with positive integers, e.g. 4/4, got {text!r}")
    return (int(parts[0]), int(parts[1]))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import a .mid subject into the DCP library")
    parser.add_argument("--midi", type=Path, required=True,
                        help="the .mid holding ONE monophonic soprano subject; it must live under "
                             "data/counterpoint/imported/_sources/ so the row it writes stays "
                             "reproducible -- an out-of-repo path is refused")
    parser.add_argument("--key", required=True,
                        help="the key the .mid is WRITTEN in, so its pitches read as degrees: "
                             "major is the bare root (C, Eb, F#), minor appends m (Am, Ebm). The "
                             "stored subject is keyless, and is spelled in C or Am by its mode.")
    parser.add_argument("--name", required=True,
                        help="your name for this subject; its rows are stemmed import_<name>_<NN>. "
                             "ASCII letters, digits and underscores only")
    parser.add_argument("--metre", type=_metre, default=None,
                        help="override the .mid's own time signature (required if it has none)")
    parser.add_argument("--bars", type=int, default=None,
                        help="the subject's length in bars (default: derived from where it ends)")
    parser.add_argument("--harmonic-rhythm", choices=("bar", "half_bar"), default="bar",
                        help="chord slots per bar: bar=1 (the default, and what a subject is), "
                             "half_bar=2")
    parser.add_argument("--head-notes", type=int, default=None,
                        help="how many opening notes the head holds; overrides the derivation "
                             "(the head arrives on its first longest note). It decides whether the "
                             "answer comes out TONAL or REAL, so it is a musical choice, not "
                             "bookkeeping")
    parser.add_argument("--invertible", choices=("both", "true", "false"), default="both",
                        help="which FRAME KIND(s) to write. 'both' (the default) writes the "
                             "invertible frame AND its line frame, so every shipped genre can "
                             "reach the subject -- the invention draws the line frame, the others "
                             "the invertible one. 'true'/'false' write just the one")
    parser.add_argument("--voices", type=int, choices=(2, 3), default=2,
                        help="2 = subject + countersubject + answer (the default); 3 additionally "
                             "layers CS2 onto the rows this import just wrote")
    parser.add_argument("--layer-rows", type=int, default=12,
                        help="how many of this import's top-ranked countersubject rows --voices 3 "
                             "layers CS2 onto (0 = all). A triple needs one countersubject and "
                             "the rows are ranked, so layering the whole population costs minutes "
                             "for rows you will not reach (default: 12)")
    parser.add_argument("--demos", type=int, default=8,
                        help="how many top-ranked rows to render as .mid/.note/.pdf (default: 8)")
    parser.add_argument("--tempo", type=int, default=110, help="demo tempo BPM (default: 110)")
    parser.add_argument("--workers", type=int, default=DEFAULT_BUDGET,
                        help="processes the independent skeletons (and CS2 rows) solve on; the "
                             "result is the serial run's whatever the count (default: "
                             f"{DEFAULT_BUDGET}, the operator's hardwired count). Heavy: run it "
                             "under tools\\machine_lock.py")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    run_import(
        midi=args.midi, key=args.key, name=args.name, metre=args.metre, bars=args.bars,
        harmonic_rhythm=args.harmonic_rhythm, head_notes=args.head_notes, voices=args.voices,
        demos=args.demos, tempo=args.tempo, layer_rows=args.layer_rows,
        invertible=args.invertible, workers=args.workers,
    )


if __name__ == "__main__":
    main()
