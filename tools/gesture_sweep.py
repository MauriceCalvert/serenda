"""Gesture survival-funnel sweep (#0027, affect-owned gesture admission).

For each gesture_pool_bias across the five batch seeds, reports a
PER-GESTURE survival funnel through the whole pipeline:

    instantiated -> admitted -> reached_pool -> selected
        -> pair_completed -> rendered_faultless

Admission is the affect's allow-list (ResolvedBrief.allowed_gestures): a
metre-compatible gesture is instantiated, but only an allow-listed one is
admitted to the pool, and even then the e/f/g legality checks (chord
membership, inversion consonance, stretto) stay hard. The enumerator's
interest heuristics (no_repeat/tonic_cap/characteristic_leap) and the
affect head max-leap NEVER judge a curated gesture.

Every column is derived from REAL run data, never log-string parsing
(D003): stages 1-3 replay the actual gesture-instantiation and kopfmotiv
admission functions deterministically; stages 4-6 read the real
GeneratedSubjectPair.gesture and the real driver fault list. Diagnostics
accumulate in LOCAL variables only and are returned, never shared mutable
state across call boundaries (L022). Deterministic given (seed, bias).

No live file is modified: each bias level is a generated override copy of
sg_tunables.yaml under the output directory, fed to probe subprocesses via
SERENDA_SG_TUNABLES (the leap_sweep.py pattern). The committed default
(gesture_pool_bias 0.5) never moves.

Usage:
    python tools/gesture_sweep.py                       # sweep + report
    python tools/gesture_sweep.py --probe BRIEF --seed N  # one probe (JSON)
"""

import argparse
import json
import logging
import os
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

logging.basicConfig(level=logging.WARNING)

# 0.0 is also probed so the byte-identical reference row is visible (no
# gestures instantiated there); 0.5 is the committed default.
BIAS_LEVELS: tuple[float, ...] = (0.0, 0.5, 1.0)

# The committed #0027 audition: the two real calibration affects across
# the five batch seeds. This is what a no-arg run reproduces.
BRIEFS_AND_SEEDS: tuple[tuple[str, int], ...] = (
    ("briefs/v1_freude_c.yaml", 42),
    ("briefs/v1_freude_c.yaml", 7),
    ("briefs/v1_freude_c.yaml", 13),
    ("briefs/v1_2_klage_am.yaml", 99),
    ("briefs/v1_2_klage_am.yaml", 2026),
)

# The five batch seeds, for sweeping a SINGLE brief (--brief) over the
# same seed spread the committed audition uses.
BATCH_SEEDS: tuple[int, ...] = (42, 7, 13, 99, 2026)

# Funnel stages in order; a gesture's "furthest" stage is the last True.
STAGES: tuple[str, ...] = (
    "instantiated",
    "admitted",
    "reached_pool",
    "selected",
    "pair_completed",
    "rendered_faultless",
)

REPORT_PATH: Path = _ROOT / "workflow" / "gesture_sweep.md"
SWEEP_DIR: Path = _ROOT / "output" / "gesture_sweep"


def _first_death_gate(
    seed_obj: object,
    brief: object,
    harmonic_slots: list[str],
    span_limit: int,
) -> str | None:
    """Replay the real kopfmotiv admission cascade for one gesture seed.

    Returns None when the seed is admitted (produces a candidate),
    otherwise the name of the first gate it dies at. Uses the actual
    admission path, so the verdict matches search_kopfmotiv exactly:
    allow-list membership, then the e/f/g legality checks. The interest
    heuristics and the affect head max-leap are NOT applied to curated
    gestures (#0027).
    """
    from subject_generator.kopfmotiv import _evaluate_candidate

    degrees: list[int] = [brief.opening_degree]
    for iv in seed_obj.intervals:
        degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
    pls: list[int] = [0]
    for iv in seed_obj.intervals:
        pls.append(pls[-1] + iv)
    deg: tuple[int, ...] = tuple(degrees)
    pl: tuple[int, ...] = tuple(pls)
    if deg[0] != brief.opening_degree:
        return "opening_degree"
    if seed_obj.name not in brief.allowed_gestures:
        return "not_allowed"
    # Break out the (e) strong-beat chord-membership gate -- the expected
    # do-not-fix death that bridges to the suspension work -- from the
    # (f) inversion / (g) stretto legality checks. Replicates
    # _evaluate_candidate's (e) block exactly; the f/g remainder is read
    # off _evaluate_candidate returning None.
    from fractions import Fraction as _Fr
    from subject_generator.rhythm_enum import classify_beats
    from subject_generator.zones import chord_at_onset
    from subject_generator.sg_constants import CHORD_TONES
    pattern: list = list(seed_obj.durations)
    strong_indices, _weak = classify_beats(
        durations=pattern, zone_onset=_Fr(0), metre=brief.metre,
    )
    for k in strong_indices:
        onset = sum(pattern[:k], _Fr(0))
        active = chord_at_onset(
            onset=onset, harmonic_slots=harmonic_slots, brief=brief,
        )
        if deg[k] not in CHORD_TONES[active]:
            return "chord_membership_e"
    candidate = _evaluate_candidate(
        degrees=deg, pitch_levels=pl, brief=brief,
        harmonic_slots=harmonic_slots, pattern=pattern,
        span_limit=span_limit,
    )
    if candidate is None:
        return "inversion_or_stretto_fg"
    return None


def probe(brief_path: Path, seed: int) -> dict:
    """Compose one (brief, seed) under the current env tunables and return
    the per-gesture funnel. Reads gesture_pool_bias from the env-overridden
    sg_constants."""
    from brief.brief_resolver import resolve
    from driver import compose
    from subject_generator.generate import generate
    from subject_generator.gestures import gesture_seeds, load_head_gestures
    from subject_generator.kopfmotiv import search_kopfmotiv
    from subject_generator.layer1_harmony import build_harmonic_skeleton
    from subject_generator.metre import bar_length
    from subject_generator.rhythm_enum import enumerate_km_rhythm_patterns
    from subject_generator.sg_constants import (
        GESTURE_POOL_BIAS,
        KOPFMOTIV_SPAN_FUGUE,
        KOPFMOTIV_SPAN_INV,
        SEED_COUNT,
    )

    with brief_path.open(encoding="utf-8") as fh:
        brief_dict: dict = yaml.safe_load(fh)
    brief_dict["seed"] = seed
    brief = resolve(
        genres_dir=_ROOT / "data" / "genres",
        affects_dir=_ROOT / "data" / "rhetoric" / "affects",
        brief=brief_dict,
    )
    bias: float = GESTURE_POOL_BIAS
    all_names: list[str] = sorted(load_head_gestures())

    # Per-gesture local accumulator (L022: local, returned, never shared).
    funnel: dict[str, dict] = {
        name: {s: False for s in STAGES} | {"first_death": None}
        for name in all_names
    }

    # --- Stages 1-3: deterministic replay of the real attempt-0 prefix. ---
    bl: Fraction = bar_length(metre=brief.metre)
    base_rng: random.Random = random.Random(brief.seed)
    derived: list[int] = [base_rng.randint(0, 2**31 - 1) for _ in range(SEED_COUNT)]
    rng: random.Random = random.Random(derived[0])
    length_bars: int = brief.subject_length_bars
    total_dur: Fraction = bl * length_bars
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief, length_bars=length_bars, rng=rng,
    )
    km_patterns = enumerate_km_rhythm_patterns(
        total_dur=total_dur, length_bars=length_bars, bl=bl,
        rhythmic_archetype=brief.rhythmic_archetype,
    )
    span_limit: int = (
        KOPFMOTIV_SPAN_FUGUE if brief.stretto == "required"
        else KOPFMOTIV_SPAN_INV
    )
    seeds_for_search = None
    if bias != 0:
        seeds_for_search = gesture_seeds(
            brief=brief, total_dur=total_dur, length_bars=length_bars,
            bl=bl, rng=rng,
        )
        for so in seeds_for_search:
            funnel[so.name]["instantiated"] = True
            gate = _first_death_gate(
                seed_obj=so, brief=brief, harmonic_slots=harmonic_slots,
                span_limit=span_limit,
            )
            if gate is None:
                funnel[so.name]["admitted"] = True
            elif funnel[so.name]["first_death"] is None:
                funnel[so.name]["first_death"] = gate
        pool = search_kopfmotiv(
            brief=brief, harmonic_slots=harmonic_slots,
            rhythm_patterns=km_patterns, rng=rng,
            gesture_seeds=seeds_for_search, gesture_bias=bias,
        )
        for c in pool:
            if c.gesture is not None:
                funnel[c.gesture]["reached_pool"] = True

    # --- Stages 4-5: the real selection. generate() returns the first
    # fully-completing pair (CS solved, invertible, D013 walk), so a
    # non-None pair.gesture means that gesture both was selected and
    # completed its pair. ---
    pair = generate(brief=brief)
    selected: str | None = pair.gesture
    if selected is not None:
        funnel[selected]["selected"] = True
        funnel[selected]["pair_completed"] = True

    # --- Stage 6: the real render. Only the selected gesture reaches it. ---
    render_errors: int | None = None
    if selected is not None:
        out = SWEEP_DIR / "render" / f"{brief_path.stem}_{seed}"
        result = compose(
            brief_dict=dict(brief_dict), output_dir=out, trace=False,
        )
        render_errors = sum(1 for f in result.faults if f.severity == "error")
        funnel[selected]["rendered_faultless"] = render_errors == 0

    return {
        "seed": seed,
        "brief": brief_path.name,
        "bias": bias,
        "selected": selected,
        "render_errors": render_errors,
        "funnel": funnel,
    }


def _write_override(bias: float) -> Path:
    live: Path = _ROOT / "data" / "rules" / "sg_tunables.yaml"
    with live.open(encoding="utf-8") as fh:
        doc: dict = yaml.safe_load(fh)
    doc["gesture_pool_bias"] = bias
    tag: str = f"b{str(bias).replace('.', '_')}"
    out: Path = SWEEP_DIR / f"tunables_{tag}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(doc, fh, sort_keys=False)
    return out


def _furthest(stage_flags: dict) -> str:
    """The last stage reached (or 'none' if not even instantiated)."""
    reached: str = "none"
    for s in STAGES:
        if stage_flags.get(s):
            reached = s
    return reached


def _stage_rank(stage: str) -> int:
    """Order index of a stage; 'none' ranks below every real stage."""
    return STAGES.index(stage) if stage in STAGES else -1


def orchestrate(
    briefs_and_seeds: tuple[tuple[str, int], ...],
    report_path: Path,
) -> int:
    # combo_rows[bias] -> list of per-seed probe dicts
    combo_rows: dict[float, list[dict]] = {}
    for bias in BIAS_LEVELS:
        override: Path = _write_override(bias=bias)
        env: dict = dict(os.environ)
        env["SERENDA_SG_TUNABLES"] = str(override)
        rows: list[dict] = []
        for brief_rel, seed in briefs_and_seeds:
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()),
                 "--probe", str(_ROOT / brief_rel), "--seed", str(seed)],
                capture_output=True, text=True, env=env,
                cwd=str(_ROOT), timeout=1800,
            )
            if proc.returncode != 0:
                tail: str = (
                    proc.stderr.strip().splitlines()[-1]
                    if proc.stderr.strip() else "no stderr"
                )
                rows.append({"seed": seed, "ok": False, "error": tail})
                print(f"b={bias} seed={seed:<5} FAILED: {tail}")
                continue
            r: dict = json.loads(proc.stdout.strip().splitlines()[-1])
            r["ok"] = True
            rows.append(r)
            print(
                f"b={bias} seed={seed:<5} "
                f"selected={r['selected'] or '-':<22} "
                f"errors={r['render_errors']}"
            )
        combo_rows[bias] = rows
    _write_report(combo_rows=combo_rows, report_path=report_path)
    print(f"report: {report_path}")
    return 0


def _write_report(combo_rows: dict[float, list[dict]], report_path: Path) -> None:
    from subject_generator.gestures import load_head_gestures
    all_names: list[str] = sorted(load_head_gestures())

    lines: list[str] = [
        "# Gesture survival-funnel sweep (#0027, affect-owned admission)",
        "",
        "Generated by tools/gesture_sweep.py. Per-gesture survival through",
        "the whole pipeline, one block per gesture_pool_bias. Cells are",
        "counts over the five batch seeds (n/5) reaching each stage.",
        "Stages: instantiated (metre-compatible seed) -> admitted (the",
        "affect's allow-list lists it AND it clears the e/f/g chord/",
        "inversion/stretto legality block) -> reached_pool (in the",
        "rng-shuffled selectable pool) -> selected (won the continuation",
        "race, GeneratedSubjectPair.gesture) -> pair_completed (CS solved,",
        "invertible, D013 walk) -> rendered_faultless (whole piece, 0 hard",
        "faults). All data is real (replayed admission functions + real",
        "pair tag + real driver faults), not log parsing (D003). 'dies at'",
        "is the furthest stage reached; for an admission death the first",
        "failing gate is shown (not_allowed = the affect does not list it;",
        "chord_membership_e = the strong-beat chord wall, the expected",
        "do-not-fix death bridging to the suspension work).",
        "",
        "Committed default is gesture_pool_bias 0.5. The bias-0 block is the",
        "byte-identical v8 reference (no gestures instantiated there).",
        "",
    ]
    hdr: str = (
        "| gesture | inst | admitted | pool | selected | completed "
        "| rendered | dies at |"
    )
    sep: str = "|---|---|---|---|---|---|---|---|"
    for bias in BIAS_LEVELS:
        if bias not in combo_rows:
            continue
        rows = combo_rows[bias]
        ok_rows = [r for r in rows if r.get("ok")]
        lines.append(f"## bias={bias}")
        lines.append("")
        if not ok_rows:
            errs = "; ".join(
                f"seed {r['seed']}: {r.get('error', '?')}" for r in rows
            )
            lines.append(f"All probes failed: {errs}")
            lines.append("")
            continue
        n: int = len(ok_rows)
        lines.append(hdr)
        lines.append(sep)
        for name in all_names:
            counts: dict[str, int] = {s: 0 for s in STAGES}
            deaths: dict[str, int] = {}
            furthest_any: str = "none"
            for r in ok_rows:
                f = r["funnel"][name]
                for s in STAGES:
                    if f.get(s):
                        counts[s] += 1
                fr = _furthest(f)
                if _stage_rank(fr) > _stage_rank(furthest_any):
                    furthest_any = fr
                fd = f.get("first_death")
                if fd:
                    deaths[fd] = deaths.get(fd, 0) + 1
            if counts["instantiated"] == 0:
                continue  # never instantiated in this combo (length/metre)
            dies: str = furthest_any
            if deaths and not counts["reached_pool"]:
                top_gate = sorted(deaths.items(), key=lambda t: (-t[1], t[0]))[0][0]
                dies = f"{furthest_any} ({top_gate})"
            lines.append(
                f"| {name} | {counts['instantiated']}/{n} "
                f"| {counts['admitted']}/{n} "
                f"| {counts['reached_pool']}/{n} "
                f"| {counts['selected']}/{n} "
                f"| {counts['pair_completed']}/{n} "
                f"| {counts['rendered_faultless']}/{n} | {dies} |"
            )
        lines.append("")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Gesture survival-funnel sweep")
    parser.add_argument("--probe", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--brief", type=str, default=None,
        help="Repo-relative brief to sweep over the five batch seeds "
        "(e.g. briefs/full.yaml). Default: the committed #0027 brief set.",
    )
    parser.add_argument(
        "--out", type=Path, default=None,
        help="Report output path. Default: workflow/gesture_sweep.md. "
        "Use a separate path with --brief to avoid clobbering the "
        "committed #0027 report.",
    )
    args = parser.parse_args()
    if args.probe is not None:
        assert args.seed is not None, "--probe requires --seed"
        print(json.dumps(probe(brief_path=args.probe, seed=args.seed)))
        return 0

    if args.brief is None:
        briefs_and_seeds = BRIEFS_AND_SEEDS
    else:
        brief_abs = _ROOT / args.brief
        assert brief_abs.exists(), (
            f"--brief {args.brief!r} not found at {brief_abs}; pass a "
            f"repo-relative path such as briefs/full.yaml"
        )
        briefs_and_seeds = tuple((args.brief, s) for s in BATCH_SEEDS)
    assert not (args.brief is not None and args.out is None), (
        "refusing to overwrite the committed report at "
        f"{REPORT_PATH} with a non-default brief; pass --out "
        "(e.g. --out workflow/gesture_sweep_full.md)"
    )
    if args.out is None:
        report_path = REPORT_PATH
    elif args.out.is_absolute():
        report_path = args.out
    else:
        report_path = _ROOT / args.out
    return orchestrate(
        briefs_and_seeds=briefs_and_seeds, report_path=report_path,
    )


if __name__ == "__main__":
    sys.exit(main())
