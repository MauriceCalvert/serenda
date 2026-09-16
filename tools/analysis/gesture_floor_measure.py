# lawcheck: M008 a measurement report -- one function per table; cut at a statement count it would scatter the measurements away from the report they build
"""Reproduce the gesture floor's measurements (`docs/Tier3_Design/gesture_floor.md`).

    .venv\\Scripts\\python.exe tools\\analysis\\gesture_floor_measure.py --corpus <main checkout>\\corpus
        --against telemann,handel,pachelbel,vivaldi,rameau [--size 20] [--draws 200]

Two parts, both read-only over the corpus DBs.

PART A re-validates the RULER on canonical.db: for each feature group of the 29-d vector (tonal,
rhythm, sequence, coordination, all), Bach against each of the first three roster composers, real
and contour-scrambled (distance, permutation p, leave-one-out accuracy), and Bach's self-null.

PART B measures the floor's decision rules on sets whose answer is known: random Bach sets and
Bach's catalogued genres (both LEFT OUT of the Bach they are judged against), other composers'
sets (left out of their own region), and two orderless controls built from Bach's own notes --
contour-scrambled, and NOODLED: each voice keeps its slots, durations and every bar's pitch
content, re-ordered into a run (up in odd bars, down in even), which is Bach's rhythm, register
and harmony with the contour of a scale exercise. Every proxy reports four rules:

  NEAREST  Bach's region is the nearest composer region (the floor's first condition, alone)
  R2       the centre shift is within the largest of the random Bach sets' (Bach "from himself"
           in the random-split sense)
  INSIDE   the centre shift is within Bach's farthest catalogued genre (the floor's second)
  FLOOR    NEAREST and INSIDE
"""
import argparse
import random
import sys
from dataclasses import dataclass
from statistics import mean

from analysis.gesture.gesture_features import feature_vector
from analysis.gesture.gesture_figures import FEATURES
from analysis.gesture.gesture_floor import BACH, FloorVerdict, genre_shifts, judge
from analysis.gesture.gesture_regions import load_region, piece_tonics, region_by_unit
from analysis.gesture.gesture_ruler import corpus_db, null_split
from analysis.gesture.gesture_signed_region import signed_region_by_unit, signed_rows
from analysis.gesture.gesture_stats import Region, separate
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.movement_genre import movement_genres

_SEED: int = 1729
_GROUPS: dict[str, tuple[int, ...]] = {
    "tonal": tuple(j for j, f in enumerate(FEATURES) if f[1:3] == "T_"),
    "rhythm": tuple(j for j, f in enumerate(FEATURES) if f[1:3] == "R_"),
    "sequence": tuple(FEATURES.index(f) for f in ("mSeq", "bSeq")),
    "coordination": tuple(FEATURES.index(f) for f in ("sync", "gap", "mb")),
    "all": tuple(range(len(FEATURES))),
}
_BATTERY_COMPOSERS: int = 3


@dataclass(frozen=True)
class World:
    """Every region the measurements read, loaded once."""
    bach_raw: dict[int, list[float]]
    bach_signed: dict[int, list[float]]
    bach_scrambled: dict[int, list[float]]
    bach_noodled: dict[int, list[float]]
    genres: dict[int, str]
    composers: dict[str, dict[int, list[float]]]


def _write(line: str) -> None:
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def _noodle(*, rows: list[Row]) -> list[Row]:
    """Each (voice, bar)'s pitches re-assigned to its own slots as a run: up in odd bars, down
    in even. Slots, durations, register and the bar's pitch content are Bach's; contour is not."""
    by_bar: dict[tuple[str, int], list[Row]] = {}
    for row in rows:
        by_bar.setdefault((row.track, row.bar), []).append(row)
    out: list[Row] = []
    for (track, bar), bar_rows in by_bar.items():
        bar_rows.sort(key=lambda r: (r.offset, -r.midi))
        pitches = sorted((r.midi for r in bar_rows), reverse=bar % 2 == 0)  # lawcheck: L028 the noodle CONTROL alternates its run by bar parity by definition; a measurement fixture, never a musical decision
        out.extend(Row(offset=r.offset, midi=p, duration=r.duration, track=track, bar=r.bar,
                       beat=r.beat, pitch="") for r, p in zip(bar_rows, pitches))
    return out


def _noodled_region(*, db_path: str, movements: tuple[int, ...]) -> dict[int, list[float]]:
    conn = open_ro(db_path=db_path)
    tonics = piece_tonics(conn=conn, movements=movements)
    out: dict[int, list[float]] = {}
    for movement in movements:
        rows, _refused = signed_rows(conn=conn, movement=movement)
        vector = feature_vector(rows=_noodle(rows=rows), tonic=tonics[movement])
        if vector is not None:
            out[movement] = vector
    conn.close()
    return out


def _load(*, corpus: str, roster: list[str]) -> World:
    canonical = corpus_db(corpus_dir=corpus, composer="canonical")
    bach_raw = region_by_unit(db_path=canonical)
    units = tuple(bach_raw)
    bach_signed, _refusals = signed_region_by_unit(db_path=canonical, movements=units)
    scrambled, _ = signed_region_by_unit(db_path=canonical, movements=units,
                                         rng=random.Random(_SEED))
    conn = open_ro(db_path=canonical)
    genres = movement_genres(conn=conn, movements=units)
    conn.close()
    composers = {name: region_by_unit(db_path=corpus_db(corpus_dir=corpus, composer=name))
                 for name in roster}
    return World(bach_raw=bach_raw, bach_signed=bach_signed, bach_scrambled=scrambled,
                 bach_noodled=_noodled_region(db_path=canonical, movements=units), genres=genres,
                 composers=composers)


def _sub(*, region: Region, group: tuple[int, ...]) -> Region:
    return [[row[j] for j in group] for row in region]


def part_a(*, corpus: str, roster: list[str]) -> None:
    """The ruler battery on canonical.db, per feature group, real and contour-scrambled."""
    canonical = corpus_db(corpus_dir=corpus, composer="canonical")
    bach = load_region(db_path=canonical)
    bach_scr = load_region(db_path=canonical, rng=random.Random(_SEED))
    _write(f"PART A  ruler battery on canonical.db ({len(bach)} two-voice movements)")
    for name in roster[:_BATTERY_COMPOSERS]:
        other = load_region(db_path=corpus_db(corpus_dir=corpus, composer=name))
        other_scr = load_region(db_path=corpus_db(corpus_dir=corpus, composer=name),
                                rng=random.Random(_SEED))
        _write(f"  bach vs {name} ({len(other)})    real: dist p LOO  | scrambled: dist p LOO")
        for group_name, group in _GROUPS.items():
            d, p, acc = separate(a=_sub(region=bach, group=group), b=_sub(region=other, group=group),
                               rng=random.Random(_SEED))
            ds, ps, accs = separate(a=_sub(region=bach_scr, group=group), b=_sub(region=other_scr, group=group),
                                    rng=random.Random(_SEED))
            _write(f"    {group_name:13s} {d:5.2f} {p:.3f} {acc * 100:5.1f}%  | "
                   f"{ds:5.2f} {ps:.3f} {accs * 100:5.1f}%")
    null_mean, null_max = null_split(region_rows=bach, rng=random.Random(_SEED))
    _write(f"  bach vs self (random halves): LOO mean {null_mean * 100:.1f}% max {null_max * 100:.1f}%")


def _leave_out(*, world: World, units: set[int]) -> tuple[Region, dict[int, list[float]]]:
    """Bach's raw region and signed map without `units`."""
    raw = [vector for unit, vector in world.bach_raw.items() if unit not in units]
    signed = {unit: vector for unit, vector in world.bach_signed.items() if unit not in units}
    return raw, signed


def _composers(*, world: World, without: str = "", units: set[int] | None = None) -> dict[str, Region]:
    return {name: [v for u, v in region.items() if not (name == without and units and u in units)]
            for name, region in world.composers.items()}


def _judge_bach_set(*, world: World, source: dict[int, list[float]], units: set[int]) -> FloorVerdict:
    raw, signed = _leave_out(world=world, units=units)
    return judge(sample=[source[u] for u in units], bach_raw=raw, bach_signed=signed,
                 genres=world.genres, composers=_composers(world=world))


def _line(*, label: str, verdicts: list[FloorVerdict], r2_max: float) -> str:
    n = len(verdicts)
    nearest = sum(v.ranked[0][0] == BACH for v in verdicts)
    r2 = sum(v.shift <= r2_max for v in verdicts)
    inside = sum(v.shift <= v.bound for v in verdicts)
    floor = sum(v.passed for v in verdicts)
    shifts = [v.shift for v in verdicts]
    return (f"  {label:34s} NEAREST {nearest:3d}/{n}  R2 {r2:3d}/{n}  INSIDE {inside:3d}/{n}  "
            f"FLOOR {floor:3d}/{n}   shift mean {mean(shifts):.2f} [{min(shifts):.2f}, {max(shifts):.2f}]")


def part_b(*, world: World, size: int, draws: int) -> None:
    """The four rules on sets whose answer is known."""
    rng = random.Random(_SEED)
    ids = sorted(world.bach_signed)
    picks = [set(rng.sample(ids, size)) for _ in range(draws)]
    bach_sets = [_judge_bach_set(world=world, source=world.bach_signed, units=pick) for pick in picks]
    r2_max = max(v.shift for v in bach_sets)
    full = genre_shifts(bach=world.bach_signed, genres=world.genres)
    _write(f"PART B  rules on known sets ({size} pieces, {draws} draws; R2 bound = the random Bach "
           f"sets' largest shift {r2_max:.2f}; INSIDE bound on all of Bach "
           f"{max(s for _g, _n, s in full):.2f})")
    _write(_line(label="Bach, random sets (left out)", verdicts=bach_sets, r2_max=r2_max))
    _write(_line(label="Bach scrambled (left out)", r2_max=r2_max, verdicts=[
        _judge_bach_set(world=world, source=world.bach_scrambled, units=pick) for pick in picks]))
    _write(_line(label="Bach noodled (left out)", r2_max=r2_max, verdicts=[
        _judge_bach_set(world=world, source=world.bach_noodled, units=pick) for pick in picks]))
    for name, region in world.composers.items():
        units = sorted(region)
        if len(units) - size < 10:
            continue
        verdicts = []
        for _ in range(draws):
            pick = set(rng.sample(units, size))
            verdicts.append(judge(sample=[region[u] for u in pick],
                                  bach_raw=list(world.bach_raw.values()),
                                  bach_signed=world.bach_signed, genres=world.genres,
                                  composers=_composers(world=world, without=name, units=pick)))
        _write(_line(label=f"{name} sets", verdicts=verdicts, r2_max=r2_max))
    _write("  Bach's catalogued genres, each left out of the Bach it is judged against:")
    for genre, count, all_shift in full:
        units = {u for u, g in world.genres.items() if g == genre and u in world.bach_signed}
        v = _judge_bach_set(world=world, source=world.bach_signed, units=units)
        margin = v.ranked[1][1] - v.ranked[0][1]
        _write(f"    {genre:10s} ({count:2d})  nearest {v.ranked[0][0]:9s} (+{margin:.2f})  "
               f"shift {v.shift:.2f}  bound without it {v.bound:.2f}  R2 {'pass' if v.shift <= r2_max else 'FAIL'}  "
               f"FLOOR {'pass' if v.passed else 'FAIL'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--corpus", required=True, help="the main checkout's corpus directory")
    ap.add_argument("--against", required=True, help="comma-separated legacy composer DB names")
    ap.add_argument("--size", type=int, default=20, help="pieces per measured set")
    ap.add_argument("--draws", type=int, default=200, help="random sets per proxy")
    ns = ap.parse_args()
    roster = [name.strip() for name in str(ns.against).split(",") if name.strip()]
    assert roster and not set(roster) & {BACH, "canonical"}, (
        f"--against names other composers, never bach or canonical: got {roster}")
    part_a(corpus=ns.corpus, roster=roster)
    part_b(world=_load(corpus=ns.corpus, roster=roster), size=ns.size, draws=ns.draws)


if __name__ == "__main__":
    main()
