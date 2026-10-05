# lawcheck: M008 a measurement script: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""The episode BASS of OUR composed pieces, measured for the FRAGEN prediction (design_fortspinnung.md S8.5.14).

Per piece directory (`<name>.note`, `<name>.trace`, `<name>.brief`, as `driver` writes them): the PLANNED episodes are
the trace's `L2 Episode bars X-Y` lines (bars X..Y inclusive, 4/4, a bar = one whole note); the harmony is the trace's
`L2h Harmony bar N[+a/b] KEY NUMERAL` slots; the notes are read by `our_episodes.read_note` (A007). An episode's BASS is
the track with the lowest mean pitch over it among the tracks attacking 4+ times there (Bach's reading,
`episode_bass_mine.bass_part`); every part is read as its lowest note per attack. A SEAT is the bass note attacked on a
half-bar line. Reads per episode, pooled per piece and per genre:

- quaver IOI share: inter-onset gaps inside the episode equal to a quaver, PLANNED BREATHS EXCLUDED (W5: the gap over
  the episode's last beat when the next planned entry is the bass's own track);
- steps (1-2 semitones), leaps of 5+ semitones, octaves (12 semitones or wider) as shares of the bass's intervals;
- the ROOT on half-bar lines: of the lines the bass attacks, the share sounding the slot's root;
- step-step turns as a share of turns (a direction change between non-zero intervals, both within 2 semitones);
  a-b-a by step as a share of notes (of the n - 2 triples);
- every 3+-bar episode's seat span (highest minus lowest seat) against `seat_reach` (the population's p10,
  `episode_bass_mine.seat_reach`, the population the genre names as `episode_idiom`);
- crossings and unisons with an upper part (at every attack point, an upper part's sounding note below / at the bass's);
- seat moves of a sixth or more (8+ semitones) as a share of seat moves (reported against Bach's .14-.19);
- the NOODLE law's faults (W4 N1-N5) by the predicate passed in.

The noodle predicate is a parameter: `measure_piece(..., noodle=...)`. Its default, `noodle_faults`, is this tool's
LOCAL statement of design S8.5.4 W4 N1-N5; a FRAGEN engine would replace it by its own `weave_fragen_noodle` (L017: the
prediction reads the law the engine composes by), which must keep the signature
`(notes: Sequence[our_episodes.N], lo: Fraction, hi: Fraction) -> list[str]` (one string per fault).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_bass.py <piece dir> [<piece dir> ...] [--json <out.json>]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable, Sequence

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import episode_bass_mine as mine  # noqa: E402
import our_episodes as oe  # noqa: E402
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key  # noqa: E402

REPO = HERE.parents[1]
GENRES = REPO / "data" / "genres"
BAR = Fraction(1)
HALF = Fraction(1, 2)
BEAT = Fraction(1, 4)
QUAVER = Fraction(1, 8)
LIMIT = 192
MIN_ATTACKS = 4
STEP_MAX = 2          # semitones: a step
LEAP_MIN = 5          # semitones: a leap of a fourth or more
OCTAVE = 12
SIXTH = 8             # semitones: a seat move of a sixth or more
REACH_BARS = 3        # an episode of 3+ bars spans its seats at least seat_reach (W2)
NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII")
# Diatonic size (steps, mod 7) -> the semitone sizes of its perfect, major and minor forms; anything else is augmented
# or diminished (N4).
PLAIN = {0: (0,), 1: (1, 2), 2: (3, 4), 3: (5,), 4: (7,), 5: (8, 9), 6: (10, 11)}
# The registered prediction's pooled bands (S8.5.14), printed beside the reads; Bach's numbers are rules, not targets.
BANDS = {"quaver": (0.95, 1.0), "steps": (0.30, 0.55), "leaps5": (0.22, 0.40), "octaves": (0.03, 0.15),
         "root_lines": (0.45, 0.70)}
TURN_MAX, ABA_MAX = 0.15, 0.05      # per episode: step-step turns of turns, a-b-a by step of notes
_EPISODE = re.compile(r"^L2 Episode bars (\d+)-(\d+) ")
_ENTRY = re.compile(r"^L2 Entry\s+bar (\d+) \S+ \S+ voice=(\d+)")
_HARMONY = re.compile(r"^L2h Harmony bar (\d+)(?:\+(\d+)/(\d+))? (\S+) (\S+) ")

NoodleLaw = Callable[[Sequence[oe.N], Fraction, Fraction], list[str]]


@dataclass(frozen=True)
class Planned:
    first_bar: int
    last_bar: int
    next_entry_voice: int | None

    @property
    def lo(self) -> Fraction:
        return (self.first_bar - 1) * BAR

    @property
    def hi(self) -> Fraction:
        return self.last_bar * BAR


@dataclass(frozen=True)
class EpisodeRead:
    """One planned episode's raw counts (shares are derived when pooling, so pieces and genres pool exactly)."""
    piece: str
    genre: str
    bars: str
    n_bars: int
    bass_track: int
    notes: int
    quaver_gaps: int
    gaps: int
    breath_gaps: int
    steps: int
    leaps5: int
    octaves: int
    intervals: int
    root_lines: int
    lines_attacked: int
    stepstep_turns: int
    turns: int
    aba_step: int
    triples: int
    seat_span: int | None
    seat_reach: int
    seat_moves_6plus: int
    seat_moves: int
    crossings: int
    unisons: int
    noodle: tuple


# ---------------------------------------------------------------- the plan (trace)

def numeral_root(key: str, numeral: str) -> int:
    """The slot's root pitch class. A plain numeral is a degree of KEY's natural scale (definitions.md S Roman
    Numerals; minor VII the subtonic, as `anticopy_gate.trace_roots` reads it). A `b` / `#` prefix is the MAJOR
    scale's degree lowered / raised a semitone (the borrowed root; `harmonic_planner_seam_grade._ROMAN_BY_SEMITONE`
    writes applied targets so: in Em, V/bVI is V of C). `X/Y` is X read in the key of Y (major if Y is upper case)."""
    head, _, target = numeral.partition("/")
    tonic, mode = parse_key(key)
    if target:
        tonic = numeral_root(key, target)
        mode = "major" if target.lstrip("b#")[:1].isupper() else "minor"
    accidental = {"b": -1, "#": 1}.get(head[:1], 0)
    core = head[1:].upper() if accidental else head.upper()
    assert core in NUMERALS, f"numeral {numeral!r} in {key}: {core!r} is no degree numeral (definitions.md)"
    scale = MAJOR_SCALE_ST if mode == "major" or accidental else MINOR_SCALE_ST
    return (tonic + scale[NUMERALS.index(core)] + accidental) % 12   # lawcheck: L028 pitch-class fold


def plan_of(trace: str) -> tuple[list[Planned], list[tuple[Fraction, int]]]:
    """The planned episodes (each with the voice of the next planned entry after it) and the harmony slots
    (onset, root pc), in onset order."""
    eps: list[tuple[int, int]] = []
    entries: list[tuple[int, int]] = []
    slots: list[tuple[Fraction, int]] = []
    for line in trace.splitlines():
        if m := _EPISODE.match(line):
            eps.append((int(m.group(1)), int(m.group(2))))
        elif m := _ENTRY.match(line):
            entries.append((int(m.group(1)), int(m.group(2))))
        elif m := _HARMONY.match(line):
            frac = Fraction(int(m.group(2)), int(m.group(3))) if m.group(2) else Fraction(0)
            slots.append(((int(m.group(1)) - 1) * BAR + frac, numeral_root(m.group(4), m.group(5))))
    assert eps and slots, "the trace states no `L2 Episode` or no `L2h Harmony` line: not a planned imitative piece"
    planned = [Planned(a, b, next((v for bar, v in sorted(entries) if bar > b), None)) for a, b in eps]
    return planned, sorted(slots)


def root_at(slots: list[tuple[Fraction, int]], t: Fraction) -> int:
    before = [r for on, r in slots if on <= t]
    assert before, f"no harmony slot at or before {t}"
    return before[-1]


# ---------------------------------------------------------------- the noodle law (local statement of W4)

def _spelled_plain(a: oe.N, b: oe.N) -> bool:
    steps, semis = abs(b.pos - a.pos), abs(b.midi - a.midi)
    return semis - OCTAVE * (steps // 7) in PLAIN[steps % 7]   # lawcheck: L028 a compound interval reduced by its octaves (semitones vs diatonic steps)


def noodle_faults(notes: Sequence[oe.N], lo: Fraction, hi: Fraction) -> list[str]:
    """Design S8.5.4 W4, stated locally until a FRAGEN engine passes its own `weave_fragen_noodle`. `notes` = the bass's
    notes inside [lo, hi) in onset order; bars 1-based.
    N1 at most one step-step turn per bar (a turn placed at its middle note), none in consecutive half bars.
    N2 no a-b-a-b; an a-b-a by step only as a neighbour figure LEFT BY A LEAP (5+ semitones; an a-b-a ending the
       episode is not left by one).
    N3 each bar holds a leap of 5+ semitones between two of its notes, or two consecutive seats (the bar's two, or
       its second and the next bar's first) 5-7 semitones apart joined by one monotone scale.
    N4 no repeated note; no augmented or diminished interval as spelled.
    N5 any four consecutive half bars inside the episode span an octave or more."""
    out: list[str] = []
    m = [n.midi for n in notes]
    bar = lambda n: int(n.onset // BAR) + 1  # noqa: E731
    half = lambda n: int(n.onset // HALF)  # noqa: E731
    turns = [notes[i] for i in range(1, len(m) - 1)
             if (m[i] - m[i - 1]) * (m[i + 1] - m[i]) < 0 and max(abs(m[i] - m[i - 1]), abs(m[i + 1] - m[i])) <= STEP_MAX]
    for b, c in Counter(bar(n) for n in turns).items():
        if c > 1:
            out.append(f"N1 bar {b}: {c} step-step turns")
    halves = sorted({half(n) for n in turns})
    out += [f"N1 half bars {h + 1}/{h + 2}: step-step turns in consecutive half bars" for h in halves if h + 1 in halves]
    for i in range(len(m) - 2):
        if m[i] != m[i + 2] or m[i] == m[i + 1]:
            continue
        if i + 3 < len(m) and m[i + 3] == m[i + 1]:
            out.append(f"N2 bar {bar(notes[i])}: a-b-a-b")
        elif abs(m[i + 1] - m[i]) <= STEP_MAX and not (i + 3 < len(m) and abs(m[i + 3] - m[i + 2]) >= LEAP_MIN):
            out.append(f"N2 bar {bar(notes[i])}: a-b-a by step not left by a leap")
    seats = {n.onset: n for n in notes if n.onset % HALF == 0}
    for b in range(int(lo // BAR) + 1, int(hi // BAR) + 1):
        ins = [n for n in notes if bar(n) == b]
        leap = any(abs(y.midi - x.midi) >= LEAP_MIN for x, y in zip(ins, ins[1:]))
        scale = False
        for t in ((b - 1) * BAR, (b - 1) * BAR + HALF):
            if t in seats and t + HALF in seats and LEAP_MIN <= abs(seats[t + HALF].midi - seats[t].midi) <= 7:
                run = [n.midi for n in notes if t <= n.onset <= t + HALF]
                ivs = [y - x for x, y in zip(run, run[1:])]
                scale = scale or (all(1 <= abs(x) <= STEP_MAX for x in ivs) and len({x > 0 for x in ivs}) == 1)
        if not (leap or scale):
            out.append(f"N3 bar {b}: neither a leap nor a seat-to-seat scale")
    for x, y in zip(notes, notes[1:]):
        if x.midi == y.midi:
            out.append(f"N4 bar {bar(y)}: repeated note")
        elif not _spelled_plain(x, y):
            out.append(f"N4 bar {bar(y)}: augmented or diminished interval ({x.midi}->{y.midi})")
    t = lo
    while t + 4 * HALF <= hi:
        span = [n.midi for n in notes if t <= n.onset < t + 4 * HALF]
        if span and max(span) - min(span) < OCTAVE:
            out.append(f"N5 bars {int(t // BAR) + 1}-{int((t + 4 * HALF) // BAR)}: four half bars span {max(span) - min(span)}")
        t += HALF
    return out


# ---------------------------------------------------------------- one episode

def _lines(path: Path) -> dict[int, tuple]:
    parts, metre = oe.read_note(path)
    assert metre == (4, 4), f"{path}: metre {metre}; the plan reader assumes 4/4 (a bar = one whole note)"
    return {t: tuple(at[-1] for at in attacks) for t, attacks in parts.items()}


def _sounding(line: tuple, t: Fraction):
    return next((n for n in line if n.onset <= t < n.end), None)


def measure_episode(lines: dict[int, tuple], ep: Planned, slots: list, *, piece: str, genre: str, reach: int,
                    noodle: NoodleLaw) -> EpisodeRead:
    lo, hi = ep.lo, ep.hi
    ins = {t: [n for n in ln if lo <= n.onset < hi] for t, ln in lines.items()}
    means = {t: sum(n.midi for n in ns) / len(ns) for t, ns in ins.items() if len(ns) >= MIN_ATTACKS}
    assert len(means) >= 2, f"{piece} bars {ep.first_bar}-{ep.last_bar}: fewer than 2 parts attack {MIN_ATTACKS}+ times"
    track = min(means, key=means.get)
    bass = ins[track]
    uppers = [ln for t, ln in lines.items() if t != track]
    breath = (hi - BEAT, hi) if ep.next_entry_voice == track else None
    gaps = [(a, b) for a, b in zip(bass, bass[1:])]
    in_breath = [g for g in gaps if breath is not None and g[0].onset < breath[1] and g[1].onset > breath[0]]
    kept = [b.onset - a.onset for a, b in gaps if (a, b) not in in_breath]
    semis = [b.midi - a.midi for a, b in gaps]
    nz = [s for s in semis if s]
    turns = [(x, y) for x, y in zip(nz, nz[1:]) if (x > 0) != (y > 0)]
    lines_t = [lo + k * HALF for k in range(int((hi - lo) / HALF))]
    seats = [n for n in (next((b for b in bass if b.onset == t), None) for t in lines_t) if n is not None]
    seat_moves = [b.midi - a.midi for a, b in zip(seats, seats[1:])]
    events = sorted({n.onset for ns in ins.values() for n in ns})
    cross = uni = 0
    for t in events:
        b = _sounding(bass, t)
        for u in (_sounding(ln, t) for ln in uppers):
            if b is not None and u is not None:
                cross += u.midi < b.midi
                uni += u.midi == b.midi
    m = [n.midi for n in bass]
    return EpisodeRead(
        piece=piece, genre=genre, bars=f"{ep.first_bar}-{ep.last_bar}", n_bars=ep.last_bar - ep.first_bar + 1,
        bass_track=track, notes=len(bass), quaver_gaps=sum(1 for g in kept if g == QUAVER), gaps=len(kept),
        breath_gaps=len(in_breath), steps=sum(1 for s in semis if 1 <= abs(s) <= STEP_MAX),
        leaps5=sum(1 for s in semis if abs(s) >= LEAP_MIN), octaves=sum(1 for s in semis if abs(s) >= OCTAVE),
        intervals=len(semis), root_lines=sum(1 for n in seats if n.midi % 12 == root_at(slots, n.onset)),  # lawcheck: L028 pitch-class fold
        lines_attacked=len(seats), stepstep_turns=sum(1 for x, y in turns if max(abs(x), abs(y)) <= STEP_MAX),
        turns=len(turns),
        aba_step=sum(1 for i in range(2, len(m)) if m[i] == m[i - 2] and 1 <= abs(m[i - 1] - m[i]) <= STEP_MAX),
        triples=max(0, len(m) - 2),
        seat_span=(max(s.midi for s in seats) - min(s.midi for s in seats)) if seats else None, seat_reach=reach,
        seat_moves_6plus=sum(1 for x in seat_moves if abs(x) >= SIXTH), seat_moves=len(seat_moves),
        crossings=cross, unisons=uni, noodle=tuple(noodle(bass, lo, hi)))


# ---------------------------------------------------------------- pieces and pooling

def population_of(genre: str) -> str:
    path = GENRES / f"{genre}.yaml"
    assert path.exists(), f"no genre file {path}"
    pop = yaml.safe_load(path.read_text(encoding="utf-8")).get("episode_idiom")
    assert pop in mine.POPULATIONS, f"{path}: episode_idiom {pop!r} is none of {mine.POPULATIONS}"
    return pop


def measure_piece(piece: Path, reach: dict[str, int], noodle: NoodleLaw = noodle_faults) -> list[EpisodeRead]:
    """Every planned episode of the composed piece in directory `piece`. `reach` = {population: seat_reach}."""
    name = piece.name
    brief = yaml.safe_load((piece / f"{name}.brief").read_text(encoding="utf-8"))
    genre = brief["genre"]
    assert list(brief["metre"]) == [4, 4], f"{piece}: metre {brief['metre']}; the reader assumes 4/4"
    planned, slots = plan_of((piece / f"{name}.trace").read_text(encoding="utf-8"))
    lines = _lines(piece / f"{name}.note")
    pop = population_of(genre)
    return [measure_episode(lines, ep, slots, piece=name, genre=genre, reach=reach[pop], noodle=noodle)
            for ep in planned]


def _share(a: int, b: int) -> float | None:
    return round(a / b, 3) if b else None


def pooled(reads: Sequence[EpisodeRead]) -> dict:
    """Pooled shares over `reads`, with their counts, and the per-episode floors (episodes failing each)."""
    s = lambda k: sum(getattr(r, k) for r in reads)  # noqa: E731
    reach_eps = [r for r in reads if r.n_bars >= REACH_BARS]
    return {
        "episodes": len(reads), "notes": s("notes"),
        "quaver": _share(s("quaver_gaps"), s("gaps")), "gaps": s("gaps"), "breath_gaps": s("breath_gaps"),
        "steps": _share(s("steps"), s("intervals")), "leaps5": _share(s("leaps5"), s("intervals")),
        "octaves": _share(s("octaves"), s("intervals")), "intervals": s("intervals"),
        "root_lines": _share(s("root_lines"), s("lines_attacked")), "lines_attacked": s("lines_attacked"),
        "stepstep_of_turns": _share(s("stepstep_turns"), s("turns")), "turns": s("turns"),
        "aba_step_of_notes": _share(s("aba_step"), s("triples")),
        "seat_moves_6plus": _share(s("seat_moves_6plus"), s("seat_moves")), "seat_moves": s("seat_moves"),
        "crossings": s("crossings"), "unisons": s("unisons"),
        "episodes_over_turn_max": sum(1 for r in reads if r.turns and r.stepstep_turns / r.turns > TURN_MAX),
        "episodes_over_aba_max": sum(1 for r in reads if r.triples and r.aba_step / r.triples > ABA_MAX),
        "reach_episodes": len(reach_eps),
        "reach_short": sum(1 for r in reach_eps if r.seat_span is None or r.seat_span < r.seat_reach),
        "noodle_faults": sum(len(r.noodle) for r in reads),
        "noodle_by_rule": dict(sorted(Counter(f.split()[0] for r in reads for f in r.noodle).items())),
    }


def _band(key: str, v: float | None) -> str:
    lo, hi = BANDS[key]
    return "-" if v is None else ("in" if lo <= v <= hi else "OUT")


def report(reads: Sequence[EpisodeRead]) -> list[str]:
    out = []
    groups = [("piece", r.piece) for r in reads] + [("genre", r.genre) for r in reads] + [("all", "all")]
    for level, name in dict.fromkeys(groups):
        sel = [r for r in reads if name in ("all", r.piece if level == "piece" else r.genre)]
        p = pooled(sel)
        bands = " ".join(f"{k} {p[k]}({_band(k, p[k])})" for k in BANDS)
        out.append(f"{level:5s} {name:20s} eps {p['episodes']} notes {p['notes']} | {bands} | turns s-s "
                   f"{p['stepstep_of_turns']} of {p['turns']} (eps > {TURN_MAX}: {p['episodes_over_turn_max']}) | "
                   f"aba-step {p['aba_step_of_notes']} (eps > {ABA_MAX}: {p['episodes_over_aba_max']}) | reach short "
                   f"{p['reach_short']}/{p['reach_episodes']} | cross {p['crossings']} uni {p['unisons']} | seat moves "
                   f"6th+ {p['seat_moves_6plus']} of {p['seat_moves']} | breath gaps {p['breath_gaps']} | noodle "
                   f"{p['noodle_faults']} {p['noodle_by_rule']}")
    return out


def main(argv: list[str]) -> int:
    out_json = Path(argv[argv.index("--json") + 1]) if "--json" in argv else None
    dirs = [Path(a) for i, a in enumerate(argv) if a != "--json" and (i == 0 or argv[i - 1] != "--json")]
    assert dirs, "usage: episode_bass.py <piece dir> [...] [--json out.json]"
    reach = {pop: v["p10"] for pop, v in mine.seat_reach().items()}
    reads = [r for d in dirs for r in measure_piece(d, reach)]
    print("\n".join(report(reads)))
    for r in reads:
        print(f"  {r.piece} bars {r.bars}: bass t{r.bass_track} span {r.seat_span}/{r.seat_reach} "
              f"s-s {r.stepstep_turns}/{r.turns} aba {r.aba_step}/{r.triples} noodle {len(r.noodle)}")
    if out_json is not None:
        out_json.write_text(json.dumps({"reach": reach, "episodes": [asdict(r) for r in reads],
                                        "pooled": report(reads)}, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
