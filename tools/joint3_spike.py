"""v1.7 Phase-5c QUALITY spike — run the real joint-3 solve on real episodes.

The tractability spike (`tools/tractability_spike.py`) answered the COMPUTE
question (joint-3 is feasible — the production solver is already a beam search).
This spike answers the EAR/QUALITY question the v1.7 plan says joint-3 lives or
dies on: does a co-equal joint-3 solve, at the production beam width, place a
SINGING middle voice and keep the bass in its register — vs the reactive middle
(approach B) that #0081 shows falling silent and the bass stacking high?

It composes the sinfonia with `episode_solver.PAIR_SPIKE_SINK` armed, so it
captures the REAL outer-pair problems each episode solved (`PairVoiceInput` for
leader + follower). For each, it builds a faithful consort inner voice between
them (mirroring `episode_renderer._layer_middle_voice`'s anchor-only, contour-
driven middle, re-anchored midway), runs the real `solve_episode_joint` over the
three co-equal voices, and reports the realised register of every voice — so the
middle's coverage and the bass's floor are visible BEFORE any pipeline wiring.

Run:  python tools/joint3_spike.py [--seeds 42]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from driver import compose  # noqa: E402
from episode import episode_solver  # noqa: E402
from episode.episode_solver import (  # noqa: E402
    EpisodeKnot,
    PairVoiceInput,
    solve_episode_joint,
)

_BRIEF: Path = _ROOT / "briefs" / "sinfonia_probe.yaml"
_ANCHOR_DEGREE: int = 1            # MIDDLE_VOICE_ANCHOR_DEGREE
_SOFT_WINDOW: int = 2             # EPISODE_SOFT_KNOT_WINDOW
_SOFT_PULL: float = 100.0        # EPISODE_SOFT_KNOT_PULL


def _capture_pairs(seeds: list[int]) -> list[dict]:
    brief: dict = yaml.safe_load(_BRIEF.read_text())
    sink: list[dict] = []
    episode_solver.PAIR_SPIKE_SINK = sink
    try:
        for seed in seeds:
            pb: dict = dict(brief)
            pb["seed"] = seed
            try:
                compose(brief_dict=pb, output_dir=None, trace=False,
                        humanise_profile=None)
            except (AssertionError, ValueError) as exc:
                print(f"  seed {seed}: SKIPPED ({str(exc).splitlines()[0][:70]})")
    finally:
        episode_solver.PAIR_SPIKE_SINK = None
    return sink


def _inner_voice(leader: PairVoiceInput, follower: PairVoiceInput) -> PairVoiceInput:
    """A faithful consort inner voice between the captured outer pair: the
    follower's real rhythm grid (so attack density is real), anchor-only knots
    (open/close on the anchor degree, pl 0 — no skeleton, D005), contour-driven
    (no figure targets), soft last knot, re-anchored to the register midway
    between the outer voices (where a consort tenor sits). Mirrors
    `_layer_middle_voice`'s middle, dimensioned from the captured data."""
    grid: list[tuple] = list(follower.rhythm_grid)
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=grid[0][0], degree=_ANCHOR_DEGREE, pitch_level=0),
        EpisodeKnot(onset=grid[-1][0], degree=_ANCHOR_DEGREE, pitch_level=0),
    ]
    mid_base: int = (leader.base_pos + follower.base_pos) // 2
    width: int = (follower.pl_high - follower.pl_low)
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots,
        pl_low=-(width // 2), pl_high=width - width // 2,
        opening_degree=_ANCHOR_DEGREE, is_above=True, base_pos=mid_base,
        chord_tones_per_beat=None, figure_targets=None,
        knot_window=_SOFT_WINDOW, knot_pull=_SOFT_PULL, knot_soft_last=True,
    )


def _line_register(base_pos: int, pls: tuple[int, ...]) -> tuple[int, int, int]:
    """(min, max, span) realised diatonic positions for a solved line."""
    rs: list[int] = [base_pos + pl for pl in pls]
    return (min(rs), max(rs), max(rs) - min(rs))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42])
    args = parser.parse_args()

    print(f"Composing sinfonia for seeds {args.seeds} (pair sink armed)...")
    records = _capture_pairs(args.seeds)
    print(f"Captured {len(records)} real outer-pair episode solves.\n")
    if not records:
        return 1

    print("=" * 78)
    print("JOINT-3 QUALITY SPIKE — real solve_episode_joint on real episodes")
    print("=" * 78)
    print(f"beam_width: {records[0]['beam_width']}\n")

    feasible: int = 0
    total_wall: float = 0.0
    for ep, r in enumerate(records):
        leader: PairVoiceInput = r["leader"]
        follower: PairVoiceInput = r["follower"]
        inner: PairVoiceInput = _inner_voice(leader, follower)
        # Nominal top->bottom order by realised anchor (the crossing contract).
        trio = sorted(
            [("L", leader), ("M", inner), ("F", follower)],
            key=lambda t: t[1].base_pos, reverse=True,
        )
        names = [t[0] for t in trio]
        voices = [t[1] for t in trio]

        t0 = time.perf_counter()
        res = solve_episode_joint(
            voices=voices, metre=r["metre"], mode=r["mode"],
        )
        dt = time.perf_counter() - t0
        total_wall += dt

        n: int = len(follower.rhythm_grid)
        print(f"episode {ep:2d}  n={n:3d}  metre={r['metre']}  mode={r['mode']}  "
              f"bases L={leader.base_pos} M={inner.base_pos} F={follower.base_pos}  "
              f"{dt*1e3:6.1f} ms")
        if res is None:
            print("           INFEASIBLE (joint DP found no path)")
            continue
        feasible += 1
        # res aligns with `voices` order; report each with its nominal name.
        regs = {names[i]: _line_register(voices[i].base_pos, res[i].pitch_levels)
                for i in range(3)}
        # crossing: at how many of the inner voice's grid positions does the
        # middle leave the band strictly between the outer pair?
        order_top = names  # already top->bottom by base
        lo_n, mi_n, hi_n = regs[order_top[0]], regs[order_top[1]], regs[order_top[2]]
        print(f"           top {order_top[0]} reg [{lo_n[0]:+d}..{lo_n[1]:+d}]   "
              f"mid {order_top[1]} reg [{mi_n[0]:+d}..{mi_n[1]:+d}]   "
              f"bot {order_top[2]} reg [{hi_n[0]:+d}..{hi_n[1]:+d}]")
        # middle coverage: every grid position is an attack -> always sounds.
        mid_idx = names.index("M")
        mid_notes = len(res[mid_idx].pitch_levels)
        print(f"           middle(M) notes={mid_notes} (= full grid, never silent)"
              f"   joint cost={res[0].total_cost:.0f}")

    print("-" * 78)
    print(f"feasible: {feasible}/{len(records)}   "
          f"total joint wall: {total_wall*1e3:.0f} ms   "
          f"mean/episode: {total_wall/max(len(records),1)*1e3:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
