"""v1.7 Phase-1 tractability spike — measure approach A (joint solve) at K=2/3.

Composes real sinfonia episodes, captures the real outer-pair solver problems
(`episode_solver.PAIR_SPIKE_SINK`), and reports, on those real problems:

  * the measured domain (legal pitch levels per voice) and merged-grid length;
  * the K=2 UNPRUNED reachable-state count per column from the PRODUCTION solver
    (the empirical baseline) cross-checked against the count-only spike model;
  * the K=3 unpruned reachable-state count per column from the spike model, with
    a faithfully-constructed inner (consort tenor) voice between the captured
    outer pair;
  * the per-transition wall cost, timed on the production solver, and the
    projected joint-3 wall time;
  * the beam-adequacy verdict: how far K=3's legal-state count outruns the
    fixed beam_width.

Run:  python tools/tractability_spike.py [--seeds 42 13 7]
"""
from __future__ import annotations

import argparse
import sys
import time
from dataclasses import replace
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from driver import compose  # noqa: E402
from episode import episode_solver  # noqa: E402
from episode.episode_solver import PairVoiceInput, solve_episode_pair  # noqa: E402
from episode.joint_tractability import JointStat, measure_joint_k  # noqa: E402

_BRIEF: Path = _ROOT / "briefs" / "sinfonia_probe.yaml"


def _capture_pairs(seeds: list[int]) -> list[dict]:
    """Compose the sinfonia for each seed with the pair sink armed; return the
    captured per-call records (real outer-pair solver problems)."""
    brief: dict = yaml.safe_load(_BRIEF.read_text())
    sink: list[dict] = []
    episode_solver.PAIR_SPIKE_SINK = sink
    try:
        for seed in seeds:
            piece_brief: dict = dict(brief)
            piece_brief["seed"] = seed
            # Mirror the production CLI (compose_cli._compose_seed): an
            # infeasible seed is skipped, not fatal — the spike only needs the
            # episodes that do compose.
            try:
                compose(
                    brief_dict=piece_brief, output_dir=None,
                    trace=False, humanise_profile=None,
                )
            except (AssertionError, ValueError) as exc:
                print(f"  seed {seed}: SKIPPED ({str(exc).splitlines()[0][:70]})")
    finally:
        episode_solver.PAIR_SPIKE_SINK = None
    return sink


def _inner_voice(leader: PairVoiceInput, follower: PairVoiceInput) -> PairVoiceInput:
    """A faithfully-dimensioned consort inner voice between the captured outer
    pair: the follower's real rhythm grid, knot count and register WIDTH (so the
    domain and attack density are real), re-anchored to the register midway
    between leader and follower (where a consort tenor sits)."""
    mid_base: int = (leader.base_pos + follower.base_pos) // 2
    return replace(follower, base_pos=mid_base, is_above=True)


def _summarise(tag: str, stats: list[JointStat]) -> dict:
    cols = [c for s in stats for c in s.columns]
    domains = [d for s in stats for d in s.domains]
    unpruned = [c.unpruned_states for c in cols]
    return {
        "tag": tag,
        "episodes": len(stats),
        "domain_min": min(domains) if domains else 0,
        "domain_max": max(domains) if domains else 0,
        "n_cols": len(cols),
        "max_unpruned": max(unpruned) if unpruned else 0,
        "mean_unpruned": (sum(unpruned) / len(unpruned)) if unpruned else 0.0,
        "p95_unpruned": sorted(unpruned)[int(0.95 * (len(unpruned) - 1))] if unpruned else 0,
        "total_transitions": sum(c.transitions for c in cols),
        "beam_overflow_cols": sum(s.beam_overflow_columns for s in stats),
        "infeasible": sum(1 for s in stats if not s.feasible),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 13, 7])
    args = parser.parse_args()

    print(f"Composing sinfonia for seeds {args.seeds} (pair sink armed)...")
    records = _capture_pairs(args.seeds)
    print(f"Captured {len(records)} real outer-pair episode solves.\n")
    if not records:
        print("No pair solves captured — sinfonia may not route episodes "
              "through solve_episode_pair on these seeds.")
        return 1

    beam_width: int = records[0]["beam_width"]

    # --- per-transition wall cost: time the PRODUCTION solver re-solving the
    # captured pairs (sink off), divide by the transitions it evaluated. ---
    episode_solver.PAIR_SPIKE_SINK = None
    real_transitions: int = 0
    for r in records:
        for c in r["columns"]:
            real_transitions += c["prev_states"] * c["l_cands"] * c["f_cands"]
    t0: float = time.perf_counter()
    for r in records:
        solve_episode_pair(
            leader=r["leader"], follower=r["follower"],
            metre=r["metre"], mode=r["mode"],
        )
    wall: float = time.perf_counter() - t0
    us_per_tr: float = (wall / real_transitions) * 1e6 if real_transitions else 0.0

    # --- K=2 production baseline vs spike model, and K=3 spike model. ---
    k2_model: list[JointStat] = []
    k3_model: list[JointStat] = []
    prod_unpruned: list[int] = []
    model_k2_unpruned: list[int] = []
    for r in records:
        leader: PairVoiceInput = r["leader"]
        follower: PairVoiceInput = r["follower"]
        metre = r["metre"]
        s2 = measure_joint_k([leader, follower], metre=metre)
        k2_model.append(s2)
        mid = _inner_voice(leader, follower)
        s3 = measure_joint_k([leader, mid, follower], metre=metre)
        k3_model.append(s3)
        prod_cols = {c["merged_pos"]: c["unpruned_states"] for c in r["columns"]}
        for c in s2.columns:
            if c.merged_pos in prod_cols:
                prod_unpruned.append(prod_cols[c.merged_pos])
                model_k2_unpruned.append(c.unpruned_states)

    s_k2 = _summarise("K=2 (spike model)", k2_model)
    s_k3 = _summarise("K=3 (spike model)", k3_model)
    prod_max: int = max((c["unpruned_states"] for r in records for c in r["columns"]), default=0)
    prod_mean: float = (
        sum(c["unpruned_states"] for r in records for c in r["columns"])
        / sum(len(r["columns"]) for r in records)
    )

    # K=2 cross-check: spike model should track the production count's order.
    ratios = [
        m / p for m, p in zip(model_k2_unpruned, prod_unpruned) if p > 0
    ]
    ratio_med: float = sorted(ratios)[len(ratios) // 2] if ratios else 0.0

    d_lo, d_hi = s_k3["domain_min"], s_k3["domain_max"]
    proj_tr_k3: int = s_k3["total_transitions"]
    proj_wall_k3: float = proj_tr_k3 * us_per_tr / 1e6

    print("=" * 72)
    print("TRACTABILITY SPIKE — joint solve on real sinfonia episodes")
    print("=" * 72)
    print(f"beam_width (solver_config)         : {beam_width}")
    print(f"episodes captured                  : {len(records)}")
    print(f"domain D (legal pls / voice)       : {d_lo}..{d_hi}")
    print(f"per-transition wall (production)    : {us_per_tr:.2f} us "
          f"({real_transitions} transitions in {wall*1e3:.1f} ms)")
    print()
    print(f"{'':24}{'max/col':>10}{'mean/col':>10}{'p95/col':>10}{'>beam cols':>12}")
    print(f"{'K=2 production (real)':24}{prod_max:>10}{prod_mean:>10.1f}"
          f"{'-':>10}{'-':>12}")
    print(f"{'K=2 spike model':24}{s_k2['max_unpruned']:>10}"
          f"{s_k2['mean_unpruned']:>10.1f}{s_k2['p95_unpruned']:>10}"
          f"{s_k2['beam_overflow_cols']:>12}")
    print(f"{'K=3 spike model':24}{s_k3['max_unpruned']:>10}"
          f"{s_k3['mean_unpruned']:>10.1f}{s_k3['p95_unpruned']:>10}"
          f"{s_k3['beam_overflow_cols']:>12}")
    print()
    print(f"K=2 model/production unpruned ratio : {ratio_med:.2f} (median; "
          f"~1 means the model tracks the real solver)")
    print(f"K=3 total transitions (all eps)    : {proj_tr_k3:,}")
    print(f"K=3 projected wall (all eps)       : {proj_wall_k3*1e3:.1f} ms "
          f"(= transitions x per-transition wall)")
    print()
    growth: float = (s_k3["max_unpruned"] / s_k2["max_unpruned"]) if s_k2["max_unpruned"] else 0.0
    print(f"state-count growth K=2 -> K=3 (max): {growth:.1f}x")
    print(f"K=3 columns exceeding beam_width    : {s_k3['beam_overflow_cols']} "
          f"of {s_k3['n_cols']}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
