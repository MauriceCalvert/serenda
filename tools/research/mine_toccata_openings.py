# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements written as one
# artefact; cutting it at a statement count would scatter them away from the artefact they build.

"""Mine T1's measurements of the toccata openings into data/mined/manualiter_toccata/t1.yaml (toccata.md S6c.2 layer 1).

    .venv\\Scripts\\python.exe tools\\research\\mine_toccata_openings.py [--db <canonical.db>] [--out <yaml>]

Every value is a WITNESS row: the measured fact with the work and bars it was read from, so a draw is
weighted by its witnesses and states them n/n. Nothing here is a rule or a default; the planners that will
read the file (T1c's sweep, T1d's held support, toccata.md S6c.6) draw from the rows. The measuring code
is `tools/research/toccata_t1_study.py`'s, imported, so the artefact and the study can never read the corpus two ways.

Three row families:

  free_line       one row per free-line passage of at least two bars inside an S2.2 FREE section
                  (`toccata_t1_study.passages`): its bars, gesture FAMILY (scale when the cello study's stepwise
                  bar-family share is at least one half, else broken chord), currency, compass, where the
                  apex and nadir fall (share of the line), where its first and last notes sit in the compass
                  (`start_height`, `end_height`: 0 at the nadir, 1 at the apex; toccata.md S6d.3, the sweep's
                  contour), its scale runs and its `tHarmony` span count.
  handover        one row per FREE -> ADAGIO hand-over (S6b): the bar, whether the line's last note steps
                  into the Adagio's first BASS or its first chord's TOP, the signed step, and the first
                  `tHarmony` span's function and root degree.
  adagio_opening  one row per such Adagio's first `_OPENING_BARS` bars: harmony spans, struck chords per bar
                  and their sizes, support attacks per bar, runner onsets per bar, and the runner's gap
                  above the support's top at every support attack (S6c.4 Q4: sounding = onset to MIDI gate);
                  and, by the study's `support` reading (toccata.md S6e), the inner parts' note value
                  (`inner_value`) and the top line's arch (`runner_apex_at`, `runner_start_height`).

The corpus stamp of the database read is written into the file (`corpus_stamp`), as every mined artefact
carries one. Exit code 0 always.

Every row states the METRE it was read in (`metre: "4/4"`), the metre segment its first bar sits in: a per-bar
rate is a fact of its bar, and a planner composing in another metre must not draw it (toccata.md S6d.2).
"""

import argparse
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from mine_cello_prelude_figures import load_sections, measure_section
from toccata_measure import SECTIONS
from toccata_t1_study import (_CHORD_MIN, _DB, _OPENING_BARS, _cut, _movement_events, _tonic, inner_value, opening_notes,
                              passages, runner_arch)

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT: Path = _REPO / "data" / "mined" / "manualiter_toccata" / "t1.yaml"
_SCALE_SHARE: float = 0.5      # a passage is a SCALE sweep when its stepwise bar-family share reaches this
_DEGREE: tuple[str, ...] = ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7")
_OCTAVE: int = 12
_SPANS_SQL: str = ("SELECT onset, root_pc, function FROM tHarmony WHERE movement = ? AND onset >= ? AND onset < ? "
                   "ORDER BY onset")
_GATE_SQL: str = ("SELECT actuator_ordinal, midiNote, onset_tick, release_tick, bar FROM vNoteStrict "
                  "WHERE movement = ? AND bar BETWEEN ? AND ? ORDER BY onset_tick")


def _work(label: str) -> str:
    return f"BWV {label}"


def free_line_rows(db: sqlite3.Connection) -> list[dict]:
    rows: list[dict] = []
    for label, kind, _organ, mid, _key, section, lo, hi in passages(db):
        if kind != "FREE" or hi == lo:
            continue
        grid, _sections = load_sections(db, mid)
        cut = _cut(section, lo, hi)
        doc = measure_section(db, label.split("/")[0], mid, grid, cut)
        tops = [e.top for e in cut.events]
        stepwise = doc["figures"]["bar_family_shares"].get("stepwise", 0.0)
        start, stop = cut.events[0].onset, cut.events[-1].onset + cut.events[-1].ioi
        spans = db.execute(_SPANS_SQL, (mid, float(start), float(stop))).fetchall()
        rows.append({"work": _work(label), "metre": f"{section.num}/{section.den}", "bars": [lo, hi],
                     "family": "scale" if stepwise >= _SCALE_SHARE else "broken_chord",
                     "currency": doc["currency"], "compass": max(tops) - min(tops),
                     "apex_at": round((tops.index(max(tops)) + 1) / len(tops), 2),
                     "nadir_at": round((tops.index(min(tops)) + 1) / len(tops), 2),
                     "start_height": round((tops[0] - min(tops)) / (max(tops) - min(tops)), 2),
                     "end_height": round((tops[-1] - min(tops)) / (max(tops) - min(tops)), 2),
                     "scale_runs": [s["notes"] for s in doc["rhythm"]["scale_runs"]],
                     "harmony_spans": len(spans)})
    return rows


def _metre_at(sections: tuple, bar: int) -> str:
    """The metre of the segment holding *bar*."""
    section = next(s for s in sections if s.bar_lo <= bar <= s.bar_hi)
    return f"{section.num}/{section.den}"


def _free_adagios() -> list[tuple[str, int, int, int]]:
    """(bwv, ordinal, first bar, last bar) of each Adagio whose preceding section is FREE (S6b's three)."""
    before = {(b, o, hi + 1): k for b, o, _lo, hi, k in SECTIONS}
    return [(b, o, lo, hi) for b, o, lo, hi, k in SECTIONS if k == "ADAGIO" and before.get((b, o, lo)) == "FREE"]


def handover_rows(db: sqlite3.Connection) -> list[dict]:
    rows: list[dict] = []
    for bwv, ordinal, lo, _hi in _free_adagios():
        mid, key, events, sections = _movement_events(db, bwv, ordinal)
        tonic = _tonic(key)
        assert tonic is not None, f"BWV {bwv}/{ordinal} states no readable key ({key!r})"
        last = [e for e in events if e.bar < lo][-1]
        first = next(e for e in events if e.bar >= lo)
        nearest = min(first.pitches, key=lambda p: abs(p - last.top))
        into = "bass" if nearest == first.pitches[0] else "top" if nearest == first.pitches[-1] else "inner"
        span = db.execute(_SPANS_SQL, (mid, float(first.onset), float(first.onset) + 1e9)).fetchone()
        rows.append({"work": _work(f"{bwv}/{ordinal}"), "metre": _metre_at(sections, lo), "at_bar": lo,
                     "into": into, "step": nearest - last.top,
                     "start_function": span[2], "start_root_degree": _DEGREE[(span[1] - tonic) % _OCTAVE]})
    return rows


def _per_bar(values: list[int], lo: int, hi: int) -> list[int]:
    counts = Counter(values)
    return [counts[b] for b in range(lo, hi + 1)]


def _texture(db: sqlite3.Connection, mid: int, lo: int, top: int, *, metre: str) -> dict:
    """The support's inner-part value and the top line's arch (toccata.md S6e.4), by the study's own readings."""
    num, den = (int(x) for x in metre.split("/"))
    notes = opening_notes(db, mid, lo, top)
    apex_at, start_height = runner_arch(notes, beat=Fraction(1, den), beats=num * (top - lo + 1))
    value: Fraction = inner_value(notes)
    return {"inner_value": f"{value.numerator}/{value.denominator}", "runner_apex_at": round(apex_at, 3),
            "runner_start_height": round(start_height, 3)}


def adagio_rows(db: sqlite3.Connection) -> list[dict]:
    rows: list[dict] = []
    for bwv, ordinal, lo, hi in _free_adagios():
        mid, _key, events, sections = _movement_events(db, bwv, ordinal)
        top = min(hi, lo + _OPENING_BARS - 1)
        window = [e for e in events if lo <= e.bar <= top]
        notes = db.execute(_GATE_SQL, (mid, lo, top)).fetchall()
        runner = Counter(n[0] for n in notes).most_common(1)[0][0]
        run = [n for n in notes if n[0] == runner]
        sup = [n for n in notes if n[0] != runner]
        gaps: list[int] = []
        for t in sorted({n[2] for n in sup}):
            sounding = [n[1] for n in sup if n[2] <= t < n[3]]
            over = [n[1] for n in run if n[2] <= t < n[3]]
            if sounding and over:
                gaps.append(over[0] - max(sounding))
        gaps.sort()
        start, stop = window[0].onset, window[-1].onset + window[-1].ioi
        struck = [e for e in window if len(e.pitches) >= _CHORD_MIN]
        rows.append({"work": _work(f"{bwv}/{ordinal}"), "metre": _metre_at(sections, lo), "bars": [lo, top],
                     "harmony_spans": len(db.execute(_SPANS_SQL, (mid, float(start), float(stop))).fetchall()),
                     "struck_per_bar": _per_bar([e.bar for e in struck], lo, top),
                     "struck_sizes": [len(e.pitches) for e in struck],
                     "support_attacks_per_bar": _per_bar([bar for _tick, bar in {(n[2], n[4]) for n in sup}], lo, top),
                     "runner_onsets_per_bar": _per_bar([n[4] for n in run], lo, top),
                     "runner_gap": {"min": gaps[0], "median": gaps[len(gaps) // 2], "max": gaps[-1], "n": len(gaps)},
                     **_texture(db, mid, lo, top, metre=_metre_at(sections, lo))})
    return rows


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--out", type=Path, default=_OUT, help="the artefact to write")
    args = parser.parse_args()
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    doc = {"corpus_stamp": to_json(stamp_of(db, str(args.db))), "schema": "witnesses", "slice": "toccata_openings",
           "tool": "tools/research/mine_toccata_openings.py",
           "free_line": free_line_rows(db), "handover": handover_rows(db), "adagio_opening": adagio_rows(db)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    print(f"wrote {args.out}: {len(doc['free_line'])} free-line, {len(doc['handover'])} hand-over, "
          f"{len(doc['adagio_opening'])} Adagio-opening rows")


if __name__ == "__main__":
    main()
