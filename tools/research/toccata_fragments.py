# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""A toccata (default BWV 911), movement by movement: the top and bottom lines as repeated, transposed fragments.

    .venv\\Scripts\\python.exe tools\\research\\toccata_fragments.py [--bwv 911] [--match generic|semitone]
                                                              [--min-len 4] [--max-len 64] [--min-count 3]
                                                              [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_fragments.py --note <ours.note> [--bars LO HI] [...]

`--note` reads one of OUR 4/4 `.note` files instead (`note_source`, via `note_movement`: a note sounds for its
written value), with the same eyes (docs/Tier3_Design/toccata/toccata_implement.md S1).

The operator's observation (2026-10-08): Bach builds the toccata from small, often scalar or near-scalar runs,
rather like a subject and countersubject; the subject is restated with transposition, the countersubject too, in
close to lockstep rhythm. This tool measures it, movement by movement, off `canonical.db`:

  1. TIMESTEPS. Every distinct onset tick of the movement is a timestep. At each, the notes SOUNDING (from onset to
     the later of the MIDI gate and the inter-onset interval) give a TOP and a BOTTOM pitch.
  2. LINES. The TOP LINE is the top pitch at every timestep where it is STRUCK (a note of that pitch starts there);
     the BOTTOM LINE likewise. A held top note over a running inner part is one entry, not many.
  3. FRAGMENTS. A sliding window of `--min-len`..`--max-len` line entries is keyed on its RELATIVE PITCHES (the
     interval from each entry to the next) and its RHYTHM (each inter-onset interval in 32nds). `--match semitone`
     keys the intervals in semitones (a real transposition); `--match generic` (the default) keys them by step
     class -- 0 repeat, 1 step (1-2 semitones), 2 third (3-4), 3 fourth/fifth (5-7), 4 wider, signed -- so a
     DIATONIC transposition (a sequence up a step in the key, a tonal answer) matches too. A key seen `--min-count`
     times or more is a repeated fragment; the longest are reported and a shorter one only where it recurs OUTSIDE
     every longer fragment already reported.
  4. LOCKSTEP. For each occurrence of a repeated top fragment the bottom line over the same tick span is read the
     same way (relative pitch and rhythm). Occurrences whose bottom shape agrees are in LOCKSTEP: the subject's
     countersubject came with it, transposed. The share reported is the largest agreeing group over the count.

A fragment is SCALAR where every interval is a step or a repeat, NEAR-SCALAR where at most one is wider.
Exit code 0 always: a measurement.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_reader import pitch_name
import note_movement
from toccata_t1_study import _DB

_GRAIN_PER_WHOLE: int = 32             # rhythm is keyed in 32nds
_WHOLE_PER_QUARTER: Fraction = Fraction(1, 4)
_STEP_CLASS_BOUNDS: tuple[int, ...] = (0, 2, 4, 7)   # repeat | step | third | fourth-fifth | wider
_MOVEMENT_SQL: str = ("SELECT m.ID, m.ordinal, m.notes, f.ppq FROM vMovement m JOIN tFile f ON f.ID = m.file "
                      "WHERE m.catalog = 'BWV' AND m.catalog_number = ? ORDER BY m.ordinal")
_NOTE_SQL: str = ("SELECT n.onset_tick, n.release_tick, n.Duration, n.midiNote FROM tNote n "
                  "JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID "
                  "WHERE a.movement = ? AND j.note IS NULL ORDER BY n.onset_tick, -n.midiNote")


@dataclass(frozen=True)
class Note:
    on: int        # onset tick
    off: int       # end of sounding: the later of the MIDI gate and the inter-onset interval
    pitch: int


@dataclass(frozen=True)
class Entry:
    """One struck entry of a line: the tick it is struck on and its pitch."""
    tick: int
    pitch: int


@dataclass(frozen=True)
class Fragment:
    """A repeated window of a line: its key and the entry indices where it starts."""
    length: int
    key: tuple
    starts: tuple[int, ...]


def _notes(db: sqlite3.Connection, movement: int, ppq: int) -> list[Note]:
    """The movement's sounding notes, junk excluded, in onset order."""
    rows = db.execute(_NOTE_SQL, (movement,)).fetchall()
    out: list[Note] = []
    for on, release, duration, pitch in rows:
        ioi_ticks: int = int(Fraction(duration) / _WHOLE_PER_QUARTER * ppq) if duration is not None else 0
        out.append(Note(on=int(on), off=max(int(release), int(on) + ioi_ticks), pitch=int(pitch)))
    assert out, f"movement {movement}: no notes"
    return out


def note_source(path: Path, *, bars: list[int] | None = None) -> tuple[MovementGrid, list[Note], int]:
    """One of OUR `.note` files as a movement (`note_movement`): its grid, its sounding notes, its ppq."""
    rows = note_movement.read_rows(path, bars=(bars[0], bars[1]) if bars else None)
    return (note_movement.grid(), [Note(on=on, off=off, pitch=pitch) for on, off, pitch in note_movement.sounding(rows)],
            note_movement.PPQ)


def _lines(notes: list[Note]) -> tuple[list[Entry], list[Entry]]:
    """The TOP and BOTTOM lines: at every onset tick, the extreme sounding pitch where it is struck there."""
    ticks: list[int] = sorted({n.on for n in notes})
    top: list[Entry] = []
    bottom: list[Entry] = []
    for t in ticks:
        sounding: list[Note] = [n for n in notes if n.on <= t < n.off]
        struck: set[int] = {n.pitch for n in notes if n.on == t}
        hi: int = max(n.pitch for n in sounding)
        lo: int = min(n.pitch for n in sounding)
        if hi in struck:
            top.append(Entry(tick=t, pitch=hi))
        if lo in struck:
            bottom.append(Entry(tick=t, pitch=lo))
    return top, bottom


def _step_class(semitones: int) -> int:
    """Signed step class: 0 repeat, 1 step, 2 third, 3 fourth/fifth, 4 wider."""
    size: int = abs(semitones)
    cls: int = sum(1 for bound in _STEP_CLASS_BOUNDS if size > bound)
    return cls if semitones >= 0 else -cls


def _key(entries: list[Entry], start: int, length: int, *, match: str, ppq: int) -> tuple:
    """The window's key: relative pitches then the inter-onset rhythm in 32nds."""
    window: list[Entry] = entries[start:start + length]
    semis: list[int] = [b.pitch - a.pitch for a, b in zip(window, window[1:])]
    pitches: tuple[int, ...] = tuple(semis) if match == "semitone" else tuple(_step_class(s) for s in semis)
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    rhythm: tuple[Fraction, ...] = tuple(Fraction(b.tick - a.tick) / grain for a, b in zip(window, window[1:]))
    return pitches, rhythm


def _fragments(entries: list[Entry], *, match: str, ppq: int, min_len: int, max_len: int,
               min_count: int) -> list[Fragment]:
    """The maximal repeated windows, longest first. A shorter window is kept only where at least `min_count` of
    its occurrences start outside every longer fragment's occurrences."""
    covered: set[int] = set()        # entry indices inside a reported fragment's occurrences
    out: list[Fragment] = []
    for length in range(min(max_len, len(entries)), min_len - 1, -1):
        starts_by_key: dict[tuple, list[int]] = defaultdict(list)
        for start in range(len(entries) - length + 1):
            starts_by_key[_key(entries, start, length, match=match, ppq=ppq)].append(start)
        for key, starts in starts_by_key.items():
            fresh: list[int] = [s for s in starts if not all(i in covered for i in range(s, s + length))]
            if len(starts) < min_count or len(fresh) < min_count:
                continue
            out.append(Fragment(length=length, key=key, starts=tuple(starts)))
            covered.update(i for s in starts for i in range(s, s + length))
    return out


def _span(entries: list[Entry], start: int, length: int) -> tuple[int, int]:
    """The tick span an occurrence covers: its first strike to the strike after it (or its last strike)."""
    end_index: int = start + length
    end: int = entries[end_index].tick if end_index < len(entries) else entries[end_index - 1].tick + 1
    return entries[start].tick, end


def _shape(entries: list[Entry], lo: int, hi: int, *, match: str, ppq: int) -> frozenset[tuple]:
    """A line's relative shape over a tick span: each entry inside it as (offset in 32nds, pitch relative to the
    first entry inside), so two spans compare as sets and one extra note costs one element, not the match."""
    inside: list[Entry] = [e for e in entries if lo <= e.tick < hi]
    if not inside:
        return frozenset()
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    rel = (lambda s: s) if match == "semitone" else _step_class
    return frozenset((Fraction(e.tick - lo) / grain, rel(e.pitch - inside[0].pitch)) for e in inside)


def _lockstep(frag: Fragment, line: list[Entry], other: list[Entry], *, match: str, ppq: int) -> float:
    """How far the other line moves in lockstep with the fragment: the mean, over every pair of occurrences, of
    the overlap (intersection over union) of the other line's shape across the two spans."""
    shapes: list[frozenset[tuple]] = [_shape(other, *_span(line, s, frag.length), match=match, ppq=ppq)
                                      for s in frag.starts]
    pairs: list[float] = [len(a & b) / len(a | b) for i, a in enumerate(shapes) for b in shapes[i + 1:] if a | b]
    return sum(pairs) / len(pairs) if pairs else 0.0


def _census(line: list[Entry]) -> str:
    """The line's intervals by step class, as shares: repeat, step, third, fourth/fifth, wider."""
    classes: list[int] = [abs(_step_class(b.pitch - a.pitch)) for a, b in zip(line, line[1:])]
    names: tuple[str, ...] = ("repeat", "step", "third", "4th/5th", "wider")
    return ", ".join(f"{names[c]} {100 * classes.count(c) / len(classes):.0f}%" for c in range(len(names)))


def _scalar_label(key: tuple, match: str) -> str:
    """SCALAR where every interval is a step or repeat, NEAR-SCALAR where at most one is wider, else LEAPING."""
    wide: int = sum(1 for p in key[0] if (abs(p) > 2 if match == "semitone" else abs(p) > 1))
    return "scalar" if wide == 0 else "near-scalar" if wide == 1 else "leaping"


def _interval_text(key: tuple, match: str) -> str:
    """The relative pitches as text: semitones signed, or step classes as R S 3 5 W with direction."""
    if match == "semitone":
        return " ".join(f"{p:+d}" for p in key[0])
    names: dict[int, str] = {0: "R", 1: "S", 2: "3", 3: "5", 4: "W"}
    return " ".join(("" if p == 0 else "+" if p > 0 else "-") + names[abs(p)] for p in key[0])


def _rhythm_text(key: tuple) -> str:
    """The inter-onset rhythm in 32nds, each as an integer or a fraction."""
    return " ".join(str(r) for r in key[1])


def _where(grid: MovementGrid, entries: list[Entry], start: int) -> str:
    """bar.beat and pitch of an occurrence's first strike."""
    bar, beat = grid.bar_beat(onset_tick=entries[start].tick)
    return f"{bar}.{float(beat):g}:{pitch_name(entries[start].pitch)}"


def _dump(name: str, line: list[Entry], grid: MovementGrid, *, lo: int, hi: int) -> None:
    """The line's entries over bars lo..hi, one bar per row: bar, then beat:pitch per strike."""
    print(f"\n### {name} line, bars {lo}-{hi}")
    by_bar: dict[int, list[str]] = defaultdict(list)
    for e in line:
        bar, beat = grid.bar_beat(onset_tick=e.tick)
        if lo <= bar <= hi:
            by_bar[bar].append(f"{float(beat):g}:{pitch_name(e.pitch)}")
    for bar in sorted(by_bar):
        print(f"- b{bar}: " + " ".join(by_bar[bar]))


def _report_line(name: str, line: list[Entry], other: list[Entry], grid: MovementGrid, *, match: str, ppq: int,
                 min_len: int, max_len: int, min_count: int) -> None:
    frags: list[Fragment] = _fragments(line, match=match, ppq=ppq, min_len=min_len, max_len=max_len,
                                       min_count=min_count)
    covered: set[int] = {i for f in frags for s in f.starts for i in range(s, s + f.length)}
    print(f"\n### {name} line: {len(line)} entries, {len(frags)} repeated fragments, "
          f"{len(covered)}/{len(line)} entries inside one ({100 * len(covered) / len(line):.0f}%)")
    print(f"intervals: {_census(line)}")
    print("| len | x | kind | intervals | rhythm (32nds) | lockstep | at |")
    print("|---|---|---|---|---|---|---|")
    for f in sorted(frags, key=lambda f: (-f.length * len(f.starts), -f.length)):
        at: str = " ".join(_where(grid, line, s) for s in f.starts)
        print(f"| {f.length} | {len(f.starts)} | {_scalar_label(f.key, match)} | `{_interval_text(f.key, match)}` | "
              f"`{_rhythm_text(f.key)}` | {100 * _lockstep(f, line, other, match=match, ppq=ppq):.0f}% | {at} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bwv", default="911", help="catalogue number (default 911)")
    parser.add_argument("--match", choices=("generic", "semitone"), default="generic")
    parser.add_argument("--min-len", type=int, default=4, help="shortest window, in line entries")
    parser.add_argument("--max-len", type=int, default=64, help="longest window, in line entries; it must exceed "
                        "the longest real repeat, or that repeat is reported as a comb of shifted windows")
    parser.add_argument("--min-count", type=int, default=3, help="a fragment must recur this often")
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--dump", type=int, nargs=2, metavar=("BAR_LO", "BAR_HI"),
                        help="instead of mining, print the two lines' entries over these bars (1-based, inclusive)")
    parser.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 .note files instead of the corpus")
    parser.add_argument("--bars", type=int, nargs=2, metavar=("LO", "HI"), help="with --note: these bars only")
    args = parser.parse_args()
    assert 2 <= args.min_len <= args.max_len, f"--min-len {args.min_len} must be 2..--max-len {args.max_len}"
    if args.note:
        grid, sounding, ppq = note_source(args.note, bars=args.bars)
        sources = [(args.note.name, len(sounding), grid, sounding, ppq)]
    else:
        assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
        db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
        movements = db.execute(_MOVEMENT_SQL, (args.bwv,)).fetchall()
        assert movements, f"BWV {args.bwv}: no preferred movement in {args.db}"
        sources = [(f"{ordinal} (id {movement})", count, movement_grid(db, movement), _notes(db, movement, ppq), ppq)
                   for movement, ordinal, count, ppq in movements]
    print(f"# {args.note.name if args.note else 'BWV ' + args.bwv} fragments: match={args.match}, windows "
          f"{args.min_len}-{args.max_len} entries, min count {args.min_count}")
    for label, notes, grid, sounding, ppq in sources:
        top, bottom = _lines(sounding)
        print(f"\n## movement {label}: {notes} notes, {len(top)} top strikes, "
              f"{len(bottom)} bottom strikes")
        if args.dump:
            _dump("TOP", top, grid, lo=args.dump[0], hi=args.dump[1])
            _dump("BOTTOM", bottom, grid, lo=args.dump[0], hi=args.dump[1])
            continue
        _report_line("TOP", top, bottom, grid, match=args.match, ppq=ppq, min_len=args.min_len,
                     max_len=args.max_len, min_count=args.min_count)
        _report_line("BOTTOM", bottom, top, grid, match=args.match, ppq=ppq, min_len=args.min_len,
                     max_len=args.max_len, min_count=args.min_count)


if __name__ == "__main__":
    main()
