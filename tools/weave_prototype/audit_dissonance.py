"""Independent dissonance auditor for out_woven_A.json.

Law audited (dissonance dimension only):
  Dissonant pairs = 2nds/7ths/9ths (and compounds), any tritone (6 semis mod 12),
  and a 4th-class interval (5 semis mod 12, diatonic size 4th) ONLY against the
  lowest currently-sounding voice.  A dissonant pair at an attack is legal iff
    (a) an attacking member is approached AND left by step (1-2 semis) with no
        rest on either side, and the attack is NOT at a bar-start onset;
    (b) a sustained member was consonant with everything sounding at its own
        attack and its very next contiguous note steps DOWN by 1-2 semis
        (suspension);
    (c) the pair is a 4th-over-bass whose full sounding vertical is a consonant
        major/minor 6/4 triad, at any position except the bar start.
  Additionally a suspension's resolution note must not be attacked
  simultaneously by another voice at the same pitch class (masked resolution).
"""
from __future__ import annotations

import json
import re
from fractions import Fraction
from typing import Optional

PATH = r"C:\Users\Momo\AppData\Local\Temp\claude\D--projects-Barok-barok-source-serenda\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\out_woven_A.json"

LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
LETTER_IDX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
NAME_RE = re.compile(r"^([A-G])(#{0,2}|b{0,2})(-?\d+)$")


class Note:
    __slots__ = ("idx", "on", "off", "midi", "dia", "voice", "name", "prov", "prev", "nxt")

    def __init__(self, idx: int, on: Fraction, off: Fraction, midi: int,
                 dia: int, voice: int, name: str, prov: str) -> None:
        self.idx = idx
        self.on = on
        self.off = off
        self.midi = midi
        self.dia = dia
        self.voice = voice
        self.name = name
        self.prov = prov
        self.prev: Optional["Note"] = None   # contiguous predecessor (no rest)
        self.nxt: Optional["Note"] = None    # contiguous successor (no rest)

    def pos(self) -> str:
        bar = int(self.on) + 1
        beat = 1 + 4 * (self.on - int(self.on))
        return f"bar {bar} beat {float(beat):g}"


def load() -> list[Note]:
    data = json.load(open(PATH, encoding="utf-8"))
    out: list[Note] = []
    for i, row in enumerate(data["notes"]):
        onset, dur, name, midi, voice, prov = row
        on = Fraction(onset)
        d = Fraction(dur)
        m = NAME_RE.match(name)
        assert m, f"unparsable spelling {name!r} at row {i}"
        letter, acc, octv = m.group(1), m.group(2), int(m.group(3))
        alt = acc.count("#") - acc.count("b")
        pc = (LETTER_PC[letter] + alt) % 12
        assert pc == midi % 12, f"spelling/midi mismatch row {i}: {name} vs {midi}"
        dia = LETTER_IDX[letter] + 7 * octv
        assert d > 0, f"non-positive duration row {i}"
        out.append(Note(i, on, on + d, midi, dia, voice, name, prov))
    return out


def link_voices(notes: list[Note]) -> list[str]:
    """Sort per voice, link contiguous neighbours, sanity-check overlap."""
    problems: list[str] = []
    for v in sorted({n.voice for n in notes}):
        vn = sorted((n for n in notes if n.voice == v), key=lambda n: n.on)
        for a, b in zip(vn, vn[1:]):
            if a.off > b.on:
                problems.append(f"voice {v} internal overlap: {a.name}@{a.on} .. {b.name}@{b.on}")
            if a.off == b.on:
                a.nxt = b
                b.prev = a
    return problems


def moment_sounding(notes: list[Note], t: Fraction) -> list[Note]:
    return [n for n in notes if n.on <= t < n.off]


def classify(lo: Note, hi: Note, lowest_midi: int) -> tuple[bool, str]:
    """Return (dissonant, kind) for a pair, lo.midi <= hi.midi.
    lowest_midi = lowest currently-sounding pitch (for the 4th rule)."""
    s12 = (hi.midi - lo.midi) % 12
    d7 = (hi.dia - lo.dia) % 7
    letters_2nd7th = d7 in (1, 6)
    semis_2nd7th = s12 in (1, 2, 10, 11)
    if letters_2nd7th or semis_2nd7th:
        tag = "2nd/7th/9th-class"
        if letters_2nd7th != semis_2nd7th:
            tag += " (letters/semis disagree)"
        return True, tag
    if s12 == 6:
        return True, "tritone"
    if s12 == 5 and d7 == 3:
        if lo.midi == lowest_midi:
            return True, "4th-over-lowest"
        return False, "4th-between-uppers (consonant)"
    return False, "consonant"


def is_step(a: int, b: int) -> bool:
    return 1 <= abs(b - a) <= 2


def main() -> None:
    notes = load()
    structural = link_voices(notes)

    onsets = sorted({n.on for n in notes})
    violations: list[dict] = []
    tally = {"pairs_checked": 0, "dissonant_pairs": 0,
             "excused_a": 0, "excused_b": 0, "excused_c": 0}
    context_notes: list[str] = []
    suspensions_seen: list[str] = []

    for t in onsets:
        sounding = moment_sounding(notes, t)
        if len(sounding) < 2:
            continue
        lowest_midi = min(n.midi for n in sounding)
        bar_start = (t % 1 == 0)
        pcs_rel_lowest = {(n.midi - lowest_midi) % 12 for n in sounding}

        for i in range(len(sounding)):
            for j in range(i + 1, len(sounding)):
                a, b = sounding[i], sounding[j]
                if a.voice == b.voice:
                    continue
                lo, hi = (a, b) if a.midi <= b.midi else (b, a)
                attackers = [n for n in (a, b) if n.on == t]
                if not attackers:
                    # pair fully sustained: only report if its dissonance is NEW
                    # (context change) relative to its own judging moment.
                    diss_now, kind_now = classify(lo, hi, lowest_midi)
                    if diss_now:
                        t0 = max(a.on, b.on)
                        s0 = moment_sounding(notes, t0)
                        diss_then, _ = classify(lo, hi, min(n.midi for n in s0))
                        if not diss_then:
                            context_notes.append(
                                f"{lo.name}/{hi.name} (v{lo.voice}/v{hi.voice}) became "
                                f"{kind_now} at {Note(0,t,t+1,0,0,0,'','').pos()} by context change")
                    continue

                tally["pairs_checked"] += 1
                diss, kind = classify(lo, hi, lowest_midi)
                if not diss:
                    continue
                tally["dissonant_pairs"] += 1

                # --- excuse (a): attacking member approached AND left by step,
                # contiguous both sides, not at a bar start ---
                a_ok = False
                a_detail = []
                if bar_start:
                    a_detail.append("(a) unavailable: bar-start onset")
                else:
                    for n in attackers:
                        appr = n.prev is not None and is_step(n.prev.midi, n.midi)
                        left = n.nxt is not None and is_step(n.midi, n.nxt.midi)
                        if appr and left:
                            a_ok = True
                        a_detail.append(
                            f"(a) v{n.voice} {n.name}: approach="
                            f"{'none' if n.prev is None else n.prev.midi - n.midi}"
                            f" left={'none' if n.nxt is None else n.nxt.midi - n.midi}")
                if a_ok:
                    tally["excused_a"] += 1
                    continue

                # --- excuse (b): sustained member = suspension ---
                b_ok = False
                b_detail = []
                masked = None
                sustained = [n for n in (a, b) if n.on < t]
                for m in sustained:
                    s0 = moment_sounding(notes, m.on)
                    low0 = min(n.midi for n in s0)
                    cons0 = True
                    for other in s0:
                        if other is m or other.voice == m.voice:
                            continue
                        l2, h2 = (m, other) if m.midi <= other.midi else (other, m)
                        d2, _ = classify(l2, h2, low0)
                        if d2:
                            cons0 = False
                            break
                    res = m.nxt
                    resolves = res is not None and -2 <= res.midi - m.midi <= -1
                    b_detail.append(
                        f"(b) v{m.voice} {m.name}@{m.on}: consonant-at-own-attack={cons0}, "
                        f"next={'none' if res is None else f'{res.name} ({res.midi - m.midi:+d})'}")
                    if cons0 and resolves:
                        b_ok = True
                        # masked-resolution check
                        maskers = [x for x in notes
                                   if x.on == res.on and x.voice != m.voice
                                   and x.midi % 12 == res.midi % 12]
                        suspensions_seen.append(
                            f"{m.name} v{m.voice} at {m.pos()} resolving to {res.name}")
                        if maskers:
                            masked = (m, res, maskers)
                if b_ok:
                    tally["excused_b"] += 1
                    if masked is not None:
                        m, res, maskers = masked
                        violations.append({
                            "where": f"{res.pos()} (resolution of suspension {m.name} v{m.voice} from {m.pos()})",
                            "what": "masked resolution: suspension resolution attacked simultaneously "
                                    "at the same pitch class by another voice",
                            "evidence": f"suspension v{m.voice} {m.name} [{m.prov}] resolves to "
                                        f"{res.name} [{res.prov}] at onset {res.on}; masked by " +
                                        ", ".join(f"v{x.voice} {x.name} [{x.prov}]" for x in maskers),
                        })
                    continue

                # --- excuse (c): 6/4 chord ---
                if kind == "4th-over-lowest" and not bar_start:
                    if pcs_rel_lowest in ({0, 5, 9}, {0, 5, 8}):
                        tally["excused_c"] += 1
                        continue
                    c_note = f"(c) vertical pcs rel lowest = {sorted(pcs_rel_lowest)} not a 6/4 triad"
                else:
                    c_note = "(c) n/a" if kind != "4th-over-lowest" else "(c) unavailable: bar-start"

                interval = hi.midi - lo.midi
                violations.append({
                    "where": f"bar {int(t) + 1} beat {float(1 + 4 * (t - int(t))):g}, "
                             f"v{lo.voice} {lo.name} vs v{hi.voice} {hi.name}",
                    "what": f"unexcused dissonance ({kind}, {interval} semis) at attack",
                    "evidence": f"onset {t}; attackers: " +
                                ", ".join(f"v{n.voice} {n.name} [{n.prov}]" for n in attackers) +
                                "; " + "; ".join(a_detail + b_detail) + "; " + c_note +
                                f"; sounding vertical: " +
                                " ".join(f"v{n.voice}:{n.name}" for n in sorted(sounding, key=lambda x: -x.midi)),
                })

    report = {
        "tally": tally,
        "structural_problems": structural,
        "context_change_dissonances": context_notes,
        "suspensions_recognised": suspensions_seen,
        "violations": violations,
    }
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
