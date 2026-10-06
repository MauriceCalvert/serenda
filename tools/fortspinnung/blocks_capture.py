# lawcheck: M008 a measurement script (analysis tool, operator ruling 2026-08-18)
"""Capture one screen piece's PLAYED weave for the sequenced-block dry run (design_fortspinnung.md S8.12.1).

Composes one seed IN-PROCESS (compose_run._compose_seed, the per-seed worker body, called directly so the spy below
sees the weave) and pickles what the weave realiser received and returned on its LAST successful call -- the subject
that played: its pair, scoring, plan, the drawn part homes, the interior-cadence stamps and the woven notes. Nothing
in the engine is changed; the realiser is wrapped, its result passed through untouched.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\blocks_capture.py <genre> <home key> <seed> <out dir>
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools"))
import compose  # noqa: E402
import compose_run  # noqa: E402
from compose_brief_args import brief_dict_from_args  # noqa: E402
from weave import weave_realise  # noqa: E402

_ARGC: int = 5


def main() -> None:
    assert len(sys.argv) == _ARGC, f"usage: blocks_capture.py <genre> <home key> <seed> <out dir>, got {sys.argv[1:]}"
    genre, key, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    stem: str = f"{genre}_{key}_{seed}"
    out.mkdir(parents=True, exist_ok=True)
    played: dict = {}
    original = weave_realise.realise_notes

    def spy(**kwargs):
        result = original(**kwargs)
        if result is not None:
            played.clear()
            played.update(kwargs, notes=result[0])
        return result

    weave_realise.realise_notes = spy
    args = compose._build_parser().parse_args(
        ["--genre", genre, "--home-key", key, "--seed", str(seed), "--out", str(out / stem)])
    args.annotate = compose_run._resolve_annotate(annotate=args.annotate, publish=args.publish)
    task = compose_run._SeedTask(
        brief_dict=brief_dict_from_args(args), seed=seed, out=args.out, tempo=args.tempo, bars=args.bars,
        humanise=None if args.mechanical else args.humanise, annotate=args.annotate, pdf=args.pdf)
    result = compose_run._compose_seed(task)
    assert played, f"{stem}: the weave realiser never returned a surface (result {result})"
    with open(out / f"{stem}.pkl", "wb") as fh:
        pickle.dump(played, fh)
    print(f"{stem}: captured; plan {len(played['plan'].episodes)} episodes, {len(played['notes'])} woven notes")


if __name__ == "__main__":
    main()
