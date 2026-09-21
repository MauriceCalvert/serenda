# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""Does the PAIR mark time together? The joint-stall census #0498 asks for, on Bach and on the
committed DCP library.

Blind Bob, twice, on two different invention subjects: *"the companion line stalls in the same
half-bar"*, *"the entry's second half has two pitches in each voice and no motion in either"*,
*"both voices repeating a note simultaneously"*. #0497's moving-tail screen reads the SUBJECT
alone, so it cannot see that. This probe measures the two-voice property, in Bob's own unit.

Definitions, falsifiable and stated once:

  * a voice's PITCHES over a window are the distinct diatonic positions it SOUNDS there -- a note
    attacked in the window or held across it. A restruck note and a held one are one pitch: the
    ear hears no motion either way, which is the whole point of the measurement.
  * a voice MARKS TIME over a window when it sounds at most two of them (Bob's "two pitches ...
    and no motion"). At one pitch it is FROZEN.
  * the window is the HALF-BAR, bar-aligned, and only half-bars lying wholly inside the pair's
    span are read.
  * a half-bar is a JOINT STALL when BOTH voices mark time in it, and JOINTLY FROZEN when both
    are frozen.

Bach's side reuses the countersubject mine's own extractor (`analysis.device.extract_countersubject`),
so the population is the mine's population -- voice A's line against the first answer over the
preferred inventions, sinfonias and WTC fugues -- and not a second, differently-drawn one. The
library's side reads each frame's committed `subject_prizes.yaml` rows as they stand.

This probe writes nothing and promotes nothing. The numbers say WHERE #0498's fix goes; they are
not a target (operator, 2026-09-19).

Usage:
    .venv/Scripts/python tools/probe_joint_stall.py --db ../../projects/serenda/corpus/canonical.db
    .venv/Scripts/python tools/probe_joint_stall.py            # the library only
"""
import argparse
import sqlite3
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.device.countersubject_types import CsLine, CsWindow
from analysis.device.extract_countersubject import extract_windows
from analysis.device.extract_countersubject_io import read_movements
from common.constants import _ROOT

# Bob's unit: a pair marking time over HALF a bar is the fault he named, twice.
_WINDOW_OF_BAR: Fraction = Fraction(1, 2)
# At most this many distinct sounding pitches in a window and the voice marks time (Bob: "two
# pitches in each voice and no motion in either"); at FROZEN it restrikes or holds one.
_MARK_TIME_PITCHES: int = 2
_FROZEN_PITCHES: int = 1
_LIBRARY: Path = _ROOT / "data" / "counterpoint" / "subjects"


@dataclass(frozen=True)
class Voiced:
    """One voice as (onset, end, diatonic position) triples, in onset order."""

    notes: tuple[tuple[Fraction, Fraction, int], ...]

    def pitches(self, lo: Fraction, hi: Fraction) -> frozenset[int]:
        """The distinct positions sounding anywhere in [lo, hi) -- attacked there or held over it."""
        return frozenset(pos for onset, end, pos in self.notes if onset < hi and end > lo)


def _of_line(line: CsLine) -> Voiced:
    return Voiced(notes=tuple((n.onset, n.end, n.pos) for n in line.notes))


def _of_row(pitch_levels: list[int], durations: list[str]) -> Voiced:
    """A committed manifest voice: its pitch levels are already diatonic positions relative to its
    own first note, which is all a distinct-pitch count needs."""
    notes: list[tuple[Fraction, Fraction, int]] = []
    onset: Fraction = Fraction(0)
    for pos, text in zip(pitch_levels, durations):
        length: Fraction = Fraction(text)
        notes.append((onset, onset + length, pos))
        onset += length
    return Voiced(notes=tuple(notes))


def _windows(*, lo: Fraction, hi: Fraction, bar: Fraction) -> list[tuple[Fraction, Fraction]]:
    """The bar-aligned half-bars lying wholly inside [lo, hi)."""
    step: Fraction = bar * _WINDOW_OF_BAR
    first: int = -(-lo // step)
    return [(k * step, (k + 1) * step) for k in range(first, int(hi // step)) if (k + 1) * step <= hi]


def _census(pairs: list[tuple[Voiced, Voiced, Fraction, Fraction, Fraction]]) -> Counter:
    """Every half-bar of every pair, keyed (pitches the SUBJECT sounds, pitches the COUNTERSUBJECT
    sounds). The roles are kept because Bob's sentence is conditional: the countersubject's tail
    must go somewhere *while the subject is resting*."""
    tally: Counter = Counter()
    for subject, cs, lo, hi, bar in pairs:
        for window_lo, window_hi in _windows(lo=lo, hi=hi, bar=bar):
            a: int = len(subject.pitches(window_lo, window_hi))
            b: int = len(cs.pitches(window_lo, window_hi))
            tally["silent" if a == 0 or b == 0 else (a, b)] += 1
    return tally


def _stalls(tally: Counter) -> tuple[int, int, int, int]:
    """(half-bars read, the subject resting, of those the countersubject also resting, both frozen)."""
    live: list[tuple[tuple[int, int], int]] = [(k, n) for k, n in tally.items() if k != "silent"]
    read: int = sum(n for _k, n in live)
    resting: int = sum(n for k, n in live if k[0] <= _MARK_TIME_PITCHES)
    joint: int = sum(n for k, n in live if max(k) <= _MARK_TIME_PITCHES)
    frozen: int = sum(n for k, n in live if max(k) <= _FROZEN_PITCHES)
    return read, resting, joint, frozen


def _report(name: str, tally: Counter) -> None:
    read, resting, joint, frozen = _stalls(tally)
    assert read > 0, f"{name}: no half-bar lies wholly inside any pair's span -- nothing to report"
    assert resting > 0, f"{name}: the subject rests in no half-bar -- the conditional has no population"
    print(f"{name}: {read} half-bars read, {tally['silent']} with a silent voice")
    print(f"  subject resting (<= {_MARK_TIME_PITCHES} pitches):  {resting} ({100 * resting / read:.1f}%)")
    print(f"  ... and the countersubject too: {joint} ({100 * joint / resting:.1f}% of those, "
          f"{100 * joint / read:.1f}% of all)")
    print(f"  both frozen (<= {_FROZEN_PITCHES} pitch):          {frozen} ({100 * frozen / read:.1f}%)")
    under: Counter = Counter()
    for key, n in tally.items():
        if key != "silent" and key[0] <= _MARK_TIME_PITCHES:
            under[min(key[1], 5)] += n
    print("  countersubject pitches while the subject rests (5 = five or more): "
          + ", ".join(f"{k}={under[k]} ({100 * under[k] / resting:.0f}%)" for k in sorted(under)))


def _positions(pairs: list[tuple[Voiced, Voiced, Fraction, Fraction, Fraction]]) -> Counter:
    """WHERE in the pair's span a joint stall falls: the half-bar's place among the span's own
    half-bars, as first / interior / last. The keep-moving rule's partner list is read off this."""
    tally: Counter = Counter()
    for subject, cs, lo, hi, bar in pairs:
        spans: list[tuple[Fraction, Fraction]] = _windows(lo=lo, hi=hi, bar=bar)
        for i, (window_lo, window_hi) in enumerate(spans):
            a: int = len(subject.pitches(window_lo, window_hi))
            b: int = len(cs.pitches(window_lo, window_hi))
            if a == 0 or b == 0 or max(a, b) > _MARK_TIME_PITCHES:
                continue
            tally["last" if i == len(spans) - 1 else ("first" if i == 0 else "interior")] += 1
            tally["subject also last"] += int(i == len(spans) - 1)
    return tally


def _position_report(name: str, pairs: list[tuple[Voiced, Voiced, Fraction, Fraction, Fraction]]) -> None:
    tally: Counter = _positions(pairs)
    total: int = tally["first"] + tally["interior"] + tally["last"]
    assert total > 0, f"  {name}: no joint stall to place"
    print(f"  {name}: {total} joint stalls -- first {tally['first']} "
          f"({100 * tally['first'] / total:.0f}%), interior {tally['interior']} "
          f"({100 * tally['interior'] / total:.0f}%), last {tally['last']} "
          f"({100 * tally['last'] / total:.0f}%)")


def _beats(voice: Voiced, *, lo: Fraction, hi: Fraction, beat: Fraction) -> list[tuple[tuple, ...]]:
    """Each whole beat's ATTACKS as (offset in the beat, position), beats with none left empty."""
    first: int = -(-lo // beat)
    out: list[tuple[tuple, ...]] = []
    for k in range(first, int(hi // beat)):
        start: Fraction = k * beat
        out.append(tuple((onset - start, pos) for onset, _end, pos in voice.notes
                         if start <= onset < start + beat))
    return out


def _restates(voice: Voiced, *, lo: Fraction, hi: Fraction, beat: Fraction) -> tuple[int, int, int]:
    """(consecutive sounding beat pairs, pairs restating the previous beat's PITCHES verbatim, pairs
    repeating its rhythm at a new pitch -- a sequence, which goes somewhere)."""
    cells: list[tuple[tuple, ...]] = _beats(voice, lo=lo, hi=hi, beat=beat)
    pairs = same = moved = 0
    for one, two in zip(cells, cells[1:]):
        if not one or not two:
            continue
        pairs += 1
        if [o for o, _p in one] != [o for o, _p in two]:
            continue
        steps: set[int] = {b - a for (_o, a), (_q, b) in zip(one, two)}
        same += int(steps == {0})
        moved += int(len(steps) == 1 and steps != {0})
    return pairs, same, moved


def _oscillation(voice: Voiced, *, lo: Fraction, hi: Fraction) -> int:
    """The longest run of consecutive ATTACKS covering at most two distinct pitches -- Bob's "same
    two-note alternation, played twice". A run of two is any two notes and says nothing; a run of
    four is A-G-A-G."""
    pitches: list[int] = [pos for onset, _end, pos in voice.notes if lo <= onset < hi]
    longest = start = 0
    for end in range(len(pitches)):
        while len(set(pitches[start:end + 1])) > _MARK_TIME_PITCHES:
            start += 1
        longest = max(longest, end + 1 - start)
    return longest


def _oscillation_report(name: str, rows: list[tuple[Voiced, Fraction, Fraction, Fraction]]) -> None:
    runs: Counter = Counter(min(_oscillation(voice, lo=lo, hi=hi), 6) for voice, lo, hi, _beat in rows)
    total: int = sum(runs.values())
    print(f"  {name}: longest two-pitch attack run per line (6 = six or more): "
          + ", ".join(f"{k}={runs[k]} ({100 * runs[k] / total:.0f}%)" for k in sorted(runs)))


def _restate_report(name: str, rows: list[tuple[Voiced, Fraction, Fraction, Fraction]]) -> None:
    pairs = same = moved = 0
    for voice, lo, hi, beat in rows:
        got: tuple[int, int, int] = _restates(voice, lo=lo, hi=hi, beat=beat)
        pairs, same, moved = pairs + got[0], same + got[1], moved + got[2]
    assert pairs > 0, f"{name}: no two consecutive sounding beats -- nothing to report"
    print(f"  {name}: {pairs} consecutive sounding beat pairs; "
          f"verbatim restatement {same} ({100 * same / pairs:.1f}%), "
          f"same rhythm at a new pitch {moved} ({100 * moved / pairs:.1f}%)")


def _bach(db: Path) -> Counter:
    """Every mined countersubject window as a pair: the countersubject against the answer."""
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    census = extract_windows(read_movements(conn))
    conn.close()
    pairs: list[tuple[Voiced, Voiced, Fraction, Fraction, Fraction]] = []
    for window in census.windows:
        pairs.append((_of_line(window.ans_line), _of_line(window.cs_line), window.tb, window.t1, window.bar))
    print(f"bach: {len(census.windows)} countersubject windows of {census.movements} movements")
    _oscillation_report("bach countersubject",
                        [(cs, lo, hi, w.beat) for (_s, cs, lo, hi, _bar), w in zip(pairs, census.windows)])
    _oscillation_report("bach answer",
                        [(s, lo, hi, w.beat) for (s, _cs, lo, hi, _bar), w in zip(pairs, census.windows)])
    _restate_report("bach countersubject",
                    [(cs, lo, hi, w.beat) for (_s, cs, lo, hi, _bar), w in zip(pairs, census.windows)])
    _restate_report("bach answer",
                    [(s, lo, hi, w.beat) for (s, _cs, lo, hi, _bar), w in zip(pairs, census.windows)])
    _position_report("bach", pairs)
    return _census(pairs)


def _row_pair(row: dict) -> tuple[Voiced, Voiced, Fraction, Fraction, Fraction]:
    subject: Voiced = _of_row(row["subject_pitch_levels"], row["subject_durations"])
    cs: Voiced = _of_row(row["cs_pitch_levels"], row["cs_durations"])
    span: Fraction = sum((Fraction(d) for d in row["subject_durations"]), Fraction(0))
    return subject, cs, Fraction(0), span, Fraction(1)


def _row_stalls(row: dict) -> int:
    """How many of this row's half-bars are a joint stall."""
    one, two, lo, hi, bar = _row_pair(row)
    return sum(1 for window_lo, window_hi in _windows(lo=lo, hi=hi, bar=bar)
               if max(len(one.pitches(window_lo, window_hi)),
                      len(two.pitches(window_lo, window_hi))) <= _MARK_TIME_PITCHES)


def _frame(folder: Path) -> Counter:
    """One committed frame's listed rows AND its prizes -- the library is the union of both spans
    (#0497), so a census of one of them is a census of part of the library."""
    doc: dict = yaml.safe_load((folder / "subject_prizes.yaml").read_text(encoding="utf-8"))
    rows: dict[str, dict] = {r["stem"]: r for r in doc["prizes"] + doc["subjects"]}
    refused: int = sum(1 for row in rows.values() if _row_stalls(row) > 0)
    print(f"{folder.name}: {len(rows)} rows, {refused} hold a joint stall "
          f"({100 * refused / len(rows):.1f}% -- what a joint screen would refuse)")
    built: list[tuple[Voiced, Voiced, Fraction, Fraction, Fraction]] = [_row_pair(row) for row in rows.values()]
    beat: Fraction = Fraction(1, 4)
    _oscillation_report("countersubject", [(two, lo, hi, beat) for _one, two, lo, hi, _bar in built])
    _oscillation_report("subject", [(one, lo, hi, beat) for one, _two, lo, hi, _bar in built])
    _restate_report("countersubject", [(two, lo, hi, beat) for _one, two, lo, hi, _bar in built])
    _restate_report("subject", [(one, lo, hi, beat) for one, _two, lo, hi, _bar in built])
    _position_report(folder.name, built)
    return _census(built)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=None,
                        help="canonical.db (main checkout only); omit to census the library alone")
    args = parser.parse_args()
    if args.db is not None:
        assert args.db.is_file(), (
            f"corpus DB not found: {args.db}. canonical.db is gitignored and lives in the main "
            f"checkout only (CLAUDE.md) -- pass --db pointing at it, read-only.")
        _report("bach", _bach(args.db))
    for folder in sorted(p for p in _LIBRARY.iterdir() if (p / "subject_prizes.yaml").is_file()):
        _report(folder.name, _frame(folder))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
