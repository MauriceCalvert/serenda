"""How many DISTINCT materials does a committed DCP row give the episode planner?

    .venv/Scripts/python tools/research/probe_subject_zones.py data/counterpoint/subjects/4-4_1bar_bar_2v

An episode is a sequence of transposed repetitions of a PAIRED SKELETON cut from one of the
subject's four zones (`episode_planner_skeleton.extract_all_skeletons`), and which zones exist
is decided by `pair_export.subject_zones` on the row's own `kopfmotiv_notes`. A row whose spin
and close zones hold fewer than two notes each leaves `kopfmotiv` and its inversion as the only
sources, so EVERY episode of every piece drawn on that row spins the same head and differs from
its neighbours by transposition alone -- the whole developmental vocabulary is one object.

The probe reports that capability per row, because nothing else does: the condition is silent at
compose time and only readable, after the fact, by counting `L2e ... skeleton` trace lines.
`inverted_kopfmotiv` is the head again, so the DISTINCT MATERIALS column folds it into
`kopfmotiv` -- head / spin / close -- and 1 is the condemned case.

Read-then-report (#0496): it writes nothing and promotes nothing. The zone predicate is imported
from the planner, private included -- a probe that re-implemented it would measure a different
planner. Strata are reported apart because a genre pinned to the `grail` rung (the duetto) draws
from `prizes:` alone, and the two strata do not have the same zone profile.
"""
# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
import sys
import argparse
from collections import Counter
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

import yaml

from common.domain import GeneratedSubjectPair
from episode.episode_planner_zone import _zone_viable
from subject_generator.subject_dcp_render import pair_from_survivor

PRIZES_MANIFEST: str = "subject_prizes.yaml"
# extract_all_skeletons' own extraction order, so a printed set reads as the planner sees it.
ZONES: tuple[str, ...] = ("kopfmotiv", "fortspinnung", "kadenz", "inverted_kopfmotiv")
# The zone -> MATERIAL map: the inverted head is the head, read upside down, not a second object.
MATERIAL: dict[str, str] = {
    "kopfmotiv": "head", "inverted_kopfmotiv": "head",
    "fortspinnung": "spin", "kadenz": "close",
}
_STRATA: tuple[str, ...] = ("prizes", "subjects")


def viable_zones(pair: GeneratedSubjectPair) -> tuple[str, ...]:
    """The zones this pair can spin, in the planner's extraction order."""
    return tuple(z for z in ZONES if _zone_viable(pair=pair, source=z))


def distinct_materials(zones: tuple[str, ...]) -> int:
    """How many of head / spin / close the pair actually offers. 1 = one object, transposed."""
    return len({MATERIAL[z] for z in zones})


def _rows(manifest: dict, stratum: str) -> list[dict]:
    """One stratum's rows, deduped on `stem` (every manifest row is named, ruling 2026-09-15)."""
    seen: set[str] = set()
    out: list[dict] = []
    for row in (manifest.get(stratum) or []):
        assert "stem" in row, (
            f"a {stratum} row (seed {row.get('seed')}) carries no stem: the manifest predates "
            f"the naming ruling of 2026-09-15 and cannot be addressed row by row")
        if row["stem"] in seen:
            continue
        seen.add(row["stem"])
        out.append(row)
    return out


def _census(rows: list[dict], frame: dict) -> tuple[Counter, Counter, Counter, list[str]]:
    """(materials histogram, per-zone counts, zone-set counts, the one-material stems)."""
    materials: Counter = Counter()
    per_zone: Counter = Counter()
    sets: Counter = Counter()
    condemned: list[str] = []
    for row in rows:
        pair, _brief = pair_from_survivor(row, frame)
        zones: tuple[str, ...] = viable_zones(pair)
        n: int = distinct_materials(zones)
        materials[n] += 1
        sets["+".join(zones) or "NONE"] += 1
        for zone in zones:
            per_zone[zone] += 1
        if n <= 1:
            condemned.append(row["stem"])
    return materials, per_zone, sets, condemned


def _report(*, stratum: str, rows: list[dict], frame: dict) -> None:
    """One stratum's census, printed."""
    materials, per_zone, sets, condemned = _census(rows, frame)
    total: int = len(rows)
    one: int = materials[0] + materials[1]
    print(f"  {stratum:9} n={total:4d}   ONE MATERIAL {one:4d} ({one / total:.3f})")
    print(f"             distinct materials {dict(sorted(materials.items()))}")
    print(f"             per zone           {dict(per_zone)}")
    for names, count in sets.most_common():
        print(f"             {count:5d}  {names}")
    print(f"             one-material stems: {', '.join(condemned[:12]) or '(none)'}"
          + (" ..." if len(condemned) > 12 else ""))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Zone-capability census over a committed DCP frame (#0496)")
    parser.add_argument("frame_dir", type=Path, nargs="+",
                        help="committed frame dir(s) holding subject_prizes.yaml")
    args = parser.parse_args()
    for frame_dir in args.frame_dir:
        manifest_path: Path = frame_dir / PRIZES_MANIFEST
        assert manifest_path.is_file(), (
            f"no {PRIZES_MANIFEST} in {frame_dir} -- pass a committed frame directory")
        manifest: dict = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        print(f"\n=== {frame_dir.name}")
        for stratum in _STRATA:
            rows: list[dict] = _rows(manifest, stratum)
            if not rows:
                continue
            _report(stratum=stratum, rows=rows, frame=manifest["frame"])


if __name__ == "__main__":
    main()
