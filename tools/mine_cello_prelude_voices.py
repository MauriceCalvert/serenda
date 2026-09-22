# lawcheck: M008 measurement tool, one function per statistic
r"""Assign every NOTE of Bach's solo-cello preludes to a register STRAND, and report how sure the rule is (M4).

    .venv\Scripts\python.exe tools\mine_cello_prelude_voices.py --db D:\projects\serenda\corpus\canonical.db

`docs/Tier3_Design/cello_prelude.md` S18.5 asks for this and S18.9 says what it must not be. Writes
`data/mined/cello_preludes/voices.yaml`. Exit code 0: a measurement, not a gate.

WHY THE PREVIOUS ATTEMPT WAS WITHDRAWN, AND WHAT THAT FORCES HERE. `tools/probe_cello_prelude_voices.py`
assigned notes so as to MINIMISE the total melodic motion of the parts, then reported that the parts moved
conjunctly. The objective WAS the reported quantity, so the report said nothing; and because the rule never
looked at register it put BWV 1009 bar 1's descending scale in one part and the three low notes in the
other, and labelled BWV 1007 bar 4's actual bass G2 "inner". **A measurement whose objective is the
quantity it reports measures nothing.** So:

THE RULE IS REGISTER AND NOTHING ELSE. Inside each window the struck tones are sorted by pitch and cut into
`k` CONTIGUOUS groups, the cut chosen to minimise the total squared deviation from each group's own mean
(exact 1-D k-means; the optimum of a 1-D k-means is contiguous, and a window holds few enough notes to
enumerate every cut, so there is no initialisation, no tolerance and no iteration to tune). Strand `i` is
the `i`-th lowest group. ACROSS windows a strand is identified by that register ORDER and by nothing else
-- no nearest-continuation, no reach limit, no retirement window, none of the invented numbers that would
decide the answer by themselves. The only free parameter is `k`, and every part is reported at k = 2, 3
and 4 with none of them chosen.

WHAT IS THEREFORE A FINDING RATHER THAN A RESTATEMENT. Step and leap shares, median move, contour, span,
how often a strand rests, how far its register drifts window to window, the order the strands are visited
in, and what the middle strand does with the chord -- none of these is constrained by the objective, so
each is an output. That is the shape of argument S18.9 demanded, and it is the same shape as the strands
mine's own seventh-resolution proof, whose control isolates register and which already shows the
window-level strands resolving like voices.

WHAT THE RULE CANNOT DO, REPORTED RATHER THAN HIDDEN.
  * A window holding fewer notes than `k` cannot say which strand rests: register inside one window is all
    the rule reads. Such a window is UNDECIDED, its notes are counted and excluded from the lines, and the
    count is published.
  * A window whose notes are evenly spread -- a scale -- has no register structure to find, and its cut is
    near-tied. Both are published: the share of windows whose optimal cut is NOT unique, and the per-note
    MARGIN (how many semitones closer a note sits to its own group's mean than to the nearest other).
  * The NULL is a GLOBAL shuffle of the part's pitches. A within-bar shuffle preserves the bar's pitch
    multiset and therefore its register bands, which is exactly what this measures -- it cannot test them
    (the first null of S18.6 made that mistake and is recorded there).

INPUTS. Every note, window and chord comes from `tools/mine_cello_prelude_strands.py` (A007: one reader,
never a second derivation of the note stream) -- its `_tones`, `_parts`, `_chord_windows`,
`_figure_windows` and `_strands`, and its hand-read passages as this tool's own validation: the pitch a
human read as the window's bass must land in the LOWEST strand and the one read as its top in the highest.
"""
from __future__ import annotations

import argparse
import bisect
import random
import sqlite3
import statistics
import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import pitch_name
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from theory.melodic_motion import COARSE_CLASSES, coarse_class, motion_class

from mine_cello_prelude_strands import (  # the one reader (A007)
    _CATALOG, _CELLO, _COMPARATOR, _OUT_DIR, _OUT_OF_FAMILY, _PASSAGES, _ROUND, _SELECT_SQL,
    Part, Strand, Tone, Window,
    _chord_windows, _figure_windows, _function, _harmony_doc, _no_adjacent_repeat, _parts, _select,
    _strands, _tones)

_OUT_YAML: str = "voices.yaml"
# Every part is reported at each strand count; the measurement chooses none of them.
_KS: tuple[int, ...] = (2, 3, 4)
# The margins a note's assignment is reported at, in semitones: 0 is a tie, 2 is a whole tone of slack.
_MARGIN_CUTS: tuple[int, ...] = (0, 1, 2)
_NULL_SEED: int = 20260920
_TIE: float = 1e-9                 # two cuts whose cost differs by less than this are the same cut


@dataclass(frozen=True)
class Voiced:
    """One window's notes assigned to register strands. `groups[i]` is strand `i`'s tones in onset order,
    lowest strand first; `undecided` marks a window with fewer notes than strands, where register inside
    one window cannot say which strand is resting."""
    strand:    Strand
    groups:    tuple[tuple[Tone, ...], ...]
    means:     tuple[float, ...]
    unique:    bool
    undecided: bool

    @property
    def tones(self) -> tuple[Tone, ...]:
        return self.strand.struck

    def margin(self, tone: Tone) -> float:
        """How many semitones closer the tone sits to its own strand's mean than to the nearest other."""
        mine = next(i for i, g in enumerate(self.groups) if tone in g)
        others = [abs(tone.midi - m) for i, m in enumerate(self.means) if i != mine and self.groups[i]]
        return min(others) - abs(tone.midi - self.means[mine]) if others else 0.0


# ----------------------------------------------------------------------------------------------
# The rule
# ----------------------------------------------------------------------------------------------

def cuts(count: int, k: int) -> list[tuple[int, ...]]:
    """Every way to cut `count` sorted pitches into `k` contiguous non-empty groups, as split indices."""
    return [tuple(c) for c in combinations(range(1, count), k - 1)]


def cost(pitches: list[int], split: tuple[int, ...]) -> float:
    """The total squared deviation from each group's own mean -- what the cut minimises, and all it does."""
    edges = (0,) + split + (len(pitches),)
    total = 0.0
    for lo, hi in zip(edges, edges[1:]):
        group = pitches[lo:hi]
        mean = sum(group) / len(group)
        total += sum((p - mean) ** 2 for p in group)
    return total


def assign(strand: Strand, k: int) -> Voiced:
    """One window's tones cut into `k` register strands, with whether that cut is the only best one."""
    order = sorted(strand.struck, key=lambda t: t.midi)
    pitches = [t.midi for t in order]
    if len(order) < k:
        return Voiced(strand=strand, groups=((),) * k, means=(0.0,) * k,
                      unique=True, undecided=True)
    options = cuts(len(order), k)
    scored = [(cost(pitches, split), split) for split in options]
    best = min(c for c, _split in scored)
    split = next(s for c, s in scored if c <= best + _TIE)
    edges = (0,) + split + (len(order),)
    groups = tuple(tuple(sorted(order[lo:hi], key=lambda t: (t.onset, t.midi)))
                   for lo, hi in zip(edges, edges[1:]))
    return Voiced(strand=strand, groups=groups,
                  means=tuple(sum(t.midi for t in g) / len(g) for g in groups),
                  unique=sum(1 for c, _s in scored if c <= best + _TIE) == 1, undecided=False)


def voiced_windows(strands: list[Strand], k: int) -> list[Voiced]:
    return [assign(s, k) for s in strands if s.struck]


# ----------------------------------------------------------------------------------------------
# The statistics -- every one of them measured AFTER the assignment
# ----------------------------------------------------------------------------------------------

def stat_coverage(voiced: list[Voiced], k: int) -> dict:
    """How much of the surface the rule placed, and how much it declined to."""
    notes = sum(len(v.tones) for v in voiced)
    undecided = sum(len(v.tones) for v in voiced if v.undecided)
    return {"windows": len(voiced), "notes": notes,
            "undecided_windows": sum(1 for v in voiced if v.undecided), "undecided_notes": undecided,
            "assigned_notes": notes - undecided,
            "assigned_share": _share(notes - undecided, notes),
            "notes_per_strand": [sum(len(v.groups[i]) for v in voiced if not v.undecided)
                                 for i in range(k)]}


def stat_ambiguity(voiced: list[Voiced]) -> dict:
    """THE RULE'S OWN UNCERTAINTY. A cut that is not unique, and a note that sits as near the next strand's
    mean as its own, are both the rule saying it cannot tell -- published rather than resolved."""
    decided = [v for v in voiced if not v.undecided]
    margins = [v.margin(t) for v in decided for t in v.tones]
    return {"windows": len(decided),
            "windows_whose_cut_is_not_unique": sum(1 for v in decided if not v.unique),
            "not_unique_share": _share(sum(1 for v in decided if not v.unique), len(decided)),
            "notes": len(margins),
            "margin_median_semitones": round(statistics.median(margins), _ROUND) if margins else None,
            "margin_at_most": {str(cut): _share(sum(1 for m in margins if m <= cut), len(margins))
                               for cut in _MARGIN_CUTS}}


def stat_bands(voiced: list[Voiced], k: int) -> list[dict]:
    """The GAP between one strand's highest note and the next strand's lowest, inside a window. A real
    register band shows a gap; a scale cut into strands shows one semitone, which is the rule saying the
    structure is not there."""
    out = []
    for i in range(k - 1):
        gaps = [min(t.midi for t in v.groups[i + 1]) - max(t.midi for t in v.groups[i])
                for v in voiced if not v.undecided and v.groups[i] and v.groups[i + 1]]
        out.append({"pair": f"{i}-{i + 1}", "windows": len(gaps),
                    "median_gap_semitones": statistics.median(gaps) if gaps else None,
                    "gap_at_most_2_share": _share(sum(1 for g in gaps if g <= 2), len(gaps))})
    return out


def stat_lines(part: Part, voiced: list[Voiced], k: int) -> list[dict]:
    """EACH STRAND AS A LINE -- the finding, not the objective. Its notes, span, register drift, how often
    it rests, and how it moves from one of its own notes to the next."""
    decided = [v for v in voiced if not v.undecided]
    out = []
    for i in range(k):
        notes = [t for v in decided for t in v.groups[i]]
        if not notes:
            out.append({"strand": i, "notes": 0})
            continue
        line = sorted(notes, key=lambda t: (t.onset, t.midi))
        moves = [b.midi - a.midi for a, b in zip(line, line[1:])]
        present = [v for v in decided if v.groups[i]]
        drift = [abs(_mean(b.groups[i]) - _mean(a.groups[i]))
                 for a, b in zip(present, present[1:])]
        out.append({
            "strand": i, "notes": len(line), "notes_per_bar": _round(len(line) / part.bars),
            "span": [pitch_name(min(t.midi for t in line)), pitch_name(max(t.midi for t in line))],
            "span_semitones": max(t.midi for t in line) - min(t.midi for t in line),
            "mean_pitch": _round(sum(t.midi for t in line) / len(line)),
            "silent_window_share": _share(len(decided) - len(present), len(decided)),
            "motion": _motion(moves),
            "register_drift_median_semitones": _round(statistics.median(drift)) if drift else None})
    return out


def _motion(moves: list[int]) -> dict:
    """A strand's own melodic behaviour, in the shared vocabulary (`theory.melodic_motion`)."""
    if not moves:
        return {"moves": 0}
    coarse = Counter(coarse_class(d) for d in moves)
    return {"moves": len(moves),
            "same_step_leap": {c: _share(coarse[c], len(moves)) for c in COARSE_CLASSES},
            "median_size_semitones": statistics.median(sorted(abs(d) for d in moves)),
            "by_class": dict(Counter(motion_class(d) for d in moves).most_common())}


def stat_weave(voiced: list[Voiced], k: int) -> dict:
    """THE ORDER the strands are visited in, window by window, with consecutive repeats collapsed. S2.10
    refuted a FIXED slot-to-member map over the re-fits; this measures whether the weave is a pattern at
    all, and it is the direct successor to that refutation."""
    orders: Counter = Counter()
    opens: Counter = Counter()
    for v in voiced:
        if v.undecided:
            continue
        where = {id(t): i for i, g in enumerate(v.groups) for t in g}
        seq = [where[id(t)] for t in sorted(v.tones, key=lambda t: (t.onset, t.midi))]
        if not seq:
            continue
        opens[seq[0]] += 1
        collapsed = [a for j, a in enumerate(seq) if j == 0 or a != seq[j - 1]]
        orders["-".join(str(a) for a in collapsed)] += 1
    total = sum(orders.values())
    return {"windows": total, "distinct_orders": len(orders),
            "most_common_share": _share(orders.most_common(1)[0][1], total) if orders else None,
            "orders": dict(orders.most_common(8)),
            "opens_window": {str(i): _share(opens[i], total) for i in range(k)}}


def stat_middle(voiced: list[Voiced], chords: list[Window], k: int) -> dict | None:
    """WHAT THE MIDDLE STRANDS ARE -- the candidate FILLER. Their share of the surface, and which member of
    the window's own chord they take: an arpeggiation states chord tones, a voice does not have to."""
    if k < 3:
        return None
    starts = [w.lo for w in chords]
    inner = [(v, t) for v in voiced if not v.undecided
             for i in range(1, k - 1) for t in v.groups[i]]
    notes = sum(len(v.tones) for v in voiced if not v.undecided)
    functions: Counter = Counter()
    for v, t in inner:
        found = _host_chord(chords, starts, v.strand.window.lo)
        functions[_function(found, t.midi) or "no_chord"] += 1
    return {"strands": list(range(1, k - 1)), "notes": len(inner),
            "share_of_surface": _share(len(inner), notes),
            "function_counts": dict(functions.most_common()),
            "chord_tone_share": _share(sum(functions[f] for f in ("root", "third", "fifth", "seventh")),
                                       sum(functions.values()))}


def _host_chord(chords: list[Window], starts: list[Fraction], at: Fraction):
    """The chord sounding where a window starts -- the strands mine's own lookup, not a second one."""
    i = bisect.bisect_right(starts, at) - 1
    if i < 0 or not chords[i].lo <= at < chords[i].hi:
        return None
    return chords[i].chord


def stat_filler_seats(strands: list[Strand], chords: list[Window]) -> dict:
    """HOW MUCH CHOICE THE ARPEGGIATION HAS. A window's filler is every note that is neither its lowest nor
    its highest, and 70-75% of those state a chord tone. This asks how many seats that chord tone COULD
    have taken: the pitches strictly between the window's two extremes that sound the same member.

    It decides whether the filler needs a contour model of its own. If the count is almost always one, the
    member decides the pitch and the arpeggiation's shape follows from the two strands; if it is often two
    or more, something else is choosing, and that something has to be measured before it can be drawn."""
    starts = [w.lo for w in chords]
    seats: Counter = Counter()
    ties: Counter = Counter()
    forced = unique_taken = 0
    for s in strands:
        chord = _host_chord(chords, starts, s.window.lo)
        if chord is None or len(s.struck) < 3:
            continue
        for tone in s.struck:
            if tone.midi in (s.bass, s.top):
                continue
            member = _function(chord, tone.midi)
            if member is None or member == "nct":
                continue
            same = [p for p in range(s.bass + 1, s.top)
                    if _function(chord, p) == member]
            seats[min(len(same), 4)] += 1
            forced += len(same) == 1
            unique_taken += len(same) == 1 and same == [tone.midi]
            if len(same) == 2:
                ties[("lower" if tone.midi == min(same) else "upper")] += 1
    total = sum(seats.values())
    return {"inner_chord_tones": total,
            "same_member_seats_between_the_extremes": {str(k): seats[k] for k in sorted(seats)},
            "forced_share": _share(forced, total),
            "forced_and_taken_share": _share(unique_taken, total),
            "two_seats_taken": dict(ties),
            "two_seats_lower_share": _share(ties["lower"], sum(ties.values()))}


def stat_null_flat(part: Part, strands: list[Strand], k: int) -> dict:
    """THE NULL THAT TESTS THE BANDS. Each window keeps its note COUNT and its two extremes, and therefore
    its tessitura and its span; every other pitch is redrawn uniformly from that same range. The only
    thing destroyed is the one thing claimed -- that the notes GROUP inside the range rather than spread
    across it. Bands that are real separate more crisply than this; bands that are an artefact of the cut
    do not."""
    rng = random.Random(_NULL_SEED)
    return _reclustered(part, [_flattened(s, rng) for s in strands if s.struck], k)


def _flattened(strand: Strand, rng: random.Random) -> Strand:
    """One window with its extremes kept and its interior redrawn uniformly between them."""
    pitches = [t.midi for t in strand.struck]
    lo, hi = min(pitches), max(pitches)
    fixed = {pitches.index(lo), len(pitches) - 1 - pitches[::-1].index(hi)}
    return _restruck(strand, tuple(
        t if i in fixed else replace(t, midi=rng.randint(lo, hi))
        for i, t in enumerate(strand.struck)))


def stat_null_global(part: Part, strands: list[Strand], k: int) -> dict:
    """THE NULL THAT DOES NOT WORK, kept so that it is not run again by someone believing it does.

    Shuffling the part's pitches globally draws every window from the WHOLE piece's range, so a random
    window spreads over three octaves where a real arpeggio spans one -- and it therefore separates into
    register groups BETTER than Bach does. What it destroys is the window's compactness, which is not the
    claim under test. It is the mirror of S18.6's first null: that one preserved the very structure it
    meant to test, this one relaxes a structure the test depends on. A null holds everything constant
    except the claim."""
    rng = random.Random(_NULL_SEED)
    heard = [s for s in strands if s.struck]
    pitches = [t.midi for s in heard for t in s.struck]
    rng.shuffle(pitches)
    taken, out = 0, []
    for s in heard:
        struck = tuple(replace(t, midi=pitches[taken + j]) for j, t in enumerate(s.struck))
        taken += len(s.struck)
        out.append(_restruck(s, struck))
    return _reclustered(part, out, k) | {
        "verdict": "NOT a test of banding: a global shuffle widens every window past its own tessitura"}


def _restruck(strand: Strand, struck: tuple[Tone, ...]) -> Strand:
    """The same window with other pitches in it, its own extremes recomputed."""
    heard = [t.midi for t in struck]
    return replace(strand, struck=struck, bass=min(heard), top=max(heard))


def _reclustered(part: Part, strands: list[Strand], k: int) -> dict:
    """A null measured exactly as the music is, LINES INCLUDED. Cutting any compact window into k
    contiguous slices yields k conjunct lines whatever the notes are, so a strand's step and leap shares
    mean nothing until they are read against this."""
    voiced = voiced_windows(strands, k)
    return {"ambiguity": stat_ambiguity(voiced), "bands": stat_bands(voiced, k),
            "lines": stat_lines(part, voiced, k)}


# ----------------------------------------------------------------------------------------------
# Validation: the hand-read passages, as this tool's own falsifier
# ----------------------------------------------------------------------------------------------

def validate_passages(levels: dict[str, dict[str, list[Voiced]]]) -> dict:
    """A pitch a human read as the window's BASS must land in the lowest strand and one read as its TOP in
    the highest. Read at k = 3, the count with a middle strand to get wrong.

    A passage is only ASKED of the rule where the rule can answer. A window holding fewer notes than
    strands is undecided by construction, and a pitch that is only HELD IN was struck in an earlier window
    and assigned there -- neither is a disagreement, and both are counted and named rather than scored."""
    rows, agree, asked = [], 0, 0
    for label, level, bar, index, bass, _bass_slot, top, _top_slot in _PASSAGES:
        found = next((v for v in levels.get(label, {}).get(level, [])
                      if v.strand.window.bar == bar and v.strand.window.index == index), None)
        row = {"part": label, "level": level, "window": f"{bar}.{index}", "expected": [bass, top]}
        if found is None or found.undecided:
            rows.append(row | {"asked": False,
                               "why": "no window" if found is None else "fewer notes than strands"})
            continue
        struck = {pitch_name(t.midi) for t in found.tones}
        held = [name for name in (bass, top) if name not in struck]
        if held:
            rows.append(row | {"asked": False, "why": f"held in from an earlier window: {held}"})
            continue
        got = [any(pitch_name(t.midi) == bass for t in found.groups[0]),
               any(pitch_name(t.midi) == top for t in found.groups[-1])]
        asked += 1
        agree += got == [True, True]
        rows.append(row | {"asked": True, "bass_in_lowest_strand": got[0],
                           "top_in_highest_strand": got[1], "agree": got == [True, True]})
    return {"passages": len(rows), "asked": asked, "agree": agree,
            "not_asked": len(rows) - asked, "rows": rows}


# ----------------------------------------------------------------------------------------------

def measure_part(part: Part, block: dict, tones: list[Tone]) -> tuple[dict, dict[str, list[Voiced]]]:
    in_part = [t for t in tones if part.bar_lo <= t.bar <= part.bar_hi]
    chords = _chord_windows(part, block)
    levels = {"chord": _strands(chords, in_part)}
    fig = _figure_windows(part, chords)
    levels["figure"] = _strands(fig, in_part) if fig else []
    out: dict = {"movement": part.movement, "metre": part.metre, "bars": [part.bar_lo, part.bar_hi],
                 "family": part.label not in _OUT_OF_FAMILY,
                 "figure_window_whole_notes": str(part.figure_len) if part.figure_len else None}
    kept: dict[str, list[Voiced]] = {}
    for name, strands in levels.items():
        if not strands:
            out[f"{name}_level"] = None
            continue
        out[f"{name}_level"] = {f"k{k}": _block(part, strands, chords, k) for k in _KS}
        out[f"{name}_level"]["filler_seats"] = stat_filler_seats(strands, chords)
        kept[name] = voiced_windows(strands, 3)
    if levels["figure"]:
        # The weave reads its filler's seat split off the figure windows its no-adjacency law can write
        # (#0491, operator ruling 2026-09-22): the population of strands' `figure_slots_no_adjacency`.
        out["figure_level"]["filler_seats_no_adjacency"] = stat_filler_seats(
            [s for s in levels["figure"] if _no_adjacent_repeat(s)], chords)
    return out, kept


def _block(part: Part, strands: list[Strand], chords: list[Window], k: int) -> dict:
    voiced = voiced_windows(strands, k)
    return {"coverage": stat_coverage(voiced, k), "ambiguity": stat_ambiguity(voiced),
            "bands": stat_bands(voiced, k), "lines": stat_lines(part, voiced, k),
            "weave": stat_weave(voiced, k), "middle": stat_middle(voiced, chords, k),
            "null_flat_within_window": stat_null_flat(part, strands, k),
            "null_global_shuffle": stat_null_global(part, strands, k)}


def _mean(tones: tuple[Tone, ...]) -> float:
    return sum(t.midi for t in tones) / len(tones)


def _round(value: float) -> float:
    return round(value, _ROUND)


def _share(part: int, whole: int) -> float | None:
    return round(part / whole, _ROUND) if whole else None


_HEADER: str = """\
# MEASUREMENT M4: every NOTE assigned to a register STRAND, and how sure the rule is (cello_prelude.md S18.5).
# THE RULE IS REGISTER AND NOTHING ELSE: inside a window the struck tones are cut into k contiguous groups
# minimising each group's squared deviation from its own mean (exact, every cut enumerated); strand i is the
# i-th lowest; across windows a strand is its register ORDER and nothing more. The only parameter is k, and
# every part is reported at k = 2, 3, 4 with none chosen. Step and leap shares, span, silence, drift, the
# weave order and the middle strand's chord functions are therefore OUTPUTS -- the objective constrains none
# of them (S18.9: a measurement whose objective is the quantity it reports measures nothing).
# `undecided` = a window with fewer notes than strands; register inside one window cannot say which strand
# rests, so its notes are counted and left out of the lines. `margin` = how many semitones closer a note is
# to its own strand's mean than to the nearest other (0 = the rule cannot tell). `not_unique` = the best cut
# is tied. TWO NULLS, and only one of them is a test. `null_flat_within_window` keeps each window's note
# count, extremes, tessitura and span and redraws the interior uniformly between them, so the only thing it
# destroys is the grouping under test -- read the bands against THIS one. `null_global_shuffle` is kept only
# to record that it does NOT work: it draws each window from the whole piece's range, so it separates better
# than Bach and tests nothing (the mirror of S18.6's first null, which preserved what it meant to test).
# Notes, windows and chords come from mine_cello_prelude_strands (A007: one reader, never a second one).
# Bars 1-based; a window is bar.n. BWV 1011 is two parts (fugue family: false); BWV 1006/1 is a comparator.
# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_voices.py --db <main>\\corpus\\canonical.db
"""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    cello_ids, comparator_ids = _select(conn, _CELLO), _select(conn, _COMPARATOR)
    harmony = _harmony_doc(conn, args.db, cello_ids | comparator_ids)
    parts_out: dict[str, dict] = {}
    comparator_out: dict[str, dict] = {}
    levels: dict[str, dict[str, list[Voiced]]] = {}
    for ids, blocks, sink in ((cello_ids, harmony["parts"], parts_out),
                              (comparator_ids, harmony["comparator"], comparator_out)):
        for number, movement in ids.items():
            tones, _grid, _counts = _tones(conn, movement)
            for part, block in _parts(conn, number, movement, blocks, tones, _grid):
                sink[part.label], levels[part.label] = measure_part(part, block, tones)
    doc = {
        "meta": {"slice": {"catalog": _CATALOG, "numbers": list(_CELLO), "query": _SELECT_SQL},
                 "movements": {f"BWV {k}": v for k, v in cello_ids.items()},
                 "corpus": to_json(stamp_of(conn, str(args.db))), "interpret_version": INTERPRET_VERSION,
                 "reader": "tools/mine_cello_prelude_strands.py (A007: notes, windows and chords)",
                 "parameters": {"strand_counts": list(_KS), "margin_cuts": list(_MARGIN_CUTS),
                                "null": "global pitch shuffle", "null_seed": _NULL_SEED}},
        "validation": {"passages": validate_passages(levels)},
        "parts": parts_out,
        "comparator": comparator_out,
    }
    conn.close()
    _OUT_DIR.mkdir(parents=True, exist_ok=True)
    (_OUT_DIR / _OUT_YAML).write_text(
        _HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140,
                                 allow_unicode=False),
        encoding="utf-8")
    v = doc["validation"]["passages"]
    print(f"passages {v['agree']}/{v['asked']} asked ({v['not_asked']} not asked of {v['passages']})")
    for label, row in parts_out.items():
        level = row.get("figure_level") or row.get("chord_level")
        if level is None:
            continue
        three = level["k3"]
        seats = level["filler_seats"]
        print(f"{label}: filler chord tones {seats['inner_chord_tones']}, seats "
              f"{seats['same_member_seats_between_the_extremes']}, forced "
              f"{seats['forced_share']}")
        flat = three["null_flat_within_window"]["bands"]
        print(f"{label}: k3 undecided {three['coverage']['undecided_windows']}"
              f"/{three['coverage']['windows']}, tied {three['ambiguity']['not_unique_share']}, "
              f"margin<=1 {three['ambiguity']['margin_at_most']['1']}, middle "
              f"{three['middle']['share_of_surface']}, gaps "
              f"{[b['median_gap_semitones'] for b in three['bands']]} vs flat null "
              f"{[b['median_gap_semitones'] for b in flat]}")
    print(f"wrote {_OUT_DIR / _OUT_YAML}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
