# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements written as one
# artefact; cutting it at a statement count would scatter them away from the artefact they build.

"""Mine T2's measurements of the toccata Adagios into data/mined/manualiter_toccata/t2.yaml (toccata.md S6h, S6i).

Two families: the `adagio_body` rows below, and the `cells` VOCABULARY (`cell_rows`, S6i.3): every half bar of
those rows' bodies whose top or bass line carries a figure, taken WHOLE -- the top's and the bass's onsets and
steps from their heads, and the INNER LINE's onsets and steps (S6j: one inner attack an onset, chained by pitch,
`toccata_t2_study._inner_line`) -- each distinct cell once, with how often and where.

    .venv\\Scripts\\python.exe tools\\research\\mine_toccata_adagios.py [--db <canonical.db>] [--out <yaml>]

One WITNESS row (`adagio_body`) per CHORDAL Adagio: an S2.2 Adagio with a home close (`toccata_t2_study.home_close`)
and at least `_CHORDAL_MIN` CHORDAL bars (914/3, the recitative, has none; 915/1 states only a half close). Every
value is read by `tools/research/toccata_t2_study.py`'s functions, imported, so the artefact and the study never read the
corpus two ways; the inner value and the top line's arch are T1's study's (`toccata_t1_study.inner_value`,
`runner_arch`), as the opening rows' are. A row is measured over the Adagio from its first bar to its home close:

  bars                 [first bar, home close bar]; `body_bars` is that length less T1's opening (`_OPENING_BARS`)
  key_areas            the BODY's keys (`bar_keys` over the bars after the opening to the close), in Bach's order and whole
                       bars summing to `body_bars`, as the key-journey resolver's labels. Only the DIATONIC keys of its
                       minor home (`_DIATONIC`) count: a major tonic or dominant "area" is a Picardy or dominant chord
                       tonicised, not a key, and its bars are home's; so are an away area's under `_MIN_AREA` bars
  suspensions_per_bar  `tNoteRole` suspensions a bar, and their places (top, inner, bass)
  top_onsets           the top line's notes a bar, the median over the CHORDAL bars
  movers               who moves ALONE over the body (`lone_movers`): notes by place (top, inner, bass)
  approach_onsets      the top line's notes in the two bars before the home close
  inner_value          the inner parts' note value; runner_gap: the top above the next note down at every attack under
                       it (min, median, max); runner_apex_at / runner_start_height: the top line's arch

Every row states its METRE, and a planner composing in another metre must not draw it (toccata.md S6d.2). The corpus
stamp is written into the file. Exit code 0 always.
"""

import argparse
import sqlite3
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from toccata_t1_study import _DB, _OPENING_BARS, inner_value, opening_notes, runner_arch
from toccata_t2_study import (Adagio, Cell, _sounding, adagios, bar_keys, bars, cells, fast_spans, home_close,
                               lone_movers, recit_bars, recitative, top_line)

_REPO: Path = Path(__file__).resolve().parents[2]
_OUT: Path = _REPO / "data" / "mined" / "manualiter_toccata" / "t2.yaml"
_CHORDAL_MIN: int = 5           # an Adagio with this many CHORDAL bars is a chordal Adagio
_DIATONIC: frozenset[str] = frozenset({"i", "III", "iv", "v", "bVI", "VII"})   # a minor home's diatonic keys
_HOME: str = "i"                # every row's home is minor
_MIN_AREA: int = 2              # an area away from home holds a phrase: two bars
_PLACE: dict[str, str] = {"T": "top", "I": "inner", "B": "bass"}
_GRID: Fraction = Fraction(1, 32)       # a cell's onsets fall on the 32nd grid (S6k: Bach's 32nd runs; no 64ths)
_HELD_VALUE: Fraction = Fraction(3, 32)  # the dotted 16th: no cell holds one (his hold, 2026-10-07)
_HALF: Fraction = Fraction(1, 2)        # a cell's half bar of 4/4
_FIGURED: int = 3                       # a line of this many notes in a half bar carries a figure
_OCTAVE: int = 12                       # a cell's steps stay within an octave (the critique's M8: 914's 26-semitone bass)
_COMMON_TIME: tuple[int, int] = (4, 4)  # the fast cells come from 4/4 sections, as the body is (S6n)
_INTRICATE: int = 2                     # a fast half bar this many figured lines at once is counterpoint (S6n)


def _fraction(v: Fraction) -> str:
    return f"{v.numerator}/{v.denominator}"


def _collapse(labels: list[str]) -> list[list]:
    out: list[list] = []
    for lab in labels:
        if out and out[-1][0] == lab:
            out[-1][1] += 1
            continue
        out.append([lab, 1])
    return out


def _areas(a: Adagio, *, first: int, last: int) -> list[list]:
    """The body's key areas in Bach's own order and whole bars (`bar_keys` over *first*..*last*), an area away from
    home shorter than `_MIN_AREA` bars given back to home: a phrase needs two bars, and a one-bar visit is a
    tonicisation the body's walk may make on its own."""
    runs = _collapse(bar_keys(a, first=first, last=last, keep=_DIATONIC))
    labels: list[str] = []
    for lab, n in runs:
        labels += [lab if lab == _HOME or n >= _MIN_AREA else _HOME] * n
    return _collapse(labels)


def _gaps(a: Adagio, close: int) -> list[int]:
    """The top above the next note down at every attack under the top, up to the home close."""
    line = set(top_line(a))
    out: list[int] = []
    for n in a.notes:
        if n.bar > close or n in line:
            continue
        stack = [m.pitch for m in _sounding(a, n.on)]
        if len(stack) >= 2:
            out.append(stack[-1] - stack[-2])
    return sorted(out)


def body_row(db: sqlite3.Connection, a: Adagio) -> dict | None:
    home = home_close(a)
    rows = bars(a)
    chordal = sorted(r.top for r in rows if r.texture == "CHORDAL")
    if home is None or len(chordal) < _CHORDAL_MIN:
        return None
    close: int = home[0]
    span = [r for r in rows if r.bar <= close]
    places = {"top": 0, "inner": 0, "bass": 0}
    for r in span:
        for c in r.suspensions.split():
            places[{"T": "top", "I": "inner", "B": "bass"}[c[0]]] += int(c[1:])
    mid: int = db.execute("SELECT ID FROM vMovement WHERE catalog_number = ? AND ordinal = ?",
                          tuple(a.label.split(" ")[0].split("/"))).fetchone()[0]
    notes = opening_notes(db, mid, a.lo, close)
    num, den = a.section.num, a.section.den
    apex_at, start_height = runner_arch(notes, beat=Fraction(1, den), beats=num * (close - a.lo + 1))
    gaps = _gaps(a, close)
    movers = lone_movers(a, first=a.lo + _OPENING_BARS, last=close)
    tops = {r.bar: r.top for r in rows}
    return {"work": f"BWV {a.label.split(' ')[0]}", "metre": f"{num}/{den}", "key": a.key, "bars": [a.lo, close],
            "body_bars": close - a.lo + 1 - _OPENING_BARS,
            "key_areas": _areas(a, first=a.lo + _OPENING_BARS, last=close),
            "suspensions_per_bar": round(sum(places.values()) / len(span), 2), "suspension_places": places,
            "top_onsets": chordal[len(chordal) // 2], "approach_onsets": [tops[close - 1], tops[close]],
            "movers": {name: movers[p] for p, name in _PLACE.items()},
            "inner_value": _fraction(inner_value(notes)),
            "runner_gap": {"min": gaps[0], "median": gaps[len(gaps) // 2], "max": gaps[-1], "n": len(gaps)},
            "runner_apex_at": round(apex_at, 3), "runner_start_height": round(start_height, 3)}


def _dotted_sixteenth(onsets: tuple[Fraction, ...]) -> bool:
    """Whether a line of a half bar (4/4) holds a dotted 16th: a 3/32 note, his *"hold off on 3/32 for now"* (S6k.6)."""
    return _HELD_VALUE in [b - a for a, b in zip(onsets, onsets[1:] + (_HALF,))]


def _on_grid(v: Fraction) -> bool:
    """On the generator's grid: a multiple of `_GRID` (the critique's M8: no triplets; S6k: 32nds, never 64ths)."""
    return (v / _GRID).denominator == 1


def cell_rows(rows: list[dict], adagios_: list[Adagio]) -> list[dict]:
    """The VOCABULARY of whole half-bar cells (toccata.md S6i.3): every half bar of the chordal rows' bodies (the
    `adagio_body` pool, 4/4) whose top or bass line carries `_FIGURED` notes or more (one line alone -- top and bass the
    same notes -- is a run, not a cell), every onset on the grid, every step
    within an octave, and some part striking at the half bar's start; each distinct cell once, with how often and where
    Bach writes it."""
    pool = {r["work"] for r in rows}
    seen: dict[tuple, dict] = {}
    for a in adagios_:
        work = f"BWV {a.label.split(' ')[0]}"
        if work not in pool:
            continue
        close = home_close(a)
        for c in cells(a, first=a.lo + _OPENING_BARS, last=close[0]):
            _tally(seen, c, work)
    return _sorted(seen)


def _kept(c: Cell) -> bool:
    """A cell the vocabulary keeps (`cell_rows`' docstring), never a dotted 16th (his hold)."""
    ons = c.top_onsets + c.bass_onsets + c.inner_onsets
    return not (max(len(c.top_onsets), len(c.bass_onsets)) < _FIGURED or not all(_on_grid(o) for o in ons)
                or c.top_onsets == c.bass_onsets and c.top_steps == c.bass_steps
                or Fraction(0) not in ons
                or any(abs(s) > _OCTAVE for s in c.top_steps + c.bass_steps + c.inner_steps)
                or any(_dotted_sixteenth(o) for o in (c.top_onsets, c.bass_onsets, c.inner_onsets) if o))


def _tally(seen: dict[tuple, dict], c: Cell, work: str) -> None:
    """Count *c* into *seen* where the vocabulary keeps it, each distinct cell once."""
    if not _kept(c):
        return
    key = (c.top_onsets, c.top_steps, c.bass_onsets, c.bass_steps, c.inner_onsets, c.inner_steps)
    row = seen.setdefault(key, {"top_onsets": [_fraction(o) if o else "0" for o in c.top_onsets],
                                "top_steps": list(c.top_steps),
                                "bass_onsets": [_fraction(o) if o else "0" for o in c.bass_onsets],
                                "bass_steps": list(c.bass_steps),
                                "inner_onsets": [_fraction(o) if o else "0" for o in c.inner_onsets],
                                "inner_steps": list(c.inner_steps),
                                "count": 0, "works": []})
    row["count"] += 1
    row["works"] += [] if work in row["works"] else [work]


def _sorted(seen: dict[tuple, dict]) -> list[dict]:
    return sorted(seen.values(), key=lambda r: (-r["count"], r["top_onsets"], r["bass_onsets"], r["top_steps"]))


def recit_cell_rows(db: sqlite3.Connection) -> list[dict]:
    """The RECITATIVE vocabulary (toccata.md S6l): 903/1's Recitativ half bars (`toccata_t2_study.recitative`, its
    rolled chords read as strikes, its 32nd arpeggios out), kept and counted as `cell_rows` keeps Bach's Adagio cells."""
    a = recitative(db)
    seen: dict[tuple, dict] = {}
    for b in recit_bars(a):
        for c in cells(a, first=b, last=b):
            _tally(seen, _over_held(c), "BWV 903/1")
    return _sorted(seen)


def fast_cell_rows(db: sqlite3.Connection) -> list[dict]:
    """The COUNTERPOINT vocabulary (toccata.md S6n; his 2026-10-07 *"the majority must be intense, intricate
    counterpoint"*): the half bars of the 4/4 FAST sections (IMIT, FUGUE, CONCERTO, `toccata_t2_study.fast_spans`)
    where two or more of the top, the bass and the inner line carry a figure at once, kept and counted as `cell_rows`
    keeps Bach's Adagio cells. (S6n.4's transplant -- one-chord, role-bound, triad-only -- left 7 cells and still held
    12 of D/1004's 30 half bars: refused, the study's `transplant` report keeps the measurement.)"""
    seen: dict[tuple, dict] = {}
    for _kind, a in fast_spans(db):
        if (a.section.num, a.section.den) != _COMMON_TIME:
            continue
        for c in cells(a, first=a.lo, last=a.hi):
            if sum(len(o) >= _FIGURED for o in (c.top_onsets, c.bass_onsets, c.inner_onsets)) >= _INTRICATE:
                _tally(seen, c, f"BWV {a.label.split(' ')[0]}")
    return _sorted(seen)


def _over_held(c: Cell) -> Cell:
    """A LONE declamation read as the line over its HELD chord: the played file releases the chords Bach holds under
    the Recitativ's line, so the lowest sounding note IS the line, and its bass holds the half bar (S6l). The line is
    known by the bass following the top for its first `_FIGURED` attacks, onsets and steps: a legato overlap in the
    played file can sound a line note under the next, so the two need not agree to the end (S6l.16, Bob's BLOCKER on
    C/1000 b16: four such "doubled runs" realised in parallel twelfths)."""
    if (c.top_onsets[:_FIGURED] != c.bass_onsets[:_FIGURED] or c.top_steps[:_FIGURED] != c.bass_steps[:_FIGURED]
            or len(c.bass_onsets) < _FIGURED):
        return c
    return replace(c, bass_onsets=(Fraction(0),), bass_steps=(0,))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--out", type=Path, default=_OUT, help="the artefact to write")
    args = parser.parse_args()
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    every = adagios(db)
    rows = [r for r in (body_row(db, a) for a in every) if r is not None]
    doc = {"corpus_stamp": to_json(stamp_of(db, str(args.db))), "schema": "witnesses", "slice": "toccata_adagios",
           "tool": "tools/research/mine_toccata_adagios.py", "adagio_body": rows, "cells": cell_rows(rows, every),
           "recit_cells": recit_cell_rows(db), "fast_cells": fast_cell_rows(db)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    print(f"wrote {args.out}: {len(rows)} Adagio-body rows ({', '.join(r['work'] for r in rows)}), "
          f"{len(doc['cells'])} cells, {len(doc['recit_cells'])} recitative cells, {len(doc['fast_cells'])} fast cells")


if __name__ == "__main__":
    main()
