# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""probe_bar_repeats -- does a composed piece REPLAY a bar note for note? The census behind #0415.

    .venv\\Scripts\\python.exe tools\\probe_bar_repeats.py <dir> [<dir> ...]

Read-then-report over a `prelude`-family compose directory (`.note` + `.trace` + `.brief`, stem
by stem). Three statistics, each the one #0415's 2026-09-22 anchor ruling is judged on:

1. **LITERAL BAR REPEATS, both voices.** A bar's content in one voice is the set of its notes as
   (onset from the barline, MIDI, duration). Two DIFFERENT bars of one voice whose content is
   identical and non-empty are a literal pair. EVERY pair is counted -- adjacent ones and ones
   further apart, same-chord ones (a returning root, #0415's head) and CROSS-chord ones (two
   chords whose figure opens on one pitch) -- and each is reported under all three splits. #0415's
   own historical definition (upper voice, bars at least two apart) is one cell of that table.

2. **THE FIGURE'S PER-BAR REGISTER MOVE**, the statistic `planner.figure_register_trajectory`'s
   docstring measures and `register_authority.md` S2 names: Bach's WTC preludes move a median
   2.46 semitones per bar. The figure's voice per bar is the trace's own (`soprano-led` -> voice 0,
   `bass-led` -> voice 1); a bar's register is the mean MIDI of that voice's onsets in it
   (`tools/mine_register_common.per_bar_centres`, onset-unweighted). A move is read only across a
   seam where the SAME voice carries the figure on both sides (#0333: a carrier swap is the figure
   changing hands, not a register move). The OPENING move -- the figure's first pitch bar to bar,
   the anchor itself -- is reported beside it, because that is the quantity the anchor decides.

3. **THE LOWEST VOICE ON THE ROOT** -- the 2026-08-05 guard (harmonic_grammar_campaign.md S5.15:
   1.7% before that ruling, 83.3% after). Per traced bar, the lowest MIDI with an onset on the
   downbeat, against the trace's planned root.

Error and warning counts are read from the trace's FAULTS line (E010 gates on the first).

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here, outside
`src/`; it throws rather than degrading (L021).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean, median

import yaml

# One traced bar: `b12  F.subject  bass-led  Em:F# PD  -> spun_dialogue`, or with the half-bar
# clock's second chord, `b1  F.subject  soprano-led  C:C T | E T  -> spun_dialogue`.
_BAR_LINE: re.Pattern[str] = re.compile(
    r"\bb(\d+)\s+F\.\S+\s+(soprano|bass)-led\s+([A-G][#b]?m?):([A-G][#b]?)\s+\S+"
    r"(?:\s+\|\s+([A-G][#b]?)\s+\S+)?\s+->\s+(\w+)")
_FAULTS: re.Pattern[str] = re.compile(r"^FAULTS\s+(\d+) error\D+(\d+) warning")
_LED_VOICE: dict[str, int] = {"soprano": 0, "bass": 1}
_NATURAL_PC: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL: dict[str, int] = {"": 0, "#": 1, "b": -1}
_PCS: int = 12
_VOICES: tuple[int, ...] = (0, 1)

Content = tuple[tuple[Fraction, int, Fraction], ...]


@dataclass(frozen=True)
class TracedBar:
    """What the planner said about one bar: its figure voice, root and family."""
    bar: int
    fig_voice: int
    chord: str
    root_pc: int
    family: str


@dataclass(frozen=True)
class Piece:
    """One composed piece, read."""
    name: str
    bars: int
    content: dict[int, dict[int, Content]]
    traced: dict[int, TracedBar]
    errors: int
    warnings: int


def _pc(name: str) -> int:
    """A note name's pitch class (`F#` -> 6)."""
    return (_NATURAL_PC[name[0]] + _ACCIDENTAL[name[1:]]) % _PCS


def _bar_length(*, brief: Path) -> Fraction:
    """The piece's bar length in whole notes, from its `.brief` metre."""
    data: dict = yaml.safe_load(brief.read_text(encoding="utf-8"))
    num, den = data["metre"]
    return Fraction(int(num), int(den))


def _content(*, note: Path, bar_len: Fraction) -> tuple[dict[int, dict[int, Content]], int]:
    """Per voice, per bar: its notes as (onset from the barline, MIDI, duration), sorted."""
    raw: dict[int, dict[int, list[tuple[Fraction, int, Fraction]]]] = {v: {} for v in _VOICES}
    last: int = 0
    with note.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            bar: int = int(row["bar"])
            voice: int = int(row["track"])
            assert voice in _VOICES, f"{note}: track {voice} -- this census reads two voices"
            onset: Fraction = Fraction(row["offset"]) - (bar - 1) * bar_len
            assert 0 <= onset < bar_len, (
                f"{note}: a note at offset {row['offset']} is labelled bar {bar}, which does not "
                f"hold it at a bar of {bar_len} -- a metre change or an anacrusis this census "
                f"does not model. Extend it before reading this piece.")
            raw[voice].setdefault(bar, []).append((onset, int(row["midi"]), Fraction(row["duration"])))
            last = max(last, bar)
    return {v: {b: tuple(sorted(ns)) for b, ns in bars.items()} for v, bars in raw.items()}, last


def _traced(*, trace: Path) -> tuple[dict[int, TracedBar], int, int]:
    """The trace's per-bar figure lines, and its error / warning counts."""
    bars: dict[int, TracedBar] = {}
    faults: tuple[int, int] | None = None
    for line in trace.read_text(encoding="utf-8").splitlines():
        found = _BAR_LINE.search(line)
        if found is not None:
            bar = int(found.group(1))
            second: str = f"|{found.group(5)}" if found.group(5) else ""
            bars[bar] = TracedBar(
                bar=bar, fig_voice=_LED_VOICE[found.group(2)],
                chord=f"{found.group(3)}:{found.group(4)}{second}", root_pc=_pc(found.group(4)),
                family=found.group(6))
        counted = _FAULTS.match(line)
        if counted is not None:
            faults = (int(counted.group(1)), int(counted.group(2)))
    assert faults is not None, f"{trace}: no FAULTS line -- not a compose trace"
    return bars, faults[0], faults[1]


def read_piece(*, note: Path) -> Piece:
    """One piece, from its `.note` and the `.trace` / `.brief` beside it."""
    trace: Path = note.with_suffix(".trace")
    brief: Path = note.with_suffix(".brief")
    assert trace.is_file() and brief.is_file(), f"{note}: its .trace and .brief must sit beside it"
    content, bars = _content(note=note, bar_len=_bar_length(brief=brief))
    traced, errors, warnings = _traced(trace=trace)
    return Piece(name=note.stem, bars=bars, content=content, traced=traced,
                 errors=errors, warnings=warnings)


def literal_pairs(piece: Piece) -> list[tuple[int, int, int]]:
    """Every (voice, earlier bar, later bar) whose non-empty content is identical."""
    out: list[tuple[int, int, int]] = []
    for voice in _VOICES:
        bars: dict[int, Content] = piece.content[voice]
        for a, b in combinations(sorted(bars), 2):
            if bars[a] and bars[a] == bars[b]:
                out.append((voice, a, b))
    return out


def _chord(piece: Piece, bar: int) -> str:
    """The traced chord of *bar*, or '-' where no figure line names one."""
    return piece.traced[bar].chord if bar in piece.traced else "-"


def figure_moves(piece: Piece) -> tuple[list[float], list[tuple[int, int]]]:
    """(centre moves, (voice, opening move)) across every seam the SAME voice figures on both
    sides. The opening move is kept per voice: the anchor ruling's own baseline (5.00, the root
    motion) is the UPPER figure's, and a bass figure keeps its root by rule."""
    centres: list[float] = []
    openings: list[tuple[int, int]] = []
    for bar in sorted(piece.traced):
        prev: TracedBar | None = piece.traced.get(bar - 1)
        here: TracedBar = piece.traced[bar]
        if prev is None or prev.fig_voice != here.fig_voice:
            continue
        a: Content = piece.content[here.fig_voice].get(bar - 1, ())
        b: Content = piece.content[here.fig_voice].get(bar, ())
        if not a or not b:
            continue
        centres.append(abs(mean(m for _o, m, _d in b) - mean(m for _o, m, _d in a)))
        openings.append((here.fig_voice, abs(b[0][1] - a[0][1])))
    return centres, openings


def bass_on_root(piece: Piece) -> tuple[int, int]:
    """(traced bars whose lowest downbeat onset is the planned root, traced bars read)."""
    hit: int = 0
    read: int = 0
    for bar, traced in piece.traced.items():
        down: list[int] = [m for v in _VOICES for o, m, _d in piece.content[v].get(bar, ()) if o == 0]
        if not down:
            continue
        read += 1
        hit += int(min(down) % _PCS == traced.root_pc)
    return hit, read


def _pair_line(piece: Piece, voice: int, a: int, b: int) -> str:
    """One pair, with what distinguishes it: the chords, the families, the opening pitch."""
    fam = lambda bar: piece.traced[bar].family if bar in piece.traced else "-"  # noqa: E731
    return (f"    v{voice} bars {a:>2}/{b:<2} gap {b - a:>2}  {_chord(piece, a):>6} / "
            f"{_chord(piece, b):<6} {fam(a)}/{fam(b)}  opens {piece.content[voice][a][0][1]}")


def report(pieces: list[Piece]) -> None:
    """Per piece, then pooled: the three statistics and the fault counts."""
    all_pairs: list[tuple[Piece, int, int, int]] = []
    centres: list[float] = []
    openings: list[tuple[int, int]] = []
    hit_all: int = 0
    read_all: int = 0
    print(f"{'piece':18} {'bars':>4} {'err':>3} {'warn':>4} {'pairs':>5} {'v0':>3} {'v1':>3} "
          f"{'adj':>3} {'cross':>5} {'med_ctr':>7} {'med_open':>8} {'root':>9}")
    for piece in pieces:
        pairs = literal_pairs(piece)
        all_pairs.extend((piece, v, a, b) for v, a, b in pairs)
        c, o = figure_moves(piece)
        centres.extend(c)
        openings.extend(o)
        hit, read = bass_on_root(piece)
        hit_all += hit
        read_all += read
        cross = sum(1 for _v, a, b in pairs if _chord(piece, a) != _chord(piece, b))
        print(f"{piece.name:18} {piece.bars:4} {piece.errors:3} {piece.warnings:4} {len(pairs):5} "
              f"{sum(1 for v, _a, _b in pairs if v == 0):3} {sum(1 for v, _a, _b in pairs if v == 1):3} "
              f"{sum(1 for _v, a, b in pairs if b - a == 1):3} {cross:5} "
              f"{median(c) if c else float('nan'):7.2f} "
              f"{median(m for _v, m in o) if o else float('nan'):8.2f} "
              f"{hit:>4}/{read:<4}")
        for v, a, b in pairs:
            print(_pair_line(piece, v, a, b))
    bars: int = sum(p.bars for p in pieces)
    n: int = len(all_pairs)
    upper_far: int = sum(1 for _p, v, a, b in all_pairs if v == 0 and b - a >= 2)
    cross: int = sum(1 for p, _v, a, b in all_pairs if _chord(p, a) != _chord(p, b))
    print(f"\nPOOLED over {len(pieces)} pieces, {bars} bars")
    print(f"  errors {sum(p.errors for p in pieces)}, warnings {sum(p.warnings for p in pieces)}")
    print(f"  literal pairs, both voices: {n} = {n / bars:.3f} per bar "
          f"(v0 {sum(1 for _p, v, _a, _b in all_pairs if v == 0)}, "
          f"v1 {sum(1 for _p, v, _a, _b in all_pairs if v == 1)}; "
          f"adjacent {sum(1 for _p, _v, a, b in all_pairs if b - a == 1)}; cross-chord {cross})")
    print(f"  #0415's own definition (upper voice, bars >= 2 apart): {upper_far}")
    print(f"  pieces carrying a pair: {len({p.name for p, _v, _a, _b in all_pairs})} of {len(pieces)}")
    print(f"  figure per-bar CENTRE move: median {median(centres):.2f} st, mean {mean(centres):.2f} "
          f"over {len(centres)} seams (Bach 2.46 / 3.26)")
    for label, keep in (("both voices", _VOICES), ("upper figure", (0,)), ("bass figure", (1,))):
        moves: list[int] = [m for v, m in openings if v in keep]
        print(f"  figure per-bar OPENING move, {label}: median {median(moves):.2f} st, mean "
              f"{mean(moves):.2f} over {len(moves)} seams")
    print(f"  lowest downbeat voice on the planned root: {hit_all}/{read_all} = "
          f"{hit_all / read_all:.3f}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dirs", nargs="+", help="compose --out directories holding .note files")
    args = parser.parse_args(argv)
    notes: list[Path] = []
    for d in args.dirs:
        path: Path = Path(d)
        assert path.is_dir(), f"{path} is not a directory -- point this at a compose --out dir"
        notes.extend(sorted(p for p in path.glob("*.note") if not p.stem.endswith(".human")))
    assert notes, f"no .note files under {args.dirs}"
    report([read_piece(note=n) for n in notes])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
