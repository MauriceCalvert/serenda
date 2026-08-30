"""Strict-reading cross-checks for the dissonance audit.

1. Every suspension-shaped event (sustained member of any dissonant pair at any
   attack moment, consonant at its own attack, resolving down by contiguous
   step) gets a masked-resolution check, regardless of which excuse cleared the
   pair.
2. Excuse (a) re-run under the strict 'diatonic 2nd' reading: a step must move
   one letter, not be a chromatic inflection of the same letter.
3. Dump the (b)- and (c)-excused moments for manual verification.
"""
from __future__ import annotations

import json
from fractions import Fraction

from audit_dissonance import Note, classify, is_step, link_voices, load, moment_sounding


def dia_step(a: Note, b: Note) -> bool:
    return abs(b.dia - a.dia) == 1 and 1 <= abs(b.midi - a.midi) <= 2


def pos(t: Fraction) -> str:
    return f"bar {int(t) + 1} beat {float(1 + 4 * (t - int(t))):g}"


def main() -> None:
    notes = load()
    link_voices(notes)
    onsets = sorted({n.on for n in notes})

    masked_hits: list[str] = []
    chromatic_steps: list[str] = []
    strict_a_failures: list[str] = []
    b_dump: list[str] = []
    c_dump: list[str] = []
    seen_susp: set[int] = set()

    # any same-letter chromatic joint anywhere (context for check 2)
    for n in notes:
        if n.nxt is not None and is_step(n.midi, n.nxt.midi) and abs(n.nxt.dia - n.dia) != 1:
            chromatic_steps.append(
                f"v{n.voice} {n.name}->{n.nxt.name} at {pos(n.nxt.on)} "
                f"({n.nxt.midi - n.midi:+d} semis, letter dist {abs(n.nxt.dia - n.dia)})")

    for t in onsets:
        sounding = moment_sounding(notes, t)
        if len(sounding) < 2:
            continue
        lowest = min(n.midi for n in sounding)
        pcs_rel = {(n.midi - lowest) % 12 for n in sounding}
        bar_start = (t % 1 == 0)
        for i in range(len(sounding)):
            for j in range(i + 1, len(sounding)):
                a, b = sounding[i], sounding[j]
                if a.voice == b.voice:
                    continue
                attackers = [n for n in (a, b) if n.on == t]
                if not attackers:
                    continue
                lo, hi = (a, b) if a.midi <= b.midi else (b, a)
                diss, kind = classify(lo, hi, lowest)
                if not diss:
                    continue

                # 1) suspension shape + masked resolution, excuse-independent
                for m in (n for n in (a, b) if n.on < t):
                    s0 = moment_sounding(notes, m.on)
                    low0 = min(n.midi for n in s0)
                    cons0 = all(
                        not classify(*((m, o) if m.midi <= o.midi else (o, m)), low0)[0]
                        for o in s0 if o is not m and o.voice != m.voice)
                    res = m.nxt
                    if not (cons0 and res is not None and -2 <= res.midi - m.midi <= -1):
                        continue
                    if m.idx in seen_susp:
                        continue
                    seen_susp.add(m.idx)
                    maskers = [x for x in notes
                               if x.on == res.on and x.voice != m.voice
                               and x.midi % 12 == res.midi % 12]
                    if maskers:
                        masked_hits.append(
                            f"suspension v{m.voice} {m.name}@{pos(m.on)} [{m.prov}] resolves to "
                            f"{res.name}@{pos(res.on)}; masked by " +
                            ", ".join(f"v{x.voice} {x.name} [{x.prov}]" for x in maskers))

                # 2) strict (a): diatonic 2nd required
                loose_a = strict_a = False
                if not bar_start:
                    for n in attackers:
                        appr_l = n.prev is not None and is_step(n.prev.midi, n.midi)
                        left_l = n.nxt is not None and is_step(n.midi, n.nxt.midi)
                        appr_s = n.prev is not None and dia_step(n.prev, n)
                        left_s = n.nxt is not None and dia_step(n, n.nxt)
                        loose_a = loose_a or (appr_l and left_l)
                        strict_a = strict_a or (appr_s and left_s)
                if loose_a and not strict_a:
                    strict_a_failures.append(
                        f"{pos(t)}: {lo.name}/{hi.name} v{lo.voice}/v{hi.voice} ({kind}) — "
                        "excuse (a) holds only under semis-only step reading")

                # 3) dump the non-(a) excusals for eyeballing
                if not loose_a:
                    vert = " ".join(f"v{n.voice}:{n.name}" for n in sorted(sounding, key=lambda x: -x.midi))
                    for m in (n for n in (a, b) if n.on < t):
                        s0 = moment_sounding(notes, m.on)
                        low0 = min(n.midi for n in s0)
                        cons0 = all(
                            not classify(*((m, o) if m.midi <= o.midi else (o, m)), low0)[0]
                            for o in s0 if o is not m and o.voice != m.voice)
                        res = m.nxt
                        if cons0 and res is not None and -2 <= res.midi - m.midi <= -1:
                            b_dump.append(
                                f"{pos(t)}: pair {lo.name}/{hi.name} v{lo.voice}/v{hi.voice} ({kind}); "
                                f"suspension v{m.voice} {m.name}@{pos(m.on)} -> {res.name}@{pos(res.on)}; "
                                f"vertical {vert}")
                    if kind == "4th-over-lowest" and not bar_start and pcs_rel in ({0, 5, 9}, {0, 5, 8}):
                        c_dump.append(
                            f"{pos(t)}: 6/4 excusal, pair {lo.name}/{hi.name} v{lo.voice}/v{hi.voice}; "
                            f"vertical {' '.join(f'v{n.voice}:{n.name}' for n in sorted(sounding, key=lambda x: -x.midi))}")

    print(json.dumps({
        "masked_resolutions_any_path": masked_hits,
        "chromatic_same_letter_step_joints": chromatic_steps,
        "excuse_a_strict_diatonic_failures": strict_a_failures,
        "excuse_b_moments": b_dump,
        "excuse_c_moments": c_dump,
    }, indent=1))


if __name__ == "__main__":
    main()
