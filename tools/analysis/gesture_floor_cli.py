"""CLI for the gesture FLOOR (`analysis.gesture.gesture_floor`): is a composed set inside Bach's region?

    .venv\\Scripts\\python.exe tools\\analysis\\gesture_floor_cli.py --corpus <main checkout>\\corpus
        --composed <a compose --out directory> --against telemann,handel,pachelbel,vivaldi,rameau

Exit 0 when the set PASSES and 1 when it FAILS: a gate's status, never a count. The report leads
with the verdict, then its evidence -- every region's distance, the set's centre shift against
Bach's genre bound and the genres that set it -- and the features that carry the set's distance
from Bach, largest first. That list is the diagnosis a FAIL needs (D003), not a target: the floor
is never a generation objective (operator ruling 2026-07-11).
"""
import argparse
import sys

from analysis.gesture.gesture_figures import FEATURES
from analysis.gesture.gesture_floor import BACH, FloorVerdict, judge
from analysis.gesture.gesture_note_set import note_set_vectors
from analysis.gesture.gesture_regions import load_region, region_by_unit
from analysis.gesture.gesture_ruler import corpus_db
from analysis.gesture.gesture_signed_region import signed_region_by_unit
from analysis.gesture.gesture_stats import Region, centroid, zscore
from analysis.io.corpus_reader import open_ro
from analysis.io.movement_genre import movement_genres

# bach.db is RETIRED and never analysed (CLAUDE.md); canonical.db IS Bach, the region judged
# against, so neither may stand in the roster of other composers.
_NOT_A_ROSTER_NAME: tuple[str, ...] = (BACH, "canonical")
_CARRIERS: int = 8


def _carriers(*, sample: Region, bach: Region) -> list[tuple[str, float]]:
    """The features whose centre difference (set minus Bach, pooled z) is largest."""
    a, b = zscore(regions=[sample, bach])
    ca, cb = centroid(region=a), centroid(region=b)
    diffs = [(FEATURES[j], ca[j] - cb[j]) for j in range(len(FEATURES))]
    return sorted(diffs, key=lambda fd: -abs(fd[1]))[:_CARRIERS]


def _report(*, verdict: FloorVerdict, composed: int, dropped: tuple[str, ...],
            refusals: int, carriers: list[tuple[str, float]]) -> str:
    """The human report: verdict first, then the evidence for each condition."""
    nearest = " | ".join(f"{name} {d:.2f}" for name, d in verdict.ranked)
    calibration = ", ".join(f"{g} ({n}) {s:.2f}" for g, n, s in verdict.genres)
    return "\n".join([
        f"GESTURE FLOOR: {'PASS' if verdict.passed else 'FAIL'}  ({composed} composed pieces; "
        f"dropped: {', '.join(dropped) or 'none'})",
        f"  NEAREST {'yes' if verdict.ranked[0][0] == BACH else 'NO '}  {nearest}",
        f"  INSIDE  {'yes' if verdict.shift <= verdict.bound else 'NO '}  centre shift "
        f"{verdict.shift:.2f} against Bach's farthest genre {verdict.bound:.2f}",
        f"          genres: {calibration}",
        f"          ornament groups the collapse left as notes: {refusals}",
        "  carriers (set minus Bach, pooled z): "
        + ", ".join(f"{name} {z:+.2f}" for name, z in carriers),
    ])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--corpus", required=True, help="the main checkout's corpus directory")
    ap.add_argument("--composed", required=True, help="a compose --out directory of .note/.brief")
    ap.add_argument("--against", required=True,
                    help="comma-separated legacy composer DB names, each with 10+ two-voice pieces")
    ns = ap.parse_args()
    roster = [name.strip() for name in str(ns.against).split(",") if name.strip()]
    assert roster and not set(roster) & set(_NOT_A_ROSTER_NAME), (
        f"--against must name other composers' DBs, never {list(_NOT_A_ROSTER_NAME)}: got {roster}")
    canonical = corpus_db(corpus_dir=ns.corpus, composer="canonical")
    bach_raw = region_by_unit(db_path=canonical)
    bach_signed, refusals = signed_region_by_unit(db_path=canonical, movements=tuple(bach_raw))
    conn = open_ro(db_path=canonical)
    genres = movement_genres(conn=conn, movements=tuple(bach_signed))
    conn.close()
    composers = {name: load_region(db_path=corpus_db(corpus_dir=ns.corpus, composer=name))
                 for name in roster}
    composed, dropped = note_set_vectors(directory=ns.composed)
    sample = list(composed.values())
    verdict = judge(sample=sample, bach_raw=list(bach_raw.values()), bach_signed=bach_signed,
                    genres=genres, composers=composers)
    sys.stdout.write(_report(verdict=verdict, composed=len(sample), dropped=dropped,
                             refusals=len(refusals),
                             carriers=_carriers(sample=sample, bach=list(bach_signed.values())))
                     + "\n")
    sys.exit(0 if verdict.passed else 1)


if __name__ == "__main__":
    main()
