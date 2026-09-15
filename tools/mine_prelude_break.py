# lawcheck: M008 analysis tool -- one flat list of single-purpose measurement functions per statistic
"""Mine the BREAK GRAMMAR of a Bach prelude slice (prelude_break_plan.md S5.2, step 0).

    python tools/mine_prelude_break.py --db <canonical.db> --slice motion_preludes

Per piece: the two-voice CONTRACT (opening window), the per-bar busy share, the harmonic
CLOCK (tHarmony rows per bar), the far-point key area, the 4-bar windows and the break EVENTS
with their crest window (`src/analysis/form/break_*`). Pooled rates are written beside the
per-piece rows, for the whole slice and -- when the slice carries non-motion members (English
Suite, lute, partita preludes) -- for the motion-only subset too.

A010: argv parsed by hand out here. `--db` and `--slice` are REQUIRED (L021); the out path is
DERIVED from `analysis.io.paths.mined_dir`. Movements the reader or Tier 2 cannot serve are
COUNTED and skipped, never silently dropped.
"""
import sqlite3
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.features.feature_calc import bass_step_profile                    # noqa: E402
from analysis.form.break_contract import (                                       # noqa: E402
    bass_running_share, busy_shares, contract, overdispersion,
)
from analysis.form.break_events import classify                                  # noqa: E402
from analysis.form.break_grammar_report import OUT_NAME, render                  # noqa: E402
from analysis.form.break_windows import WindowNumbers, piece_windows             # noqa: E402
from analysis.form.form_windows import bar_length, rebar                         # noqa: E402
from analysis.harmony.journey_mine import parse_key                              # noqa: E402
from analysis.io.canonical_reader import load_movement                           # noqa: E402
from analysis.io.corpus_provenance import (                                      # noqa: E402
    require_current_interpret, stamp_of, to_json,
)
from analysis.io.corpus_reader import Row, voices                                # noqa: E402
from analysis.io.mined_slice import slice_movements                              # noqa: E402
from analysis.io.paths import mined_dir                                          # noqa: E402
from analysis.piece.piece_recurrence import bar_streams                          # noqa: E402
from common.constants import PITCH_CLASS_NAMES_MIXED                             # noqa: E402
from planner.climax_placement import fifths_distance                             # noqa: E402

# tHarmony rows per bar at or under which the harmonic clock is the BAR (one chord a bar is
# 1.0; 850 turns 1.2); above it the chord moves inside the bar (860/865 2.5, 856 5.5).
HALF_BAR_CLOCK_ABOVE: float = 1.5
# Members of the all-preludes slice that are not motion preludes: the lute works by BWV number,
# and any prelude whose WORK is a suite/partita/sonata (English Suites carry an empty work_genre
# and a "Suites" work title). Flagged, never dropped: both populations are reported.
_LUTE_NUMBERS: frozenset[str] = frozenset({"995", "996", "997", "998", "999", "1006"})
_NON_MOTION_WORK_GENRES: frozenset[str] = frozenset({"suite", "partita", "sonata"})
_WORK_SQL = "SELECT catalog_number, work_title, work_genre FROM vMovement WHERE ID = ?"


def _flag(argv: list[str], name: str) -> str:
    """The value after `--name`, or throw (L021)."""
    assert name in argv, (
        f"missing required argument {name}; usage: "
        f"python tools/mine_prelude_break.py --db <canonical.db> --slice <name>")
    idx: int = argv.index(name)
    assert idx + 1 < len(argv), f"{name} needs a value"
    return argv[idx + 1]


def _pctl(values: list[float], q: float) -> float:
    """Nearest-rank quantile on the sorted sample -- a real member, no interpolation."""
    assert values, "percentile of an empty sample"
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))]


def _engine_key(key: str) -> str:
    """`"F# minor"` (Tier 2) -> `"F#m"` (the engine's key spelling)."""
    pc, mode = parse_key(key=key)
    return PITCH_CLASS_NAMES_MIXED[pc] + ("m" if mode == "minor" else "")


def _far_point(areas: list[tuple[int, int, str]]) -> dict | None:
    """The key area farthest from the first on the circle of fifths (ties -> latest), or None
    when no area leaves home -- climax_placement.climax_block's own rule."""
    home: str = _engine_key(areas[0][2])
    best: dict | None = None
    for lo, hi, key in areas:
        distance: int = fifths_distance(key=_engine_key(key), home=home)
        if distance > 0 and (best is None or distance >= best["distance"]):
            best = {"key": key, "lo": lo, "hi": hi, "distance": distance}
    return best


def _non_motion_flag(conn: sqlite3.Connection, movement: int) -> str:
    number, title, genre = conn.execute(_WORK_SQL, (movement,)).fetchone()
    if str(number) in _LUTE_NUMBERS:
        return "lute"
    if str(genre) in _NON_MOTION_WORK_GENRES or "Suite" in str(title):
        return str(genre) or "suite"
    return "motion"


def _outer_streams(rows: list[Row]) -> tuple[str, str]:
    """(upper, lower) stream names by piece-level mean pitch."""
    vs = voices(rows)
    assert len(vs) >= 2, "a one-stream movement has no outer pair"
    ranked = sorted(vs, key=lambda k: sum(r.midi for r in vs[k]) / len(vs[k]))
    return ranked[-1], ranked[0]


def _opening(rows: list[Row], first: WindowNumbers) -> dict:
    """The opening-window contract inputs: outer onsets, the bass's leap share, its running share."""
    win = [r for r in rows if first.lo <= r.bar <= first.hi]
    vs = voices(win)
    ranked = sorted(vs.values(), key=lambda v: sum(r.midi for r in v) / len(v))
    treble, bass = ranked[-1], ranked[0]
    return {"treble": first.treble, "bass": first.bass,
            "bass_leap": bass_step_profile(bass)["leap"],
            "bass_running": bass_running_share(treble=treble, bass=bass)}


def _piece(conn: sqlite3.Connection, movement: int, work: str) -> dict | tuple[str, str]:
    """One piece's row, or (work, reason) when it cannot be measured."""
    areas = conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement=? ORDER BY bar_lo",
        (movement,)).fetchall()
    if not areas:
        return (work, "no tKeyArea rows (metre refused)")
    piece = load_movement(conn, movement)
    bl: float = bar_length(piece.header)
    rows = rebar(piece.rows, bl)
    max_bar: int = max(r.bar for r in rows)
    windows = piece_windows(rows=rows, max_bar=max_bar)
    if windows[0].bass == 0:
        return (work, "single-stream opening window: no two-voice contract")
    n_harm: int = conn.execute(
        "SELECT COUNT(*) FROM tHarmony WHERE movement=?", (movement,)).fetchone()[0]
    upper, lower = _outer_streams(rows)
    opening = _opening(rows, windows[0])
    far = _far_point(areas)
    rows_per_bar: float = round(n_harm / max_bar, 2)
    return {
        "work": work, "movement": movement, "home": areas[0][2],
        "metre": f"{piece.header['timenum']}/{piece.header['timeden']}", "bars": max_bar,
        "voices": len(voices(rows)), "flag": _non_motion_flag(conn, movement),
        "contract": contract(opening=windows[0], bass_leap=opening["bass_leap"],
                             bass_running=opening["bass_running"]),
        "opening": opening,
        "busy": busy_shares(bars=bar_streams(rows, bl), upper=upper, lower=lower),
        "clock": {"rows_per_bar": rows_per_bar,
                  "class": "half_bar" if rows_per_bar > HALF_BAR_CLOCK_ABOVE else "bar"},
        "far": far, "windows": windows,
        "events": classify(windows=windows, far=None if far is None else (far["lo"], far["hi"])),
    }


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the slice and measure every piece. The DB work is confined here."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    stamp = to_json(stamp_of(conn, str(db)))
    pieces: list[dict] = []
    skipped: list[tuple[str, str]] = []
    for movement in sorted(works):
        row = _piece(conn, movement, works[movement])
        (skipped if isinstance(row, tuple) else pieces).append(row)
    conn.close()
    assert pieces, f"no prelude in slice {slice_name!r} could be measured"
    return {"stamp": stamp, "pieces": pieces, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(works)}


def _rates(pieces: list[dict]) -> dict:
    """The pooled rates of one population."""
    classified = [p for p in pieces if p["events"] is not None]
    kinds = Counter(e.kind for p in classified for e in p["events"])
    with_event = [p for p in classified if p["events"]]
    at_far = sum(1 for p in with_event if any(e.at_far_point for e in p["events"]))
    crest: dict[str, list[float]] = {}
    for p in classified:
        for e in p["events"]:
            crest.setdefault(e.kind, []).append(round(((e.lo + e.hi) / 2) / p["bars"], 3))
    busy_rows = [(p["busy"], sum(p["busy"])) for p in pieces if sum(p["busy"]) > 0]
    pooled_n: int = sum(n for _b, n in busy_rows)
    lower_shares = [b[1] / n for b, n in busy_rows]
    return {
        "pieces": len(pieces), "too_short": len(pieces) - len(classified),
        "events_per_piece": Counter(len(p["events"]) for p in classified),
        "event_pieces": kinds, "flat": len(classified) - len(with_event),
        "with_event": len(with_event), "at_far_point": at_far,
        "crest_fraction": {k: {"p10": _pctl(v, 0.10), "median": statistics.median_low(v),
                               "p90": _pctl(v, 0.90), "n": len(v)} for k, v in crest.items()},
        "contract": Counter(p["contract"] for p in pieces),
        "clock": Counter(p["clock"]["class"] for p in pieces),
        "contract_x_clock": Counter(f"{p['contract']}/{p['clock']['class']}" for p in pieces),
        "busy": {
            "pooled": {k: sum(b[i] for b, _n in busy_rows) / pooled_n
                       for i, k in enumerate(("upper", "lower", "equal"))},
            "lower_p10": _pctl(lower_shares, 0.10),
            "lower_median": statistics.median_low(lower_shares),
            "lower_p90": _pctl(lower_shares, 0.90),
            "chi2_lower": overdispersion(pairs=[(b[1], n) for b, n in busy_rows]),
            "chi2_equal": overdispersion(pairs=[(b[2], n) for b, n in busy_rows]),
        },
    }


def _aggregate(pieces: list[dict]) -> dict:
    agg = {"all": _rates(pieces)}
    motion = [p for p in pieces if p["flag"] == "motion"]
    if len(motion) < len(pieces):
        agg["motion_only"] = _rates(motion)
    return agg


def _report(result: dict, agg: dict) -> None:
    for p in sorted(result["pieces"], key=lambda r: r["work"]):
        ev = "too_short" if p["events"] is None else (
            " ".join(f"{e.kind}@{e.lo}-{e.hi}{'*' if e.at_far_point else ''}" for e in p["events"])
            or "flat")
        far = "-" if p["far"] is None else f"{p['far']['key']} b{p['far']['lo']}-{p['far']['hi']}"
        print(f"  {p['work']:<9} {p['contract']:<24} clock {p['clock']['rows_per_bar']:<5} "
              f"far {far:<20} {ev}")
    for name, r in agg.items():
        print(f"{name}: {r['pieces']} pieces, events {dict(r['event_pieces'])}, flat {r['flat']}, "
              f"crest at far point {r['at_far_point']}/{r['with_event']}, contracts "
              f"{dict(r['contract'])}, clock {dict(r['clock'])}, busy X2/df lower "
              f"{r['busy']['chi2_lower']} equal {r['busy']['chi2_equal']}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(_flag(argv, "--db"))
    slice_name = _flag(argv, "--slice")
    result = mine(db=db, slice_name=slice_name)
    agg = _aggregate(result["pieces"])
    out = Path(mined_dir(slice_name)) / OUT_NAME
    out.write_text(render(result=result, agg=agg), encoding="utf-8")
    _report(result, agg)
    print(f"{out}: {len(result['pieces'])} preludes mined, {len(result['skipped'])} skipped "
          f"of {result['n_works']} in slice")
    for work, reason in result["skipped"]:
        print(f"  SKIPPED {work}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
