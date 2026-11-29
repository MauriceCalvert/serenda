# lawcheck: M008 analysis tool: one function per statistic, and both sides of the comparison must be computed by the same code or the numbers are not comparable
"""How much of a MINOR key area is dominant, and how often does its leading tone sound? (#0411)

    .venv/Scripts/python.exe tools/research/probe_station_dominant.py --db <canonical.db> \
        [--compose sinfonia:C:1002 sinfonia:Am:1000 ...]

Bob, blind, on sinfonia C/1002's D minor station: *"Drifting. Modal, unled."* Two causes were open:
the PLAN gives the station too few dominants, or the SURFACE does not sound the ones it plans. This
measures both on both sides with one instrument.

A minor KEY AREA is, in Bach, a `tKeyArea` row (the corpus's own reading) of >= 3 bars; in ours, a
maximal run of harmonic-grid slots with one minor `local_key`, the same length floor. A STATION is
an area whose key is not the movement's home key. Per area, read at the HALF-BAR (the grain our grid
plans at), each half-bar taking the chord that covers its first instant:

  * `dominant`   the chord contains the area's leading tone and is rooted on degree 5 or on the
                 leading tone -- `interpret_chords.function`'s own 'dominant' in Bach, the same
                 test on the slot's `chord_pcs` in ours. A half-bar Bach's analysis withholds (no
                 `tHarmony` row covers it) is left out of the denominator, never counted absent.
  * `lt_halves`  half-bars in which the leading tone is ATTACKED.
  * `lt_per_bar` leading-tone onsets per bar.

Ours also reports every DOMINANT RUN of the body -- adjacent grid slots whose chord's leading tone
(`theory.grid_harmony.leading_tone_pc`) is CHROMATIC in the slot's key and the same pitch class
throughout, one planned dominant -- and whether its leading tone sounds in it. Bach's side also
reports what sounds at the DOWNBEAT a minor dominant resolves onto (a `tHarmony` 'dominant' row
followed by the tonic, `tSlice`'s sounding set).

Mechanical only: it reports what sounds, never whether that is wanted.
"""
from __future__ import annotations

import argparse
import sqlite3
import statistics
from fractions import Fraction

from analysis.harmony.journey_mine import parse_key as parse_corpus_key
from analysis.io.mined_slice import slice_movements
from common.domain import HarmonicGrid
from driver import compose
from theory.grid_harmony import leading_tone_pc
from theory.harmony_scale import parse_key

_MIN_AREA_BARS: int = 3            # the finding's own floor for a key area (#0411 first pass)
_LT: int = 11                      # the leading tone, semitones above the tonic
_FIFTH: int = 7
_THIRD_MINOR: int = 3
_EPS: float = 1e-9


def _q(xs: list[float]) -> str:
    xs = sorted(xs)
    return (f"median {statistics.median(xs):.3f}  p10 {xs[len(xs) // 10]:.3f}  "
            f"p90 {xs[(9 * len(xs)) // 10]:.3f}  range {xs[0]:.3f}-{xs[-1]:.3f}")


def _report(label: str, rows: list[dict]) -> None:
    if not rows:
        print(f"  {label}: none")
        return
    dom, cov = sum(r["dom"] for r in rows), sum(r["cov"] for r in rows)
    lth, halves = sum(r["lt_halves"] for r in rows), sum(r["halves"] for r in rows)
    print(f"  {label}: {len(rows)} areas, {sum(r['bars'] for r in rows):g} bars")
    print(f"    dominant half-bars  {dom}/{cov} = {dom / cov:.3f}  per area "
          f"{_q([r['dom'] / r['cov'] for r in rows if r['cov']])}")
    print(f"    LT-attacked halves  {lth}/{halves} = {lth / halves:.3f}  per area "
          f"{_q([r['lt_halves'] / r['halves'] for r in rows])}")
    print(f"    LT onsets per bar   pooled {sum(r['lt'] for r in rows) / sum(r['bars'] for r in rows):.2f}"
          f"  per area {_q([r['lt'] / r['bars'] for r in rows])}")


# ---------------------------------------------------------------- the corpus side


def _bach_area(conn: sqlite3.Connection, movement: int, lo: float, hi: float, tonic: int,
               bar: float) -> dict:
    harm = list(conn.execute("SELECT onset, span, function FROM tHarmony WHERE movement=? "
                             "ORDER BY onset", (movement,)))
    half: float = bar / 2
    starts: list[float] = [lo + k * half for k in range(round((hi - lo) / half))]
    covering = [next((f for on, sp, f in harm if on - _EPS <= s < on + sp - _EPS), None)
                for s in starts]
    lts: list[float] = [off for (off, midi) in conn.execute(
        "SELECT Offset, midiNote FROM vNoteStrict WHERE movement=? AND junk_reason IS NULL "
        "AND Offset >= ? AND Offset < ?", (movement, lo - _EPS, hi - _EPS))
        if midi % 12 == (tonic + _LT) % 12]  # lawcheck: L028 pitch-class wrap
    return {"bars": (hi - lo) / bar, "halves": len(starts),
            "cov": sum(1 for f in covering if f is not None),
            "dom": sum(1 for f in covering if f == "dominant"),
            "lt": len(lts), "lt_halves": len({int((t - lo) // half) for t in lts})}


def bach_areas(conn: sqlite3.Connection, movements: dict[int, str]) -> list[dict]:
    """Every minor key area of >= 3 bars, measured, and tagged station or home."""
    out: list[dict] = []
    for movement in movements:
        num, den, home = conn.execute(
            "SELECT time_num, time_den, key FROM vMovement WHERE ID=?", (movement,)).fetchone()
        bar: float = num / den
        for bar_lo, bar_hi, key in conn.execute(
                "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement=? ORDER BY bar_lo",
                (movement,)):
            tonic, mode = parse_corpus_key(key=key)
            if mode != "minor" or bar_hi - bar_lo + 1 < _MIN_AREA_BARS:
                continue
            row = _bach_area(conn, movement, (bar_lo - 1) * bar, bar_hi * bar, tonic, bar)
            row["station"] = key != home
            out.append(row)
    return out


def bach_arrivals(conn: sqlite3.Connection, movements: dict[int, str]) -> None:
    """What sounds at the downbeat a minor-key dominant resolves onto."""
    n = complete = third = root_third = 0
    for movement in movements:
        num, den = conn.execute("SELECT time_num, time_den FROM vMovement WHERE ID=?",
                                (movement,)).fetchone()
        harm = list(conn.execute("SELECT onset, span, local_key, root_pc, function FROM tHarmony "
                                 "WHERE movement=? ORDER BY onset", (movement,)))
        for a, b in zip(harm, harm[1:]):
            tonic, mode = parse_corpus_key(key=b[2])
            on: float = b[0]
            if (mode != "minor" or b[3] != tonic or a[4] != "dominant" or a[2] != b[2]
                    or abs(a[0] + a[1] - on) > _EPS or abs(on / (num / den) - round(on / (num / den))) > _EPS):
                continue
            got = conn.execute("SELECT pitchset FROM tSlice WHERE movement=? AND offset <= ? "
                               "ORDER BY offset DESC LIMIT 1", (movement, on + _EPS)).fetchone()
            pcs = {int(x) for x in got[0].split(",")}
            triad = {tonic, (tonic + _THIRD_MINOR) % 12, (tonic + _FIFTH) % 12}  # lawcheck: L028 pitch-class wrap
            n += 1
            complete += triad <= pcs
            third += (tonic + _THIRD_MINOR) % 12 in pcs  # lawcheck: L028 pitch-class wrap
            root_third += {tonic, (tonic + _THIRD_MINOR) % 12} <= pcs  # lawcheck: L028 pitch-class wrap
    print(f"  V -> i on a DOWNBEAT in a minor local key: n={n}; COMPLETE triad {complete}/{n}, "
          f"root+third {root_third}/{n}, third {third}/{n}")


# ---------------------------------------------------------------- our side


def dominant_runs(grid: HarmonicGrid) -> list[tuple[Fraction, Fraction, int]]:
    """(start, end, leading-tone pc) of every maximal run of adjacent slots whose chord's leading
    tone is CHROMATIC in the slot's `local_key` (a natural its warrant raises) and is the same pitch
    class throughout. (The stated-dominant gate that first held this, #0411, was ear-refused and
    reverted; the measurement kept it.)"""
    runs: list[tuple[Fraction, Fraction, int]] = []
    for slot in grid.slots:
        lead = leading_tone_pc(slot=slot)
        if lead is None or (lead - 1) % 12 not in slot.raised_natural_pcs:  # lawcheck: L028 pitch-class wrap
            continue
        if runs and runs[-1][1] == slot.start and runs[-1][2] == lead:
            runs[-1] = (runs[-1][0], slot.end, lead)
        else:
            runs.append((slot.start, slot.end, lead))
    return runs


def _is_dominant(slot) -> bool:
    tonic, _mode = parse_key(key=slot.local_key)
    return (tonic + _LT) % 12 in slot.chord_pcs and slot.root_pc in (  # lawcheck: L028 pitch-class wrap
        (tonic + _FIFTH) % 12, (tonic + _LT) % 12)  # lawcheck: L028 pitch-class wrap


def ours(spec: str) -> list[dict]:
    """One composed piece: its minor areas measured, its dominant runs listed."""
    genre, key, seed = spec.split(":")
    result = compose({"genre": genre, "home_key": key, "seed": int(seed)}, trace=False,
                     humanise_profile=None)
    plan = result.plan
    bar: Fraction = plan.bar_length
    body_end: Fraction = plan.body_bars * bar
    notes = result.notes
    errors = sum(1 for f in result.faults if f.severity == "error")
    print(f"\n{spec}: {len(notes)} notes, {errors} error(s), body bars {plan.body_bars}")
    areas: list[list] = []
    for slot in plan.harmonic_grid.slots:
        if slot.start >= body_end:
            break
        if areas and areas[-1][0] == slot.local_key:
            areas[-1][2] = slot.end
        else:
            areas.append([slot.local_key, slot.start, slot.end])
    out: list[dict] = []
    for local_key, lo, hi in areas:
        tonic, mode = parse_key(key=local_key)
        if mode != "minor" or (hi - lo) / bar < _MIN_AREA_BARS:
            continue
        starts = [lo + k * bar / 2 for k in range(int((hi - lo) / (bar / 2)))]
        dom = sum(1 for s in starts for sl in plan.harmonic_grid.slots
                  if sl.start <= s < sl.end and _is_dominant(sl))
        lts = [n.onset for n in notes if lo <= n.onset < hi and n.pitch % 12 == (tonic + _LT) % 12]  # lawcheck: L028 pitch-class wrap
        row = {"bars": float((hi - lo) / bar), "halves": len(starts), "cov": len(starts), "dom": dom,
               "lt": len(lts), "lt_halves": len({(t - lo) // (bar / 2) for t in lts}),
               "station": local_key != key}
        print(f"  {local_key} {'station' if row['station'] else 'home'} bars "
              f"{float(lo / bar) + 1:g}-{float(hi / bar) + 1:g}: dominant halves {dom}/{len(starts)}, "
              f"LT halves {row['lt_halves']}/{len(starts)}, LT onsets {len(lts)}")
        out.append(row)
    for start, end, lead in dominant_runs(plan.harmonic_grid):
        if end > body_end:
            continue
        said = any(n.pitch % 12 == lead and n.onset < end and n.onset + n.duration > start
                   for n in notes)
        print(f"  dominant run bars {float(start / bar) + 1:g}-{float(end / bar) + 1:g} "
              f"leading tone pc {lead}: {'SOUNDED' if said else 'silent'}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="the main checkout's corpus/canonical.db")
    parser.add_argument("--compose", nargs="*", default=[], help="genre:key:seed pieces of ours")
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    movements = slice_movements(conn=conn, db=args.db, slice_name="sinfonias")
    rows = bach_areas(conn, movements)
    print(f"BACH, the {len(movements)} Sinfonias, minor key areas >= {_MIN_AREA_BARS} bars")
    _report("stations", [r for r in rows if r["station"]])
    _report("home", [r for r in rows if not r["station"]])
    bach_arrivals(conn, movements)
    mine = [r for spec in args.compose for r in ours(spec)]
    print("\nOURS, pooled")
    _report("stations", [r for r in mine if r["station"]])
    _report("home", [r for r in mine if not r["station"]])


if __name__ == "__main__":
    main()
