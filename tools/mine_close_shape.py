"""Mine the corpus-wide close LENGTH from the canonical corpus (S5.3, finding #0283).

    python tools/mine_close_shape.py [--db corpus/canonical.db] [--out <path>]

Replaces the 752-movement population that had no recorded selection criterion. Every
decision this mine makes is AUTHORED and recorded in `planner_authority_measurements.md`
S2 BEFORE it ran -- that ordering is the whole point of #0283, whose defect was a number
nobody could reproduce and a guard (`assert population == 752`) passable only by
confirmation-by-construction.

THE THREE AUTHORED RULES, restated here so the code and the doc cannot drift apart:

  1 POPULATION. A movement qualifies when it has a `tHarmony` reading, its final cadence
    type is not 'unknown', and it has bar numbers. Each conjunct is forced by the
    measurement itself: no harmony, no non-tonic bars to find; no known type, no cadence
    bar to measure back from; no bar numbers, no run to count. Plagal, half and Phrygian
    closes are KEPT -- excluding them contradicts the 2026-07-21 ruling that the final
    close may be any distinctly audible cadence.

  2 A BAR'S FUNCTION IS ITS PREVAILING HARMONY -- whichever function holds the most total
    span in the bar; the bar is non-tonic when that winner is not `tonic`. A span is
    attributed wholly to the bar it STARTS in (matching interpret_harmony.py:111, which
    bars a span by its start offset), and an exact tie resolves to TONIC, so a bar holding
    as much home as away has not left.

    THIS REPLACES A REFUTED RULE, and the refutation is why the mine is worth reading.
    The first authoring was "non-tonic when NO harmony in the bar is tonic", taken from
    S2's phrase "leaves home and does not come back". Measured, it was degenerate:
    population 306 of 1021, median 1, max 6, and 70% of movements with no close at all.
    The cause was measured, not supposed -- harmony is segmented at 2.22 spans per bar and
    tonic is 41.5% of spans, so 67.5% of bars carry SOME tonic and a run of non-tonic bars
    is geometrically short by construction. That rule tracked segmentation granularity,
    not harmonic departure. Do not re-derive it from S2's prose.

  3 A ZERO-LENGTH RUN IS NOT A CLOSE. If the bar before the final cadence is already
    tonic, the piece never left home, there is no close to measure, and the movement
    leaves the population. This is why the reported minimum is 1 and not 0.

`tHarmony` has NO bar column -- it is beat-aligned `(onset, span)` -- so the bar is
reconstructed with the SAME call the builder used and then discarded:
`interpret_harmony.py:111` is `bar=bar_and_beat(offset=lo, metre=metre)[0]` over the very
value it stores as `onset`. Reconstructing it any other way would be inventing a second
convention.

A010: the argv parsing lives here, outside `src/`. It throws rather than degrading (L021).

The corpus traps this honours, all of which silently corrupt the count:
  * dedup on (catalog, catalog_number, ordinal, title) -- keying on the WORK alone would
    collapse a suite to one movement;
  * `span_bars` NULL or 0 marks a movement with no bar numbers -- EXCLUDED, never zero;
  * a movement whose metre the corpus refused yields an empty MetreMap -- EXCLUDED, never
    defaulted to 4/4.
"""
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from math import erfc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.io.corpus_provenance import stamp_of, to_json                  # noqa: E402
from corpus.tools.canonical.canonical_quantise import movement_metre        # noqa: E402
from corpus.tools.canonical.quantise_rebar import (MetreMap, bar_and_beat,   # noqa: E402
                                                   segment_at)

_DEFAULT_DB: str = "corpus/canonical.db"
# The mine STAGES; promotion into data/grammars/ is a separate, deliberate manual act,
# exactly as tools/mine_genre_length.py stages. More so here: re-mining this file moves
# the close of EVERY piece the engine produces.
_DEFAULT_OUT: str = "data/mined/_corpus/close_shape.yaml"
_TONIC: str = "tonic"

# Rule 1. The final cadence must have a KNOWN type; `is_final` alone gives 1221.
_CANDIDATES: str = """
    SELECT m.ID, f.ppq, c.bar, c.onset, m.catalog, m.catalog_number, m.ordinal,
           COALESCE(m.movement_title, '')
    FROM vMovement m
    JOIN tFile f            ON f.ID = m.file
    JOIN tMovementMetric x  ON x.movement = m.ID
    JOIN tCadence c         ON c.movement = m.ID AND c.is_final = 1
    WHERE x.span_bars IS NOT NULL AND x.span_bars > 0
      AND c.type IS NOT NULL AND c.type != '' AND c.type != 'unknown'
    ORDER BY m.ID
"""
_HARMONY: str = "SELECT onset, span, function FROM tHarmony WHERE movement = ?"
_ACTUATORS: str = "SELECT COUNT(*) FROM tActuator WHERE movement = ?"
# The four predictors S5.3 claims nothing predicts the close from, plus the key-area count.
_PREDICTORS: str = ("SELECT x.span_bars, x.n_notes, x.note_density, "
                    "(SELECT COUNT(*) FROM tKeyArea k WHERE k.movement = x.movement) "
                    "FROM tMovementMetric x WHERE x.movement = ?")
# The cadential dominant: the LAST dominant-function harmony starting before the cadence
# bar's own start (rule b). `span` is unused -- the moment is the onset.
_DOMINANT: str = ("SELECT onset FROM tHarmony WHERE movement = ? AND function = 'dominant' "
                  "AND onset < ? ORDER BY onset DESC LIMIT 1")
# Rule (c): the voice's pitch at `t` is its LAST onset at or before `t`, never a
# [Offset, Offset+Duration) containment test -- Duration is an IOI and a held note in a
# polyphonic stream carries a truncated one, so containment under-reports sustained voices.
_SOUNDING: str = ("SELECT n.midiNote, n.Offset FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
                  "WHERE a.movement = ? AND a.ID = ? AND n.Offset <= ? "
                  "ORDER BY n.Offset DESC LIMIT 1")
_ACTUATOR_IDS: str = "SELECT ID FROM tActuator WHERE movement = ? ORDER BY ID"
# Rule (e): semitone class -> CLOSE_INTERVALS name. 1, 2 and 6 have NO name; a close
# landing there is excluded and counted, never coerced to a neighbour (that would be an
# L021 fallback corrupting the distribution the draw reads).
_INTERVAL_NAME: dict[int, str] = {
    0: "unison_octave", 3: "minor_third", 4: "major_third", 5: "dissonant_fourth",
    7: "fifth", 8: "minor_sixth", 9: "major_sixth", 10: "minor_seventh",
    11: "major_seventh",
}


def _tonic_bars(conn: sqlite3.Connection, *, movement_id: int,
                metre: "MetreMap") -> dict[int, bool]:
    """{bar: is_tonic} over every bar carrying harmony (rule 2).

    The bar's function is its PREVAILING one -- the function holding the most total span
    in the bar (rule 2) -- and the bar is tonic when that winner is `tonic`, ties going to
    tonic.

    Returns an empty dict when the movement carries no harmony; the caller distinguishes
    that from a refused metre, which it checks before calling. Conflating the two would
    report a metre problem where there is a harmony problem, and this mine exists because
    an earlier population could not be explained.
    """
    weights: dict[int, dict[str, float]] = {}
    for onset, span, function in conn.execute(_HARMONY, (movement_id,)):
        bar = bar_and_beat(offset=Fraction(str(onset)), metre=metre)[0]
        per_function = weights.setdefault(bar, {})
        per_function[str(function)] = per_function.get(str(function), 0.0) + float(span)
    # max() over (weight, is_tonic) makes the tie-break explicit and deterministic: at an
    # exact weight tie the tonic entry wins on the second element, so a bar holding as much
    # home as away counts as home. Relying on dict order here would be a silent tie-break.
    return {bar: max(per_function.items(),
                     key=lambda kv: (kv[1], kv[0] == _TONIC))[0] == _TONIC
            for bar, per_function in weights.items()}


def close_length(*, tonic_bars: dict[int, bool], final_bar: int) -> int:
    """The terminal run of non-tonic-function bars before *final_bar* (rules 2 and 3).

    Walks back from the bar before the cadence while the bar is known AND non-tonic. A bar
    carrying no harmony at all stops the walk: it is not evidence of leaving home. Returns
    0 for a movement with no close, which the caller drops from the population.
    """
    run: int = 0
    bar: int = final_bar - 1
    while bar >= 1 and tonic_bars.get(bar) is False:
        run += 1
        bar -= 1
    return run


def dominant_interval(conn: sqlite3.Connection, *, movement_id: int, cadence_onset: float,
                      bar_len: float, census: dict[str, int]) -> str | None:
    """The interval over the cadential dominant's bass, or None with *census* charged.

    Rules (b)-(e) of S2's `dominant_upper` block, in order: the last dominant before the
    cadence; each voice's pitch by last onset; bass is the LOWER PITCH, never the lower
    actuator ordinal (`tActuator.ordinal` is MIDI order, not register); an interval with no
    name in CLOSE_INTERVALS is refused rather than coerced.
    """
    row = conn.execute(_DOMINANT, (movement_id, cadence_onset)).fetchone()
    if row is None:
        census["no_dominant"] += 1
        return None
    t = float(row[0])
    pitches: list[int] = []
    for (actuator_id,) in conn.execute(_ACTUATOR_IDS, (movement_id,)):
        note = conn.execute(_SOUNDING, (movement_id, actuator_id, t)).fetchone()
        if note is None or t - float(note[1]) > bar_len:
            census["voice_silent"] += 1
            return None
        pitches.append(int(note[0]))
    name = _INTERVAL_NAME.get((max(pitches) - min(pitches)) % 12)
    if name is None:
        census["unnamed_interval"] += 1
        return None
    return name


def close_lengths(*, db: Path) -> tuple[list[int], list[tuple], Counter, dict[str, int]]:
    """Every qualifying movement's close length, plus a census of what was dropped."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    seen: set[tuple] = set()
    lengths: list[int] = []
    predictors: list[tuple[float, float, float, float]] = []
    intervals: Counter = Counter()
    census = {"candidates": 0, "duplicate": 0, "no_metre": 0, "no_harmony": 0,
              "zero_run": 0, "kept": 0, "two_voice": 0, "no_dominant": 0,
              "voice_silent": 0, "unnamed_interval": 0, "interval_kept": 0}
    for mid, ppq, final_bar, cadence_onset, catalog, number, ordinal, title in \
            conn.execute(_CANDIDATES):
        census["candidates"] += 1
        key = (catalog, number, ordinal, title)
        if key in seen:
            census["duplicate"] += 1
            continue
        seen.add(key)
        metre = movement_metre(conn, movement_id=int(mid), ppq=int(ppq))
        if not metre.segments:
            census["no_metre"] += 1
            continue
        bars = _tonic_bars(conn, movement_id=int(mid), metre=metre)
        if not bars:
            census["no_harmony"] += 1
            continue
        run = close_length(tonic_bars=bars, final_bar=int(final_bar))
        if run == 0:
            census["zero_run"] += 1
            continue
        census["kept"] += 1
        lengths.append(run)
        predictors.append(tuple(float(v if v is not None else 0)
                                for v in conn.execute(_PREDICTORS, (int(mid),)).fetchone()))
        # Rule (a): the interval is a TWO-VOICE reading. A wider texture has no single
        # "upper", so it contributes a length and no interval -- the two populations are
        # deliberately different sizes.
        if int(conn.execute(_ACTUATORS, (int(mid),)).fetchone()[0]) != 2:
            continue
        census["two_voice"] += 1
        segment = segment_at(offset=Fraction(str(cadence_onset)), metre=metre)
        name = dominant_interval(conn, movement_id=int(mid),
                                 cadence_onset=float(cadence_onset),
                                 bar_len=float(Fraction(segment.num, segment.den)),
                                 census=census)
        if name is not None:
            census["interval_kept"] += 1
            intervals[name] += 1
    conn.close()
    assert lengths, f"{db}: no movement yielded a close under the authored criterion"
    assert intervals, f"{db}: no two-voice close yielded a nameable dominant interval"
    return lengths, predictors, intervals, census


def _ranks(values: list[float]) -> list[float]:
    """Average ranks, ties shared -- the standard Spearman treatment."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        shared = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = shared
        i = j + 1
    return out


def spearman(*, xs: list[float], ys: list[float]) -> tuple[float, float]:
    """(rho, two-sided p) by Pearson over average ranks; p by NORMAL approximation.

    The normal approximation is stated rather than hidden: at n = 433 it is accurate to
    well past the precision anyone reads off it, and pulling in scipy for one number would
    be a dependency nobody else needs. A rho reported here with p < 1e-6 should be read as
    "vanishing", never as an exact figure.
    """
    n = len(xs)
    assert n == len(ys) and n > 2, f"spearman needs paired samples, got {n} and {len(ys)}"
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx) ** 0.5
    vy = sum((b - my) ** 2 for b in ry) ** 0.5
    rho = cov / (vx * vy) if vx and vy else 0.0
    z = abs(rho) * ((n - 1) ** 0.5)
    return rho, erfc(z / (2 ** 0.5))


def to_cdf(*, counts: list[int]) -> list[tuple[int, float]]:
    """An ascending (bars, cumulative) CDF; last cumulative exactly 1."""
    histogram = Counter(counts)
    total = len(counts)
    cumulative = 0
    out: list[tuple[int, float]] = []
    for bars in sorted(histogram):
        cumulative += histogram[bars]
        out.append((bars, round(cumulative / total, 4)))
    out[-1] = (out[-1][0], 1.0)
    return out


def statistics(*, counts: list[int]) -> dict[str, float]:
    """The published figures S5.3's gate asserts, recomputed for the new population."""
    ordered = sorted(counts)
    n = len(ordered)
    mean = sum(ordered) / n
    sd = (sum((c - mean) ** 2 for c in ordered) / n) ** 0.5

    def q(p: float) -> int:
        return ordered[min(n - 1, int(p * n))]

    return {"n": n, "min": ordered[0], "max": ordered[-1], "mean": mean, "sd": sd,
            "p10": q(0.10), "p25": q(0.25), "median": q(0.50), "p75": q(0.75),
            "p90": q(0.90), "p95": q(0.95), "p99": q(0.99),
            "mass1": ordered.count(1) / n, "mass2": ordered.count(2) / n,
            "mass3": ordered.count(3) / n}


def render(*, counts: list[int], intervals: Counter, stamp: dict,
           census: dict[str, int]) -> str:
    """The emitter: hand-rolled flow YAML, line by line, never yaml.dump (S10.2).

    `dominant_upper` is a SEPARATE measurement over a NARROWER population (rule a: exactly
    two actuators), so its masses are shares of the two-voice closes that yielded a
    nameable interval, not of `population`. The two counts are both printed, because a
    reader who assumes they are the same population will misread every mass here.
    """
    stats = statistics(counts=counts)
    total_intervals = sum(intervals.values())
    lines = [
        "# data/mined/_corpus/close_shape.yaml -- STAGED. Promotion into data/grammars/ is",
        "# a separate, deliberate act; re-mining this file moves the close of EVERY piece.",
        "# Regenerable: python tools/mine_close_shape.py",
        "#",
        f"# `length_cdf` is over {len(counts)} movements. `dominant_upper` is a SEPARATE",
        f"# measurement over the {total_intervals} TWO-VOICE closes that yielded a nameable",
        "# interval -- a narrower population, and its masses are shares of THAT, not of",
        "# `population`. Do not read the two as one number.",
        "#",
        "# The authored rules behind both are recorded in",
        "# planner_authority_measurements.md S2, written BEFORE this ran (#0283).",
        "# Census: " + ", ".join(f"{k}={v}" for k, v in census.items()),
        f"# mean {stats['mean']:.4f}  sd {stats['sd']:.4f}  "
        f"min {stats['min']}  max {stats['max']}",
        f"# p10 {stats['p10']} p25 {stats['p25']} median {stats['median']} "
        f"p75 {stats['p75']} p90 {stats['p90']} p95 {stats['p95']} p99 {stats['p99']}",
        f"# mass@1 {stats['mass1']:.4f}  mass@2 {stats['mass2']:.4f}  "
        f"mass@3 {stats['mass3']:.4f}",
        f"population: {len(counts)}",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "length_cdf:",
    ]
    for bars, cumulative in to_cdf(counts=counts):
        lines.append(f"  - [{bars}, {cumulative:.4f}]")
    # Masses are rounded to 4 dp and the LARGEST absorbs the rounding residual, so the
    # loader's "sums to 1" assertion holds exactly. Spreading the residual would perturb
    # several measured shares; putting it on the largest perturbs the least sensitive one.
    lines.append("dominant_upper:")
    rounded = [(name, round(n / total_intervals, 4)) for name, n in intervals.most_common()]
    rounded[0] = (rounded[0][0], round(rounded[0][1] + 1.0 - sum(m for _n, m in rounded), 4))
    for name, mass in rounded:
        lines.append(f"  - [{name + ',':20} {mass:.4f}]"
                     f"   # {intervals[name]} of {total_intervals}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    counts, predictors, intervals, census = close_lengths(db=db)
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    stamp = to_json(stamp_of(conn, str(db)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(counts=counts, intervals=intervals, stamp=stamp,
                          census=census), encoding="utf-8")
    stats = statistics(counts=counts)
    print(f"{out}: population {len(counts)}")
    print("  census: " + ", ".join(f"{k}={v}" for k, v in census.items()))
    print(f"  mean {stats['mean']:.4f}  sd {stats['sd']:.4f}  "
          f"min {stats['min']}  max {stats['max']}")
    print(f"  p10 {stats['p10']} p25 {stats['p25']} median {stats['median']} "
          f"p75 {stats['p75']} p90 {stats['p90']} p95 {stats['p95']} p99 {stats['p99']}")
    print(f"  mass@1 {stats['mass1']:.4f}  mass@2 {stats['mass2']:.4f}  "
          f"mass@3 {stats['mass3']:.4f}")
    print("  correlations (Spearman rho, normal-approximation p):")
    floats = [float(c) for c in counts]
    for i, label in enumerate(("total bars", "note count", "density", "key areas")):
        rho, pv = spearman(xs=floats, ys=[row[i] for row in predictors])
        print(f"    close vs {label:12s} rho {rho:+.3f}  p {pv:.3g}")
    share = [c / row[0] for c, row in zip(counts, predictors) if row[0] > 0]
    bars = [row[0] for row in predictors if row[0] > 0]
    rho, pv = spearman(xs=share, ys=bars)
    print(f"    close-as-SHARE vs total bars   rho {rho:+.3f}  p {pv:.3g}   (n={len(share)})")
    total = sum(intervals.values())
    print(f"  dominant_upper over {total} two-voice closes:")
    for name, n in intervals.most_common():
        print(f"    {name:18s} {n / total:.4f}  ({n})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
