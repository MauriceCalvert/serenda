# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""T2's study: the toccata Adagio after its opening bars -- its length, harmonic rhythm, durezze, recitative runs,
texture and close (docs/Tier3_Design/toccata.md S6h).

    .venv\\Scripts\\python.exe tools\\research\\toccata_t2_study.py bars|summary [--db <canonical.db>]

Every Adagio of S2.2 (`toccata_measure.SECTIONS`, kind ADAGIO) is read whole, off the decorated corpus:

  `bars`     one line per bar: merged onsets, struck chords (an onset attacking at least `_CHORD_MIN` notes), the
             mean number of notes sounding (sampled every 32nd, onset to MIDI gate), attacks UNDER the top line, the
             TOP LINE (the attacked note that is the highest sounding at its onset: its notes, its distinct values
             and its fastest), the `tHarmony` spans starting in the bar (root degree in the movement's home key and
             the local key where it leaves home), the suspensions (`tNoteRole`) by their place in the sounding stack
             (T top, I inner, B bass), and the cadences `tCadence` states.
  `summary`  per Adagio: its length and metre; its harmonic rhythm (spans a bar); the local keys it visits; its
             suspensions (a bar, by place, and their CHAINS: suspensions whose onsets lie at most `_CHAIN_GAP` of a
             bar apart); its RECITATIVE RUNS (`_RUN_MIN` or more top-line notes in a row at an IOI of at most
             `_RUN_IOI`, MIXED when they hold two or more values); the bars of each texture (`_texture`); and its
             CLOSE (the last cadence stated, the last onset's chord, how long it is held, and what comes next).

The texture of a bar (`_texture`), read off the measures above: CHORDAL where at least `_CHORDAL_STRUCK` onsets
strike a chord; RUN where the top line runs (`_RUN_ONSETS` notes or more) over a support (`_SUPPORT_SOUNDING` notes
or more sounding on average); ALONE where it runs over less; otherwise HELD.

Reads the corpus as fixed on 2026-10-06 (toccata.md S8). Exit code 0 always: a measurement.
"""

import argparse
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_reader import pitch_name
from mine_cello_prelude_figures import Section, load_sections
from toccata_measure import SECTIONS
from planner.key_journey_resolver import ROMAN_OFFSETS
from toccata_t1_study import _DB, _DEGREE, _tonic

_OCTAVE: int = 12
_GRAIN: Fraction = Fraction(1, 32)     # the sounding stack is sampled every 32nd
_CHORD_MIN: int = 3                    # an onset attacking this many notes strikes a chord
_CHAIN_GAP: Fraction = Fraction(1, 2)  # suspensions at most half a bar apart are one chain
_RUN_IOI: Fraction = Fraction(1, 16)   # a top-line note this short or shorter runs
_RUN_MIN: int = 6                      # ... and this many in a row are a recitative run
_RUN_ONSETS: int = 8                   # a bar's top line RUNS at this many notes
_SUPPORT_SOUNDING: float = 2.5         # ... over a support when this many notes sound on average
_FIGURED: int = 3                       # a line of this many notes in a half bar carries a figure
_CHORDAL_STRUCK: int = 2               # a bar striking this many chords is CHORDAL
_SEQ_SHARE: float = 0.8                # a bar restates the one before where this share of its top intervals match
                                       # (a gate gap drops the top at a bar line: 913/3 b4 opens on the bass)
_TICK_DEN: int = 1 << 12
# An Adagio in another key than its work's: 916's (G major) is in E minor, its relative, and closes there (b22 PAC
# E minor). Every other Adagio is in its work's key (toccata.md S2.2 rule 5).
_ADAGIO_KEY: dict[tuple[str, int], str] = {("916", 2): "E minor"}
_NOTES_SQL: str = ("SELECT n.ID, n.Offset, n.release_tick - n.onset_tick, n.midiNote, f.ppq, n.bar, n.actuator_ordinal "
                   "FROM vNoteStrict n JOIN tMovement m ON m.ID = n.movement JOIN tFile f ON f.ID = m.file "
                   "WHERE n.movement = ? AND n.bar BETWEEN ? AND ? AND n.junk_reason IS NULL ORDER BY n.onset_tick")
_ROLE_SQL: str = "SELECT note_id FROM tNoteRole WHERE movement = ? AND role = 'suspension'"
_HARMONY_SQL: str = ("SELECT onset, span, root_pc, quality, local_key FROM tHarmony WHERE movement = ? AND onset >= ? "
                     "AND onset < ? ORDER BY onset")
_CADENCE_SQL: str = "SELECT bar, type, key, is_final FROM tCadence WHERE movement = ? AND bar BETWEEN ? AND ? ORDER BY onset"


@dataclass(frozen=True)
class Note:
    """One sounding note: onset and release in whole notes from the movement start (release = MIDI gate)."""
    nid: int
    on: Fraction
    off: Fraction
    pitch: int
    bar: int
    part: int                          # the actuator's MIDI order: a stream, not a register


@dataclass(frozen=True)
class Adagio:
    label: str
    key: str
    tonic: int
    lo: int
    hi: int
    section: Section
    notes: tuple[Note, ...]
    suspensions: frozenset[int]
    harmony: tuple[tuple[Fraction, Fraction, int, str, str], ...]
    cadences: tuple[tuple[int, str, str, int], ...]
    next_kind: str

    @property
    def bar_len(self) -> Fraction:
        return self.section.bar_len


def _frac(x: float) -> Fraction:
    return Fraction(x).limit_denominator(_TICK_DEN)


def _load(db: sqlite3.Connection, bwv: str, ordinal: int, lo: int, hi: int, next_kind: str) -> Adagio:
    mid, key = db.execute("SELECT ID, key FROM vMovement WHERE catalog_number = ? AND ordinal = ?",
                          (bwv, ordinal)).fetchone()
    _grid, sections = load_sections(db, mid)
    section = next(s for s in sections if s.bar_lo <= lo <= s.bar_hi)
    assert hi <= section.bar_hi, f"{bwv}/{ordinal} b{lo}-{hi} crosses a metre change"
    notes = tuple(Note(nid, _frac(off), _frac(off) + Fraction(gate, 4 * ppq), pitch, bar, part)
                  for nid, off, gate, pitch, ppq, bar, part in db.execute(_NOTES_SQL, (mid, lo, hi)))
    start, stop = section.bar_start(lo), section.bar_start(hi + 1)
    harmony = tuple((_frac(o), _frac(s), int(r), q, k) for o, s, r, q, k in db.execute(_HARMONY_SQL, (mid, float(start),
                                                                                                   float(stop))))
    key = _ADAGIO_KEY.get((bwv, ordinal), key).replace(chr(0x266F), "#").replace(chr(0x266D), "b")
    tonic = _tonic(key)
    assert tonic is not None, f"{bwv}/{ordinal}: home key {key!r} unread"
    return Adagio(f"{bwv}/{ordinal} b{lo}-{hi}", key, tonic, lo, hi, section, notes,
                  frozenset(n for (n,) in db.execute(_ROLE_SQL, (mid,))), harmony,
                  tuple(db.execute(_CADENCE_SQL, (mid, lo, hi)).fetchall()), next_kind)


def adagios(db: sqlite3.Connection) -> list[Adagio]:
    order = list(SECTIONS)
    out: list[Adagio] = []
    for i, (bwv, ordinal, lo, hi, kind) in enumerate(order):
        if kind != "ADAGIO":
            continue
        nxt = order[i + 1] if i + 1 < len(order) and order[i + 1][0] == bwv else None
        out.append(_load(db, bwv, ordinal, lo, hi, nxt[4] if nxt else "the work ends"))
    return out


def _sounding(a: Adagio, t: Fraction) -> list[Note]:
    return sorted((n for n in a.notes if n.on <= t < n.off), key=lambda n: n.pitch)


def _place(a: Adagio, n: Note) -> str:
    """T, I or B: the note's place in the stack sounding at its onset."""
    stack = [m.pitch for m in _sounding(a, n.on)]
    if len(stack) < 2 or n.pitch >= stack[-1]:
        return "T"
    return "B" if n.pitch <= stack[0] else "I"


def top_line(a: Adagio) -> list[Note]:
    """The attacked notes that are the highest sounding at their onset, one per onset."""
    out: list[Note] = []
    for on in sorted({n.on for n in a.notes}):
        stack = _sounding(a, on)
        if stack and stack[-1].on == on:
            out.append(stack[-1])
    return out


def _ioi(line: list[Note], i: int, end: Fraction) -> Fraction:
    return (line[i + 1].on if i + 1 < len(line) else end) - line[i].on


def runs(a: Adagio, line: list[Note]) -> list[tuple[int, int]]:
    """Maximal stretches (first, last index) of at least `_RUN_MIN` top-line notes at an IOI of at most `_RUN_IOI`."""
    end = a.section.bar_start(a.hi + 1)
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(line):
        j = i
        while j < len(line) and _ioi(line, j, end) <= _RUN_IOI:
            j += 1
        if j - i >= _RUN_MIN:
            out.append((i, j - 1))
        i = j + 1
    return out


@dataclass(frozen=True)
class Bar:
    bar: int
    onsets: int
    struck: int
    sounding: float
    under: int
    top: int
    values: tuple[Fraction, ...]
    harmony: tuple[str, ...]
    suspensions: str
    cadences: str
    texture: str


def _texture(struck: int, top: int, sounding: float) -> str:
    if struck >= _CHORDAL_STRUCK:
        return "CHORDAL"
    if top >= _RUN_ONSETS:
        return "RUN" if sounding >= _SUPPORT_SOUNDING else "ALONE"
    return "HELD"


def _degree(a: Adagio, root: int) -> str:
    return _DEGREE[(root - a.tonic) % _OCTAVE]


def bars(a: Adagio) -> list[Bar]:
    line = top_line(a)
    end = a.section.bar_start(a.hi + 1)
    iois = {id(n): _ioi(line, i, end) for i, n in enumerate(line)}
    out: list[Bar] = []
    for b in range(a.lo, a.hi + 1):
        start, stop = a.section.bar_start(b), a.section.bar_start(b + 1)
        mine = [n for n in a.notes if n.bar == b]
        onsets = Counter(n.on for n in mine)
        samples = [len(_sounding(a, start + k * _GRAIN)) for k in range(int((stop - start) / _GRAIN))]
        tops = [n for n in line if n.bar == b]
        sus = Counter(_place(a, n) for n in mine if n.nid in a.suspensions)
        harm = tuple(f"{_degree(a, r)}{q[:3]}{'' if k == a.key else '@' + k}"
                     for o, _s, r, q, k in a.harmony if start <= o < stop)
        cad = ", ".join(f"{t} {k}{' FINAL' if f else ''}" for cb, t, k, f in a.cadences if cb == b)
        struck = sum(1 for c in onsets.values() if c >= _CHORD_MIN)
        sounding = sum(samples) / len(samples)
        out.append(Bar(b, len(onsets), struck, sounding, sum(1 for n in mine if n not in tops), len(tops),
                       tuple(sorted({iois[id(n)] for n in tops})), harm,
                       " ".join(f"{p}{c}" for p, c in sorted(sus.items())), cad,
                       _texture(struck, len(tops), sounding)))
    return out


def _print_bars(a: Adagio) -> None:
    print(f"== {a.label} ({a.section.num}/{a.section.den}, home {a.key}) -> {a.next_kind}")
    for r in bars(a):
        values = " ".join(str(v) for v in r.values)
        print(f"  b{r.bar:<3d} {r.texture:7s} on {r.onsets:2d} struck {r.struck} snd {r.sounding:.1f} under {r.under:2d} "
              f"top {r.top:2d} [{values}]  harm {' '.join(r.harmony)}"
              f"{'  sus ' + r.suspensions if r.suspensions else ''}{'  CAD ' + r.cadences if r.cadences else ''}")


def chains(a: Adagio) -> list[int]:
    """The lengths of the suspension chains: suspensions in onset order, a gap over `_CHAIN_GAP` of a bar cuts."""
    ons = sorted({n.on for n in a.notes if n.nid in a.suspensions})
    out: list[int] = []
    for i, on in enumerate(ons):
        if i and on - ons[i - 1] <= _CHAIN_GAP * a.bar_len:
            out[-1] += 1
            continue
        out.append(1)
    return out


def _label(a: Adagio, key: str) -> str:
    """*key* as the key-journey resolver's roman label relative to the Adagio's home (`ROMAN_OFFSETS`), '?' off it."""
    pc = _tonic(key)
    mode = "minor" if key.endswith("minor") else "major"
    assert pc is not None, f"{a.label}: local key {key!r} unread"
    offset = (pc - a.tonic) % _OCTAVE
    return next((lab for lab, (o, m) in ROMAN_OFFSETS.items() if o == offset and m == mode), f"?{offset}{mode[:3]}")


def key_runs(a: Adagio) -> list[tuple[str, Fraction, Fraction]]:
    """Runs of `tHarmony` spans in one local key, as (key, onset, length) in whole notes."""
    runs_: list[list] = []
    for o, s, _r, _q, k in a.harmony:
        if runs_ and runs_[-1][0] == k:
            runs_[-1][2] += s
            continue
        runs_.append([k, o, s])
    return [(k, o, s) for k, o, s in runs_]


def bar_keys(a: Adagio, *, first: int, last: int, keep: frozenset[str]) -> list[str]:
    """One label per bar of *first*..*last*: the label (`_label`) of the key run lasting a bar or more that covers most
    of the bar, where it is in *keep*; else the home's ("i" or "I", by the home's mode). A tonicised chord is no key."""
    home = "i" if a.key.endswith("minor") else "I"
    areas = [(_label(a, k), o, o + s) for k, o, s in key_runs(a) if s >= a.bar_len]
    out: list[str] = []
    for b in range(first, last + 1):
        lo, hi = a.section.bar_start(b), a.section.bar_start(b + 1)
        cover = max(areas, key=lambda r: min(hi, r[2]) - max(lo, r[1]), default=None)
        hit = cover is not None and min(hi, cover[2]) - max(lo, cover[1]) > (hi - lo) / 2 and cover[0] in keep
        out.append(cover[0] if hit else home)
    return out


def key_areas(a: Adagio) -> list[tuple[str, Fraction]]:
    """The keys the Adagio dwells in: runs of `tHarmony` spans in one local key lasting at least a bar, consecutive
    equal areas merged, each as (roman label relative to home, bars)."""
    out: list[tuple[str, Fraction]] = []
    for k, _o, span in key_runs(a):
        if span < a.bar_len:
            continue
        lab = _label(a, k)
        if out and out[-1][0] == lab:
            out[-1] = (lab, out[-1][1] + span / a.bar_len)
            continue
        out.append((lab, span / a.bar_len))
    return out


def _keys(a: Adagio) -> list[str]:
    out: list[str] = []
    for _o, _s, _r, _q, k in a.harmony:
        if not out or out[-1] != k:
            out.append(k)
    return out


def _beats(a: Adagio, span: Fraction) -> Fraction:
    return span / (a.bar_len / a.section.num)


def final_chord(a: Adagio) -> tuple[list[int], Fraction]:
    """The stack the Adagio ENDS on and how long it has sounded unchanged: the notes sounding at its last onset that
    still sound when the last of them is attacked, held to the latest release (a fermata's proxy: MIDI has none)."""
    last_on = max(n.on for n in a.notes)
    stack = _sounding(a, last_on)
    since = min(n.on for n in stack)
    tail = [n for n in a.notes if n.on > since]
    if tail and all(n in stack for n in tail):
        since = min(n.on for n in tail)
    return sorted(n.pitch for n in stack), max(n.off for n in stack) - max(n.on for n in stack)


def home_close(a: Adagio) -> tuple[int, str] | None:
    """The last PAC or IAC `tCadence` states in the Adagio's own key (its home), as (bar, type)."""
    found = [(b, t) for b, t, k, _f in a.cadences if k == a.key and t in ("PAC", "IAC")]
    return found[-1] if found else None


def _close(a: Adagio) -> str:
    chord, held = final_chord(a)
    bass = _DEGREE[(chord[0] - a.tonic) % _OCTAVE]
    third = {(p - chord[0]) % _OCTAVE for p in chord} & {3, 4}
    home = home_close(a)
    rows = {r.bar: r for r in bars(a)}
    tail = "" if home is None else "".join(rows[b].texture[0] for b in range(home[0] + 1, a.hi + 1))
    return (f"home close {'b%d %s' % home if home else 'none stated'}, then {a.hi - home[0] if home else '-'} bar(s) "
            f"[{tail}]; ends on [{' '.join(pitch_name(p) for p in chord)}] bass degree {bass}"
            f"{' major' if 4 in third else ' minor' if 3 in third else ' (no third)'}, held {_beats(a, held)} beats; "
            f"then {a.next_kind}")


def suspension_mechanics(a: Adagio) -> Counter:
    """Per suspension (`tNoteRole`): its length in beats, whether it is attacked off the beat (a syncope), and how its
    part leaves it -- the next note in the same stream, by its signed interval."""
    out: Counter = Counter()
    beat = a.bar_len / a.section.num
    for n in a.notes:
        if n.nid not in a.suspensions:
            continue
        after = sorted((m for m in a.notes if m.part == n.part and m.on > n.on), key=lambda m: m.on)
        start = a.section.bar_start(n.bar)
        out[f"len {_beats(a, n.off - n.on).limit_denominator(4)}"] += 1
        out["on the beat" if (n.on - start) % (2 * beat) == 0 else "syncope"] += 1
        move = after[0].pitch - n.pitch if after else None
        out["down a step" if move in (-1, -2) else f"then {move:+d}" if move is not None else "unresolved"] += 1
    return out


def _bar_shape(a: Adagio, b: int) -> tuple[tuple, list[int]]:
    """A bar's merged events as (onset in the bar, size) and the top SOUNDING at each; a sequence compares onsets and tops only (a note tied over the bar line changes a size, not the figure)."""
    start = a.section.bar_start(b)
    ons = sorted({n.on for n in a.notes if n.bar == b})
    stacks = [[m.pitch for m in a.notes if m.on == on] for on in ons]
    return tuple((on - start, len(s)) for on, s in zip(ons, stacks)), [_sounding(a, on)[-1].pitch for on in ons]


def _near_class(d: int) -> bool:
    """Whether two intervals differing by *d* semitones are one interval: within a semitone (a diatonic transposition),
    an octave displacement aside (913/3 b5-6 restates its figure an octave up)."""
    return min(d % _OCTAVE, -d % _OCTAVE) <= 1


def sequences(a: Adagio) -> list[tuple[int, int]]:
    """Runs of bars (first, last) each restating the bar before at another pitch: the same onsets, and the same
    top-line intervals (`_near_class`), the top shifted."""
    out: list[tuple[int, int]] = []
    for b in range(a.lo + 1, a.hi + 1):
        (r0, t0), (r1, t1) = _bar_shape(a, b - 1), _bar_shape(a, b)
        same = ([o for o, _n in r0] == [o for o, _n in r1] and len(t0) >= 2 and t0[0] != t1[0]
                and sum(_near_class((x1 - x0) - (y1 - y0)) for x0, x1, y0, y1 in zip(t0, t0[1:], t1, t1[1:]))
                >= _SEQ_SHARE * (len(t0) - 1))
        if not same:
            continue
        if out and out[-1][1] == b - 1:
            out[-1] = (out[-1][0], b)
            continue
        out.append((b - 1, b))
    return out


def approach(a: Adagio) -> str:
    """The top line's notes a bar in the two bars before the home close, against the Adagio's median bar."""
    home = home_close(a)
    if home is None:
        return "no home close"
    rows = {r.bar: r.top for r in bars(a)}
    counts = sorted(rows.values())
    before = [rows[b] for b in (home[0] - 1, home[0]) if b in rows]
    return f"top notes in b{home[0] - 1}-{home[0]}: {before} against a median bar's {counts[len(counts) // 2]}"


def _print_summary(a: Adagio) -> None:
    rows = bars(a)
    n = a.hi - a.lo + 1
    line = top_line(a)
    end = a.section.bar_start(a.hi + 1)
    found = runs(a, line)
    mixed = [r for r in found if len({_ioi(line, i, end) for i in range(r[0], r[1])}) >= 2]
    run_bars = sorted({line[i].bar for r in found for i in range(r[0], r[1] + 1)})
    sus = Counter(c for r in rows for c in r.suspensions.split() if c)
    places = Counter()
    for c in sus.elements():
        places[c[0]] += int(c[1:])
    textures = Counter(r.texture for r in rows)
    profile = "".join(r.texture[0] for r in rows)
    print(f"== {a.label} ({a.section.num}/{a.section.den}, home {a.key}): {n} bars")
    print(f"   harmonic rhythm {len(a.harmony) / n:.2f} spans a bar; keys {' > '.join(_keys(a))}")
    print(f"   key areas (a bar or more): {' '.join(f'{lab}:{float(b):.1f}' for lab, b in key_areas(a))}")
    print(f"   suspensions {sum(places.values())} ({sum(places.values()) / n:.2f} a bar; T{places['T']} I{places['I']} "
          f"B{places['B']}); chains {sorted(chains(a), reverse=True)}; bars holding one "
          f"{sum(1 for r in rows if r.suspensions)}/{n}")
    print(f"   recitative runs {len(found)} (mixed {len(mixed)}), lengths {[r[1] - r[0] + 1 for r in found]}, "
          f"in bars {run_bars[:1] + ['..'] + run_bars[-1:] if run_bars else []} ({len(run_bars)}/{n} bars)")
    print(f"   suspension mechanics {dict(suspension_mechanics(a))}")
    interior = [(b, t, k) for b, t, k, f in a.cadences if not f]
    print(f"   interior cadences {len(interior)}: {', '.join(f'b{b} {t} {k}' for b, t, k in interior)}")
    print(f"   sequences {[f'b{x}-{y}' for x, y in sequences(a)]}")
    print(f"   textures {dict(textures)}; by bar {profile}")
    chordal = [r for r in rows if r.texture == "CHORDAL"]
    if chordal:
        struck = sorted(r.struck for r in chordal)
        tops = sorted(r.top for r in chordal)
        print(f"   chordal bars: struck chords median {struck[len(struck) // 2]} (range {struck[0]}-{struck[-1]}), "
              f"top notes median {tops[len(tops) // 2]} (range {tops[0]}-{tops[-1]})")
    print(f"   approach: {approach(a)}")
    print(f"   close: {_close(a)}")


def from_note(path: Path, *, lo: int, hi: int) -> Adagio:
    """A composed `.note` (4/4 from bar 1) read as an Adagio of bars *lo*..*hi*: its notes only, no harmony or roles."""
    rows = [r.split(",") for r in path.read_text(encoding="utf-8").splitlines()[1:] if r]
    notes = tuple(Note(i, Fraction(r[0]), Fraction(r[0]) + Fraction(r[2]), int(r[1]), int(r[4]), int(r[3]))
                  for i, r in enumerate(rows) if lo <= int(r[4]) <= hi)
    last: int = max(int(r[4]) for r in rows)
    section = Section(index=0, bar_lo=1, bar_hi=last, num=4, den=4, start=Fraction(0), events=())
    return Adagio(f"{path.name} b{lo}-{hi}", "C major", 0, lo, hi, section, notes, frozenset(), (), (), "-")


def lone_movers(a: Adagio, *, first: int, last: int) -> Counter:
    """Who moves ALONE over bars *first*..*last*: per place (T top, I inner, B bass), the notes attacked by themselves
    while two or more others hold."""
    attacks = Counter(n.on for n in a.notes if first <= n.bar <= last)
    return Counter(_place(a, n) for n in a.notes if first <= n.bar <= last and attacks[n.on] == 1
                   and len(_sounding(a, n.on)) >= _CHORD_MIN)


@dataclass(frozen=True)
class Cell:
    """One half bar of an Adagio WHOLE (toccata.md S6i.3, the critique's F1): the TOP line (the attacked notes highest
    sounding at their onset) and the BASS line (lowest), each with its onsets inside the half bar and its semitone steps
    from the note sounding at the half bar's start (its head) through every note it attacks, and the onsets at which
    any INNER note (neither top nor bass) attacks."""
    bar: int
    top_onsets: tuple[Fraction, ...]
    top_steps: tuple[int, ...]              # head -> first attack -> ... (one per attack)
    bass_onsets: tuple[Fraction, ...]
    bass_steps: tuple[int, ...]
    inner_onsets: tuple[Fraction, ...]
    inner_steps: tuple[int, ...]            # the INNER LINE's steps, one per inner onset (`_inner_line`, S6j)


def _line_in(a: Adagio, *, h: Fraction, half: Fraction, lowest: bool) -> tuple[tuple[Fraction, ...], tuple[int, ...]]:
    """One outer line over [h, h + half): its attacks' onsets and its steps from its head (module `Cell`)."""
    head = _sounding(a, h)
    if not head:
        return (), (), None
    pitch = head[0].pitch if lowest else head[-1].pitch
    ons: list[Fraction] = []
    steps: list[int] = []
    for on in sorted({n.on for n in a.notes if h <= n.on < h + half}):
        stack = _sounding(a, on)
        note = stack[0] if lowest else stack[-1]
        if note.on != on:
            continue
        ons.append(on - h)
        steps.append(note.pitch - pitch)
        pitch = note.pitch
    return tuple(ons), tuple(steps)


def _inner_line(a: Adagio, *, h: Fraction, half: Fraction) -> tuple[tuple[Fraction, ...], tuple[int, ...], int | None]:
    """The INNER LINE over [h, h + half) (toccata.md S6j, the critique's M2): one inner attack per inner onset, each the
    one nearest the line's last pitch, with its step from it. The line's head is the inner note sounding at *h* nearest
    the first inner attack after *h* (the part that moves); with none sounding, the first attack itself. Read by place
    and pitch continuity, not by voice: the corpus does not separate voices (S8). Third, the head's pitch (None: no line)."""
    attacks: dict[Fraction, list[int]] = {}
    for n in a.notes:
        if h <= n.on < h + half and _place(a, n) == "I":
            attacks.setdefault(n.on, []).append(n.pitch)
    if not attacks:
        return (), (), None
    ons = sorted(attacks)
    target: int = attacks[next((o for o in ons if o > h), ons[0])][0]
    sounding = [m.pitch for m in _sounding(a, h) if _place(a, m) == "I"]
    head: int = min(sounding, key=lambda p: abs(p - target)) if sounding else attacks[ons[0]][0]
    pitch: int = head
    steps: list[int] = []
    for o in ons:
        nxt = min(attacks[o], key=lambda p: abs(p - pitch))
        steps.append(nxt - pitch)
        pitch = nxt
    return tuple(o - h for o in ons), tuple(steps), head


def heads_at(a: Adagio, *, h: Fraction, half: Fraction) -> tuple[int, int | None] | None:
    """The top's and the inner line's pitch sounding at *h* once its attacks there have struck (S6n.4): the notes a
    transplanted cell's heads stand for; the inner None where the half bar has no inner line; None with nothing
    sounding."""
    stack = _sounding(a, h)
    if not stack:
        return None
    ons, steps, head = _inner_line(a, h=h, half=half)
    if head is None:
        return stack[-1].pitch, None
    return stack[-1].pitch, head + steps[0] if ons[0] == 0 else head


def cells(a: Adagio, *, first: int, last: int) -> list[Cell]:
    """Every half bar of *first*..*last* as a `Cell`."""
    half = a.bar_len / 2
    out: list[Cell] = []
    for b in range(first, last + 1):
        for h in (a.section.bar_start(b), a.section.bar_start(b) + half):
            top, bass = _line_in(a, h=h, half=half, lowest=False), _line_in(a, h=h, half=half, lowest=True)
            inner = _inner_line(a, h=h, half=half)
            out.append(Cell(b, top[0], top[1], bass[0], bass[1], inner[0], inner[1]))
    return out


def cell_report(a: Adagio, *, first: int, last: int) -> str:
    """The cells (toccata.md S6i.3): how many half bars carry a line of three or more notes in the top or the bass, how
    many distinct such rhythms, and how long Bach keeps ONE: runs of consecutive half bars whose figured line repeats a
    rhythm (top or bass), the longest first."""
    cs = cells(a, first=first, last=last)
    figured = [c for c in cs if len(c.top_onsets) >= _FIGURED or len(c.bass_onsets) >= _FIGURED]
    rhythms = Counter((c.top_onsets, c.bass_onsets) for c in figured)
    runs_: list[int] = []
    for x, y in zip([None] + cs, cs):
        same = x is not None and y in figured and (x.top_onsets == y.top_onsets and len(y.top_onsets) >= _FIGURED
                                                   or x.bass_onsets == y.bass_onsets and len(y.bass_onsets) >= _FIGURED)
        runs_ = runs_[:-1] + [runs_[-1] + 1] if same and runs_ else runs_ + [1]
    return (f"{a.label} b{first}-{last}: {len(figured)} figured half bars of {len(cs)}, {len(rhythms)} distinct; one "
            f"rhythm runs {sorted(runs_, reverse=True)[:5]} half bars")


def rhythm(a: Adagio, *, first: int, last: int) -> str:
    """How the parts move against each other and how often the music renews itself, over bars *first*..*last*:
    - TOGETHER: the share of onsets at which three or more notes attack at once (a struck chord);
    - ALONE: the share at which one note attacks while two or more others hold (a part moving on its own);
    - NEW TOP RHYTHM: the share of bars whose top-line rhythm (its onsets inside the bar) differs from both bars before;
    - TEXTURE CHANGES: the share of bar lines where the bar's texture (`_texture`) changes, and its longest run;
    - TOP VALUES: the top line's distinct note values a bar, the median."""
    ons = sorted({n.on for n in a.notes if first <= n.bar <= last})
    attacks = Counter(n.on for n in a.notes if first <= n.bar <= last)
    together = sum(1 for o in ons if attacks[o] >= _CHORD_MIN) / len(ons)
    alone = sum(1 for o in ons if attacks[o] == 1 and len(_sounding(a, o)) >= _CHORD_MIN) / len(ons)
    line = top_line(a)
    end = a.section.bar_start(a.hi + 1)
    sig = {b: tuple(n.on - a.section.bar_start(b) for n in line if n.bar == b) for b in range(first, last + 1)}
    new = [sig[b] not in (sig[b - 1], sig[b - 2]) for b in range(first + 2, last + 1)]
    letters = [r.texture[0] for r in bars(a) if first <= r.bar <= last]
    changes = sum(1 for x, y in zip(letters, letters[1:]) if x != y)
    longest, run = 1, 1
    for x, y in zip(letters, letters[1:]):
        run = run + 1 if x == y else 1
        longest = max(longest, run)
    values = sorted(len({_ioi(line, i, end) for i, n in enumerate(line) if n.bar == b}) for b in range(first, last + 1))
    movers = lone_movers(a, first=first, last=last)
    half = a.bar_len / 2
    by_half: dict[Fraction, set[str]] = {}
    for n in a.notes:
        if first <= n.bar <= last and attacks[n.on] == 1 and len(_sounding(a, n.on)) >= _CHORD_MIN:
            by_half.setdefault(n.on // half, set()).add(_place(a, n))
    per_half = Counter(len(v) for v in by_half.values())
    return (f"{a.label} b{first}-{last}: together {together:.2f}, alone {alone:.2f}, new top rhythm "
            f"{sum(new) / max(len(new), 1):.2f}, texture changes {changes}/{len(letters) - 1} (longest run {longest}: "
            f"{''.join(letters)}), top values a bar median {values[len(values) // 2]}; who moves alone "
            f"{dict(movers)}, places moving alone in one half bar {dict(sorted(per_half.items()))}")


def _figure(c: Cell) -> tuple[str, tuple[Fraction, ...]] | None:
    """The half bar's FIGURED line (the busier of top and bass, the top on a tie, three notes or more): its place and
    its onsets; None where neither line carries a figure."""
    top, bass = len(c.top_onsets), len(c.bass_onsets)
    if max(top, bass) < _FIGURED:
        return None
    return ("B", c.bass_onsets) if bass > top else ("T", c.top_onsets)


def _rate(onsets: tuple[Fraction, ...], half: Fraction) -> Fraction:
    """A figured line's fastest inter-onset value inside its half bar: its SURFACE RATE."""
    return min(b - a for a, b in zip(onsets, onsets[1:] + (half,)))


def idea_report(a: Adagio, *, first: int, last: int) -> str:
    """The IDEAS of the body (toccata.md S6i.6, cause 1): runs of half bars whose figured line keeps one rhythm (its
    onsets, whichever line carries it: an ANSWER moves it to the other line and keeps it), each with its place(s), its
    note count and its surface rate; and, between consecutive runs of two half bars or more, what changed -- the rate,
    the note count, the line."""
    half = a.bar_len / 2
    runs_: list[list] = []                                   # [first bar, half bars, onsets, places]
    for c in cells(a, first=first, last=last):
        f = _figure(c)
        if f is not None and runs_ and runs_[-1][2] == f[1]:
            runs_[-1][1] += 1
            runs_[-1][3].add(f[0])
            continue
        runs_.append([c.bar, 1, f[1] if f else None, {f[0]} if f else set()])
    ideas = [r for r in runs_ if r[2] is not None and r[1] >= 2]
    text = [f"b{r[0]} {r[1]}hb {len(r[2])}n@{_rate(r[2], half)}{''.join(sorted(r[3]))}" for r in ideas]
    changes = Counter()
    for x, y in zip(ideas, ideas[1:]):
        changes["rate" if _rate(x[2], half) != _rate(y[2], half) else "same rate"] += 1
        changes["count" if len(x[2]) != len(y[2]) else "same count"] += 1
    figured = sum(r[1] for r in runs_ if r[2] is not None)
    return (f"{a.label} b{first}-{last}: {len(ideas)} ideas of 2+ half bars covering "
            f"{sum(r[1] for r in ideas)}/{figured} figured half bars; between ideas {dict(changes)}\n   "
            + " | ".join(text))


def inner_report(a: Adagio, *, first: int, last: int) -> str:
    """What the INNER notes (neither top nor bass at their onset) do (S6i.6, causes 2-3), over bars *first*..*last*:
    - each inner attack's move from the nearest inner note sounding just before it: RE-STRIKE (the same pitch), STEP
      (one or two semitones), LEAP (more), or NEW (no inner note before it);
    - half bars with an inner LINE (three or more inner attacks);
    - KEY: inner attacks on a pitch the top line attacks in the same half bar;
    - OVER: inner attacks above the top line's lowest attacked note in the same half bar."""
    half = a.bar_len / 2
    line = top_line(a)
    inner = [n for n in a.notes if first <= n.bar <= last and _place(a, n) == "I"]
    moves: Counter = Counter()
    for n in inner:
        before = [m.pitch for m in a.notes if m.on < n.on <= m.off + _GRAIN and m is not n and _place(a, m) == "I"]
        d = min((abs(n.pitch - p) for p in before), default=None)
        where = "strike " if (n.on - a.section.bar_start(n.bar)) % half == 0 else "between "
        moves[where + ("new" if d is None else "re-strike" if d == 0 else "step" if d <= 2 else "leap")] += 1
    per_half = Counter(n.on // half for n in inner)
    top_in = {}
    for t in line:
        top_in.setdefault(t.on // half, []).append(t.pitch)
    key = sum(1 for n in inner if n.pitch in top_in.get(n.on // half, ()))
    over = sum(1 for n in inner if top_in.get(n.on // half) and n.pitch > min(top_in[n.on // half]))
    halves = 2 * (last - first + 1)
    total = max(len(inner), 1)
    lines = [c for c in cells(a, first=first, last=last) if len(c.inner_onsets) > 1]
    between = Counter("0" if s == 0 else "1-2" if abs(s) <= 2 else "3-4" if abs(s) <= 4 else "5+"
                      for c in lines for o, s in zip(c.inner_onsets, c.inner_steps) if o > 0)
    spans = sorted(max(_walk(c.inner_steps)) - min(_walk(c.inner_steps)) for c in lines)
    n_between = max(sum(between.values()), 1)
    return (f"{a.label} b{first}-{last}: {len(inner)} inner attacks ({len(inner) / halves:.1f} a half bar); moves "
            + ", ".join(f"{k} {v / total:.2f}" for k, v in sorted(moves.items()))
            + f"; half bars with an inner line {sum(1 for v in per_half.values() if v >= _FIGURED)}/{halves}; "
            f"on a top-line key {key / total:.2f}; above the top's lowest {over / total:.2f}\n   inner LINE between "
            f"strikes ({len(lines)} half bars): steps " + ", ".join(f"{k} {v / n_between:.2f}" for k, v in
                                                                 sorted(between.items()))
            + f"; span semitones median {spans[len(spans) // 2] if spans else '-'}, max {spans[-1] if spans else '-'}")


def _walk(steps: tuple[int, ...]) -> list[int]:
    """A line's pitches relative to its head, from its steps."""
    out, p = [0], 0
    for s in steps:
        p += s
        out.append(p)
    return out


_SHOW_KINDS: frozenset[str] = frozenset({"FREE", "ADAGIO", "IMIT", "CONCERTO", "CLOSE", "FANTASIA"})
# BWV 903's Fantasia (S6k): a played realisation, one stream, its key read C major from the MIDI -- it is D minor.
_EXTRA: tuple[tuple[str, int, int, int, str], ...] = (("903", 1, 1, 80, "FANTASIA"),)
_SHOW_KEY: dict[tuple[str, int], str] = {("903", 1): "D minor"}
_ROLL: Fraction = Fraction(1, 64)       # attacks this close are one strike (a rolled chord in a played file)
_HEAVY: int = 5                         # a strike of this many notes is a HEAVY chord
_FEW: int = 6                           # ... in a bar of this many strikes or fewer
_MANY: int = 8                          # a bar of this many strikes RUNS


def show_spans(db: sqlite3.Connection) -> list[tuple[str, Adagio]]:
    """Every non-fugue toccata section of S2.2, and 903's Fantasia, cut at its metre changes: (kind, span)."""
    out: list[tuple[str, Adagio]] = []
    for bwv, ordinal, lo, hi, kind in SECTIONS + _EXTRA:
        if kind not in _SHOW_KINDS:
            continue
        mid = db.execute("SELECT ID FROM vMovement WHERE catalog_number = ? AND ordinal = ?", (bwv, ordinal)).fetchone()[0]
        for s in load_sections(db, mid)[1]:
            a, b = max(lo, s.bar_lo), min(hi, s.bar_hi)
            if a <= b:
                _ADAGIO_KEY.update(_SHOW_KEY)
                out.append((kind, _load(db, bwv, ordinal, a, b, kind)))
    return out


def bar_texture(a: Adagio, b: int) -> tuple[str, Fraction, int]:
    """A bar's TEXTURE (S6k), its surface RATE (the commonest gap between its strikes) and its thickest strike:
    HEAVY (a strike of `_HEAVY` notes or more in a bar of `_FEW` strikes or fewer), SPRINT (`_MANY` strikes or more
    over fewer than `_SUPPORT_SOUNDING` notes sounding: a line alone), RUN (as many over a support), CHORDAL (two
    strikes of `_CHORD_MIN` notes or more), else SLOW."""
    start, stop = a.section.bar_start(b), a.section.bar_start(b + 1)
    strikes = Counter((n.on / _ROLL).__floor__() for n in a.notes if n.bar == b)
    times = sorted(strikes)
    gaps = Counter(y - x for x, y in zip(times, times[1:]))
    rate = Fraction(gaps.most_common(1)[0][0]) * _ROLL if gaps else stop - start
    thick = max(strikes.values(), default=0)
    sounding = sum(len(_sounding(a, start + k * _GRAIN)) for k in range(int((stop - start) / _GRAIN))) / max(
        int((stop - start) / _GRAIN), 1)
    if thick >= _HEAVY and len(times) <= _FEW:
        return "HEAVY", rate, thick
    if len(times) >= _MANY:
        return ("SPRINT" if sounding < _SUPPORT_SOUNDING else "RUN"), rate, thick
    return ("CHORDAL" if sum(1 for v in strikes.values() if v >= _CHORD_MIN) >= _CHORDAL_STRUCK else "SLOW"), rate, thick


def texture_report(kind: str, a: Adagio) -> str:
    """VARIETY (S6k): the span's runs of one texture at one rate, in order, each with its bars; the distinct textures
    and (texture, rate) pairs; the median run; and the share of run changes that change the rate."""
    rows = [bar_texture(a, b) for b in range(a.lo, a.hi + 1)]
    runs_: list[list] = []
    for t, r, _thick in rows:
        if runs_ and runs_[-1][0] == t and runs_[-1][1] == r:
            runs_[-1][2] += 1
            continue
        runs_.append([t, r, 1])
    lengths = sorted(n for _t, _r, n in runs_)
    rate_changes = sum(1 for x, y in zip(runs_, runs_[1:]) if x[1] != y[1])
    return (f"{kind:8s} {a.label} ({a.bar_len * 4:g} quarters a bar): {len(runs_)} runs over {len(rows)} bars, median "
            f"{lengths[len(lengths) // 2]}, longest {lengths[-1]}; textures {len({t for t, _r, _n in runs_})}, pairs "
            f"{len({(t, r) for t, r, _n in runs_})}; rate changes {rate_changes}/{max(len(runs_) - 1, 1)}\n   "
            + " ".join(f"{t[:2]}@{r}x{n}" for t, r, n in runs_))


def hollow_report(a: Adagio, *, first: int, last: int) -> str:
    """HOLLOW strikes (S6l.13): onsets where three or more notes attack, and among them those whose sounding notes
    carry one pitch class three times or more."""
    attacks = Counter(n.on for n in a.notes if first <= n.bar <= last)
    strikes = [o for o, c in attacks.items() if c >= _CHORD_MIN]
    hollow = [o for o in strikes if max(Counter(n.pitch % _OCTAVE for n in _sounding(a, o)).values()) >= _CHORD_MIN]
    return f"{a.label} b{first}-{last}: {len(hollow)} of {len(strikes)} struck chords hold a pitch class three times"


_FAST_KINDS: frozenset[str] = frozenset({"IMIT", "FUGUE", "CONCERTO"})


def fast_spans(db: sqlite3.Connection) -> list[tuple[str, Adagio]]:
    """Every FAST toccata section of S2.2 (IMIT, FUGUE, CONCERTO: his "intense, intricate counterpoint", 2026-10-07),
    cut at its metre changes: (kind, span)."""
    out: list[tuple[str, Adagio]] = []
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        if kind not in _FAST_KINDS:
            continue
        mid = db.execute("SELECT ID FROM vMovement WHERE catalog_number = ? AND ordinal = ?", (bwv, ordinal)).fetchone()[0]
        for s in load_sections(db, mid)[1]:
            a, b = max(lo, s.bar_lo), min(hi, s.bar_hi)
            if a <= b:
                out.append((kind, _load(db, bwv, ordinal, a, b, kind)))
    return out


def intricacy(a: Adagio) -> list[tuple[int, float, Fraction]]:
    """Per half bar (a bar of 3/4 or 3/8 read whole): how many of the three PLACES (top, inner, bass, `_place`) carry a
    figure (`_FIGURED` attacks or more), the share of attack onsets where exactly ONE place attacks (interlocking
    rhythm), and the commonest gap between attacks (its speed)."""
    step = a.bar_len / 2 if a.section.num % 2 == 0 else a.bar_len  # lawcheck: L028 an even numerator halves its bar
    out: list[tuple[int, float, Fraction]] = []
    for b in range(a.lo, a.hi + 1):
        for h in ([a.section.bar_start(b), a.section.bar_start(b) + step] if step < a.bar_len
                  else [a.section.bar_start(b)]):
            inside = [n for n in a.notes if h <= n.on < h + step]
            places = Counter(_place(a, n) for n in inside)
            ons = sorted({n.on for n in inside})
            alone = sum(1 for o in ons if len({_place(a, n) for n in inside if n.on == o}) == 1)
            gaps = Counter(y - x for x, y in zip(ons, ons[1:]))
            out.append((sum(1 for c in places.values() if c >= _FIGURED), alone / max(len(ons), 1),
                        gaps.most_common(1)[0][0] if gaps else step))
    return out


def one_chord(a: Adagio, *, h: Fraction, half: Fraction) -> tuple[int, str] | None:
    """The harmony (root pc, quality) Bach writes over the WHOLE half bar from *h* (`tHarmony`), or None where it
    changes inside it or is unread (S6n.4)."""
    return next(((r, q) for o, s, r, q, _k in a.harmony if o <= h and h + half <= o + s), None)


def head_role(*, pitch: int, root: int) -> int:
    """A head's role in its chord: the semitones from the chord's root to it, an octave folded (0 the root, 3-4 the
    third, 7 the fifth, 10-11 the seventh)."""
    return (pitch - root) % _OCTAVE  # lawcheck: L028 a pitch class above the root


def transplant_report(kind: str, a: Adagio) -> str:
    """S6n.4: of the span's figured half bars (2+ places), how many Bach writes over ONE chord, and of those the
    bass's head's role (0 the root)."""
    half = a.bar_len / 2
    figured = one = 0
    roles: Counter = Counter()
    for j, c in enumerate(cells(a, first=a.lo, last=a.hi)):
        if sum(len(o) >= _FIGURED for o in (c.top_onsets, c.bass_onsets, c.inner_onsets)) < 2:
            continue
        figured += 1
        h = a.section.bar_start(c.bar) + half * (j % 2)  # lawcheck: L028 cells come two a bar, in order
        chord = one_chord(a, h=h, half=half)
        stack = _sounding(a, h)
        if chord is None or not stack:
            continue
        one += 1
        roles[head_role(pitch=stack[0].pitch, root=chord[0])] += 1
    return f"{kind:8s} {a.label}: {figured} figured half bars, {one} over one chord; bass head roles {dict(roles)}"


def intricacy_report(kind: str, a: Adagio) -> str:
    """INTRICACY (S6n): the span's half bars by how many places carry a figure at once (0-3), the mean share of
    onsets where one place attacks alone, and its commonest speeds."""
    rows = intricacy(a)
    lines = Counter(n for n, _s, _g in rows)
    speeds = Counter(g for _n, _s, g in rows).most_common(3)
    return (f"{kind:8s} {a.label} {a.section.num}/{a.section.den}: {len(rows)} units; figured lines "
            f"{dict(sorted(lines.items()))}, 2+ in {sum(c for n, c in lines.items() if n >= 2) / len(rows):.2f}; "
            f"one place alone {sum(s for _n, s, _g in rows) / len(rows):.2f}; speeds "
            + ", ".join(f"{g}x{c}" for g, c in speeds))


RECIT_BARS: tuple[tuple[int, int], ...] = ((49, 62), (69, 75))   # 903/1's Recitativ, its 32nd arpeggios (63-68) out
_RECIT_GRID: Fraction = Fraction(1, 32)


def recitative(db: sqlite3.Connection) -> Adagio:
    """903/1's Recitativ (S6l) as an Adagio of bars 49-75, every onset read on the 32nd grid: a played file whose
    chords are ROLLED, so a chord's notes, spread under a 32nd, strike together (`_RECIT_GRID`)."""
    _ADAGIO_KEY.update(_SHOW_KEY)
    a = _load(db, "903", 1, RECIT_BARS[0][0], RECIT_BARS[-1][1], "FANTASIA")
    notes = tuple(replace(n, on=round(n.on / _RECIT_GRID) * _RECIT_GRID,
                          off=max(round(n.off / _RECIT_GRID), round(n.on / _RECIT_GRID) + 1) * _RECIT_GRID)
                  for n in a.notes)
    return replace(a, notes=notes)


def recit_bars(a: Adagio) -> list[int]:
    return [b for lo, hi in RECIT_BARS for b in range(lo, hi + 1)]


def recit_report(a: Adagio) -> str:
    """The Recitativ (S6l): per bar, its strikes (rolled chords merged), their sizes, and the top line's moves; then the
    totals -- single notes against chords, the chord sizes, the top's steps against its leaps."""
    sizes_all: Counter = Counter()
    moves: Counter = Counter()
    lines: list[str] = []
    for b in recit_bars(a):
        strikes = Counter(n.on for n in a.notes if n.bar == b)
        times = sorted(strikes)
        tops = [max(n.pitch for n in a.notes if n.on == t) for t in times]
        leaps = [y - x for x, y in zip(tops, tops[1:])]
        sizes_all.update(strikes.values())
        moves.update("step" if abs(d) <= 2 else "third" if abs(d) <= 4 else "leap" if abs(d) <= 12 else "jump"
                     for d in leaps)
        lines.append(f"   b{b}: {len(times)} strikes, sizes {[strikes[t] for t in times]}, top {leaps}")
    total = sum(sizes_all.values())
    return (f"903/1 Recitativ b49-62, 69-75: strikes by size {dict(sorted(sizes_all.items()))} ({total}); top moves "
            f"{dict(moves)}\n" + "\n".join(lines))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", choices=("bars", "summary", "rhythm", "cells", "ideas", "inner", "textures",
                                           "recit", "hollow", "intricate", "transplant"))
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--note", type=Path, default=None, help="rhythm: a composed .note to read instead")
    parser.add_argument("--bars", type=str, default=None, help="rhythm --note: the body's bars, lo-hi")
    args = parser.parse_args()
    reports = {"rhythm": rhythm, "cells": cell_report, "ideas": idea_report, "inner": inner_report,
               "hollow": hollow_report, "intricate": lambda piece, first, last: intricacy_report("ours", piece)}
    if args.note is not None:
        lo, hi = (int(b) for b in args.bars.split("-"))
        piece = from_note(args.note, lo=lo, hi=hi)
        print(texture_report("ours", piece) if args.report == "textures"
              else reports.get(args.report, rhythm)(piece, first=lo, last=hi))
        return
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    if args.report == "textures":
        for kind, a in show_spans(db):
            print(texture_report(kind, a))
        return
    if args.report == "transplant":
        for kind, a in fast_spans(db):
            if (a.section.num, a.section.den) == (4, 4):
                print(transplant_report(kind, a))
        return
    if args.report == "intricate":
        for kind, a in fast_spans(db) + [("ADAGIO", a) for a in adagios(db)] + [("RECIT", recitative(db))]:
            print(intricacy_report(kind, a))
        return
    if args.report == "recit":
        a = recitative(db)
        print(recit_report(a))
        print(cell_report(a, first=RECIT_BARS[0][0], last=RECIT_BARS[-1][1]))
        return
    for a in adagios(db):
        if args.report in reports:
            close = home_close(a)
            print(reports[args.report](a, first=a.lo + 4, last=close[0] if close else a.hi))
            continue
        (_print_bars if args.report == "bars" else _print_summary)(a)


if __name__ == "__main__":
    main()
