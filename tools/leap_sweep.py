"""Leap-diet calibration sweep (v1_4_plan M2, OD-2 ruled option a).

Sweeps candidate weight vectors for the subject generator's stepwise
calibration over the five batch seeds, measures the stepwise census of
the generated pairs, and writes the dashboard the operator auditions
from (workflow/leap_diet_sweep.md). No live file is modified: each
vector is a generated override copy of sg_tunables.yaml under the
output directory, fed to probe subprocesses via SERENDA_SG_TUNABLES.

Usage:
    python tools/leap_sweep.py                  # full sweep + report
    python tools/leap_sweep.py --probe BRIEF --seed N   # one census (JSON)

The probe mode is what the orchestrator spawns; it generates one
subject pair under whatever tunables SERENDA_SG_TUNABLES names and
prints a one-line JSON census to stdout.
"""

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent

logging.basicConfig(level=logging.WARNING)

# The sweep grid: step push S lands in stepwise_weight, the single lever
# the knob diet (2026-07-21) merged the former subject_step_weight and the
# CS stepwise_bonus into (one lever, two voices); leap_bonus L is the
# reward being dieted. (S=0, L=20) is the frozen v8 reference row.
STEP_PUSH: tuple[int, ...] = (0, 20, 40, 60)
LEAP_BONUS_LEVELS: tuple[int, ...] = (20, 10, 5)

BRIEFS_AND_SEEDS: tuple[tuple[str, int], ...] = (
    ("briefs/v1_freude_c.yaml", 42),
    ("briefs/v1_freude_c.yaml", 7),
    ("briefs/v1_freude_c.yaml", 13),
    ("briefs/v1_2_klage_am.yaml", 99),
    ("briefs/v1_2_klage_am.yaml", 2026),
)

REPORT_PATH: Path = _ROOT / "workflow" / "leap_diet_sweep.md"
SWEEP_DIR: Path = _ROOT / "output" / "leap_sweep"


def _step_pct(pitch_levels: list[int]) -> float:
    moves: int = len(pitch_levels) - 1
    assert moves >= 1, "census needs at least two notes"
    steps: int = sum(
        1 for a, b in zip(pitch_levels, pitch_levels[1:]) if abs(b - a) <= 1
    )
    return steps / moves


def _max_leap(pitch_levels: list[int]) -> int:
    return max(
        (abs(b - a) for a, b in zip(pitch_levels, pitch_levels[1:])),
        default=0,
    )


def probe(brief_path: Path, seed: int) -> dict:
    """Generate one pair under the current tunables; return its census."""
    from brief.brief_resolver import resolve
    from subject_generator.generate import generate

    with brief_path.open(encoding="utf-8") as fh:
        brief_dict: dict = yaml.safe_load(fh)
    brief_dict["seed"] = seed
    resolved = resolve(
        genres_dir=_ROOT / "data" / "genres",
        affects_dir=_ROOT / "data" / "rhetoric" / "affects",
        brief=brief_dict,
    )
    pair = generate(brief=resolved)
    return {
        "seed": seed,
        "brief": brief_path.name,
        "subject_step_pct": round(_step_pct(pair.subject_pitch_levels), 4),
        "cs_step_pct": round(_step_pct(pair.cs1_pitch_levels), 4),
        "subject_max_leap": _max_leap(pair.subject_pitch_levels),
        "subject_notes": len(pair.subject_pitch_levels),
        "subject_degrees": pair.subject_degrees,
    }


def _write_override(step_push: int, leap_bonus: int) -> Path:
    live: Path = _ROOT / "data" / "rules" / "sg_tunables.yaml"
    with live.open(encoding="utf-8") as fh:
        doc: dict = yaml.safe_load(fh)
    assert "stepwise_weight" in doc, (
        f"{live} carries no 'stepwise_weight' key; the sweep would write a "
        f"tunable sg_constants.py does not read. Re-point the sweep at the "
        f"live stepwise lever."
    )
    doc["stepwise_weight"] = step_push
    doc["leap_bonus"] = leap_bonus
    out: Path = SWEEP_DIR / f"tunables_S{step_push}_L{leap_bonus}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(doc, fh, sort_keys=False)
    return out


def orchestrate() -> int:
    rows: list[dict] = []
    for s in STEP_PUSH:
        for lb in LEAP_BONUS_LEVELS:
            override: Path = _write_override(step_push=s, leap_bonus=lb)
            env: dict = dict(os.environ)
            env["SERENDA_SG_TUNABLES"] = str(override)
            for brief_rel, seed in BRIEFS_AND_SEEDS:
                cmd: list[str] = [
                    sys.executable, str(Path(__file__).resolve()),
                    "--probe", str(_ROOT / brief_rel), "--seed", str(seed),
                ]
                proc = subprocess.run(
                    cmd, capture_output=True, text=True, env=env,
                    cwd=str(_ROOT), timeout=600,
                )
                if proc.returncode != 0:
                    rows.append({
                        "S": s, "L": lb, "seed": seed, "ok": False,
                        "error": proc.stderr.strip().splitlines()[-1]
                        if proc.stderr.strip() else "no stderr",
                    })
                    print(f"S={s:<3} L={lb:<3} seed={seed:<5} FAILED")
                    continue
                census: dict = json.loads(proc.stdout.strip().splitlines()[-1])
                census.update({"S": s, "L": lb, "ok": True})
                rows.append(census)
                print(
                    f"S={s:<3} L={lb:<3} seed={seed:<5} "
                    f"subj={census['subject_step_pct']:.2f} "
                    f"cs={census['cs_step_pct']:.2f}"
                )
    _write_report(rows=rows)
    print(f"report: {REPORT_PATH}")
    return 0


def _write_report(rows: list[dict]) -> None:
    lines: list[str] = [
        "# Leap-diet sweep dashboard (v1_4 M2, OD-2)",
        "",
        "Generated by tools/leap_sweep.py. S = step push (lands in the",
        "single stepwise_weight lever, which drives both voices; the",
        "subject's effective bonus is round(S * affect step_bias), the CS",
        "takes it flat). L = leap_bonus. The",
        "(S=0, L=20) row is the frozen v8 reference. Census = fraction",
        "of melodic moves that are diatonic steps (target: subjects",
        ">= 0.50). Pair generation includes the D013 gate, so a row",
        "succeeding means gated pairs exist for every seed.",
        "",
        "| S | L | mean subj step% | mean CS step% | min subj | max leap | fails |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in STEP_PUSH:
        for lb in LEAP_BONUS_LEVELS:
            cell: list[dict] = [
                r for r in rows if r.get("S") == s and r.get("L") == lb
            ]
            ok: list[dict] = [r for r in cell if r.get("ok")]
            fails: int = len(cell) - len(ok)
            if ok:
                mean_subj: float = sum(r["subject_step_pct"] for r in ok) / len(ok)
                mean_cs: float = sum(r["cs_step_pct"] for r in ok) / len(ok)
                min_subj: float = min(r["subject_step_pct"] for r in ok)
                max_leap: int = max(r["subject_max_leap"] for r in ok)
                lines.append(
                    f"| {s} | {lb} | {mean_subj:.2f} | {mean_cs:.2f} "
                    f"| {min_subj:.2f} | {max_leap} | {fails} |"
                )
            else:
                lines.append(f"| {s} | {lb} | - | - | - | - | {fails} |")
    lines.append("")
    lines.append("## Per-seed detail")
    lines.append("")
    lines.append(
        "| S | L | brief | seed | subj step% | cs step% | max leap | degrees |"
    )
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r.get("ok"):
            lines.append(
                f"| {r['S']} | {r['L']} | {r['brief']} | {r['seed']} "
                f"| {r['subject_step_pct']:.2f} | {r['cs_step_pct']:.2f} "
                f"| {r['subject_max_leap']} | {r['subject_degrees']} |"
            )
        else:
            lines.append(
                f"| {r['S']} | {r['L']} | - | {r['seed']} | FAIL: "
                f"{r.get('error', '?')} | - | - | - |"
            )
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Leap-diet sweep")
    parser.add_argument("--probe", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    if args.probe is not None:
        assert args.seed is not None, "--probe requires --seed"
        print(json.dumps(probe(brief_path=args.probe, seed=args.seed)))
        return 0
    return orchestrate()


if __name__ == "__main__":
    sys.exit(main())
