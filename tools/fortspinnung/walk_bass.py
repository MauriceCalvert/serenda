# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): one function per law
"""The WALK of the walking-bass prototype (design_fortspinnung.md S8.13.3 with S8.13.9 R3-R6): per half bar a SEAT on
the planned root or third and three connector quavers from Bach's mined four-quaver figures, the next seat chosen with
them; every candidate filtered by the walk's own laws (N1-N4, the contour law, no repeated half bar, spacing,
consonance on the beat, parallels), then by the checker's verified list on the notes it touches, then by spelling
(the walk is not moved by `sounded`); offered in the TIME-LEXICOGRAPHIC rank of S8.13.3 / R6.
"""
from __future__ import annotations

import sys
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path

from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from common.domain import Note
from theory.grid_harmony import degree_of_pc
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key
from weave.weave_alteration import sounded
from weave.weave_note import Placed, to_notes

sys.path.insert(0, str(Path(__file__).resolve().parent))
from episode_bass_mine import MOTION  # noqa: E402
from walk_frame import BEAT, HALF, QUAVER, Frame, fold  # noqa: E402
from walk_laws import (LEAP_STEPS, aba_ok, added_faults, against_uppers, circles, lowest_upper,  # noqa: E402
                       spelled_ok, step_turns)

FOURTH: int = 5
DIATONIC: int = 7
QUAVERS_PER_HALF: int = 4
CHECK_BACK: Fraction = Fraction(1)      # the checker reads one bar back (every listed kind's reach)


@dataclass(frozen=True)
class BassNote:
    pos: int
    pitch: int
    onset: Fraction
    duration: Fraction


@cache
def _scale(key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def pitch_of(fr: Frame, pos: int, t: Fraction) -> int:
    """The walk's pitch: the natural scale, raised where the slot raises that pitch class (S8.13.3 spelling, R3)."""
    root_pc, scale = _scale(fr.cx.key)
    natural: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
    return natural + (1 if natural % 12 in fr.slot(t).raised_natural_pcs else 0)  # lawcheck: L028 a pitch class: a MIDI pitch mod 12


def _members(fr: Frame, k: int) -> list[tuple[str, int]]:
    """(member, pc) seats of half bar k: root and third, a diminished triad its third only; the mined preference first."""
    slot = fr.slots[k]
    third = next(pc for pc in slot.chord_pcs if (pc - slot.root_pc) % 12 in (3, 4))  # lawcheck: L028 a third above
    if (slot.root_pc + 6) % 12 in slot.chord_pcs and (third - slot.root_pc) % 12 == 3:  # lawcheck: L028 the dim fifth
        return [("third", third)]
    pref: str = _preferred(fr, k)
    both = [("root", slot.root_pc), ("third", third)]
    return sorted(both, key=lambda m: m[0] != pref)


def _preferred(fr: Frame, k: int) -> str:
    table = fr.idiom["population"]["seat_table"]
    if k == 0:
        return "root"
    d = (fr.slots[k].root_pc - fr.slots[k - 1].root_pc) % 12  # lawcheck: L028 root motion
    cls = {0: "same_after_other", 5: "fifth_fall", 7: "fifth_rise", 6: "tritone"}.get(d)
    if cls is None:
        cls = "step_after_other" if d in (1, 2, 10, 11) else "third_root_new"
    return table.get(cls, {"preferred": "root"})["preferred"]


def seats(fr: Frame, k: int, uppers: list[Note]) -> list[tuple[str, int]]:
    """(member, pos) seats at half bar k inside the compass, a fourth or more under the lowest upper note."""
    t = fr.halves[k]
    lo, hi = fr.cx.compass[fr.foundation]
    low = lowest_upper(uppers, t)
    out = []
    for member, pc in _members(fr, k):
        for pos in range(0, 75):
            p = pitch_of(fr, pos, t)
            if p % 12 == pc and lo <= p <= hi and (low is None or p <= low - FOURTH):  # lawcheck: L028 pitch class
                out.append((member, pos))
    return out


def figure_order(fr: Frame, k: int, interval: int) -> list[tuple[int, ...]]:
    """Bach's figures for (root motion into the next half bar, seat interval): the exact key first, then every other
    figure pooled by count (S8.13.3 W3; the pooled order where Bach's key is missing, S8.13.8 B9)."""
    figs = fr.idiom["figures"]["keys"]
    d = (fr.slots[k + 1].root_pc - fr.slots[k].root_pc) % 12 if k + 1 < len(fr.slots) else 0  # lawcheck: L028 a pitch class: a MIDI pitch mod 12
    exact = figs.get(f"{MOTION[d]}|{interval:+d}", {"order": []})["order"]
    pooled: dict[tuple, int] = {}
    for row in figs.values():
        for o in row["order"]:
            pooled[tuple(o["offsets"])] = pooled.get(tuple(o["offsets"]), 0) + o["n"]
    first = [tuple(o["offsets"]) for o in exact]
    rest = [o for o, _n in sorted(pooled.items(), key=lambda kv: (-kv[1], kv[0])) if o not in first]
    return first + rest


def shape(pos: list[int]) -> str:
    ivs = [b - a for a, b in zip(pos, pos[1:])]
    return "".join("s" if abs(i) == 1 else "0" if i == 0 else "l" if abs(i) >= LEAP_STEPS else "t" for i in ivs)


def _bar_of(fr: Frame, t: Fraction) -> int:
    return int((t - (fr.ep.start_bar - 1) * fr.bar) // fr.bar)


def laws_ok(fr: Frame, bass: list[BassNote], new: list[BassNote], lapped: bool, uppers: list[Note]) -> bool:
    """The walk's own laws on the line so far plus *new* (its last note may be the provisional next seat)."""
    line = bass + new
    for a, b in zip(line, line[1:]):
        if a.pitch == b.pitch or not spelled_ok(b.pos - a.pos, abs(b.pitch - a.pitch)):
            return False
    pos = [n.pos for n in line]
    if not aba_ok(pos):
        return False
    halves = [int((n.onset - fr.halves[0]) // HALF) for n in line]
    for name, idx in (("turn", step_turns(pos)), ("circle", circles([n.pitch for n in line]))):
        hs = [halves[i] for i in idx]
        bars = [_bar_of(fr, line[i].onset) for i in idx]
        if any(bars.count(b) > 1 for b in bars) or any(h + 1 in hs for h in hs):
            return False
        if name == "circle" and lapped and any(h == halves[len(bass)] for h in hs):
            return False
    by_half: dict[int, list[int]] = {}
    for n, h in zip(line, halves):
        by_half.setdefault(h, []).append(n.pitch)
    hs = sorted(by_half)
    if any(by_half[a] == by_half[b] and len(by_half[a]) == QUAVERS_PER_HALF for a, b in zip(hs, hs[1:])):
        return False
    if not goes_somewhere(fr, by_half, hs, line):
        return False
    if not octaves_ok(fr, line):
        return False
    if not metric_ok(fr, line, len(new), uppers):
        return False
    return against_uppers([Note(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation, degree=1)
                           for n in line[-6:]], uppers, fr.run_parts,
                          lambda t: fr.slot(t).chord_pcs)


def metric_ok(fr: Frame, line: list[BassNote], n_new: int, uppers: list[Note]) -> bool:
    """The checker's own beat-grid predicates (L017: `find_pair_beat_octaves`, `find_pair_metric_parallels`, the
    W4 and metric classes) between the walk and each run part, applied while composing: no member arriving on the
    new notes. They were the deep refusals of the first build (fugue4 bar 19: 111 beat octaves at one half bar)."""
    if n_new == 0 or not line:
        return True
    bass = as_notes(fr, line[-8:])
    t_new = line[-n_new].onset
    lo = bass[0].onset
    for v in fr.run_parts:
        upper = [n for n in uppers if n.voice == v and n.onset + n.duration > lo]
        found = find_pair_beat_octaves(upper, bass, metre=fr.cx.metre) + \
            find_pair_metric_parallels(upper, bass, metre=fr.cx.metre)
        if any(f.onset >= t_new for f in found):
            return False
    return True


GS_BAR_MOVE: int = 3       # semitones: a bar's net seat motion, at least a minor third (S8.13.11 GS2)
GS_AIM_FAR: int = 7         # semitones: beyond a fifth from the aim, the bar moves toward it


def goes_somewhere(fr: Frame, by_half: dict[int, list[int]], hs: list[int], line: list[BassNote]) -> bool:
    """S8.13.11 (Bob: the walk 'goes around, not somewhere'): GS1 no pitch recurs within a half bar and its arrival
    (its notes and the next half bar's seat, all distinct); GS2 each bar's first seat lies a minor third or more from
    the previous bar's, toward the aim while the aim is beyond a fifth."""
    for a, b in zip(hs, hs[1:]):
        window = by_half[a] + by_half[b][:1]
        if len(set(window)) < len(window):
            return False
    seats_by_bar: dict[int, int] = {}
    for n in line:
        if n.onset in fr.halves and (n.onset - (fr.ep.start_bar - 1) * fr.bar) % fr.bar == 0:
            seats_by_bar.setdefault(_bar_of(fr, n.onset), n.pitch)
    aim = fr.aim.get(fr.foundation)
    bars = sorted(seats_by_bar)
    for u, v in zip(bars, bars[1:]):
        move = seats_by_bar[v] - seats_by_bar[u]
        if abs(move) < GS_BAR_MOVE or move % 12 == 0:  # lawcheck: L028 GS2: an octave return is no move (pitch class)
            return False
        if aim is not None and abs(aim - seats_by_bar[u]) > GS_AIM_FAR and move * (aim - seats_by_bar[u]) < 0:
            return False
    return held_chord_ok(fr, line)


OCTAVE: int = 12


def octaves_ok(fr: Frame, line: list[BassNote]) -> bool:
    """GS4 (Bob, fugue4 C 1 bars 10-16: the bass 'pumps octaves ... pumps more than it walks'): at most one octave
    leap a bar, never in two consecutive half bars (Bach's episode bass: octaves .10 of its intervals)."""
    hits = [(b.onset, _bar_of(fr, b.onset)) for a, b in zip(line, line[1:]) if abs(b.pitch - a.pitch) == OCTAVE]
    bars = [u for _t, u in hits]
    if any(bars.count(u) > 1 for u in bars):
        return False
    halves = [int((t - fr.halves[0]) // HALF) for t, _u in hits]
    return not any(h + 1 in halves for h in halves)


def held_chord_ok(fr: Frame, line: list[BassNote]) -> bool:
    """GS3 (Bob, sinfonia bar 20: the walk 'noodles on a D chord'): where the plan HOLDS a chord over two half bars,
    the bass crosses them in ONE direction (no turn from the first half's seat to the second half's arrival)."""
    for k in range(1, len(fr.halves)):
        if fr.slots[k].chord_pcs != fr.slots[k - 1].chord_pcs:
            continue
        lo, hi = fr.halves[k - 1], fr.halves[k] + HALF
        span = [n.pitch for n in line if lo <= n.onset <= hi]
        if len(span) < 3:
            continue
        ivs = [b - a for a, b in zip(span, span[1:])]
        if any(i > 0 for i in ivs) and any(i < 0 for i in ivs):
            return False
    return True


def bar_has_leap(fr: Frame, line: list[BassNote], u: int) -> bool:
    """N3: a full bar holds a leap of a fourth or more (its arrival into the next seat included)."""
    idx = [i for i, n in enumerate(line) if _bar_of(fr, n.onset) == u]
    seg = line[idx[0]: idx[-1] + 2] if idx else []
    return any(abs(b.pos - a.pos) >= LEAP_STEPS for a, b in zip(seg, seg[1:]))


def as_notes(fr: Frame, line: list[BassNote]) -> list[Note]:
    return [Note(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation,
                 degree=degree_of_pc(pc=n.pitch % 12, key=fr.cx.key), local_key=fr.cx.key) for n in line]  # lawcheck: L028 a pitch class: a MIDI pitch mod 12


def as_placed(fr: Frame, line: list[BassNote]) -> list[Placed]:
    return [Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation,
                   degree=degree_of_pc(pc=n.pitch % 12, key=fr.cx.key), role="walk", prov=f"walk.{i}",  # lawcheck: L028 a pitch class: a MIDI pitch mod 12
                   local_key=fr.cx.key) for i, n in enumerate(line)]


def checked(fr: Frame, bass: list[BassNote], new: list[BassNote], uppers_placed: list[Placed],
            uppers: list[Note]) -> bool:
    """The verified list on the notes the half bar touches (one bar back), and spelling: the walk unmoved."""
    t0 = new[0].onset
    lo = t0 - CHECK_BACK
    window = [n for n in fr.before + uppers + fr.after if n.onset + n.duration > lo]
    hist = [n for n in as_notes(fr, bass) if n.onset + n.duration > lo]
    if added_faults(fr, as_notes(fr, new), window + hist):
        return False
    walk = as_placed(fr, bass + new)
    heard = sounded(block=uppers_placed + walk, grid=fr.plan.harmonic_grid)
    return [p.pitch for p in heard if p.role == "walk"] == [n.pitch for n in bass + new]


def _figure_fits(fr: Frame, k: int, seat: int, offs: tuple[int, ...], nxt_pitch: int | None, last: bool,
                 uppers: list[Note]) -> bool:
    """A figure from *seat* obeys every law that does not read the walk's own history: the compass, lawful spelling,
    the arrival at the next seat (or the aim), and against the FIXED upper parts (spacing, consonance on the beat,
    passing treatment, parallels) over its notes and its arrival."""
    t = fr.halves[k]
    pos = [seat, seat + offs[0], seat + offs[1], seat + offs[2]]
    pitches = [pitch_of(fr, p, t + i * QUAVER) for i, p in enumerate(pos)]
    lo, hi = fr.cx.compass[fr.foundation]
    if any(not lo <= p <= hi for p in pitches):
        return False
    if any(a == b or not spelled_ok(pb - pa, abs(b - a)) for pa, pb, a, b in zip(pos, pos[1:], pitches, pitches[1:])):
        return False
    line = [Note(pitch=p, onset=t + i * QUAVER, duration=QUAVER, voice=fr.foundation, degree=1)
            for i, p in enumerate(pitches)]
    if nxt_pitch is not None:
        move = abs(nxt_pitch - pitches[-1])
        if move == 0 or (last and not (move <= 2 or move in (5, 7))):
            return False
        if not last:
            line.append(Note(pitch=nxt_pitch, onset=t + HALF, duration=QUAVER, voice=fr.foundation, degree=1))
    return against_uppers(line, uppers, fr.run_parts, lambda x: fr.slot(x).chord_pcs)


def reachable(fr: Frame, uppers: list[Note]) -> dict[int, set[int]]:
    """C's REACHABLE SET for the walk (S8.5.3 item 4): per half bar, the seat positions from which the episode's end
    can still be reached by figures obeying every history-free law (`_figure_fits`), the last half bar arriving at the
    AIM. Computed backwards once per upper plan: an upper plan with an EMPTY set anywhere is refused before any walk is
    tried (the walk never steps outside it)."""
    last_k = len(fr.halves) - 1
    aim = fr.aim.get(fr.foundation) if not fr.own_entry_next else None
    out: dict[int, set[int]] = {}
    for k in range(last_k, -1, -1):
        cands = {pos for _m, pos in seats(fr, k, uppers)}
        keep: set[int] = set()
        for s in cands:
            if k == last_k:
                if any(_figure_fits(fr, k, s, o, aim, True, uppers) for o in figure_order(fr, k, 0)[:120]):
                    keep.add(s)
                continue
            for n in out[k + 1]:
                if any(_figure_fits(fr, k, s, o, pitch_of(fr, n, fr.halves[k + 1]), False, uppers)
                       for o in figure_order(fr, k, n - s)[:120]):
                    keep.add(s)
                    break
        out[k] = keep
    return out


def register_target(fr: Frame, k: int, first: int) -> float:
    """The straight register line from the walk's first seat pitch to the aim, at half bar k (the R6 'toward the
    aim' rank, over the whole episode)."""
    aim = fr.aim.get(fr.foundation)
    if aim is None:
        return float(first)
    span = max(1, len(fr.halves) - 1)
    return first + (aim - first) * k / span


def half_options(fr: Frame, k: int, bass: list[BassNote], seat: int, uppers: list[Note], last: bool,
                 lap: tuple[int, ...] | None, reach: dict[int, set[int]] | None = None,
                 first_pitch: int | None = None) -> list[tuple[tuple, list[BassNote], int | None]]:
    """Half bar k's lawful (by the cheap laws) continuations from the pending SEAT, ranked: (rank, its notes, the next
    seat's pos or None at the episode's end)."""
    t = fr.halves[k]
    rest_before_entry = last and fr.own_entry_next
    nexts: list[tuple[str, int | None]] = [("aim", None)] if last else seats(fr, k + 1, uppers)
    if reach is not None and not last:
        nexts = [(m, n) for m, n in nexts if n in reach.get(k + 1, set())]
    out = []
    for member, nxt in nexts:
        interval = 0 if nxt is None else nxt - seat
        for offs in figure_order(fr, k, interval)[:120]:
            pos = [seat, seat + offs[0], seat + offs[1], seat + offs[2]]
            notes = [BassNote(p, pitch_of(fr, p, t + i * QUAVER), t + i * QUAVER, QUAVER) for i, p in enumerate(pos)]
            if rest_before_entry:
                notes = notes[:2]
            lo, hi = fr.cx.compass[fr.foundation]
            if any(not lo <= n.pitch <= hi for n in notes):
                continue
            tail: list[BassNote] = []
            if nxt is not None:
                tail = [BassNote(nxt, pitch_of(fr, nxt, t + HALF), t + HALF, QUAVER)]
            elif last and fr.foundation in fr.aim and not rest_before_entry:
                aim = fr.aim[fr.foundation]
                move = abs(aim - notes[-1].pitch)
                if move == 0 or not (move <= 2 or move in (5, 7)):
                    continue
            lapped = lap is not None and tuple(offs) == lap
            if not laws_ok(fr, bass, notes + tail, lapped, uppers):
                continue
            rank = _rank(fr, k, bass, notes, tail, member, lapped, offs)
            if tail and first_pitch is not None:
                rank = rank[:3] + (round(abs(tail[0].pitch - register_target(fr, k + 1, first_pitch))),) + rank[3:]
            out.append((rank, notes, nxt))
    out.sort(key=lambda o: o[0])
    return out


def _rank(fr: Frame, k: int, bass: list[BassNote], notes: list[BassNote], tail: list[BassNote], member: str,
          lapped: bool, offs: tuple[int, ...]) -> tuple:
    """S8.13.3 with R6, time-lexicographic: lapped first; the seat_table member; the seat moving with the plan's root;
    no step-step turn; no circle; a family unlike the previous half bar's; the widest four-half-bar span; Bach's order."""
    pref = _preferred(fr, k + 1) if k + 1 < len(fr.slots) else member
    direction = 0
    if tail and k + 1 < len(fr.slots):
        root_move = fold(degree_of_pc(pc=fr.slots[k + 1].root_pc, key=fr.cx.key)
                         - degree_of_pc(pc=fr.slots[k].root_pc, key=fr.cx.key))
        seat_move = tail[0].pitch - notes[0].pitch
        direction = 0 if root_move == 0 or root_move * seat_move > 0 else 1
    line = bass + notes + tail
    turns = len(step_turns([n.pos for n in line[-6:]]))
    circ = len(circles([n.pitch for n in line[-6:]]))
    prev_shape = shape([n.pos for n in bass[-4:]]) if len(bass) >= 4 else ""
    fam = int(shape([n.pos for n in notes + tail]) == prev_shape)
    recent = [n.pitch for n in line[-16:]]
    return (not lapped, member != pref, direction, turns, circ, fam, -(max(recent) - min(recent)))


def lead_in(fr: Frame, k_first: int, seat: int) -> list[list[BassNote]]:
    """The partial half bar before the first seat: quavers from the foundation's own end, stepping into the seat from
    above or below (F1's scale), or nothing when it ends on the seat's line."""
    t_seat = fr.halves[k_first]
    t0 = -(-fr.free_at[fr.foundation] // QUAVER) * QUAVER
    count = int((t_seat - t0) / QUAVER)
    if count <= 0:
        return [[]]
    out = []
    for direction in (1, -1):
        pos = [seat + direction * (count - i) for i in range(count)]
        out.append([BassNote(p, pitch_of(fr, p, t0 + i * QUAVER), t0 + i * QUAVER, QUAVER) for i, p in enumerate(pos)])
    return out
