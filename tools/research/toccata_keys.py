# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""The key journeys of Bach's keyboard toccatas BWV 910-916, above all inside their fugues
(docs/Tier3_Design/toccata/toccata_keys.md).

    .venv\\Scripts\\python.exe tools\\research\\toccata_keys.py journey|fugues|entries|moves|summary [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_keys.py ours --note <ours.note> --trace <ours.trace> --home "G minor"
                                                       --subject TOP 1.1 1.4

Every section of toccata.md S2.2's hand cuts (`toccata_measure.SECTIONS`) is read, and 912's two stored movements
whole, apart (stored incomplete, never pooled). Nothing tonal is re-derived: the key areas are `tKeyArea`'s (a
5-bar profile window, one key per bar, coalesced), the cadences `tCadence`'s, the chords `tHarmony`'s.

  `journey`  per section: the raw `tKeyArea` path clipped to the section (key, bars, share, roman in the WORK's
             home key, fifths distance), then its STATIONS, then the cadences stated in it. A STATION is a run of
             key areas of one key, counting only areas held `MODULATE_MIN_BARS` bars or more (the corpus's own
             modulation threshold, `detect_modulate`) by their unclipped length; a shorter area is a BLIP and is
             absorbed into the station before it. Stations are a READING of the areas, never written back.
  `fugues`   per fugue, one row per station: key, bars, share, the subject entries starting in it and the cadences
             stated in it (the doc's per-fugue tables).
  `entries`  per fugue: every subject entry, an EXACT or VARIANT hit of S6.2's subject cut (`toccata_ideas._scan`,
             rhythm >= `_RHYTHM_MIN`, step classes >= `_PITCH_MIN`) in an outer line, a hit said twice in a row in
             one line at one transposition counted once (x2). Per entry: bar, line, the TRANSPOSITION from the
             original statement (the commonest pitch-class difference, note for note, with its agreement share),
             the key area at its first bar, and its FORM against that area: T where the transposed subject's tonic
             is the area's tonic (a subject), D where it is the area's dominant (an answer), T~ / D~ where that holds
             only for a later area the entry spans, x where neither. Entries fall into GROUPS where the gap from one
             entry's last bar to the next's first exceeds `_GROUP_GAP` bars.
  `moves`    per fugue: each station arrival and what stands at it -- a cadence in the new key within `_NEAR` bars,
             an entry whose subject or answer form is in the new key within `_NEAR` bars, or neither (an EPISODE:
             no entry in the `_EPISODE` bars before), with a SEQUENCE where an outer line in the `_SEQ_BARS` bars
             before states one window (`_SEQ_MIN`..`_SEQ_MAX` strikes, step classes and rhythm) three times
             running at changing pitch. Then the RETURN: the first bar of the final home station, its share of the
             fugue, and what stands there (a home cadence, a home entry, the bottom line's time on the home dominant
             in the two bars before).
  `summary`  the rules over the nine fugues, n/n, and the reliability counts: one-bar areas, areas whose tonic
             triad `tHarmony` never sounds, cadences whose key is not the area's, entries of form x.

Bars are 1-based, the corpus grid's (`analysis.io.canonical_grid`). Keys print with the sharp and flat glyphs, spelt
by the home's signature side. Exit code 0 always: a measurement.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

from analysis.device.detect_modulate import MODULATE_MIN_BARS
from analysis.harmony.journey_mine import parse_key, roman
from analysis.io.canonical_grid import MovementGrid, movement_grid
from corpus.tools.canonical.quantise_rebar import bar_and_beat
from theory.fifths import fifths_distance_pc
import note_movement
import note_plan
from corpus.tools.canonical.decorate_music import name_to_pc
from toccata_fragments import Entry, _key, _lines, _notes, note_source
from toccata_ideas import Hit, _cut, _scan
from toccata_measure import SECTIONS, _movement
from toccata_t1_study import _DB, _DEGREE
from toccata_t2_study import _ADAGIO_KEY

_OCTAVE: int = 12
_FIFTH: int = 7
_RHYTHM_MIN: float = 0.85      # S6.2's (toccata_ideas' default): a hit keeps 85% of the inter-onset intervals
_PITCH_MIN: float = 0.6        # ... and a VARIANT 60% of the step classes
_GROUP_GAP: int = 2            # entries more than this many bars apart start a new group
_NEAR: int = 2                 # a cadence or entry this many bars from a station's arrival stands at it
_EPISODE: int = 3              # no entry in this many bars before an arrival: it comes out of an episode
_SEQ_BARS: int = 4             # a sequence is sought in this many bars before an arrival
_SEQ_MIN: int = 4              # a sequence's window, in strikes
_SEQ_MAX: int = 16
_SEQ_STATEMENTS: int = 3       # ... stated this many times running
_PEDAL_BARS: int = 2           # the bottom line is read for a dominant pedal over this many bars before the return
_SHARP: str = chr(0x266F)
_FLAT: str = chr(0x266D)
_SPELL_FLAT: tuple[str, ...] = ("C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
_SPELL_SHARP: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "Bb", "B")
# Homes whose signature is flat: their journey is spelt with flats (C minor's mediant is E-flat, not D-sharp).
_FLAT_HOMES: frozenset[tuple[int, str]] = frozenset({(0, "minor"), (2, "minor"), (7, "minor"), (5, "minor"),
                                                     (5, "major"), (10, "major"), (3, "major")})
# The subject cuts of toccata_fragments.md S6.2: (line, first bar.beat, last bar.beat), per fugue.
_SUBJECTS: dict[tuple[str, int], tuple[str, str, str]] = {
    ("910", 2): ("TOP", "1.2.5", "2.3"), ("910", 3): ("TOP", "1.1.5", "2.2.75"),
    ("911", 2): ("TOP", "1.2.5", "2.1.5"), ("913", 2): ("TOP", "1.2.5", "2.1.5"),
    ("913", 4): ("TOP", "1.1.5", "3.1"), ("914", 4): ("TOP", "1.1.25", "1.4.75"),
    ("915", 2): ("BOTTOM", "1.1.5", "2.1"), ("915", 3): ("TOP", "1.2.6", "3.1"),
    ("916", 3): ("TOP", "1.3.5", "2.3.75"),
}
# Sections NOT in their work's key, keyed (BWV, ordinal, first bar). The romans of such a section are read against
# its own key. Each is a measured fact, and each is a place where `tKeyArea`'s `anchored` opening row is wrong, since
# `anchor_home` relabels a movement's first area to the CATALOGUE key:
#   915/2's fugue is in B-flat major (III of G minor): over bars 1-50 F and B-flat weigh 28.8 and 22.8 whole notes,
#     F-sharp 1.5; its subject (bottom, 1.1.5) runs B-flat A G F G F E-flat D, and its answer enters on F at 6.1.5
#     in the F-major area 6-10. The anchored row calls bars 1-5 G minor (confidence 0.05).
#   916/2's Adagio is in E minor (toccata_t2_study._ADAGIO_KEY: closes PAC E minor at b22).
#   912/2's stored 44 bars are in F-sharp minor: 21 bars sit in F-sharp minor areas, 3 in F-sharp major, 8 in
#     C-sharp minor, and its last area (36-44) is F-sharp minor at confidence 0.27, the highest in the movement.
_SECTION_HOME: dict[tuple[str, int, int], str] = {
    ("915", 2, 1): "Bb major", ("912", 2, 1): "F# minor",
    **{(bwv, ordinal, 1): key for (bwv, ordinal), key in _ADAGIO_KEY.items()},
}
# 912 is stored incomplete (toccata.md S1): read whole, reported apart, never pooled.
_INCOMPLETE: tuple[tuple[str, int, int, int, str], ...] = (("912", 1, 1, 67, "STORED"), ("912", 2, 1, 44, "STORED"))
_MAJOR_QUALITIES: frozenset[str] = frozenset({"major", "major7", "dom7"})
_MINOR_QUALITIES: frozenset[str] = frozenset({"minor", "minor7"})
_AREA_SQL: str = ("SELECT bar_lo, bar_hi, key, method, confidence FROM tKeyArea WHERE movement = ? AND bar_hi >= ? "
                  "AND bar_lo <= ? ORDER BY bar_lo")
_CADENCE_SQL: str = ("SELECT bar, type, key, is_final FROM tCadence WHERE movement = ? AND bar BETWEEN ? AND ? "
                     "ORDER BY onset")
_HARMONY_SQL: str = "SELECT onset, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset"
_PPQ_SQL: str = "SELECT f.ppq FROM tMovement m JOIN tFile f ON f.ID = m.file WHERE m.ID = ?"


# ---------------------------------------------------------------- keys as text

def _spell(pc: int, mode: str, home: tuple[int, str]) -> str:
    """'E\u266d major', 'f\u266f minor' style: the key name, spelt by the home's signature side, glyphs from code points."""
    table: tuple[str, ...] = _SPELL_FLAT if home in _FLAT_HOMES else _SPELL_SHARP
    name: str = table[pc].replace("#", _SHARP).replace("b", _FLAT)
    return f"{name} {mode}"


def _roman(pc: int, mode: str, home: tuple[int, str]) -> str:
    return roman(root_pc=pc, tonic_pc=home[0], tonic_mode=home[1], token_mode=mode).replace(
        "#", _SHARP).replace("b", _FLAT)


# ---------------------------------------------------------------- the readings

@dataclass(frozen=True)
class Section:
    bwv: str
    ordinal: int
    lo: int
    hi: int
    kind: str
    movement: int
    home: tuple[int, str]    # the section's own key: the work's, unless `_SECTION_HOME` names another
    work: tuple[int, str]    # the work's key (vMovement.key)

    @property
    def label(self) -> str:
        return f"{self.bwv}/{self.ordinal} b{self.lo}-{self.hi} {self.kind}"

    @property
    def bars(self) -> int:
        return self.hi - self.lo + 1


@dataclass(frozen=True)
class Area:
    lo: int                  # clipped to the section
    hi: int
    full: int                # the area's own length in bars, unclipped
    pc: int
    mode: str
    method: str
    confidence: float

    @property
    def bars(self) -> int:
        return self.hi - self.lo + 1


@dataclass(frozen=True)
class Station:
    lo: int
    hi: int
    pc: int
    mode: str
    blips: int               # short areas absorbed into it


@dataclass(frozen=True)
class Cadence:
    bar: int
    kind: str
    pc: int
    mode: str
    final: bool


@dataclass(frozen=True)
class SubjectEntry:
    tick: int
    bar: int
    end_bar: int
    beat: Fraction
    line: str                # TOP, BOTTOM, or BOTH where the two lines coincide (one voice sounding)
    grade: str               # EXACT or VARIANT (VARIANT if any of a doubled pair is)
    times: int               # 2 where the subject is said twice in a row
    trans: int               # semitones above the original statement, mod 12
    agree: float             # share of the notes carrying that transposition
    pitch: int


def _section(db: sqlite3.Connection, bwv: str, ordinal: int, lo: int, hi: int, kind: str) -> Section:
    mid, key = _movement(db, bwv, ordinal)
    work: tuple[int, str] = parse_key(key=key.replace(_SHARP, "#").replace(_FLAT, "b"))
    own: str | None = _SECTION_HOME.get((bwv, ordinal, lo))
    return Section(bwv, ordinal, lo, hi, kind, mid, parse_key(key=own) if own else work, work)


def _areas(db: sqlite3.Connection, s: Section) -> list[Area]:
    out: list[Area] = []
    for lo, hi, key, method, confidence in db.execute(_AREA_SQL, (s.movement, s.lo, s.hi)):
        pc, mode = parse_key(key=key)
        out.append(Area(max(lo, s.lo), min(hi, s.hi), hi - lo + 1, pc, mode, method, confidence))
    assert out, f"{s.label}: no tKeyArea row; is the Tier-2 layer built?"
    return out


def _stations(areas: list[Area]) -> list[Station]:
    """Runs of held areas of one key; a blip (an area shorter than MODULATE_MIN_BARS, unclipped) joins the station
    before it. The section's first area is always a station: at a movement's start the 5-bar profile window is
    half empty, so the opening area is short by construction, and it is the home the journey leaves."""
    held: list[Area] = [a for i, a in enumerate(areas) if a.full >= MODULATE_MIN_BARS or i == 0]
    if not held:
        best: Area = max(areas, key=lambda a: a.bars)
        return [Station(areas[0].lo, areas[-1].hi, best.pc, best.mode, len(areas) - 1)]
    runs: list[list[Area]] = []
    for a in held:
        if runs and (runs[-1][-1].pc, runs[-1][-1].mode) == (a.pc, a.mode):
            runs[-1].append(a)
            continue
        runs.append([a])
    out: list[Station] = []
    for i, run in enumerate(runs):
        lo: int = areas[0].lo if i == 0 else run[0].lo
        hi: int = runs[i + 1][0].lo - 1 if i + 1 < len(runs) else areas[-1].hi
        inside: int = sum(1 for a in areas if lo <= a.lo <= hi)
        out.append(Station(lo, hi, run[0].pc, run[0].mode, inside - len(run)))
    return out


def _cadences(db: sqlite3.Connection, s: Section) -> list[Cadence]:
    out: list[Cadence] = []
    for bar, kind, key, final in db.execute(_CADENCE_SQL, (s.movement, s.lo, s.hi)):
        pc, mode = parse_key(key=key)
        out.append(Cadence(bar, kind, pc, mode, bool(final)))
    return out


def _area_at(areas: list[Area], bar: int) -> Area:
    inside: list[Area] = [a for a in areas if a.lo <= bar <= a.hi]
    assert inside, f"bar {bar} lies in no key area of {areas[0].lo}-{areas[-1].hi}"
    return inside[0]


def _ppq(db: sqlite3.Connection, movement: int) -> int:
    return int(db.execute(_PPQ_SQL, (movement,)).fetchone()[0])


@dataclass(frozen=True)
class Lines:
    grid: MovementGrid
    ppq: int
    top: list[Entry]
    bottom: list[Entry]


def _read_lines(db: sqlite3.Connection, s: Section) -> Lines:
    ppq: int = _ppq(db, s.movement)
    top, bottom = _lines(_notes(db, s.movement, ppq))
    return Lines(movement_grid(db, s.movement), ppq, top, bottom)


def _transposition(played: list[int], original: list[int]) -> tuple[int, float]:
    """The commonest pitch-class difference, note for note; a tie goes to the one heard later (a tonal answer
    alters the head, not the tail)."""
    diffs: list[int] = [(p - o) % _OCTAVE for p, o in zip(played, original)]
    counts: Counter[int] = Counter(diffs)
    best: int = max(counts, key=lambda d: (counts[d], max(i for i, x in enumerate(diffs) if x == d)))
    return best, counts[best] / len(diffs)


def _entries(s: Section, lines: Lines, cut: tuple[str, str, str] | None = None) -> list[SubjectEntry]:
    side, start, end = cut or _SUBJECTS[(s.bwv, s.ordinal)]
    by_name: dict[str, list[Entry]] = {"TOP": lines.top, "BOTTOM": lines.bottom}
    template = _cut(by_name[side], lines.grid, start=start, end=end, ppq=lines.ppq, name=f"S {side} {start}-{end}",
                    letter="S")
    hits: list[Hit] = [h for name, line in by_name.items()
                       for h in _scan(template, line, name, lines.grid, ppq=lines.ppq, rhythm_min=_RHYTHM_MIN,
                                      pitch_min=_PITCH_MIN)
                       if h.grade != "RHYTHMIC" and s.lo <= h.bar <= s.hi]
    origin: list[Hit] = sorted((h for h in hits if h.line == side and h.grade == "EXACT"), key=lambda h: h.start)
    assert origin, f"{s.label}: the subject cut {side} {start}-{end} finds not even itself"
    original: list[int] = [e.pitch for e in by_name[side][origin[0].start:origin[0].start + template.length]]
    raw: list[tuple[Hit, int, float]] = []
    for h in hits:
        played: list[int] = [e.pitch for e in by_name[h.line][h.start:h.start + template.length]]
        raw.append((h, *_transposition(played, original)))
    return _merge(raw, by_name, template.length)


def _merge(raw: list[tuple[Hit, int, float]], by_name: dict[str, list[Entry]], length: int) -> list[SubjectEntry]:
    """One entry per statement: a TOP and a BOTTOM hit on the same strike are one (BOTH), and a hit following the
    one before in the same line, at the same transposition, within one strike of its end, is its repeat (x2)."""
    tick = (lambda h: by_name[h.line][h.start].tick)
    seen: dict[tuple[int, int], int] = {}
    out: list[SubjectEntry] = []
    last_start: dict[int, int] = {}          # entry index -> start index in its line of the last hit merged
    for h, trans, agree in sorted(raw, key=lambda r: (tick(r[0]), r[0].line)):
        t: int = tick(h)
        if (t, h.pitch) in seen:
            i = seen[(t, h.pitch)]
            out[i] = replace(out[i], line="BOTH")
            continue
        prev: list[int] = [i for i, e in enumerate(out) if e.line in (h.line, "BOTH") and e.trans == trans
                           and 0 < h.start - last_start[i] <= length + 1]
        if prev and out[prev[-1]].times == 1:
            i = prev[-1]
            grade: str = "EXACT" if out[i].grade == h.grade == "EXACT" else "VARIANT"
            out[i] = replace(out[i], end_bar=h.end_bar, times=2, grade=grade)
            last_start[i] = h.start
            seen[(t, h.pitch)] = i
            continue
        seen[(t, h.pitch)] = len(out)
        last_start[len(out)] = h.start
        out.append(SubjectEntry(t, h.bar, h.end_bar, h.beat, h.line, h.grade, 1, trans, agree, h.pitch))
    return out


def _form(e: SubjectEntry, areas: list[Area], home: tuple[int, str]) -> tuple[str, Area]:
    """T (subject in the area's key), D (answer: on its dominant), T~/D~ (only for a later area it spans), x."""
    pc: int = (home[0] + e.trans) % _OCTAVE
    first: Area = _area_at(areas, e.bar)
    if pc == first.pc:
        return "T", first
    if pc == (first.pc + _FIFTH) % _OCTAVE:
        return "D", first
    later: list[Area] = [a for a in areas if e.bar < a.lo <= e.end_bar]
    if any(pc == a.pc for a in later):
        return "T~", first
    if any(pc == (a.pc + _FIFTH) % _OCTAVE for a in later):
        return "D~", first
    return "x", first


def _groups(entries: list[SubjectEntry]) -> list[list[SubjectEntry]]:
    out: list[list[SubjectEntry]] = []
    for e in entries:
        if out and e.bar - max(x.end_bar for x in out[-1]) <= _GROUP_GAP:
            out[-1].append(e)
            continue
        out.append([e])
    return out


def _sequence(line: list[Entry], grid: MovementGrid, ppq: int, lo: int, hi: int) -> str:
    """The longest window stated `_SEQ_STATEMENTS` times running, at changing pitch, starting inside bars lo..hi:
    'L strikes x3 from bar B, step +n'; '' where none. A window of one repeated step class is a scale, not a
    sequence, and is skipped."""
    idx: list[int] = [i for i, e in enumerate(line) if lo <= grid.bar_beat(onset_tick=e.tick)[0] <= hi]
    if not idx:
        return ""
    for length in range(_SEQ_MAX, _SEQ_MIN - 1, -1):
        for s in idx:
            if s + _SEQ_STATEMENTS * length > len(line):
                continue
            first = _key(line, s, length, match="generic", ppq=ppq)
            if len(set(first[0])) == 1:
                continue
            starts: list[int] = [s + k * length for k in range(_SEQ_STATEMENTS)]
            if any(_key(line, x, length, match="generic", ppq=ppq) != first for x in starts[1:]):
                continue
            steps: list[int] = [line[b].pitch - line[a].pitch for a, b in zip(starts, starts[1:])]
            if 0 in steps:
                continue
            bar: int = grid.bar_beat(onset_tick=line[s].tick)[0]
            return f"{length} strikes x{_SEQ_STATEMENTS} from b{bar}, step {'/'.join(f'{x:+d}' for x in steps)}"
    return ""


def _pedal(lines: Lines, pc: int, lo: int, hi: int) -> float:
    """The share of bars lo..hi's time the bottom line spends on pitch class pc (strike to next strike)."""
    inside: list[tuple[Entry, int]] = []
    for e, nxt in zip(lines.bottom, lines.bottom[1:]):
        if lo <= lines.grid.bar_beat(onset_tick=e.tick)[0] <= hi:
            inside.append((e, nxt.tick - e.tick))
    total: int = sum(d for _e, d in inside)
    return sum(d for e, d in inside if e.pitch % _OCTAVE == pc) / total if total else 0.0


def _tonic_sounded(db: sqlite3.Connection, s: Section, areas: list[Area], grid: MovementGrid) -> list[bool]:
    """Per area: does `tHarmony` sound the area's tonic triad (root and quality family) inside its bars?"""
    rows = db.execute(_HARMONY_SQL, (s.movement,)).fetchall()
    chords: list[tuple[int, int, str]] = []
    for onset, root, quality in rows:
        bar: int = bar_and_beat(offset=Fraction(onset).limit_denominator(1 << 12), metre=grid.metre)[0]
        if s.lo <= bar <= s.hi:
            chords.append((bar, int(root), quality))
    family = (lambda mode: _MAJOR_QUALITIES if mode == "major" else _MINOR_QUALITIES)
    return [any(a.lo <= b <= a.hi and r == a.pc and q in family(a.mode) for b, r, q in chords) for a in areas]


# ---------------------------------------------------------------- reports

def _sections(db: sqlite3.Connection) -> list[Section]:
    return [_section(db, *row) for row in SECTIONS + _INCOMPLETE]


def _fugues(db: sqlite3.Connection) -> list[Section]:
    return [s for s in _sections(db) if s.kind == "FUGUE"]


def _station_text(st: Station, s: Section) -> str:
    return (f"{_roman(st.pc, st.mode, s.home)} b{st.lo}-{st.hi} ({100 * (st.hi - st.lo + 1) / s.bars:.0f}%)"
            + (f" +{st.blips} blip" if st.blips else ""))


def journey(db: sqlite3.Connection) -> None:
    for s in _sections(db):
        areas: list[Area] = _areas(db, s)
        stations: list[Station] = _stations(areas)
        far: int = max(fifths_distance_pc(pc=a.pc, home_pc=s.home[0]) for a in areas)
        far_held: int = max(fifths_distance_pc(pc=st.pc, home_pc=s.home[0]) for st in stations)
        own: str = "" if s.home == s.work else f" ({_roman(*s.home, s.work)} of the work's {_spell(*s.work, s.work)})"
        print(f"\n## {s.label} ({s.bars} bars), home {_spell(*s.home, s.home)}{own}: {len(areas)} areas, "
              f"{sum(1 for a in areas if a.full == 1)} of one bar; farthest {far} fifths (held {far_held})")
        print("| bars | key | roman | share | fifths | method | conf |")
        print("|---|---|---|---|---|---|---|")
        for a in areas:
            print(f"| {a.lo}-{a.hi} | {_spell(a.pc, a.mode, s.home)} | {_roman(a.pc, a.mode, s.home)} | "
                  f"{100 * a.bars / s.bars:.0f}% | {fifths_distance_pc(pc=a.pc, home_pc=s.home[0])} | {a.method} | "
                  f"{a.confidence:.2f} |")
        print("stations: " + " -> ".join(_station_text(st, s) for st in stations))
        cads: list[Cadence] = _cadences(db, s)
        print("cadences: " + (", ".join(f"b{c.bar} {c.kind} {_roman(c.pc, c.mode, s.home)}"
                                         f"{' FINAL' if c.final else ''}" for c in cads) or "none stated"))


def entries(db: sqlite3.Connection) -> None:
    for s in _fugues(db):
        areas: list[Area] = _areas(db, s)
        found: list[SubjectEntry] = _entries(s, _read_lines(db, s))
        print(f"\n## {s.label}, home {_spell(*s.home, s.home)}: {len(found)} entries "
              f"({sum(e.times for e in found)} statements)")
        print("| group | bar | line | grade | x | trans | agree | entry key | area at entry | form |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for g, group in enumerate(_groups(found), start=1):
            for e in group:
                form, area = _form(e, areas, s.home)
                pc: int = (s.home[0] + e.trans) % _OCTAVE
                print(f"| {g} | {e.bar}.{float(e.beat):g} | {e.line} | {e.grade} | {e.times} | "
                      f"+{e.trans} ({_DEGREE[e.trans]}) | {e.agree:.2f} | "
                      f"{_spell(pc, s.home[1], s.home).split()[0]} | {_roman(area.pc, area.mode, s.home)} "
                      f"b{area.lo}-{area.hi} | {form} |")


@dataclass(frozen=True)
class Arrival:
    bar: int
    prev: Station
    station: Station
    cadences: tuple[str, ...]      # cadences in the new key within _NEAR bars
    subjects: tuple[str, ...]      # entries whose subject form is in the new key within _NEAR bars
    answers: tuple[str, ...]       # ... whose answer form is (on the new key's dominant)
    episode: bool                  # no entry in the _EPISODE bars before
    sequence: str

    @property
    def mode_only(self) -> bool:
        """A flip between the parallel modes on one tonic (i <-> I): not a move to another key."""
        return self.prev.pc == self.station.pc


def _arrivals(s: Section, stations: list[Station], cads: list[Cadence], found: list[SubjectEntry],
              lines: Lines) -> list[Arrival]:
    out: list[Arrival] = []
    for prev, st in zip(stations, stations[1:]):
        b: int = st.lo
        near: list[SubjectEntry] = [e for e in found if abs(e.bar - b) <= _NEAR]
        seq: str = (_sequence(lines.top, lines.grid, lines.ppq, b - _SEQ_BARS, b - 1)
                    or _sequence(lines.bottom, lines.grid, lines.ppq, b - _SEQ_BARS, b - 1))
        out.append(Arrival(
            b, prev, st,
            tuple(f"{c.kind} b{c.bar}" for c in cads if (c.pc, c.mode) == (st.pc, st.mode) and abs(c.bar - b) <= _NEAR),
            tuple(f"b{e.bar}" for e in near if (s.home[0] + e.trans) % _OCTAVE == st.pc),
            tuple(f"b{e.bar}" for e in near if (s.home[0] + e.trans) % _OCTAVE == (st.pc + _FIFTH) % _OCTAVE),
            not any(e.bar <= b - 1 and e.end_bar >= b - _EPISODE for e in found), seq))
    return out


def _arrival_text(a: Arrival, s: Section) -> str:
    how: list[str] = [f"cadence {', '.join(a.cadences)}"] if a.cadences else []
    how += [f"subject in the new key {', '.join(a.subjects)}"] if a.subjects else []
    how += [f"answer form {', '.join(a.answers)}"] if a.answers else []
    how += [f"episode{' (sequence ' + a.sequence + ')' if a.sequence else ''}"] if a.episode else []
    move: str = f"{_roman(a.prev.pc, a.prev.mode, s.home)} -> {_roman(a.station.pc, a.station.mode, s.home)}"
    return (f"| b{a.bar} ({100 * (a.bar - s.lo) / s.bars:.0f}%) | {move}{' (mode)' if a.mode_only else ''} | "
            f"{'; '.join(how) or 'none'} |")


def _return_index(s: Section, stations: list[Station]) -> int | None:
    """The index of the station that opens the LAST run of stations on the home tonic (either mode); None where
    that run opens the section (the journey never leaves the home tonic)."""
    i: int = max(j for j, st in enumerate(stations) if st.pc == s.home[0]) if any(
        st.pc == s.home[0] for st in stations) else 0
    while i > 0 and stations[i - 1].pc == s.home[0]:
        i -= 1
    return i if i > 0 else None


def _return_text(s: Section, stations: list[Station], cads: list[Cadence], found: list[SubjectEntry],
                 lines: Lines) -> str:
    i: int | None = _return_index(s, stations)
    if i is None:
        return "return: none (never leaves the home tonic)"
    b: int = stations[i].lo
    cad: list[str] = [f"{c.kind} b{c.bar}" for c in cads if c.pc == s.home[0] and abs(c.bar - b) <= _NEAR]
    ent: list[str] = [f"b{e.bar} ({_DEGREE[e.trans]})" for e in found if abs(e.bar - b) <= _NEAR]
    pedal: float = _pedal(lines, (s.home[0] + _FIFTH) % _OCTAVE, b - _PEDAL_BARS, b - 1)
    after: list[Station] = [st for st in stations[i + 1:] if st.pc != s.home[0]]
    tail: str = ("; then " + ", ".join(_station_text(st, s) for st in after)) if after else ""
    prev: Station = stations[i - 1]
    return (f"return: b{b} ({100 * (b - s.lo) / s.bars:.0f}% in), from {_roman(prev.pc, prev.mode, s.home)}; "
            f"home cadence {', '.join(cad) or 'none'}; entries {', '.join(ent) or 'none'}; "
            f"bottom on the dominant {100 * pedal:.0f}% of the {_PEDAL_BARS} bars before{tail}")


def moves(db: sqlite3.Connection) -> None:
    for s in _fugues(db):
        stations: list[Station] = _stations(_areas(db, s))
        lines: Lines = _read_lines(db, s)
        found: list[SubjectEntry] = _entries(s, lines)
        cads: list[Cadence] = _cadences(db, s)
        print(f"\n## {s.label}: {len(stations)} stations")
        print("| arrival | move | what stands there |")
        print("|---|---|---|")
        for a in _arrivals(s, stations, cads, found, lines):
            print(_arrival_text(a, s))
        print(_return_text(s, stations, cads, found, lines))


def fugues(db: sqlite3.Connection) -> None:
    """Per fugue, one row per station: its key, bars and share, the subject entries starting in it (bar, line
    T/B/both, degree of the transposition, form against the area) and the cadences stated in it."""
    side: dict[str, str] = {"TOP": "t", "BOTTOM": "b", "BOTH": "tb"}
    for s in _fugues(db):
        areas: list[Area] = _areas(db, s)
        stations: list[Station] = _stations(areas)
        found: list[SubjectEntry] = _entries(s, _read_lines(db, s))
        cads: list[Cadence] = _cadences(db, s)
        print(f"\n### {s.bwv}/{s.ordinal}, bars {s.lo}-{s.hi}, {_spell(*s.home, s.home)}")
        print("| station | key | bars | share | entries (bar line: degree form) | cadences |")
        print("|---|---|---|---|---|---|")
        for st in stations:
            ents: str = ", ".join(f"{e.bar}{side[e.line]}: {_DEGREE[e.trans].replace('b', _FLAT)}{'x2' if e.times == 2 else ''}"
                                  f" {_form(e, areas, s.home)[0]}" for e in found if st.lo <= e.bar <= st.hi)
            cs: str = ", ".join(f"{c.bar} {c.kind}{' ' + _roman(c.pc, c.mode, s.home) if (c.pc, c.mode) != (st.pc, st.mode) else ''}"
                                for c in cads if st.lo <= c.bar <= st.hi)
            print(f"| {_roman(st.pc, st.mode, s.home)} | {_spell(st.pc, st.mode, s.home)} | {st.lo}-{st.hi} | "
                  f"{100 * (st.hi - st.lo + 1) / s.bars:.0f}% | {ents or '-'} | {cs or '-'} |")


def _exposition(s: Section, stations: list[Station], found: list[SubjectEntry]) -> list[SubjectEntry]:
    """The opening entries at the tonic or the dominant (+0, +7) that start before the first station, after the
    opening one, off the home tonic and its dominant (the opening station is the home whatever its label: 915/2's
    is the anchored row that misnames it)."""
    pcs: set[int] = {s.home[0], (s.home[0] + _FIFTH) % _OCTAVE}
    away: list[int] = [st.lo for st in stations[1:] if st.pc not in pcs]
    stop: int = away[0] if away else s.hi + 1
    out: list[SubjectEntry] = []
    for e in found:
        if e.trans not in (0, _FIFTH) or e.bar >= stop:
            return out
        out.append(e)
    return out


def episode_changes(db: sqlite3.Connection) -> tuple[int, int]:
    """(key changes that come out of an episode -- no entry in the `_EPISODE` bars before -- , key changes), mode
    flips left out, pooled over the fugues (S3 rule 12; `tools/research/mine_toccata_ideas.py` writes it as `key_changes`)."""
    episode: int = 0
    changes: int = 0
    for s in _fugues(db):
        lines: Lines = _read_lines(db, s)
        arrivals: list[Arrival] = [a for a in _arrivals(s, _stations(_areas(db, s)), _cadences(db, s),
                                                        _entries(s, lines), lines) if not a.mode_only]
        episode += sum(1 for a in arrivals if a.episode)
        changes += len(arrivals)
    return episode, changes


def summary(db: sqlite3.Connection) -> None:
    fugues: list[Section] = _fugues(db)
    print(f"# {len(fugues)} fugues")
    visits: Counter[str] = Counter()
    forms: Counter[str] = Counter()
    hows: Counter[str] = Counter()
    for s in fugues:
        areas: list[Area] = _areas(db, s)
        stations: list[Station] = _stations(areas)
        lines: Lines = _read_lines(db, s)
        found: list[SubjectEntry] = _entries(s, lines)
        cads: list[Cadence] = _cadences(db, s)
        visits.update({_roman(st.pc, st.mode, s.home) for st in stations if st.pc != s.home[0]})
        dominant: int = (s.home[0] + _FIFTH) % _OCTAVE
        share = (lambda test: sum(st.hi - st.lo + 1 for st in stations if test(st)) / s.bars)
        far: int = max(fifths_distance_pc(pc=st.pc, home_pc=s.home[0]) for st in stations)
        print(f"\n## {s.label}, home {_spell(*s.home, s.home)}")
        print(f"- stations {len(stations)}; bars on the home tonic {100 * share(lambda st: st.pc == s.home[0]):.0f}%, "
              f"on the dominant {100 * share(lambda st: st.pc == dominant):.0f}%, elsewhere "
              f"{100 * share(lambda st: st.pc not in (s.home[0], dominant)):.0f}%; farthest held {far} fifths "
              f"({', '.join(_roman(st.pc, st.mode, s.home) for st in stations if fifths_distance_pc(pc=st.pc, home_pc=s.home[0]) == far)})")
        fs: list[str] = [_form(e, areas, s.home)[0] for e in found]
        forms.update(fs)
        expo: list[SubjectEntry] = _exposition(s, stations, found)
        ri: int | None = _return_index(s, stations)
        ret: int = stations[ri].lo if ri is not None else s.hi + 1
        middle: list[SubjectEntry] = [e for e in found[len(expo):] if e.bar < ret - _NEAR]
        final: list[SubjectEntry] = [e for e in found[len(expo):] if e.bar >= ret - _NEAR]
        degrees = (lambda es: " ".join(_DEGREE[e.trans] for e in es) or "-")
        print(f"- entries {len(found)}: exposition [{degrees(expo)}], middle [{degrees(middle)}], from the return "
              f"[{degrees(final)}]; forms {dict(Counter(fs))}; x at "
              f"{', '.join(f'b{e.bar}' for e, f in zip(found, fs) if f == 'x') or '-'}")
        arrivals: list[Arrival] = [a for a in _arrivals(s, stations, cads, found, lines) if not a.mode_only]
        tally: Counter[str] = Counter()
        for a in arrivals:
            tally["cadence"] += bool(a.cadences)
            tally["subject"] += bool(a.subjects)
            tally["answer only"] += bool(a.answers) and not a.subjects
            tally["episode"] += a.episode
            tally["episode+sequence"] += a.episode and bool(a.sequence)
            tally["nothing"] += not (a.cadences or a.subjects or a.answers or a.episode)
            tally["entry, no cadence"] += bool(a.subjects or a.answers) and not a.cadences
        hows.update(tally)
        hows["arrivals"] += len(arrivals)
        print(f"- key changes {len(arrivals)}: {dict(tally)}")
        print(f"- {_return_text(s, stations, cads, found, lines)}")
        sounded: list[bool] = _tonic_sounded(db, s, areas, lines.grid)
        off: list[str] = [f"b{c.bar} {c.kind} {_roman(c.pc, c.mode, s.home)} in area "
                          f"{_roman(_area_at(areas, c.bar).pc, _area_at(areas, c.bar).mode, s.home)}"
                          for c in cads if (c.pc, c.mode) != (_area_at(areas, c.bar).pc, _area_at(areas, c.bar).mode)]
        print(f"- reliability: areas {len(areas)}, of one bar {sum(1 for a in areas if a.full == 1)}, tonic triad "
              f"never sounded {sounded.count(False)} ({', '.join(f'{a.lo}-{a.hi}' for a, ok in zip(areas, sounded) if not ok) or '-'}); "
              f"cadences {len(cads)}, off their area: {'; '.join(off) or 'none'}")
    print(f"\nkeys visited off the home tonic, fugues per roman: {dict(visits.most_common())}")
    print(f"entry forms pooled: {dict(forms.most_common())}")
    print(f"key changes pooled: {dict(hows)}")


def _plan_key(token: str) -> tuple[int, str]:
    """A plan's key token ('F#m', 'Bb') as (tonic pitch class, mode)."""
    minor: bool = token.endswith("m")
    return name_to_pc(token[:-1] if minor else token), "minor" if minor else "major"


def ours(note: Path, trace: Path, home: str, cut: tuple[str, str, str]) -> None:
    """One of OUR fugues read as `journey`, `entries` and `moves` read Bach's: the key areas by the corpus's own
    detector over our notes (`note_movement.areas`), the subject entries by the same matcher off our subject *cut*,
    and the cadences the PLAN stamped (`note_plan`; Bach's are `tCadence`'s detector's, a different ruler)."""
    rows = note_movement.read_rows(note)
    bars: int = rows[-1].bar
    s = Section("ours", 0, 1, bars, "FUGUE", 0, parse_key(key=home), parse_key(key=home))
    areas: list[Area] = [Area(a.bar_lo, a.bar_hi, a.bar_hi - a.bar_lo + 1, *parse_key(key=a.key), a.method,
                              a.confidence) for a in note_movement.areas(rows, home=(*s.home, home))]
    stations: list[Station] = _stations(areas)
    grid, sounding, ppq = note_source(note)
    top, bottom = _lines(sounding)
    lines = Lines(grid, ppq, top, bottom)
    found: list[SubjectEntry] = _entries(s, lines, cut)
    plan = note_plan.read_plan(trace)
    last: int = max(c.bar for c in plan.cadences)
    cads: list[Cadence] = [Cadence(c.bar, c.kind, *_plan_key(c.key), c.bar == last) for c in plan.cadences]
    print(f"## {note.name} ({bars} bars), home {_spell(*s.home, s.home)}; plan journey "
          + " ".join(f"{_roman(*_plan_key(k), s.home)}@{b}" for k, b in plan.journey))
    print("areas: " + ", ".join(f"{_roman(a.pc, a.mode, s.home)} b{a.lo}-{a.hi}" for a in areas))
    print("stations: " + " -> ".join(_station_text(st, s) for st in stations))
    print(f"entries ({len(found)}): " + ", ".join(
        f"b{e.bar} {e.line} +{e.trans} {_form(e, areas, s.home)[0]}" for e in found))
    print("| arrival | move | what stands there |")
    print("|---|---|---|")
    for a in _arrivals(s, stations, cads, found, lines):
        print(_arrival_text(a, s))
    print(_return_text(s, stations, cads, found, lines))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", choices=("journey", "fugues", "entries", "moves", "summary", "ours"))
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--note", type=Path, help="ours: one of OUR fugues' 4/4 .note")
    parser.add_argument("--trace", type=Path, help="ours: its .trace (the plan's cadences and journey)")
    parser.add_argument("--home", help="ours: its key, e.g. 'G minor'")
    parser.add_argument("--subject", nargs=3, metavar=("LINE", "START", "END"), help="ours: the subject cut")
    args = parser.parse_args()
    if args.report == "ours":
        assert args.note and args.trace and args.home and args.subject, "ours needs --note, --trace, --home, --subject"
        ours(args.note, args.trace, args.home, (args.subject[0], args.subject[1], args.subject[2]))
        return
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    {"journey": journey, "fugues": fugues, "entries": entries, "moves": moves, "summary": summary}[args.report](db)


if __name__ == "__main__":
    main()

