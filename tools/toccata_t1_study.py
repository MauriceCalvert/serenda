# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""T1's study: the toccata's free line, its landing, and its chords (docs/Tier3_Design/toccata.md S6a, S6b).

    .venv\\Scripts\\python.exe tools\\toccata_t1_study.py passages|line|chords|adagio [--db <canonical.db>]

`passages` lists every FREE-LINE passage of the slice: a maximal run of bars, inside one metre segment,
in which one line runs alone -- at least `_RUN_ONSETS` onsets in the bar, and at least `_ALONE_SHARE` of
the bar's `tSlice` slices sounding a single note. That is the operational reading of S2.1's FREE, and
it reproduces the hand cut 915/1 bars 1-3 (every onset in one actuator, largest sonority 1).

`line` measures each passage of at least `_LINE_MIN_BARS` bars with the solo-cello study's OWN figure
measurement (`mine_cello_prelude_figures.measure_section`, the passage engine's study), imported, never
copied: the cello prelude is the other "one line carrying its own harmony", and that study already
reads the merged surface as one instrument. It prints a summary of its figure unit, modal engine class,
scale runs, 32nd runs, oscillations and sequences, then what it alone adds: the compass, where the apex
and nadir fall, and the LANDING, meaning the event after the passage, whether it is a struck chord, and
whether the line's last note belongs to it.

`adagio` reads each S2.2 Adagio's opening: the hand-over into it, its first struck chord, its first
`_OPENING_BARS` bars (onsets, struck chords, tHarmony spans) and its first suspension (tNoteRole).

`chords` reads every STRUCK CHORD (one onset of the merged surface striking at least `_CHORD_MIN` notes)
inside S2.2's sections (`toccata_measure.SECTIONS`), per section kind: size, span, doubling (and which
member of the `tHarmony` chord is doubled), the TWO-HAND SPLIT (an inference: the split point that
minimises the wider hand's span; `tActuator` is MIDI order, not a hand), and the motion between
successive chords: parallel perfects between members paired by position, outer voices apart.

The slice: the manualiter toccatas BWV 910-916, every preferred movement; for `passages` and `line`
also the fantasias 903, 904 and 906 and the organ toccatas 538, 540, 564, 565 and 566, movement 1.
The organ is a comparator only (S7 ruling 1), and a free line there may be a pedal solo. Read it
against the corpus fixed on 2026-10-06 (S8), which is the default `--db`'s once the main checkout is
rebuilt. Exit code 0 always: a measurement.
"""

import argparse
import math
import sqlite3
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_reader import pitch_name
from main_corpus import CANONICAL_DB
from mine_cello_prelude_figures import Event, Section, load_sections, measure_section
from toccata_measure import SECTIONS

_DB: Path = CANONICAL_DB             # the main checkout's, from any worktree (tools/main_corpus.py)
_TOCCATAS: tuple[str, ...] = ("910", "911", "912", "913", "914", "915", "916")
_FANTASIAS: tuple[str, ...] = ("903", "904", "906")
_ORGAN: tuple[str, ...] = ("538", "540", "564", "565", "566")
_RUN_ONSETS: int = 8           # a bar's line is RUNNING at this many onsets
_ALONE_SHARE: float = 0.9      # ... and ALONE when this share of its slices sound one note
_LINE_MIN_BARS: int = 2        # `line` measures passages this long
_CHORD_MIN: int = 3            # an onset striking this many notes is a chord
_OCTAVE: int = 12
_PERFECT: frozenset[int] = frozenset({0, 7})
_MEMBER: dict[int, str] = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth", 8: "fifth",
                           10: "seventh", 11: "seventh"}
_LETTER_PC: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_MOVEMENTS_SQL: str = ("SELECT ID, catalog_number, ordinal, key, actuators FROM vMovement WHERE catalog_number = ? "
                       "ORDER BY ordinal")
# A passage inside one of these S2.2 kinds is a fugue subject stated alone, not a free line.
_SUBJECT_KINDS: frozenset[str] = frozenset({"FUGUE", "IMIT"})
_SLICES_SQL: str = "SELECT offset, n_sounding FROM tSlice WHERE movement = ? ORDER BY offset"
_HARMONY_SQL: str = "SELECT onset, span, root_pc FROM tHarmony WHERE movement = ? ORDER BY onset"


def _movements(db: sqlite3.Connection, numbers: tuple[str, ...], *, first_only: bool) -> list[tuple]:
    rows = [r for n in numbers for r in db.execute(_MOVEMENTS_SQL, (n,))]
    return [r for r in rows if not first_only or r[2] == 1]


def _tonic(key: str | None) -> int | None:
    if not key or key[0] not in _LETTER_PC:
        return None
    accidental: str = key[1:2]
    shift: int = 1 if accidental in (chr(0x266F), "#") else -1 if accidental in (chr(0x266D), "b") else 0
    return (_LETTER_PC[key[0]] + shift) % _OCTAVE


def _bar_of(section: Section, offset: Fraction) -> int:
    return section.bar_lo + int((offset - section.start) // section.bar_len)


def _alone_bars(db: sqlite3.Connection, mid: int, section: Section) -> list[int]:
    sizes: dict[int, list[int]] = defaultdict(list)
    for offset, n in db.execute(_SLICES_SQL, (mid,)):
        at = Fraction(offset).limit_denominator(1 << 12)
        if section.start <= at < section.bar_start(section.bar_hi + 1):
            sizes[_bar_of(section, at)].append(int(n))
    onsets = Counter(e.bar for e in section.events)
    return [b for b in range(section.bar_lo, section.bar_hi + 1)
            if onsets[b] >= _RUN_ONSETS and sizes[b]
            and sum(1 for n in sizes[b] if n == 1) >= _ALONE_SHARE * len(sizes[b])]


def _runs(bars: list[int]) -> list[tuple[int, int]]:
    out: list[list[int]] = []
    for b in bars:
        if out and out[-1][1] + 1 == b:
            out[-1][1] = b
            continue
        out.append([b, b])
    return [(lo, hi) for lo, hi in out]


def _kind(number: str, ordinal: int, lo: int, hi: int) -> str:
    """The S2.2 section kind holding the passage; 'comparator' outside the toccatas."""
    kinds = {k for b, o, s_lo, s_hi, k in SECTIONS if b == number and o == ordinal and s_lo <= lo and hi <= s_hi}
    assert len(kinds) <= 1, f"{number}/{ordinal} b{lo}-{hi} sits in several S2.2 sections {kinds}"
    return next(iter(kinds), "comparator" if number not in _TOCCATAS else "uncut")


def passages(db: sqlite3.Connection) -> list[tuple]:
    """(label, kind, organ, movement id, home key, section, bar_lo, bar_hi) for every free-line passage.

    A SINGLE-ACTUATOR file is skipped: every duration in it is cut to the next onset, so nothing ever
    overlaps and `tSlice` reads a chord stream as one line (903/1 read alone for 52 bars)."""
    found: list[tuple] = []
    for numbers, first_only, organ in ((_TOCCATAS, False, False), (_FANTASIAS, True, False), (_ORGAN, True, True)):
        for mid, number, ordinal, key, actuators in _movements(db, numbers, first_only=first_only):
            if int(actuators) < 2:
                print(f"skipped {number}/{ordinal}: one actuator, so a line and a texture cannot be told apart")
                continue
            _grid, sections = load_sections(db, mid)
            for section in sections:
                for lo, hi in _runs(_alone_bars(db, mid, section)):
                    found.append((f"{number}/{ordinal}", _kind(number, ordinal, lo, hi), organ, mid, key,
                                  section, lo, hi))
    return found


def _cut(section: Section, lo: int, hi: int) -> Section:
    return replace(section, bar_lo=lo, bar_hi=hi, start=section.bar_start(lo),
                   events=tuple(e for e in section.events if lo <= e.bar <= hi))


def _landing(sections: tuple[Section, ...], cut: Section) -> str:
    after: list[Event] = [e for s in sections for e in s.events if e.onset > cut.events[-1].onset]
    if not after:
        return "the movement ends"
    nxt: Event = after[0]
    last: int = cut.events[-1].top
    kind: str = f"chord of {len(nxt.pitches)}" if len(nxt.pitches) >= _CHORD_MIN else f"{len(nxt.pitches)} note(s)"
    member: str = "in it" if last % _OCTAVE in {p % _OCTAVE for p in nxt.pitches} else "not in it"
    return (f"b{nxt.bar} {kind} [{' '.join(pitch_name(p) for p in nxt.pitches)}]; "
            f"line's last {pitch_name(last)} {member}")


def line(db: sqlite3.Connection) -> None:
    for label, kind, organ, mid, key, section, lo, hi in passages(db):
        if hi - lo + 1 < _LINE_MIN_BARS or kind in _SUBJECT_KINDS:
            continue
        grid, sections = load_sections(db, mid)
        cut: Section = _cut(section, lo, hi)
        doc = measure_section(db, label.split("/")[0], mid, grid, cut)
        fig, rhythm = doc["figures"], doc["rhythm"]
        tops: list[int] = [e.top for e in cut.events]
        apex: float = (tops.index(max(tops)) + 1) / len(tops)
        nadir: float = (tops.index(min(tops)) + 1) / len(tops)
        scales = rhythm["scale_runs"]
        print(f"{label} {kind}{' ORGAN' if organ else ''} b{lo}-{hi} {doc['metre']} home={key}: "
              f"currency {doc['currency']}, unit {doc['unit']['currency_notes']} notes, "
              f"modal class {fig['modal_class']} {fig['modal_class_share']}, families {fig['bar_family_shares']}")
        print(f"     compass {pitch_name(min(tops))}-{pitch_name(max(tops))} ({max(tops) - min(tops)}st), "
              f"apex at {apex:.2f} nadir at {nadir:.2f} of the line; scale runs {len(scales)} "
              f"({Counter(s['direction'] for s in scales)}, notes {[s['notes'] for s in scales]}); "
              f"32nd runs {Counter(r['kind'] for r in rhythm['fast_runs'])}; "
              f"oscillations {len(rhythm['step_oscillations'])}; "
              f"sequences {Counter(q['tier'] for q in doc['sequences'])}")
        print(f"     lands: {_landing(sections, cut)}")


def _harmony_root(rows: list[tuple[float, float, int]], at: Fraction) -> int | None:
    for onset, span, root in rows:
        if onset <= at < onset + span:
            return root
    return None


def _hand_split(pitches: tuple[int, ...]) -> tuple[int, int]:
    """(wider hand's span, larger hand's note count) at the split minimising the wider span."""
    best = min(range(1, len(pitches)), key=lambda k: max(pitches[k - 1] - pitches[0], pitches[-1] - pitches[k]))
    return (max(pitches[best - 1] - pitches[0], pitches[-1] - pitches[best]), max(best, len(pitches) - best))


def _parallels(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[bool, bool]:
    """(any member pair, the outer pair) moving in parallel perfects, members paired by position."""
    pairs = [(i, j) for i in range(len(a)) for j in range(i + 1, len(a))]
    hits = {(i, j) for i, j in pairs
            if (a[j] - a[i]) % _OCTAVE in _PERFECT and (b[j] - b[i]) % _OCTAVE == (a[j] - a[i]) % _OCTAVE
            and b[i] != a[i] and (b[i] - a[i]) * (b[j] - a[j]) > 0}
    return bool(hits), (0, len(a) - 1) in hits


def chords(db: sqlite3.Connection) -> None:
    stats: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        mid, key = db.execute("SELECT ID, key FROM vMovement WHERE catalog_number = ? AND ordinal = ?",
                              (bwv, ordinal)).fetchone()
        harmony = [(float(o), float(s), int(r)) for o, s, r in db.execute(_HARMONY_SQL, (mid,)) if r is not None]
        _grid, sections = load_sections(db, mid)
        events = [e for s in sections for e in s.events if lo <= e.bar <= hi]
        struck = [e for e in events if len(e.pitches) >= _CHORD_MIN]
        s = stats[kind]
        s["onsets"].append(len(events))
        for e in struck:
            s["size"].append(len(e.pitches))
            s["span"].append(e.pitches[-1] - e.pitches[0])
            hand_span, hand_notes = _hand_split(e.pitches)
            s["hand_span"].append(hand_span)
            s["hand_notes"].append(hand_notes)
            pcs = Counter(p % _OCTAVE for p in e.pitches)
            s["doubled"].append(len(pcs) < len(e.pitches))
            root = _harmony_root(harmony, e.onset)
            for pc, n in pcs.items():
                if n > 1:
                    s["member"].append(_MEMBER.get((pc - root) % _OCTAVE, "other") if root is not None else "unread")
        for x, y in zip(events, events[1:]):
            if len(x.pitches) >= _CHORD_MIN and len(y.pitches) == len(x.pitches):
                s["moves"].append(_parallels(x.pitches, y.pitches))
    for kind, s in stats.items():
        n = len(s["size"])
        if not n:
            print(f"{kind:8s} struck chords 0 of {sum(s['onsets'])} onsets")
            continue
        moves = s["moves"]
        spans, hands = sorted(s["span"]), sorted(s["hand_span"])
        print(f"{kind:8s} struck chords {n} of {sum(s['onsets'])} onsets ({n / sum(s['onsets']):.2f}); "
              f"sizes {dict(sorted(Counter(s['size']).items()))}")
        print(f"         span median {spans[n // 2]}st max {spans[-1]}st; two-hand split: wider hand median "
              f"{hands[n // 2]}st max {hands[-1]}st, notes in the fuller hand {dict(sorted(Counter(s['hand_notes']).items()))}")
        print(f"         doubled {sum(s['doubled']) / n:.2f}; doubled member {dict(Counter(s['member']).most_common())}")
        if moves:
            print(f"         chord-to-chord moves (equal size) {len(moves)}: any parallel perfect "
                  f"{sum(a for a, _o in moves) / len(moves):.2f}, outer-voice parallel perfect "
                  f"{sum(o for _a, o in moves) / len(moves):.2f}")


_OPENING_BARS: int = 4          # `adagio` reads each Adagio's first bars
_ROLE_SQL: str = ("SELECT bar, beat, role FROM vNoteRole WHERE movement = ? AND bar BETWEEN ? AND ? "
                  "AND role IN ('suspension', 'appoggiatura') ORDER BY bar, beat")
_SPANS_SQL: str = "SELECT onset, root_pc, function FROM tHarmony WHERE movement = ? ORDER BY onset"
_DEGREE: tuple[str, ...] = ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7")


def _movement_events(db: sqlite3.Connection, bwv: str, ordinal: int) -> tuple[int, str, list[Event], tuple[Section, ...]]:
    mid, key = db.execute("SELECT ID, key FROM vMovement WHERE catalog_number = ? AND ordinal = ?",
                          (bwv, ordinal)).fetchone()
    _grid, sections = load_sections(db, mid)
    return mid, key, [e for s in sections for e in s.events], sections


def _beat_label(sections: tuple[Section, ...], e: Event) -> str:
    section = next(s for s in sections if s.bar_lo <= e.bar <= s.bar_hi)
    return f"b{e.bar}+{e.onset - section.bar_start(e.bar)}"


def adagio(db: sqlite3.Connection) -> None:
    """Each Adagio's opening: the hand-over into it, its first chord, its first bars, its first suspension."""
    previous_kind = {(b, o, hi + 1): k for b, o, _lo, hi, k in SECTIONS}
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        if kind != "ADAGIO":
            continue
        mid, key, events, sections = _movement_events(db, bwv, ordinal)
        tonic = _tonic(key)
        before = [e for e in events if e.bar < lo]
        before_kind = previous_kind.get((bwv, ordinal, lo), "the previous movement")
        if not before:
            _pmid, _pkey, before, _ps = _movement_events(db, bwv, ordinal - 1)
        inside = [e for e in events if lo <= e.bar <= hi]
        first, last = inside[0], before[-1]
        nearest = min(first.pitches, key=lambda p: abs(p - last.top))
        print(f"{bwv}/{ordinal} ADAGIO b{lo}-{hi} after {before_kind}: {pitch_name(last.top)} -> "
              f"[{' '.join(pitch_name(p) for p in first.pitches)}] at {_beat_label(sections, first)}, "
              f"nearest {pitch_name(nearest)} ({nearest - last.top:+d}st, "
              f"{'the bass' if nearest == first.pitches[0] else 'the top' if nearest == first.pitches[-1] else 'inner'})")
        chord = next((e for e in inside if len(e.pitches) >= _CHORD_MIN), None)
        if chord is not None:
            print(f"     first struck chord {_beat_label(sections, chord)}: [{' '.join(pitch_name(p) for p in chord.pitches)}]"
                  f", bass degree {_DEGREE[(chord.pitches[0] - tonic) % _OCTAVE] if tonic is not None else '?'}")
        spans = [(Fraction(o).limit_denominator(1 << 12), r, f) for o, r, f in db.execute(_SPANS_SQL, (mid,))]
        window_hi = min(hi, lo + _OPENING_BARS - 1)
        start, stop = inside[0].onset, next((e.onset for e in events if e.bar > window_hi), inside[-1].onset)
        harmony = [f"{f}:{_DEGREE[(r - tonic) % _OCTAVE] if r is not None and tonic is not None else '?'}"
                   for o, r, f in spans if start <= o < stop]
        print(f"     harmony, first {window_hi - lo + 1} bars ({len(harmony)} spans): {' '.join(harmony)}")
        for b in range(lo, window_hi + 1):
            bar_events = [e for e in inside if e.bar == b]
            struck = [len(e.pitches) for e in bar_events if len(e.pitches) >= _CHORD_MIN]
            print(f"     b{b}: onsets {len(bar_events)}, struck chords {len(struck)} {struck}")
        roles = db.execute(_ROLE_SQL, (mid, lo, hi)).fetchall()
        first_sus = next(((b, beat) for b, beat, r in roles if r == "suspension"), None)
        counts = Counter(r for b, _beat, r in roles if b <= window_hi)
        print(f"     first suspension: {f'b{first_sus[0]} beat {first_sus[1]}' if first_sus else 'none'}; "
              f"in the first bars: {dict(counts)}")


# The three Adagio openings that follow a FREE line (S6b): (BWV, movement, first bar).
_AFTER_FREE: tuple[tuple[str, int, int], ...] = (("911", 1, 5), ("910", 1, 19), ("915", 1, 4))
_GRAIN: Fraction = Fraction(1, 32)  # `support` samples the sounding stack every 32nd
_STEP: int = 2                      # an inner part's move of at most this many semitones is a step
_NOTES_SQL: str = ("SELECT n.actuator_ordinal, n.Offset, n.release_tick - n.onset_tick, n.midiNote, f.ppq "
                   "FROM vNoteStrict n JOIN tMovement m ON m.ID = n.movement JOIN tFile f ON f.ID = m.file "
                   "WHERE n.movement = ? AND n.bar BETWEEN ? AND ? AND n.junk_reason IS NULL ORDER BY n.onset_tick")
# One sounding note of a texture: (onset, release, pitch, part), times in whole notes from the window's start.
Sounding = tuple[Fraction, Fraction, int, int]


def _support_profile(label: str, notes: list[Sounding], *, bar: Fraction, bars: int) -> None:
    """The texture under the top line: how many notes sound, how many INNER notes (strictly between the lowest and
    the highest), how often the parts below the top attack, how the inner parts move, and the gap from the top to
    the next note down."""
    samples: list[list[int]] = []
    t: Fraction = Fraction(0)
    while t < bars * bar:
        samples.append(sorted({p for on, off, p, _a in notes if on <= t < off}))
        t += _GRAIN
    counts: Counter = Counter(min(max(len(s) - 2, 0), 3) for s in samples if s)
    total: int = sum(counts.values())
    gaps: list[int] = sorted(s[-1] - s[-2] for s in samples if len(s) >= 2)
    below: list[Sounding] = [n for n in notes if any(m[0] <= n[0] < m[1] and m[2] > n[2] for m in notes)]
    inner: list[Sounding] = [n for n in below if any(m[0] <= n[0] < m[1] and m[2] < n[2] for m in notes)]
    moves: Counter = Counter()
    for part in {n[3] for n in inner}:
        line: list[int] = [n[2] for n in sorted(inner, key=lambda n: n[0]) if n[3] == part]
        moves.update("held" if a == b else "step" if abs(a - b) <= _STEP else "leap" for a, b in zip(line, line[1:]))
    lengths: list[Fraction] = sorted(n[1] - n[0] for n in inner)
    print(f"{label}: sounding {sum(len(s) for s in samples) / max(len(samples), 1):.2f} notes on average; "
          f"inner notes 0/1/2/3+ for {' / '.join(f'{counts[k] / total:.2f}' for k in range(4))} of the time; "
          f"below-top attacks {len(below) / bars:.1f} a bar (inner {len(inner) / bars:.1f}); "
          f"inner moves {dict(moves)}, median inner length {lengths[len(lengths) // 2] if lengths else '-'}; "
          f"top-to-next gap median {gaps[len(gaps) // 2] if gaps else '-'} (range {gaps[0] if gaps else '-'}-"
          f"{gaps[-1] if gaps else '-'})")


def opening_notes(db: sqlite3.Connection, mid: int, first: int, last: int) -> list[Sounding]:
    """The sounding notes of bars *first*..*last* of movement *mid*, times from the first note (onset to MIDI gate)."""
    rows = db.execute(_NOTES_SQL, (mid, first, last)).fetchall()
    origin: Fraction = Fraction(rows[0][1]).limit_denominator(1 << 12)
    out: list[Sounding] = []
    for actuator, offset, gate, pitch, ppq in rows:
        on: Fraction = Fraction(offset).limit_denominator(1 << 12) - origin
        out.append((on, on + Fraction(gate, 4 * ppq), pitch, actuator))
    return out


def inner_value(notes: list[Sounding]) -> Fraction:
    """The INNER parts' note value: the median length of the notes attacked strictly between a lower and a higher
    sounding note, as the power of two nearest it in log (toccata.md S6e.4 item 4)."""
    inner: list[Fraction] = sorted(n[1] - n[0] for n in notes
                                   if any(m[0] <= n[0] < m[1] and m[2] > n[2] for m in notes)
                                   and any(m[0] <= n[0] < m[1] and m[2] < n[2] for m in notes))
    assert inner, "the opening sounds no inner note: it has no support with inner parts to measure"
    median: Fraction = inner[len(inner) // 2]
    return min((Fraction(1, 2 ** k) for k in range(6)), key=lambda v: abs(math.log2(v / median)))


def runner_arch(notes: list[Sounding], *, beat: Fraction, beats: int) -> tuple[float, float]:
    """The top line's ARCH, read at every beat where at least two notes sound (a lone bass is no top line): where its
    apex falls (share of the span, the first on a tie) and where its first note sits in its compass (0 at its lowest,
    1 at its apex) -- the runner's planned contour (toccata.md S6e.4 item 5)."""
    tops: list[tuple[int, int]] = []
    for i in range(beats):
        sounding: list[int] = [n[2] for n in notes if n[0] <= i * beat < n[1]]
        if len(sounding) >= 2:
            tops.append((i, max(sounding)))
    assert len(tops) >= 2, "the opening's top line sounds over a support at fewer than two beats"
    apex_beat, apex = max(tops, key=lambda t: (t[1], -t[0]))
    low: int = min(p for _i, p in tops)
    return apex_beat / beats, (tops[0][1] - low) / (apex - low) if apex > low else 0.0


def support(db: sqlite3.Connection | None, *, note: Path | None, bars: tuple[int, int] | None) -> None:
    """The three Adagio openings after a free line (`_AFTER_FREE`), their first `_OPENING_BARS` bars, measured by
    `_support_profile`; with --note, the same measure of a composed piece's bars (--bars lo-hi)."""
    if note is not None:
        assert bars is not None, "--note needs --bars lo-hi, the composed piece's support bars"
        rows = [line.split(",") for line in note.read_text(encoding="utf-8").splitlines()[1:] if line]
        lo, hi = bars
        start: Fraction = Fraction(lo - 1)  # a .note offset is in whole notes, and the composed piece is in 4/4
        picked = [r for r in rows if lo <= int(r[4]) <= hi]
        notes: list[Sounding] = [(Fraction(r[0]) - start, Fraction(r[0]) + Fraction(r[2]) - start, int(r[1]),
                                  int(r[3])) for r in picked]
        _support_profile(f"{note.name} b{lo}-{hi}", notes, bar=Fraction(1), bars=hi - lo + 1)
        return
    for bwv, ordinal, first in _AFTER_FREE:
        mid, num, den = db.execute("SELECT ID, time_num, time_den FROM vMovement WHERE catalog_number = ? AND "
                                   "ordinal = ?", (bwv, ordinal)).fetchone()
        last: int = first + _OPENING_BARS - 1
        notes = opening_notes(db, mid, first, last)
        _support_profile(f"{bwv}/{ordinal} b{first}-{last} ({num}/{den})", notes, bar=Fraction(num, den),
                         bars=_OPENING_BARS)
        apex_at, start_height = runner_arch(notes, beat=Fraction(1, den), beats=num * _OPENING_BARS)
        print(f"     inner value {inner_value(notes)}; the top line's apex at {apex_at:.2f} of the span, its first "
              f"note at {start_height:.2f} of its compass")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", choices=("passages", "line", "chords", "adagio", "support"))
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--note", type=Path, default=None, help="support: a composed .note to measure instead")
    parser.add_argument("--bars", type=str, default=None, help="support --note: the bars to read, lo-hi")
    args = parser.parse_args()
    if args.report == "support" and args.note is not None:
        lo, hi = (int(b) for b in args.bars.split("-"))
        support(None, note=args.note, bars=(lo, hi))
        return
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    if args.report == "support":
        support(db, note=None, bars=None)
        return
    if args.report == "passages":
        for label, kind, organ, _mid, _key, section, lo, hi in passages(db):
            print(f"{label} {kind}{' ORGAN' if organ else ''} b{lo}-{hi} ({hi - lo + 1} bar(s), {section.num}/{section.den})")
        return
    {"line": line, "chords": chords, "adagio": adagio}[args.report](db)


if __name__ == "__main__":
    main()
