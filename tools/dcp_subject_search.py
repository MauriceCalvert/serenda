"""Exhaustive search for subjects in invertible double counterpoint at the
octave, tenth OR twelfth, ideally with viable stretto (overlap >= 50%).

Criterion (OR, operator ruling 2026-07-20): a subject is kept if it is
invertible at AT LEAST ONE of the octave (8), tenth (10) or twelfth (12); the
output LABELS each with which distances it is capable of (7/9/11 in
diatonic-step form) and its stretto offsets, and the rarer tenth/twelfth-capable
ones surface by ranking rather than by discarding all but the near-empty
all-three set. A statement-clean pair does NOT certify at the octave by
construction: a strong-beat fifth is clean upright and a fourth inverted.

A LINE frame (--invertible false, sg_engaging_subjects_solution.md 4.6/4.7) sweeps with
--product complex only: each composed subject is frozen against countersubjects
CONSTRUCTED from Bach's countersubject figures (a plain-mode solve was measured to
plunge), and a row needs the octave rather than any one of 8/10/12.

A survivor's countersubject must additionally MOVE -- at least
MIN_CS_ONSETS_PER_BAR attacks per bar (subject_dcp_search). A drone CS (one note
held across the bar) is invertible and even scores well on dovetailing, but is
not a countersubject and cannot voice a downstream skeleton, so it is refused
before promotion. Re-sweep + re-promote to rebuild a library that predates this
gate.

Per sweep unit the full kopfmotiv pool is enumerated (no top-K trim), every
continuation is walked, and every cascade-clean pair is collected, gated by
the production statement walk, then certified for DCP at 7/9/11 directly on
the realised derivative combinations. Survivors are ranked by intricacy rung,
alternating head classes at the Bach class shares inside a rung and note counts at
the survivors' own shares inside a class (subject_dcp_result_rank), and written like
subject_writer.py: <out>/{subject,prize}_<key>_<seed>_<NN>.mid / .note / .pdf / .yaml,
plus ONE sweep manifest: the CURATED <out>/subject_prizes.yaml (the --manifest-limit
top-ranked subjects + the full prize span; rewritten periodically so it is the live,
durable record a killed run keeps). The layered CS2 sweep (--voices 3) reads this same
curated manifest, unioning its prize and subject spans (operator ruling 2026-09-01; the
retired complete subject_all.yaml is gone). The demo files and the `_readme.csv` index are
written once, at the end, over the deduped ranked catalogue -- a killed run keeps
subject_prizes.yaml, from which any row is re-renderable via tools/dcp_render_entry.py.

This is a MECHANICAL search: it needs no genre, affect or key. Invertible
double counterpoint is a transposition-invariant interval property, so the tool
owns its FRAME directly (subject_dcp_brief) -- subject length, metre, harmonic
rhythm and mode -- with every other generator parameter set to its widest legal
value so invertibility alone gates the space. Key is fixed to C for output
spelling only.

Usage (from the repo root, with the checkout's .venv python):
    .venv/Scripts/python tools/dcp_subject_search.py --skeletons   # default frame
    .venv/Scripts/python tools/dcp_subject_search.py --skeletons --length-bars 1 --workers 6
    .venv/Scripts/python tools/dcp_subject_search.py --skeletons --workers 6 --log-file output/dcp_sweep.log

--skeletons is exhaustive over the HARMONIC-SKELETON axis ONLY: it enumerates EVERY
skeleton the frame can draw (per mode; a "both" sweep unions major and minor) and
runs one unit per skeleton, deterministically and without the coupon-collector
redundancy of a random seed sweep. But the skeleton count is fixed by the frame --
a bar-rate 1- or 2-bar subject admits exactly ONE skeleton (tonic open, V close, no
interior slot to vary) -- and PRIZES live in the OTHER axis, the head x rhythm
realization, which --skeletons samples only one unit deep. So --skeletons is the
right mode for many-skeleton frames (>=3 slots) and for cheap deterministic
coverage; to MINE prizes on a low-slot frame use the default seed sweep (--seeds,
drop --skeletons) or raise --per-mode-limit. Subjects are BAR-rate (operator 2026-08-19: a `beat`-rate
subject packs a chord onto every beat, a cadence device, not a subject baseline);
`--length-bars` sets the subject length. --log-file mirrors the live progress for
watching (Get-Content -Wait / tail -f); --max-units caps a sanity slice.

This module is a thin CLI facade: the orchestration lives in
subject_generator.subject_dcp_run (and subject_dcp_pool) so it is importable
and testable, and the engine imports stay behind the BLAS cap below.
"""
import argparse
import os
import time
from pathlib import Path

# Cap BLAS threading BEFORE the engine (numpy/OpenBLAS) loads, exactly as the
# sibling parallel-seed tools do (genresamples.py, compose_run.py): an uncapped
# OpenBLAS pool spins one core-sized thread buffer per worker (cores^2 blow-up)
# and, under memory pressure, degrades the solves. setdefault so an operator
# override wins. The per-worker CP-SAT pool division is set in run_search.
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
for _var in _BLAS_THREAD_VARS:
    os.environ.setdefault(_var, "1")

_ROOT: Path = Path(__file__).resolve().parent.parent

from counterpoint.head_gesture import set_head_source_mode
from subject_generator.subject_dcp_bridge import PER_MODE_LIMIT, set_subject_product_mode
from subject_generator.subject_dcp_campaign import load_frame_configs, run_campaign
from subject_generator.subject_dcp_run import run_search

_DEFAULT_OUT: Path = _ROOT / "output" / "subjects_dcp"
# Under the OR criterion octave-only survivors are plentiful; cap the ranked
# entries written out in full so the manifest stays readable (the capability
# tallies still cover every survivor). Every tenth/twelfth-capable subject, and
# the best octave-only, always make the cut.
_MANIFEST_LIST_DEFAULT: int = 500


def _parse_metre(text: str) -> tuple[int, int]:
    """A metre string "N/D" -> (N, D). Argparse type; raises on malformed input
    so the operator sees the fix, not a downstream failure."""
    parts: list[str] = text.split("/")
    assert len(parts) == 2 and all(p.isdigit() and int(p) > 0 for p in parts), (
        f"--metre must be N/D with positive integers, e.g. 4/4, got {text!r}"
    )
    return (int(parts[0]), int(parts[1]))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Exhaustive DCP 8/10/12 (OR) subject search")
    parser.add_argument("--configs", type=Path, default=None,
                        help="YAML list of frame configs {bars, harmonic_rhythm, "
                             "metre, mode} for an overnight multi-frame campaign; "
                             "each frame runs exhaustively into its own "
                             "<metre>_<bars>bar_<hr> subfolder of --out. Overrides "
                             "the single-frame flags below.")
    parser.add_argument("--length-bars", type=int, default=2,
                        help="Subject length in bars (default: 2)")
    parser.add_argument("--metre", type=_parse_metre, default=(4, 4),
                        help="Metre as N/D (default: 4/4)")
    parser.add_argument("--harmonic-rhythm", choices=("bar", "half_bar"),
                        default="bar",
                        help="Chord-slots per bar: bar=1, half_bar=2. Sets the "
                             "skeleton space. `beat` is excised -- a subject is bar-rate "
                             "(operator 2026-08-19) (default: bar)")
    parser.add_argument("--mode", choices=("major", "minor", "both"),
                        default="both",
                        help="Enumerate major, minor, or both skeleton graphs "
                             "(default: both)")
    parser.add_argument("--voices", type=int, choices=(2, 3), default=2,
                        help="2 = the S+CS1 invention sweep (fresh generation); 3 = the "
                             "sinfonia layered-CS2 sweep (design S8), which LAYERS a third "
                             "invertible line onto the committed 2-voice frame and writes "
                             "into its own `_3v` folder (default: 2)")
    parser.add_argument("--seeds", type=int, default=24, help="Sweep seed count (default: 24)")
    parser.add_argument("--seed-base", type=int, default=0, help="First sweep seed (default: 0)")
    parser.add_argument("--demos", type=int, default=20,
                        help="How many top-ranked survivors to RENDER as demo files "
                             "(.mid/.note/.pdf/.yaml); every prize is rendered on top "
                             "regardless. Does not affect either manifest (default: 20)")
    parser.add_argument("--tempo", type=int, default=110, help="Demo tempo BPM (default: 110)")
    parser.add_argument("--out", type=Path, default=_DEFAULT_OUT, help="Output directory")
    parser.add_argument("--workers", type=int, default=1, help="Worker processes (default: 1)")
    parser.add_argument("--log-file", type=Path, default=None,
                        help="Also mirror progress logging to this file "
                             "(watch with Get-Content -Wait / tail -f)")
    parser.add_argument("--skeletons", action="store_true",
                        help="Enumerate one unit per harmonic skeleton "
                             "(deterministic, complete over skeletons) instead of "
                             "the seed sweep; right for >=3-slot frames, but a 1- or "
                             "2-bar bar-rate frame has ONE skeleton so this finds ~no "
                             "prizes -- seed-sweep those. --seeds/--seed-base ignored")
    parser.add_argument("--max-units", type=int, default=0,
                        help="Cap the units actually run (0 = all); a quick slice")
    parser.add_argument("--manifest-limit", type=int, default=_MANIFEST_LIST_DEFAULT,
                        help=f"How many top-ranked subjects to list in full beside the prize "
                             f"span in subject_prizes.yaml (0 = all; default: "
                             f"{_MANIFEST_LIST_DEFAULT}). The prize span is ALWAYS full, so "
                             f"the layered CS2 pool (--voices 3 unions both spans) is bounded "
                             f"only for NON-prize subjects; tallies cover every survivor")
    parser.add_argument("--per-mode-limit", type=int, default=PER_MODE_LIMIT,
                        help=f"Sample budget per invertibility mode per unit "
                             f"(default: {PER_MODE_LIMIT}). Design S7 is COVERAGE, not "
                             f"exhaustion: the solver draws this many rhythm templates per "
                             f"mode, spread over the head pool. Raise it to hunt the rare "
                             f"grail deeper -- cost scales ~linearly with it")
    parser.add_argument("--head-source", choices=("enumerated", "gesture"), default="enumerated",
                        help="Where the opening head comes from: 'enumerated' (default, the "
                             "memorability-ranked shape enumeration) or 'gesture' (subject_gesture_first: "
                             "a RESOLVED-LEAP shape on a DISTINCTIVE rhythm, selected from the corpus "
                             "shoulder). Set once; inherited by the worker processes. EAR-gated")
    parser.add_argument("--product", choices=("joint", "complex"), default="joint",
                        help="How the subject is produced (sg_engaging_subjects_solution.md 4): 'joint' "
                             "(default) is the head-first S+CS solve -- the committed library's origin, "
                             "byte-identical; 'complex' (product B) composes product-A subjects "
                             "gesture-first and solves a countersubject against each FROZEN subject, so "
                             "the subject is never bent for its CS. Set once; inherited by the workers. "
                             "The manifest header stamps which product built the rows "
                             "(subject_source). EAR-gated (--head-source is inert under 'complex' "
                             "-- no head pool)")
    parser.add_argument("--invertible", choices=("true", "false"), default="true",
                        help="'true' (default) sweeps the INVERTIBLE frame. 'false' sweeps its LINE frame "
                             "(sg_engaging_subjects_solution.md 4.7): 2 voices and --product complex only, "
                             "each composed subject frozen against countersubjects CONSTRUCTED from Bach's "
                             "countersubject figures, rows kept when they invert at the octave; it writes "
                             "the `_line` frame. A campaign frame sets `invertible:` in its config")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    assert args.configs is None or args.invertible == "true", (
        "--invertible is a single-frame flag; a campaign frame sets `invertible:` in its config")
    set_head_source_mode(args.head_source)  # before the pool starts, so every worker inherits it
    set_subject_product_mode(args.product)  # ditto: the subject product (joint / complex product B)
    start: float = time.perf_counter()
    if args.configs is not None:
        run_campaign(
            configs=load_frame_configs(args.configs), out=args.out, n=args.demos,
            tempo=args.tempo, workers=args.workers, log_file=args.log_file,
            max_units=args.max_units, manifest_limit=args.manifest_limit,
            per_mode_limit=args.per_mode_limit,
        )
    else:
        run_search(
            mode=args.mode, length_bars=args.length_bars, metre=args.metre,
            harmonic_rhythm=args.harmonic_rhythm, seeds=args.seeds,
            seed_base=args.seed_base, n=args.demos, tempo=args.tempo, out=args.out,
            workers=args.workers, log_file=args.log_file, skeletons=args.skeletons,
            max_units=args.max_units, manifest_limit=args.manifest_limit,
            per_mode_limit=args.per_mode_limit, voice_count=args.voices,
            invertible=args.invertible == "true",
        )
    # L016 sanctioned: a CLI's closing wall-clock summary (deliberate stdout report).
    elapsed: float = time.perf_counter() - start
    print(f"run time: {elapsed:.1f} s ({elapsed / 60:.2f} min), "
          f"per_mode_limit={args.per_mode_limit}")


if __name__ == "__main__":
    main()
