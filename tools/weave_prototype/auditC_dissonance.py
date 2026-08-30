"""Independent dissonance audit of out_woven_C.json.

Law (dissonance dimension only):
  Dissonant interval classes (mod 12): 1,2,10,11 (2nds/7ths/9ths+compounds), 6 (tritone),
  and 5 (4th-class) ONLY when the pair involves the lowest sounding voice at that moment.
  Evaluated at every attack moment, for every pair of sounding notes in distinct voices
  with at least one member attacking at that moment.
  Excuses:
    (a) an attacking member is step-approached AND step-left (1-2 semitones both sides),
        contiguous both sides (no gap/rest), and the moment is NOT a bar start
        (onset mod 3/4 == 0 in whole-note units, 6/8 metre).
    (b) a sustained member was consonant vs everything sounding at its own attack moment,
        and its next contiguous note steps DOWN 1-2 semitones (suspension); the resolution
        must not be attacked simultaneously by another voice at the same pitch class
        (masked resolution voids the excuse).
    (c) the pair is a 4th-class over the lowest sounding voice, the moment is not a bar
        start, and the full vertical (all sounding pitch classes) is a consonant 6/4
        triad (relative pcs over the bass exactly {0,5,9} major or {0,5,8} minor).
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Optional

PATH = (r"C:\Users\Momo\AppData\Local\Temp\claude"
        r"\D--projects-Barok-barok-source-serenda"
        r"\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\out_woven_C.json")

BAR = Fraction(3, 4)          # one 6/8 bar in whole-note units
SIXTEENTH = Fraction(1, 16)


class Note:
    __slots__ = ("onset", "dur", "name", "midi", "voice", "prov", "idx")

    def __init__(self, row: list, idx: int) -> None:
        self.onset = Fraction(row[0])
        self.dur = Fraction(row[1])
        self.name = row[2]
        self.midi = int(row[3])
        self.voice = int(row[4])
        self.prov = row[5]
        self.idx = idx

    @property
    def end(self) -> Fraction:
        return self.onset + self.dur

    def where(self) -> str:
        bar = self.onset // BAR + 1
        pos = (self.onset % BAR) / SIXTEENTH
        return f"bar {bar} + {pos} sixteenths"


def load() -> list[Note]:
    with open(PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    notes = [Note(row, i) for i, row in enumerate(data["notes"])]
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes


def sounding_at(notes: list[Note], t: Fraction) -> list[Note]:
    return [n for n in notes if n.onset <= t < n.end]


def voice_stream(notes: list[Note], voice: int) -> list[Note]:
    return sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)


def prev_in_voice(stream: list[Note], n: Note) -> Optional[Note]:
    prior = [m for m in stream if m.onset < n.onset]
    return prior[-1] if prior else None


def next_in_voice(stream: list[Note], n: Note) -> Optional[Note]:
    later = [m for m in stream if m.onset > n.onset]
    return later[0] if later else None


def is_dissonant(a: Note, b: Note, lowest_midi: int) -> Optional[str]:
    """Return a label if the pair is dissonant under the law, else None."""
    ic = abs(a.midi - b.midi) % 12
    if ic in (1, 2, 10, 11):
        return f"2nd/7th/9th-class ({ic} semis mod 12)"
    if ic == 6:
        return "tritone"
    if ic == 5 and min(a.midi, b.midi) == lowest_midi:
        return "4th-class against lowest voice"
    return None


def bar_start(t: Fraction) -> bool:
    return t % BAR == 0


def excuse_a(streams: dict[int, list[Note]], member: Note, t: Fraction) -> bool:
    """Attacking member step-approached and step-left, contiguous, not at bar start."""
    assert member.onset == t
    if bar_start(t):
        return False
    stream = streams[member.voice]
    prev = prev_in_voice(stream, member)
    if prev is None or prev.end != member.onset:
        return False
    if not (1 <= abs(member.midi - prev.midi) <= 2):
        return False
    nxt = next_in_voice(stream, member)
    if nxt is None or member.end != nxt.onset:
        return False
    if not (1 <= abs(nxt.midi - member.midi) <= 2):
        return False
    return True


def consonant_at_own_attack(notes: list[Note], s: Note) -> bool:
    snd = sounding_at(notes, s.onset)
    others = [n for n in snd if n is not s]
    if not others:
        return True
    lowest = min(n.midi for n in snd)
    for o in others:
        if is_dissonant(s, o, lowest) is not None:
            return False
    return True


def excuse_b(notes: list[Note], streams: dict[int, list[Note]],
             member: Note, t: Fraction) -> tuple[bool, str]:
    """Suspension: sustained member, consonant at own attack, resolves down by step.

    Returns (legal, note). note explains a masked resolution when relevant."""
    assert member.onset < t
    if not consonant_at_own_attack(notes, member):
        return False, "sustained member was already dissonant at its own attack"
    stream = streams[member.voice]
    nxt = next_in_voice(stream, member)
    if nxt is None or nxt.onset != member.end:
        return False, "no contiguous resolution note"
    if not (1 <= member.midi - nxt.midi <= 2):
        return False, "next note does not step DOWN 1-2 semis"
    # masked resolution: another voice attacks the same pitch class at the resolution
    maskers = [n for n in notes
               if n.voice != member.voice and n.onset == nxt.onset
               and n.midi % 12 == nxt.midi % 12]
    if maskers:
        who = ", ".join(f"v{m.voice} {m.name}" for m in maskers)
        return False, f"suspension shape but resolution MASKED by {who}"
    return True, "suspension"


def excuse_c(notes: list[Note], a: Note, b: Note, t: Fraction, lowest_midi: int) -> bool:
    """Consonant 6/4: 4th over the bass, full vertical a consonant 6/4 triad, not bar start."""
    ic = abs(a.midi - b.midi) % 12
    if ic != 5 or min(a.midi, b.midi) != lowest_midi:
        return False
    if bar_start(t):
        return False
    snd = sounding_at(notes, t)
    bass_pc = min(snd, key=lambda n: n.midi).midi % 12
    rel = {(n.midi - bass_pc) % 12 for n in snd}
    return rel == {0, 5, 9} or rel == {0, 5, 8}


def main() -> None:
    notes = load()
    streams = {v: voice_stream(notes, v) for v in (0, 1, 2)}
    onsets = sorted({n.onset for n in notes})

    violations: list[dict] = []
    total_pairs = 0
    dissonant_pairs = 0

    for t in onsets:
        snd = sounding_at(notes, t)
        if len(snd) < 2:
            continue
        lowest_midi = min(n.midi for n in snd)
        for i in range(len(snd)):
            for j in range(i + 1, len(snd)):
                a, b = snd[i], snd[j]
                if a.voice == b.voice:
                    continue
                if a.onset != t and b.onset != t:
                    continue  # both sustained: judged at an earlier attack
                total_pairs += 1
                label = is_dissonant(a, b, lowest_midi)
                if label is None:
                    continue
                dissonant_pairs += 1
                # excuse (a): any attacking member
                if any(m.onset == t and excuse_a(streams, m, t) for m in (a, b)):
                    continue
                # excuse (b): any sustained member
                b_notes = []
                legal = False
                for m in (a, b):
                    if m.onset < t:
                        ok, why = excuse_b(notes, streams, m, t)
                        if ok:
                            legal = True
                            break
                        b_notes.append(f"v{m.voice} {m.name}: {why}")
                if legal:
                    continue
                # excuse (c): consonant 6/4
                if excuse_c(notes, a, b, t, lowest_midi):
                    continue
                bar = t // BAR + 1
                pos = (t % BAR) / SIXTEENTH
                detail = "; ".join(b_notes) if b_notes else "no sustained member"
                attackers = [m for m in (a, b) if m.onset == t]
                att = ",".join(f"v{m.voice}" for m in attackers)
                violations.append({
                    "where": f"bar {bar}, sixteenth {pos} (onset {t})",
                    "what": (f"unexcused {label}: v{a.voice} {a.name}({a.midi}) vs "
                             f"v{b.voice} {b.name}({b.midi}), attacker {att}"),
                    "evidence": (f"onset={t}; bar_start={bar_start(t)}; "
                                 f"vertical={[f'v{n.voice}:{n.name}({n.midi})' for n in snd]}; "
                                 f"excuse(a) failed for attacker(s); excuse(b): {detail}; "
                                 f"excuse(c) 6/4: {excuse_c(notes, a, b, t, lowest_midi)}; "
                                 f"prov {a.prov} / {b.prov}"),
                })

    print(json.dumps({
        "dimension": "dissonance",
        "moments": len(onsets),
        "pairs_examined": total_pairs,
        "dissonant_pairs": dissonant_pairs,
        "violations": violations,
    }, indent=1))


if __name__ == "__main__":
    main()
