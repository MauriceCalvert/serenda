# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): one function per law
"""RUNS and the LANDING of the walking-bass prototype (design_fortspinnung.md S8.13.2, S8.13.4 and the binding fold
S8.13.9): two lines of the certified complex, a half-bar window of each, played twice in a bar (two laps) at the
plan's root offsets; ranked (KIN inside an episode; NEW then least-used cells at an episode's first run; material;
complement with the bass; band; join) and ADMITTED by stated laws only (harmony on every beat, room for the walk,
clean). The landing: each sounding run part's first-beat cell as a beat-unit sequence, then a held approach tone.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import permutations, product

from common.domain import Note
from theory.grid_harmony import degree_of_pc
from weave.weave_alteration import sounded
from weave.weave_line import WeaveLine, inverted
from weave.weave_note import Placed, to_notes
from weave.weave_place import realize_line

from walk_frame import BEAT, HALF, QUAVER, Frame
from walk_laws import added_faults

WINDOWS: tuple[Fraction, ...] = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
MATERIAL: dict[Fraction, int] = {Fraction(1, 2): 0, Fraction(1, 4): 1, Fraction(0): 2}   # tail and CS first
CONTINUE: dict[Fraction, Fraction] = {Fraction(0): Fraction(1, 2), Fraction(1, 2): Fraction(0)}
ROOM: int = 14              # the lower run note at least this far above the foundation's compass floor
STEP_MAX: int = 2           # semitones: a step
SEATS_PER_PART: int = 2
CONSONANT_LEAPS: frozenset[int] = frozenset({3, 4, 5, 7, 8, 9, 12})
SIXTH: int = 9
# The landing (S8.13.12, Bob's "every phrase ends with the same formula": parts parked on half notes): the last run's
# first-beat cell sequenced over three beats in the run's direction (Bach's fragmentation), a crotchet approach tone on
# the fourth -- never a held half note.
LANDING_CELLS: int = 3


@dataclass(frozen=True)
class RunSpec:
    window: Fraction
    lines: tuple[int, int]        # (line in run_parts[0], line in run_parts[1])
    inv: bool
    level: int

    @property
    def cells(self) -> frozenset:
        beat0: int = int(self.window / BEAT)
        return frozenset((ln, beat0 + i, self.inv) for ln in self.lines for i in (0, 1))


@dataclass(frozen=True)
class Run:
    spec: RunSpec
    bar: int                      # the episode bar index
    placed: tuple[Placed, ...]
    key: tuple                    # its rank


def cut(line: WeaveLine, lo: Fraction, length: Fraction) -> WeaveLine:
    """[lo, lo + length) of *line*, a note sounding into it starting at its edge."""
    hi: Fraction = lo + length
    degs, durs, pls = [], [], []
    on: Fraction = Fraction(0)
    for deg, dur, pl in zip(line.degrees, line.durations, line.pitch_levels):
        off = on + dur
        if off > lo and on < hi:
            degs.append(deg)
            durs.append(min(off, hi) - max(on, lo))
            pls.append(pl)
        on = off
    return WeaveLine(tuple(degs), tuple(durs), tuple(p - pls[0] for p in pls), f"{line.name}[{lo}+{length}]")


def window_lines(fr: Frame, spec: RunSpec, length: Fraction = HALF) -> list[WeaveLine]:
    out = [cut(fr.cx.lines[i], spec.window, length) for i in spec.lines]
    return [inverted(ln, 0) for ln in out] if spec.inv else out


def bar_halves(fr: Frame, u: int) -> list[int]:
    """Indices into fr.halves of episode bar *u*."""
    first = (fr.ep.start_bar - 1) * fr.bar
    return [k for k, t in enumerate(fr.halves) if (t - first) // fr.bar == u]


def _place(fr: Frame, line: WeaveLine, part: int, seat: int, onsets: list[tuple[Fraction, int]], tag: str) -> list[Placed]:
    out: list[Placed] = []
    for i, (t, level) in enumerate(onsets):
        out += [p for p in realize_line(line=line, key=fr.cx.key, seat_octave=seat, level=level, voice=part, onset=t,
                                        role=line.name, prov=f"{tag}.c{i}", pace=fr.cx.pace_for(part, line.name))
                if p.onset >= fr.free_at[part]]
    return out


def _seated(fr: Frame, line: WeaveLine, part: int, onsets, prev: int, tag: str) -> list[list[Placed]]:
    lo, hi = fr.cx.compass[part]
    fits = []
    for s in range(11):
        notes = _place(fr, line, part, s, onsets, tag)
        if notes and all(lo <= n.pitch <= hi for n in notes):
            fits.append((abs(notes[0].pitch - prev), s, notes))
    return [n for _d, _s, n in sorted(fits, key=lambda f: (f[0], f[1]))[:SEATS_PER_PART]]


def heard(fr: Frame, placed: list[Placed]) -> list[Note]:
    return to_notes(sounded(block=placed, grid=fr.plan.harmonic_grid), fr.cx.key)


def harmony_ok(fr: Frame, notes: list[Note], parts: tuple[int, ...], lo: Fraction, hi: Fraction) -> bool:
    """S8.13.9 R7: on every beat in [lo, hi) each part's sounding note is a planned chord tone, or resolves by step to a
    chord tone on its next note."""
    for v in parts:
        line = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
        for t in (lo + i * BEAT for i in range(int((hi - lo) / BEAT))):
            at = [i for i, n in enumerate(line) if n.onset <= t < n.onset + n.duration]
            if not at:
                continue
            n = line[at[0]]
            if n.pitch % 12 in fr.slot(t).chord_pcs:  # lawcheck: L028 pitch class
                continue
            nxt = line[at[0] + 1] if at[0] + 1 < len(line) else None
            if nxt is None or not 0 < abs(nxt.pitch - n.pitch) <= STEP_MAX or \
                    nxt.pitch % 12 not in fr.slot(nxt.onset).chord_pcs:  # lawcheck: L028 a pitch class: a MIDI pitch mod 12
                return False
    return True


def room_ok(fr: Frame, notes: list[Note]) -> bool:
    """The lower run note at every quaver point at least ROOM above the foundation's compass floor."""
    floor: int = fr.cx.compass[fr.foundation][0] + ROOM
    return all(n.pitch >= floor for n in notes if n.voice in fr.run_parts)


def _complement(notes: list[Note], parts: tuple[int, ...], lo: Fraction, hi: Fraction) -> tuple[float, float]:
    """(share of the bass's quaver points where an upper line sustains, the upper pair's oblique share)."""
    attacks = {v: {n.onset for n in notes if n.voice == v} for v in parts}
    points = [lo + i * QUAVER for i in range(int((hi - lo) / QUAVER))]
    sustain = sum(1 for t in points if any(t not in attacks[v] for v in parts)) / len(points)
    union = attacks[parts[0]] | attacks[parts[1]]
    oblique = sum(1 for t in union if (t in attacks[parts[0]]) != (t in attacks[parts[1]])) / max(1, len(union))
    return sustain, oblique


def _kin(prev: RunSpec | None, spec: RunSpec) -> int:
    if prev is None:
        return 0
    if spec.lines == prev.lines and spec.inv == prev.inv and CONTINUE.get(prev.window) == spec.window:
        return 0
    if spec.window == prev.window and spec.lines == prev.lines[::-1] and spec.inv == prev.inv:
        return 1
    if spec.window == prev.window and set(spec.lines) == set(prev.lines) and spec.inv != prev.inv:
        return 2
    return 3


def _memory_rank(spec: RunSpec, memory: dict) -> tuple:
    plays = memory.setdefault("plays", {})
    last = memory.setdefault("last", {})
    used = [c for c in spec.cells if c in plays]
    return (bool(used), sum(plays.get(c, 0) for c in spec.cells), max((last.get(c, -1) for c in spec.cells), default=-1))


def runs_for(fr: Frame, u: int, uppers: list[Placed], prev: RunSpec | None, memory: dict,
             last_pitch: dict[int, int]) -> Iterator[Run]:
    """Episode bar *u*'s admissible runs in rank order (S8.13.2 with S8.13.9 R1, R7)."""
    ks = bar_halves(fr, u)
    ranked = []
    for w, lines, inv in product(WINDOWS, permutations(range(len(fr.cx.lines)), 2), (False, True)):
        for level in range(7):
            spec = RunSpec(w, lines, inv, level)
            literal = (spec.cells, spec.lines, fr.cx.key, level)
            if literal in memory.setdefault("literal", set()):
                continue
            wl = window_lines(fr, spec)
            onsets = [(fr.halves[k], level + fr.offsets[k] - fr.offsets[ks[0]]) for k in ks]
            options = [_seated(fr, wl[i], part, onsets, last_pitch.get(part, fr.cx.centres[part]), f"run{u}")
                       for i, part in enumerate(fr.run_parts)]
            for choice in product(*options):
                placed = [p for ns in choice for p in ns]
                hi_mean = sum(p.pitch for p in choice[0]) / len(choice[0])
                lo_mean = sum(p.pitch for p in choice[1]) / len(choice[1])
                if hi_mean <= lo_mean:
                    continue
                key = _rank(fr, spec, prev, memory, placed, ks, last_pitch, u)
                ranked.append((key, spec, placed))
    ranked.sort(key=lambda r: r[0])
    for key, spec, placed in ranked:
        notes = heard(fr, uppers + placed)
        span = [n for n in notes if fr.halves[ks[0]] <= n.onset]
        lo, hi = fr.halves[ks[0]], fr.halves[ks[-1]] + HALF
        if not harmony_ok(fr, notes, fr.run_parts, max(lo, fr.start), hi) or not room_ok(fr, span):
            continue
        if added_faults(fr, [n for n in notes if n.onset >= lo], fr.before + [n for n in notes if n.onset < lo]):
            continue
        yield Run(spec=spec, bar=u, placed=tuple(placed), key=key)


def _rank(fr: Frame, spec: RunSpec, prev: RunSpec | None, memory: dict, placed: list[Placed], ks: list[int],
          last_pitch: dict[int, int], u: int) -> tuple:
    notes = to_notes(placed, fr.cx.key)
    lo, hi = fr.halves[ks[0]], fr.halves[ks[-1]] + HALF
    sustain, oblique = _complement(notes, fr.run_parts, lo, hi)
    band = sum(1 for p in placed if not fr.ep.register[p.voice][0] <= p.pitch <= fr.ep.register[p.voice][1]
               ) if all(v in fr.ep.register for v in fr.run_parts) else 0
    join = sum(abs(min((p for p in placed if p.voice == v), key=lambda p: p.onset).pitch
                   - last_pitch.get(v, fr.cx.centres[v])) for v in fr.run_parts)
    head = (_kin(prev, spec),) if prev is not None else _memory_rank(spec, memory)
    return (*head, MATERIAL[spec.window], spec.inv, -round(sustain, 2), -round(oblique, 2), band, join,
            spec.window, spec.lines, spec.level)


def remember(memory: dict, run: Run, fr: Frame, episode: int) -> None:
    for c in run.spec.cells:
        memory["plays"][c] = memory["plays"].get(c, 0) + 1
        memory["last"][c] = episode
    memory["literal"].add((run.spec.cells, run.spec.lines, fr.cx.key, run.spec.level))


def landings(fr: Frame, last: Run, uppers: list[Placed]) -> Iterator[list[Placed]]:
    """S8.13.4 with S8.13.9 R2: each sounding run part takes its last run's first-beat cell on beat 1 at the landing's
    level and on beats 2-3 a step further each in the run's own direction (S8.13.12), then a crotchet approach tone;
    the entering part rests as the idiom says. Admitted by harmony, room and clean against both neighbours."""
    ks = bar_halves(fr, fr.ep.bars - 1)
    k_run = bar_halves(fr, last.bar)
    t0 = fr.halves[ks[0]]
    step = fr.offsets[k_run[-1]] - fr.offsets[k_run[0]]
    direction = -1 if step <= 0 else 1
    level = last.spec.level + fr.offsets[ks[0]] - fr.offsets[k_run[0]]
    cells = window_lines(fr, last.spec, BEAT)
    per_part = []
    for i, part in enumerate(fr.run_parts):
        if part == fr.entering and fr.rest_mode in ("bar", "episode"):
            per_part.append([[]])
            continue
        prev = max((p for p in uppers if p.voice == part), key=lambda p: p.onset).pitch
        beats = [(t0 + j * BEAT, level + j * direction) for j in range(LANDING_CELLS)]
        shrink = _seated(fr, cells[i], part, beats, prev, "land")
        options = []
        for notes in shrink:
            if part == fr.entering and fr.rest_mode == "beat":
                options.append(notes)          # its last beat is the idiom's rest before its own entry
                continue
            for tone in _approach(fr, part, notes[-1].pitch, t0 + LANDING_CELLS * BEAT):
                options.append(notes + [tone])
        per_part.append(options)
    for choice in product(*per_part):
        placed = [p for ns in choice for p in ns]
        notes = heard(fr, uppers + placed)
        if not harmony_ok(fr, notes, fr.run_parts, t0, fr.end) or not room_ok(fr, [n for n in notes if n.onset >= t0]):
            continue
        if added_faults(fr, [n for n in notes if n.onset >= t0], fr.before + fr.after + [n for n in notes if n.onset < t0]):
            continue
        yield placed


def _approach(fr: Frame, part: int, last: int, t: Fraction) -> list[Placed]:
    """The held approach tone over the second slot, ranked: by step, then the smallest consonant leap, lower first;
    it leaves to the part's aim by step or a consonant leap within a sixth; a raised pitch class resolves up a
    semitone to its aim."""
    slot = fr.slot(t)
    lo, hi = fr.cx.compass[part]
    length = BEAT
    aim = fr.aim.get(part)
    out = []
    for pitch in range(max(lo, last - 12), min(hi, last + 12) + 1):
        move = abs(pitch - last)
        if pitch % 12 not in slot.chord_pcs or not (0 < move <= STEP_MAX or move in CONSONANT_LEAPS):  # lawcheck: L028 a pitch class: a MIDI pitch mod 12
            continue
        if aim is not None and not (0 < abs(aim - pitch) <= STEP_MAX or abs(aim - pitch) in CONSONANT_LEAPS
                                    and abs(aim - pitch) <= SIXTH):
            continue
        raised = (pitch - 1) % 12 in slot.raised_natural_pcs  # lawcheck: L028 the natural below a raised pitch class
        if raised and (aim is None or aim - pitch != 1):
            continue
        out.append(((0 if move <= STEP_MAX else move), pitch))
    return [Placed(pitch=p, onset=t, duration=length, voice=part, degree=degree_of_pc(pc=p % 12, key=fr.cx.key),  # lawcheck: L028 pitch class
                   role="landing", prov="land.tone", local_key=fr.cx.key) for _m, p in sorted(out)]
