# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): the dry run and the compose
"""The walking-bass-under-a-block prototype (design_fortspinnung.md S8.13.6): DRY RUN over the S8.12 captures, or a
COMPOSE of one piece with every planned episode replaced (runs + landing + walk), the rest of the pipeline unchanged.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_run.py dryrun <capture dir> <out json> [--workers 7]
  .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_run.py compose <genre> <home key> <seed> <out dir>
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(HERE))
from walk_bass import BassNote  # noqa: E402
from walk_episode import Outcome, compose_episode, splice  # noqa: E402
from walk_frame import HALF, QUAVER, Frame, frame_for  # noqa: E402
from walk_laws import circles  # noqa: E402


def _walk_stats(fr: Frame, bass: list[BassNote]) -> dict:
    """P2's reads on one episode's walk."""
    ivs = [abs(b.pitch - a.pitch) for a, b in zip(bass, bass[1:])]
    quavers = sum(1 for n in bass if n.duration == QUAVER) / max(1, len(bass))
    by_half: dict[int, list[BassNote]] = {}
    for n in bass:
        by_half.setdefault(int((n.onset - fr.halves[0]) // HALF), []).append(n)
    back = sum(1 for h, ns in by_half.items() if h + 1 in by_half and abs(by_half[h + 1][0].pitch - ns[0].pitch) <= 2)
    circ = circles([n.pitch for n in bass])
    return {"notes": len(bass), "quaver_share": round(quavers, 2),
            "steps": round(sum(1 for i in ivs if 0 < i <= 2) / max(1, len(ivs)), 2),
            "leaps4": sum(1 for i in ivs if i >= 5), "repeats": sum(1 for i in ivs if i == 0),
            "circles": len(circ), "seat_within_step_of_previous": round(back / max(1, len(by_half) - 1), 2),
            "range": (min(n.pitch for n in bass), max(n.pitch for n in bass)) if bass else None}


def _record(fr: Frame, out: Outcome) -> dict:
    return {"bar": fr.ep.start_bar, "bars": fr.ep.bars, "key": fr.ep.from_key, "step": fr.ep.sequence_step,
            "status": out.status, "nodes": out.nodes, "seconds": round(out.seconds, 1),
            "verify": sorted({f[0] for f in out.verify}), "spelling_moved": out.spelling_moved,
            "runs": [{"window": str(r.spec.window), "lines": r.spec.lines, "inv": r.spec.inv, "level": r.spec.level,
                      "rank": [str(x) for x in r.key[:3]]} for r in out.runs],
            "walk": _walk_stats(fr, out.bass) if out.bass else None}


def dry_piece(path: str) -> dict:
    d = pickle.load(open(path, "rb"))
    genre = Path(path).stem.rsplit("_", 2)[0]
    memory: dict = {}
    recs = []
    t0 = time.time()
    for i in range(len(d["plan"].episodes)):
        fr = frame_for(d, i, genre)
        out = compose_episode(fr, memory, i)
        recs.append(_record(fr, out))
        if out.status == "OK":
            d["notes"] = splice(d["notes"], fr, out.notes)
    return {"piece": Path(path).stem, "seconds": round(time.time() - t0, 1), "episodes": recs}


def dryrun(capture: Path, out: Path, workers: int) -> None:
    paths = [str(p) for p in sorted(capture.glob("*.pkl"))]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pieces = list(pool.map(dry_piece, paths))
    out.write_text(json.dumps({"seconds": round(time.time() - t0, 1), "pieces": pieces}, indent=1))
    print(f"{len(pieces)} pieces in {time.time() - t0:.0f}s -> {out}")


def compose_piece(genre: str, key: str, seed: int, out_dir: Path) -> None:
    import compose
    import compose_run
    from compose_brief_args import brief_dict_from_args
    from weave import weave_realise
    original = weave_realise.realise_notes

    def walked(**kwargs):
        result = original(**kwargs)
        if result is None:
            return None
        d = dict(kwargs, notes=result[0])
        memory: dict = {}
        for i in range(len(d["plan"].episodes)):
            fr = frame_for(d, i, genre)
            got = compose_episode(fr, memory, i)
            line = _record(fr, got)
            print(f"WALK episode bar {fr.ep.start_bar} x{fr.ep.bars}: {got.status} runs "
                  f"{[(r['window'], r['lines'], r['inv']) for r in line['runs']]} walk {line['walk']} "
                  f"verify {line['verify']} {line['seconds']}s", flush=True)
            if got.status == "OK":
                d["notes"] = splice(d["notes"], fr, got.notes)
        return (d["notes"], *result[1:])

    weave_realise.realise_notes = walked
    args = compose._build_parser().parse_args(
        ["--genre", genre, "--home-key", key, "--seed", str(seed), "--out", str(out_dir)])
    args.annotate = compose_run._resolve_annotate(annotate=args.annotate, publish=args.publish)
    task = compose_run._SeedTask(
        brief_dict=brief_dict_from_args(args), seed=seed, out=args.out, tempo=args.tempo, bars=args.bars,
        humanise=None if args.mechanical else args.humanise, annotate=args.annotate, pdf=args.pdf)
    print(compose_run._compose_seed(task).row)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    dr = sub.add_parser("dryrun")
    dr.add_argument("capture", type=Path)
    dr.add_argument("out", type=Path)
    dr.add_argument("--workers", type=int, default=7)
    cp = sub.add_parser("compose")
    cp.add_argument("genre")
    cp.add_argument("key")
    cp.add_argument("seed", type=int)
    cp.add_argument("out", type=Path)
    a = ap.parse_args()
    if a.mode == "dryrun":
        dryrun(a.capture, a.out, a.workers)
    else:
        compose_piece(a.genre, a.key, a.seed, a.out)


if __name__ == "__main__":
    main()
