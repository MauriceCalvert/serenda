# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""The SEQUENCE sections of Bach's keyboard toccatas and their kin, measured (docs/Tier3_Design/toccata.md S6q.1):
what a MODEL is, how many LINKS carry it, by what STEP each link moves, where the hands EXCHANGE it, and what the
harmony does inside a link.

    .venv\\Scripts\\python.exe tools\\research\\toccata_seq_study.py [--db <canonical.db>] [--section 910/2:61-82 ...] [--bars]
    .venv\\Scripts\\python.exe tools\\research\\toccata_seq_study.py --note <piece.note> --range 9-24 [--bars]

The sections are S6p's readers' (`SECTIONS`: the bars each reader called a sequence, in the stored movement's own
numbering). Each is read whole off `canonical.db`:

  a RESTATEMENT   bar b restates bar b-k (k = 1 or 2, the model's length) when, pairing each part of b with a part of
                  b-k, at least `_SHARE` of b's attacks lie in pairs whose RHYTHM (onsets inside the bar, on the
                  `_GRID`) is the same and whose INTERVALS are the same diatonically (each interval within a semitone
                  of its partner, in the same direction, one interval in `_JOIN` free: a figure's last notes TURN
                  into the next link, 910/2 b62-63): one bar transposed, as a sequence transposes it.
  the STEP        the transposition of the restatement: the median move of the paired parts' first notes, in
                  semitones (a sequence by STEP moves 1-2, by THIRD 3-4, by FOURTH 5, by FIFTH 7).
  an EXCHANGE     a restatement whose pairs cross parts: the figure one part played is now another's (Bach's
                  invertible counterpoint, 910/2 b68).
  a LINK          a bar that restates, or is restated: a RUN of links is the model and its restatements, unbroken.
  the HARMONY     the `tHarmony` chords starting in the bar, where the corpus states any (it withholds them over
                  most of these bars), and read off the notes: the FRAME (the lowest part's first attack) and the
                  ARRIVAL (its last), with the pitch classes attacked in the bar's second half -- the chord a V -> x
                  link arrives on, its local tonic x.

`--bars` prints every bar's reading; without it the per-section summary alone: the links, the model length, the
steps in order (with their direction runs), the exchanges, the chords a bar and the parts. One of OURS (`--note`, a
4/4 `.note`, its tracks the parts) is read with the same eyes over `--range`. Exit code 0 always.
"""

import argparse
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import median

from analysis.io.corpus_reader import pitch_name
from common.constants import PITCH_CLASS_NAMES
from main_corpus import CANONICAL_DB

_DB: Path = CANONICAL_DB             # the main checkout's, from any worktree (tools/research/main_corpus.py)
_GRID: int = 32                 # an onset is read on the 32nd grid of the whole note
_SHARE: float = 0.6             # a bar restates when this share of its attacks lies in matching pairs
_MODEL_MAX: int = 2             # the longest model looked for, in bars
_DIATONIC: int = 1              # two intervals are the same diatonically within this many semitones
_MIN_LINE: int = 2              # a part with fewer attacks in a bar states no figure (a held note matches anything)
_JOIN: int = 8                  # one interval in this many may differ: a figure's tail turns into the next link

# The readers' sequence sections (S6p, docs/Tier3_Design/toccata/study_2026-10-08/R1-R6): BWV/ordinal: first-last bar.
SECTIONS: tuple[tuple[str, int, int, int, str], ...] = (
    ("910", 2, 61, 82, "sequential Adagio: one bar, the hands exchanged at b68, the layout back at b80"),
    ("916", 2, 7, 21, "suspension chain: (x) passed part to part over a bass falling in fifths"),
    ("912", 1, 11, 17, "concerto (a): the theme sequenced up, swapped between the hands every bar"),
    ("912", 1, 18, 32, "concerto (b): broken triads stepping down, eighths and 16ths changing hands"),
    ("912", 1, 39, 42, "concerto (a) again, in F# minor"),
    ("913", 2, 18, 21, "fugue episode: two parts in thirds, a rising sequence"),
    ("913", 2, 36, 37, "fugue episode: four-part suspension sequence, falling by fifths"),
    ("913", 2, 63, 66, "fugue episode: a 16th scale sequence in the tenor under suspensions"),
    ("913", 4, 39, 42, "fugue episode: dotted-quarter suspensions falling a step a bar (3/4)"),
    ("913", 4, 63, 67, "the same, five links (3/4)"),
    ("914", 1, 1, 5, "solo run: a rising sequence, one link a bar (3/4)"),
    ("914", 1, 6, 8, "a falling sequence of three links over thirds (3/4)"),
    ("911", 2, 77, 82, "fugue episode: a 16th zigzag in both hands, through Eb back to C minor"),
    ("911", 2, 95, 100, "fugue episode: a two-voice sequence"),
    ("911", 2, 114, 119, "fugue episode: a broken figure over a bass climbing by step"),
    ("916", 1, 11, 17, "concerto solo episode (D)"),
    ("916", 1, 22, 27, "the same episode, transposed (E minor)"),
    ("916", 1, 33, 38, "the same episode, transposed (B minor)"),
    ("944", 2, 46, 52, "suspension sequence: four V7-I links each a step higher, two bars a link"),
    ("944", 2, 109, 115, "the same a fifth lower"),
    ("904", 1, 13, 19, "fantasia episode: (m) passed a1-a2-a3 bar by bar, descending (2/2)"),
    ("904", 1, 20, 29, "fantasia episode: (m) alternating a1/a2, rising by step (2/2)"),
    ("904", 1, 43, 56, "fantasia episode: descending fifths with (m) (2/2)"),
    ("904", 1, 81, 99, "fantasia episode: (r) rising by step (2/2)"),
)


@dataclass(frozen=True)
class Part:
    """One part's attacks in one bar: onsets as fractions of the bar, the top MIDI pitch of each (the line the ear
    follows), every pitch struck at each (`stacks`, highest first: a part's double stop is two notes), and each
    attack's GATE in whole notes (the top note's, how long the key was held: a played length, CLAUDE.md)."""
    onsets: tuple[Fraction, ...]
    pitches: tuple[int, ...]
    stacks: tuple[tuple[int, ...], ...]
    gates: tuple[Fraction, ...]

    @property
    def intervals(self) -> tuple[int, ...]:
        return tuple(b - a for a, b in zip(self.pitches, self.pitches[1:]))


@dataclass(frozen=True)
class Bar:
    number: int
    parts: dict[int, Part]                  # actuator ordinal -> its attacks
    chords: tuple[tuple[int, str], ...]     # (root pc, quality) of each tHarmony chord starting in the bar
    key: str
    whole: Fraction                         # the bar's length in whole notes

    @property
    def attacks(self) -> int:
        return sum(len(p.onsets) for p in self.parts.values())

    @property
    def lowest(self) -> Part | None:
        """The part whose first attack is lowest: the bass's line."""
        parts = [p for p in self.parts.values() if p.onsets]
        return min(parts, key=lambda p: p.pitches[0]) if parts else None

    @property
    def frame(self) -> int | None:
        return self.lowest.pitches[0] if self.lowest else None

    @property
    def arrival(self) -> int | None:
        return self.lowest.pitches[-1] if self.lowest else None

    def second_half_pcs(self, whole: Fraction) -> frozenset[int]:
        return frozenset(m % 12 for p in self.parts.values() for o, m in zip(p.onsets, p.pitches)  # lawcheck: L028 pc
                         if o >= whole / 2)


@dataclass(frozen=True)
class Restatement:
    of: int                                 # the bar restated
    step: int                               # semitones
    pairs: tuple[tuple[int, int], ...]      # (part in the earlier bar, part in this bar)
    share: float

    @property
    def exchange(self) -> bool:
        return any(a != b for a, b in self.pairs)


def _movement(db: sqlite3.Connection, bwv: str, ordinal: int) -> tuple[int, int, int, str, int]:
    row = db.execute("select ID, time_num, time_den, key, ppq from vMovement where catalog_number = ? and ordinal = ?",
                     (bwv, ordinal)).fetchone()
    assert row is not None and row[1] and row[2], f"BWV {bwv}/{ordinal}: no preferred movement with a metre"
    return row


def read_bars(db: sqlite3.Connection, bwv: str, ordinal: int, lo: int, hi: int) -> tuple[list[Bar], str]:
    """The bars *lo*..*hi* of BWV *bwv*/*ordinal*, each part's attacks and the chords stated (module docstring)."""
    mid, num, den, key, ppq = _movement(db, bwv, ordinal)
    bar_q: Fraction = Fraction(4 * num, den)
    whole: Fraction = Fraction(num, den)
    parts: dict[int, dict[int, list[tuple[Fraction, int, Fraction]]]] = {b: {} for b in range(lo, hi + 1)}
    for b, beat, a, m, gate in db.execute(
            "select bar, beat, actuator_ordinal, midiNote, release_tick - onset_tick from vNoteStrict "
            "where movement = ? and bar between ? and ? order by onset_tick, midiNote desc", (mid, lo, hi)):
        at: Fraction = (Fraction(beat).limit_denominator(_GRID * 4) - 1) / 4   # lawcheck: L028 beats to whole notes
        parts[b].setdefault(a, []).append((at, m, Fraction(gate, ppq * 4)))     # lawcheck: L028 ticks to whole notes
    chords: dict[int, list[tuple[int, str]]] = {b: [] for b in range(lo, hi + 1)}
    for onset, root, quality in db.execute(
            "select onset, root_pc, quality from vHarmony where movement = ? order by onset", (mid,)):
        b: int = int(Fraction(onset).limit_denominator(_GRID) // bar_q) + 1
        if lo <= b <= hi:
            chords[b].append((root, quality))
    areas = db.execute("select bar_lo, bar_hi, key from vKeyArea where movement = ?", (mid,)).fetchall()
    out: list[Bar] = []
    for b in range(lo, hi + 1):
        by_part: dict[int, Part] = {}
        for a, notes in sorted(parts[b].items()):
            # One attack per onset a part: the top note of a chord it strikes (the line the ear follows).
            struck: dict[Fraction, list[int]] = {}
            gates: dict[Fraction, Fraction] = {}
            for at, m, gate in notes:
                struck.setdefault(at, []).append(m)
                gates[at] = max(gates.get(at, gate), gate)
            onsets = tuple(sorted(struck))
            by_part[a] = Part(onsets=onsets, pitches=tuple(max(struck[o]) for o in onsets),
                              stacks=tuple(tuple(sorted(struck[o], reverse=True)) for o in onsets),
                              gates=tuple(gates[o] for o in onsets))
        out.append(Bar(number=b, parts=by_part, chords=tuple(chords[b]),
                       key=next((k for x, y, k in areas if x <= b <= y), "-"), whole=whole))
    return out, f"BWV {bwv}/{ordinal}, {key}, {num}/{den}"


def read_note(path: Path, *, lo: int, hi: int) -> tuple[list[Bar], str]:
    """The bars *lo*..*hi* of one of OUR 4/4 `.note` files, each track a part (module docstring)."""
    whole: Fraction = Fraction(1)
    rows = [r.split(",") for r in path.read_text(encoding="ascii").splitlines()[1:]]
    struck: dict[int, dict[int, dict[Fraction, list[int]]]] = {b: {} for b in range(lo, hi + 1)}
    for off, midi, _value, track, bar, _beat, _pitch in rows:
        b: int = int(bar)
        if lo <= b <= hi:
            struck[b].setdefault(int(track), {}).setdefault(Fraction(off) - (b - 1) * whole, []).append(int(midi))
    out: list[Bar] = []
    for b in range(lo, hi + 1):
        parts: dict[int, Part] = {}
        for track, by_onset in sorted(struck[b].items()):
            onsets = tuple(sorted(by_onset))
            parts[track] = Part(onsets=onsets, pitches=tuple(max(by_onset[o]) for o in onsets),
                                stacks=tuple(tuple(sorted(by_onset[o], reverse=True)) for o in onsets),
                                gates=tuple(Fraction(0) for _o in onsets))
        out.append(Bar(number=b, parts=parts, chords=(), key="-", whole=whole))
    return out, f"{path.name}, 4/4 (ours)"


def _same_line(a: Part, b: Part) -> bool:
    """*b* is *a* transposed: the same rhythm, each interval the same diatonically, `_JOIN` slack (module docstring)."""
    if len(a.onsets) < _MIN_LINE or a.onsets != b.onsets:
        return False
    off: int = sum(1 for x, y in zip(a.intervals, b.intervals) if abs(x - y) > _DIATONIC or (x >= 0) != (y >= 0))
    return off <= len(a.intervals) // _JOIN


def restatement(earlier: Bar, later: Bar) -> Restatement | None:
    """How *later* restates *earlier*, or None (module docstring)."""
    pairs: list[tuple[int, int]] = []
    matched: int = 0
    taken: set[int] = set()
    for pb, part in sorted(later.parts.items(), key=lambda kv: -len(kv[1].onsets)):
        pa = next((x for x, p in sorted(earlier.parts.items(), key=lambda kv: kv[0] != pb)
                   if x not in taken and _same_line(p, part)), None)
        if pa is None:
            continue
        taken.add(pa)
        pairs.append((pa, pb))
        matched += len(part.onsets)
    if not pairs or later.attacks == 0:
        return None
    share: float = matched / later.attacks
    if share < _SHARE:
        return None
    step: int = int(median(later.parts[pb].pitches[0] - earlier.parts[pa].pitches[0] for pa, pb in pairs))
    return Restatement(of=earlier.number, step=step, pairs=tuple(pairs), share=share)


def restatements(bars: list[Bar]) -> dict[int, Restatement]:
    """Each bar's restatement of the nearest earlier bar it restates, within `_MODEL_MAX`."""
    out: dict[int, Restatement] = {}
    for i, b in enumerate(bars):
        for k in range(1, _MODEL_MAX + 1):
            if i - k < 0:
                break
            r = restatement(bars[i - k], b)
            if r is not None:
                out[b.number] = r
                break
    return out


def _runs(steps: list[int]) -> str:
    """The direction runs of *steps*: `+3` three rising links in a row."""
    out: list[str] = []
    for s in steps:
        sign = "+" if s > 0 else "-" if s < 0 else "="
        if out and out[-1][0] == sign:
            out[-1] = sign + str(int(out[-1][1:]) + 1)
            continue
        out.append(sign + "1")
    return " ".join(out)


def _bar_line(b: Bar, r: Restatement | None) -> str:
    parts = " ".join(f"a{a}:{len(p.onsets)}" for a, p in sorted(b.parts.items()))
    frame = pitch_name(b.frame) if b.frame is not None else "-"
    arrival = pitch_name(b.arrival) if b.arrival is not None else "-"
    half = " ".join(PITCH_CLASS_NAMES[pc] for pc in sorted(b.second_half_pcs(b.whole)))
    how = (f"restates b{r.of} {r.step:+d} st" + (" EXCHANGE " + " ".join(f"a{x}>a{y}" for x, y in r.pairs)
                                                 if r.exchange else "") + f" ({r.share:.2f})") if r else "-"
    return (f"  b{b.number:<4} key {b.key:<9} frame {frame:<4} arrival {arrival:<4} 2nd half {{{half}}}"
            f"{' ' * max(1, 24 - len(half))}parts {parts:<26} {how}")


def section_report(db: sqlite3.Connection | None, bwv: str, ordinal: int, lo: int, hi: int, what: str,
                   bars_too: bool, note: Path | None = None) -> str:
    bars, title = read_note(note, lo=lo, hi=hi) if note is not None else read_bars(db, bwv, ordinal, lo, hi)
    rs = restatements(bars)
    linked: set[int] = set(rs) | {r.of for r in rs.values()}
    links: int = len(linked)
    model: Counter = Counter(b - r.of for b, r in rs.items())
    steps: list[int] = [rs[b.number].step for b in bars if b.number in rs]
    exchanges: list[int] = [b for b, r in rs.items() if r.exchange]
    stated: int = sum(len(b.chords) for b in bars)
    parts: Counter = Counter(len(b.parts) for b in bars)
    arrivals: list[str] = [pitch_name(b.arrival) for b in bars if b.arrival is not None]
    out: list[str] = [
        f"{title}, bars {lo}-{hi} ({hi - lo + 1}): {what}",
        f"  links {links}/{hi - lo + 1} bars; model length {dict(model) or '-'} bars; "
        f"steps {steps} (semitones), runs {_runs(steps) or '-'}; exchanges at {exchanges or 'none'}",
        f"  tHarmony chords stated {stated}; parts attacking {dict(sorted(parts.items()))}; "
        f"bass arrivals {' '.join(arrivals)}"]
    if bars_too:
        out.extend(_bar_line(b, rs.get(b.number)) for b in bars)
    return "\n".join(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", type=Path, default=_DB)
    p.add_argument("--section", action="append", default=None, help="BWV/ordinal:lo-hi, repeatable; default all")
    p.add_argument("--bars", action="store_true", help="print every bar's reading")
    p.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 .note files instead of the corpus")
    p.add_argument("--range", default=None, help="lo-hi, the bars of --note to read")
    args = p.parse_args()
    if args.note is not None:
        assert args.range, "--note needs --range lo-hi"
        lo, hi = (int(x) for x in args.range.split("-"))
        print(section_report(None, "", 0, lo, hi, "ours", args.bars, note=args.note))
        return
    assert args.db.is_file(), f"no corpus at {args.db}"
    db = sqlite3.connect(str(args.db))
    sections: list[tuple[str, int, int, int, str]] = list(SECTIONS)
    if args.section:
        sections = []
        for s in args.section:
            work, span = s.split(":")
            bwv, ordinal = work.split("/")
            lo, hi = span.split("-")
            sections.append((bwv, int(ordinal), int(lo), int(hi), "named on the command line"))
    for bwv, ordinal, lo, hi, what in sections:
        print(section_report(db, bwv, ordinal, lo, hi, what, args.bars))
        print()


if __name__ == "__main__":
    main()
