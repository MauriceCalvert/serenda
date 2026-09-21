"""Does Bach's chord QUALITY depend on how long the chord lasts? (#0404)

    PYTHONPATH=. .venv/Scripts/python.exe tools/probe_chord_span_quality.py [--db <path>]

#0404 holds that we copy Bach's RATE of seventh chords without noticing that his are brief
passing ones while ours last a whole bar, and the operator ruled the table be conditioned on
chord length. This measures that premise on the `preludes` slice the table is mined from --
the same 96 movements, so the two answers are about the same music.

It reports two different things about the same spans, because they are not the same question:

  * the SHARE of spans whose quality carries a seventh, per span band. This is the rate
    #0404 says falls with length.
  * whether that seventh is SOUNDING AT THE SPAN'S ONSET, per span band, against the root
    and the triad third of the same spans as controls. This is where the chord is heard to
    land, and it is not the rate.

`tHarmony.span` is in whole-note units, so a 4/4 bar is 1.0 and a 3/4 bar is 0.75; the bands
are spans, never bars, per the 2026-08-24 ruling that rebarring cannot change a quality.
Nothing is read off a role label: at-onset comes from `harmony_rungs.read_rungs`, which asks
the notes (its own module docstring says why).
"""
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, "src")
from analysis.harmony.harmony_rungs import predecessors, read_rungs
from analysis.io.mined_slice import slice_movements
from corpus.tools.canonical.decorate_read import read_movement

_DEFAULT_DB: str = "corpus/canonical.db"
_SLICE: str = "preludes"
# Whole-note upper edges. 0.75 is a 3/4 bar and MIN_SEVENTH_SPAN; 1.0 is a 4/4 bar.
_EDGES: tuple[float, ...] = (0.125, 0.25, 0.5, 0.75, 1.0, 99.0)
_SPAN_QUERY: str = (
    "SELECT onset, span, root_pc, quality, inversion FROM tHarmony "
    "WHERE movement = ? ORDER BY onset")


def band_of(span: float) -> float:
    """The upper edge of the band `span` falls in -- the row key every counter here uses."""
    for edge in _EDGES:
        if span <= edge:
            return edge
    return _EDGES[-1]


def collect(*, db: Path) -> dict[str, dict[float, Counter]]:
    """Per band: the seventh-quality share, and the at-onset rate of three rungs."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works = slice_movements(conn=conn, db=str(db), slice_name=_SLICE)
    out: dict[str, dict[float, Counter]] = {
        key: defaultdict(Counter)
        for key in ("is_seventh", "seventh_onset", "root_onset", "triad_third_onset")}
    for movement in sorted(works):
        notes = read_movement(conn, movement, policy="flagged")
        before = predecessors(notes)
        for onset, span, root_pc, quality, _inv in conn.execute(_SPAN_QUERY, (movement,)):
            band = band_of(float(span))
            rungs = {r.rung: r for r in read_rungs(
                notes=notes, before=before, lo=float(onset),
                hi=float(onset) + float(span), root_pc=int(root_pc), quality=str(quality))}
            out["is_seventh"][band]["seventh" in rungs] += 1
            out["root_onset"][band][rungs["root"].at_onset] += 1
            if "seventh" in rungs:
                out["seventh_onset"][band][rungs["seventh"].at_onset] += 1
            else:
                out["triad_third_onset"][band][rungs["third"].at_onset] += 1
    conn.close()
    assert out["is_seventh"], f"{db}: slice {_SLICE!r} has movements but no tHarmony span"
    return out


def rate(counter: Counter) -> str:
    """`n_true/n` plus its share, or a dash when the band is empty."""
    total: int = sum(counter.values())
    if total == 0:
        return "        --"
    return f"{counter[True]:5}/{total:<5} {counter[True] / total:.3f}"


def report(*, tallies: dict[str, dict[float, Counter]]) -> list[str]:
    """One row per band, every statistic stated n/n beside its share."""
    lines: list[str] = [
        f"preludes slice, {sum(sum(c.values()) for c in tallies['is_seventh'].values())} "
        f"chord spans. Every column is n/n then the share.",
        f"{'span <=':>8}  {'quality is a 7th':>17}  {'7th AT ONSET':>17}"
        f"  {'root AT ONSET':>17}  {'triad 3rd AT ONSET':>17}"]
    for edge in _EDGES:
        lines.append(
            f"{edge:8}  {rate(tallies['is_seventh'][edge])}  "
            f"{rate(tallies['seventh_onset'][edge])}  {rate(tallies['root_onset'][edge])}  "
            f"{rate(tallies['triad_third_onset'][edge])}")
    return lines


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    for line in report(tallies=collect(db=db)):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
