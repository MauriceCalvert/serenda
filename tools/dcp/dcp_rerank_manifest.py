"""Re-rank a committed DCP frame's manifest through the FIXED rules, WITHOUT re-solving.

Read-then-report only (stage B step 8): read a frame's subject_prizes.yaml, rebuild every
row to a pair (pair_from_survivor) and re-gate it (evaluate_pair), then rank the survivors
with the current keep-best dedup + order-independent tiebreak, and print a diff -- how many
rows re-evaluate clean vs are LOST to a current gate the sweep predated (e.g. the per-bar CS
motion floor), and the prize count before vs after. It writes NO manifest: promoting a
re-ranked manifest is a separate operator decision. A committed frame is the LIBRARY, so its rows
are re-gated under R1's countersubject re-strike cap (LIBRARY_LINE_RESTRIKE_MAX, operator ruling
2026-09-29): a row whose countersubject re-strikes more is reported LOST. The re-rank is the library order,
SUBJECT QUALITY FIRST (subject_dcp_result_rank / subject_dcp_quality_order); the report also lists every row whose
stored `faults` a live recount of its subject line no longer gives (subject_faults.stored_fault_disagreements) --
every row of a manifest written before rows stored their faults, none of a current one.

The recovery caveat: the manifest holds only the rows that SURVIVED the sweep's (buggy)
dedup -- the discarded pairs are gone, so a re-rank fixes ORDER and LABELS but cannot recover
a better pair the old dedup-before-sort threw away. Only a re-sweep recovers those.

Usage (from the repo root, with the checkout's .venv python):
    .venv/Scripts/python tools/dcp/dcp_rerank_manifest.py data/counterpoint/subjects/4-4_1bar_bar_2v
"""
import sys
import argparse
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

# Cap BLAS threading before the engine loads (as the sibling DCP tools do): evaluate_pair
# drags the checker/certifier, and an uncapped OpenBLAS pool degrades under memory pressure.
cap_blas_threads()

_ROOT: Path = Path(__file__).resolve().parents[2]

import yaml

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_result_rank import rank_results
from subject_generator.subject_dcp_search import DcpSubjectResult, evaluate_pair
from subject_generator.subject_faults import stored_fault_disagreements


def _load_rows(manifest: dict) -> list[dict]:
    """Every distinct survivor row in the manifest: the `subjects:` span (the capped ranked
    top) UNIONED with the full `prizes:` span, deduped by SUBJECT identity (mode + degree
    contour + rhythm + pitch levels), the same identity the rank dedups on."""
    seen: set[tuple] = set()
    rows: list[dict] = []
    for r in (manifest.get("subjects") or []) + (manifest.get("prizes") or []):
        identity: tuple = (
            r["home_mode"], tuple(r["subject_degrees"]),
            tuple(r["subject_durations"]), tuple(r["subject_pitch_levels"]),
        )
        if identity in seen:
            continue
        seen.add(identity)
        rows.append(r)
    return rows


def _reevaluate(
    *, rows: list[dict], frame: dict,
) -> tuple[list[DcpSubjectResult], list[dict]]:
    """Rebuild each row to its pair and re-gate it with the CURRENT evaluate_pair. Returns
    (clean results stamped with the row's own unit/ordinal, rows LOST to a current gate)."""
    import dataclasses
    clean: list[DcpSubjectResult] = []
    lost: list[dict] = []
    for ordinal, row in enumerate(rows):
        pair, brief = pair_from_survivor(row, frame)
        # A committed frame is the LIBRARY: its countersubjects are re-gated under R1's cap.
        result = evaluate_pair(pair=pair, brief=brief, seed=int(row["seed"]), restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
        if result is None:
            lost.append(row)
            continue
        unit: tuple[str, int, int] = (
            str(row["home_mode"]), int(row["subject_degrees"][0]), int(row["seed"]))
        clean.append(dataclasses.replace(result, unit=unit, ordinal=ordinal))
    return clean, lost


def _report(*, frame_dir: Path, rows: list[dict], clean: list[DcpSubjectResult],
            lost: list[dict], ranked: list[DcpSubjectResult]) -> None:
    """Print the diff: rows read, rows lost to a current gate, prizes before vs after, and every row whose
    stored `faults` a live recount of its subject line does not give (subject_faults)."""
    prizes_before: int = sum(
        1 for r in rows if 10 in (r.get("invertible_at") or [])
        and 12 in (r.get("invertible_at") or []) and r.get("stretto_offsets")
        and r.get("inversion_stretto_offsets"))
    prizes_after: int = sum(1 for r in ranked if r.is_prize)
    # L016 sanctioned: a read-then-report CLI's deliberate stdout report.
    print(f"rerank report for {frame_dir}")
    print(f"  rows read (deduped):     {len(rows)}")
    print(f"  re-evaluate clean:       {len(clean)}")
    print(f"  LOST to a current gate:  {len(lost)}  "
          f"(seeds {sorted({int(r['seed']) for r in lost})[:20]}{' ...' if len(lost) > 20 else ''})")
    print(f"  prizes before (labels):  {prizes_before}")
    print(f"  prizes after (re-gated): {prizes_after}")
    disagreements: list[str] = stored_fault_disagreements(rows=rows)
    print(f"  stored-vs-live FAULT disagreements: {len(disagreements)}", *disagreements, sep="\n    ")
    print("  top 10 after re-rank (home_mode, degrees):")
    for r in ranked[:10]:
        print(f"    {'prize' if r.is_prize else 'sub  '} "
              f"{r.brief.mode:5s} {list(r.pair.subject_degrees)}")


def _recertify_report(*, frame_dir: Path, rows: list[dict], frame: dict) -> None:
    """Re-realise every row WITH its chromatic alterations (stage C) and report how many rows'
    invertibility labels and self-stretto viability FLIP versus the manifest's recorded values.
    Only a row carrying an alteration can move, so a frame with no alteration (the majors, the
    1-bar frames) must report ZERO -- if a 1-bar row moves, the alteration handling is wrong."""
    from counterpoint.certify import invertibility_profile
    from subject_generator.subject_dcp_stretto_rank import subject_stretto_richness
    with_alt: int = sum(
        1 for r in rows if r.get("subject_alteration") or r.get("cs_alteration"))
    cert_flips: list[int] = []
    stretto_flips: list[int] = []
    for row in rows:
        pair, _ = pair_from_survivor(row, frame)
        new_inv: list[int] = sorted(invertibility_profile(pair).distances)
        old_inv: list[int] = sorted(int(x) for x in (row.get("invertible_at") or []))
        if new_inv != old_inv:
            cert_flips.append(int(row["seed"]))
        new_stretto: bool = subject_stretto_richness(pair) > 0.0
        if new_stretto != bool(row.get("stretto_offsets")):
            stretto_flips.append(int(row["seed"]))
    # L016 sanctioned: a read-then-report CLI's deliberate stdout report.
    print(f"recertify report for {frame_dir}")
    print(f"  rows read (deduped):        {len(rows)}")
    print(f"  rows carrying an alteration:{with_alt:5d}")
    print(f"  invertibility label FLIPS:  {len(cert_flips):5d}")
    print(f"  self-stretto viability FLIPS:{len(stretto_flips):4d}")
    if with_alt == 0:
        assert not cert_flips and not stretto_flips, (
            f"a frame with NO alteration must not move under recertify, but "
            f"{len(cert_flips)} cert + {len(stretto_flips)} stretto rows flipped -- the "
            f"alteration handling perturbs the natural-spelling path (stage C hard stop)")
        print("  -> no alteration on any row; nothing moved (as predicted for a 1-bar frame).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Re-rank a committed DCP frame's manifest (read-then-report, no re-solve)")
    parser.add_argument("frame_dir", type=Path,
                        help="A committed frame dir holding subject_prizes.yaml, e.g. "
                             "data/counterpoint/subjects/4-4_1bar_bar_2v")
    parser.add_argument("--recertify", action="store_true",
                        help="Re-realise every row WITH its chromatic alterations (stage C) and "
                             "report invertibility/stretto label flips vs the manifest, instead "
                             "of the plain rank diff")
    args = parser.parse_args()
    manifest_path: Path = args.frame_dir / PRIZES_MANIFEST
    assert manifest_path.is_file(), (
        f"no {PRIZES_MANIFEST} in {args.frame_dir} -- pass a committed frame directory")
    manifest: dict = yaml.load(manifest_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert "frame" in manifest, f"{manifest_path} has no `frame:` header -- not a renderable manifest"
    rows: list[dict] = _load_rows(manifest)
    if args.recertify:
        _recertify_report(frame_dir=args.frame_dir, rows=rows, frame=manifest["frame"])
        return
    clean, lost = _reevaluate(rows=rows, frame=manifest["frame"])
    ranked: list[DcpSubjectResult] = rank_results(results=clean)
    _report(frame_dir=args.frame_dir, rows=rows, clean=clean, lost=lost, ranked=ranked)


if __name__ == "__main__":
    main()
