# lawcheck: M008 a measurement tool (analysis tool, operator ruling 2026-08-18): one capture, one per-episode read
"""The walking-bass episodes MEASURED on the engine (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.15).

CAPTURE composes a piece in-process, the walk lit through the brief (the genre's ``episode_idiom``, ``_IDIOM``), up to
the walk -- the first subject the weave assembles -- and pickles the walk's
inputs (the home complex, the plan, the rested woven surface, the interior cadence spans, the final close). DRYRUN fills every planned
episode of each capture with the engine (``weave.weave_walk_episode``) under a node budget, splicing each filled one as
the engine does, but -- unlike the engine, which refuses the subject at the first PLAN-EMPTY episode -- reading every
episode: OK (its best walk inside the budget), BEST (the best found when the budget ran out, S8.13.18), EMPTY (no
complete episode) or BUDGET (none before the budget ran out), its score (cost, preference breaches), nodes and
seconds, and the walk's P2 reads. ``walk_report.py`` prints the result. ``--budget 0`` runs the CONSTRUCTION engine
(``weave.weave_ep_episode``, design S8.14), which has no budget: OK (an episode) or EMPTY (PLAN-EMPTY).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_run.py capture <genre> <home key> <seed> <out.pkl>
  .venv\\Scripts\\python.exe tools\\machine_lock.py run --label "walk dryrun" -- ^
      .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_run.py dryrun <capture dir> <out dir> [--workers 16]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from weave import weave_realise  # noqa: E402
from weave.weave_note import Placed, to_notes  # noqa: E402
from weave.weave_run_rank import RunMemory  # noqa: E402
from weave.weave_search_budget import SearchBudget  # noqa: E402
from weave.weave_walk_contour import circles  # noqa: E402
from weave.weave_ep_episode import compose_episode as construct  # noqa: E402
from weave.weave_walk_episode import compose_episode  # noqa: E402
from weave.weave_walk_fill import replaced_march  # noqa: E402
from weave.weave_walk_frame import episode_window  # noqa: E402
from weave.weave_walk_frame_build import frame_for  # noqa: E402
from weave.weave_walk_plans import WALK_NODE_BUDGET  # noqa: E402

_STEP: int = 2
_LEAP: int = 5
# The episode idiom each walking genre names (its commented `episode_idiom:` line): CAPTURE lights the walk through the
# brief, so a dark genre is measured as it would walk (S8.13.20).
_IDIOM: dict[str, str] = {"fugue4": "wtc4", "sinfonia": "sinfonias"}


def _walk_reads(walk: list[Placed]) -> dict:
    """P2's reads on one episode's walk (S8.13.6)."""
    ivs = [abs(b.pitch - a.pitch) for a, b in zip(walk, walk[1:])]
    return {"notes": len(walk), "steps": round(sum(1 for i in ivs if 0 < i <= _STEP) / max(1, len(ivs)), 2),
            "leaps4": sum(1 for i in ivs if i >= _LEAP), "repeats": sum(1 for i in ivs if i == 0),
            "circles": len(circles([n.pitch for n in walk])), "range": (min(n.pitch for n in walk),
                                                                         max(n.pitch for n in walk))}


def _episode(d: dict, index: int, memory: RunMemory, surface: list[Placed], nodes: int):
    cx, plan = d["cx"], d["plan"]
    ep = plan.episodes[index]
    kept = [p for p in surface if not replaced_march(p, episode_window(ep, Fraction(cx.metre[0], cx.metre[1])))]
    fr = frame_for(plan=plan, index=index, home=cx, notes=to_notes(kept, cx.key) + list(d["close"]), spans=d["spans"])
    budget = SearchBudget(nodes=nodes)
    t0 = time.time()
    fill = construct(fr, memory) if nodes == 0 else compose_episode(fr, memory, budget)
    spent: bool = budget.nodes < 0 and nodes > 0
    status = ("BEST" if spent else "OK") if fill is not None else "BUDGET" if spent else "EMPTY"
    walk = sorted((p for p in fill.sounded if p.voice == fr.foundation), key=lambda p: p.onset) if fill else []
    rec = {"bar": ep.start_bar, "bars": ep.bars, "key": ep.from_key, "step": ep.sequence_step,
           "progression": list(ep.harmonic_progression), "status": status, "nodes": nodes - budget.nodes,
           "seconds": round(time.time() - t0, 1), "trace": fill.trace if fill else "",
           "walk": _walk_reads(walk) if walk else None, "score": list(fill.score) if fill else None,
           "digest": hashlib.sha1(repr(sorted((str(p.onset), p.voice, p.pitch) for p in fill.sounded)).encode()
                                  ).hexdigest()[:12] if fill else None}
    if fill is None:
        return rec, memory, surface
    return rec, fill.memory, sorted(kept + list(fill.sounded), key=lambda p: (p.onset, p.voice, p.pitch))


def dry_piece(args: tuple[str, int]) -> dict:
    path, nodes = args
    d = pickle.loads(Path(path).read_bytes())
    memory, surface, recs = RunMemory(), list(d["surface"]), []
    t0 = time.time()
    for i in range(len(d["plan"].episodes)):
        rec, memory, surface = _episode(d, i, memory, surface, nodes)
        recs.append(rec)
    return {"piece": Path(path).stem, "seconds": round(time.time() - t0, 1), "episodes": recs}


def dryrun(capture: Path, out: Path, workers: int, nodes: int) -> None:
    """Every capture's episodes, one JSON per piece in *out* written as the piece completes (a worker that dies loses
    only its piece), skipping a piece already there (a rerun resumes)."""
    out.mkdir(parents=True, exist_ok=True)
    todo = [(str(p), nodes) for p in sorted(capture.glob("*.pkl")) if not (out / f"{p.stem}.json").exists()]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers, max_tasks_per_child=1) as pool:   # a fresh process per piece
        for done in as_completed([pool.submit(dry_piece, job) for job in todo]):
            piece = done.result()
            (out / f"{piece['piece']}.json").write_text(json.dumps(dict(piece, budget=nodes), indent=1))
            print(f"{piece['piece']}: {piece['seconds']} s", flush=True)
    print(f"{len(todo)} pieces in {time.time() - t0:.0f}s -> {out}")


def capture(genre: str, key: str, seed: int, out: Path) -> None:
    import compose
    import compose_run
    from compose_brief_args import brief_dict_from_args

    def captured(*, cx, plan, surface, record, spans, close):
        out.write_bytes(pickle.dumps({"cx": cx, "plan": plan, "surface": surface, "spans": spans, "close": close}))
        print(f"captured {out}", flush=True)
        raise SystemExit(0)

    weave_realise.walked_body = captured
    args = compose._build_parser().parse_args(
        ["--genre", genre, "--home-key", key, "--seed", str(seed), "--out", str(out.parent / f"{out.stem}_scratch")])
    args.annotate = compose_run._resolve_annotate(annotate=args.annotate, publish=args.publish)
    brief: dict = brief_dict_from_args(args)
    assert genre in _IDIOM, f"capture lights the walk for {sorted(_IDIOM)} only, got {genre!r}"
    brief["episode_idiom"] = _IDIOM[genre]   # lit through the BRIEF, never by editing the genre yaml (S8.13.20)
    task = compose_run._SeedTask(brief_dict=brief, seed=seed, out=args.out, tempo=args.tempo,
                                 bars=args.bars, humanise=None, annotate=args.annotate, pdf=args.pdf, walk_workers=1)
    compose_run._compose_seed(task)
    assert False, f"{genre} {key} {seed}: the piece composed without reaching the walk"


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    cp = sub.add_parser("capture")
    cp.add_argument("genre")
    cp.add_argument("key")
    cp.add_argument("seed", type=int)
    cp.add_argument("out", type=Path)
    dr = sub.add_parser("dryrun")
    dr.add_argument("capture", type=Path)
    dr.add_argument("out", type=Path)
    dr.add_argument("--workers", type=int, default=16)
    dr.add_argument("--budget", type=int, default=WALK_NODE_BUDGET)
    a = ap.parse_args()
    if a.mode == "capture":
        capture(a.genre, a.key, a.seed, a.out)
    else:
        dryrun(a.capture, a.out, a.workers, a.budget)


if __name__ == "__main__":
    main()
