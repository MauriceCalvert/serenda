# lawcheck: M008 a throwaway audition prototype (not engine code)
"""FRAGEN prototype v2 -- v1 (`fragen_proto.py`, his ear: "very much closer to bach ... sometimes close to baffling")
refined on his ear and Bob's read, keeping the intricacy (multi-cell chains):

- BREATH: the part that states the next entry rests through the episode's last bar (never the pedal); an imitating
  follower rests its first half bar (it enters with the leader's figure).
- IMITATION instead of the one-mannerism support: in the first figure the follower takes up the leader's chain two
  beats later, a fourth or a fifth away; in later figures an independent chain whose rhythm complements the leader's.
- No WRIGGLE (every chain spans at least a fifth), no VERBATIM source (5 consecutive notes of a source line at value),
  no repeated-note pairs in the pedal.
- MINOR: the leading note is raised only where it steps up to the tonic (no augmented second, no tripled leading tone).
- The pedal LEADS one figure (the longest episode's second figure): a quaver chain, the manuals slower above it.
Everything else as v1 (cells, chains, laps at the plan's roots, the pair gate, no unison, band, joins).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\proto\\fragen_proto2.py <piece dir> <row stem> <out dir>
"""
from __future__ import annotations

import random
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import fragen_proto as v1  # noqa: E402
from fragen_proto import BAR, Key, Note, cells, chains, cut, hard, read_note, row_lines, unisons  # noqa: E402

HALF = BAR / 2
TALLY: dict = {}
IMITATE = (-3, -4, 3, 4)   # diatonic: a fourth / fifth below, a fourth / fifth above


# ----------------------------------------------------------------------------------------------- filters
def span_ok(chain) -> bool:
    return max(chain[2]) - min(chain[2]) >= 4


def windows(lines) -> set:
    out = set()
    for durs, pls in lines.values():
        for i in range(len(durs) - 4):
            out.add((durs[i:i + 5], tuple(b - a for a, b in zip(pls[i:i + 5], pls[i + 1:i + 5]))))
    return out


def verbatim(chain, wins) -> bool:
    d, lv = chain[1], chain[2]
    steps = [b - a for a, b in zip(lv, lv[1:])]
    return any((tuple(d[i:i + 5]), tuple(steps[i:i + 4])) in wins for i in range(len(d) - 4))


def no_repeats(chain) -> bool:
    return all(b != a for a, b in zip(chain[2], chain[2][1:]))


# ----------------------------------------------------------------------------------------------- realisation
def midi_line(key: Key, positions: list[int], dominant: list[bool]) -> list[int]:
    """Pitches of a line in the HARMONY's key: in a half bar on the dominant (minor) every part sounds the raised
    leading note, and a sixth stepping up into it is raised too (the melodic minor) -- all parts agree, as the weave's
    alteration channel reads the plan's chord; elsewhere nothing is raised."""
    out = []
    for i, p in enumerate(positions):
        rise6 = p % 7 == 5 and i + 1 < len(positions) and positions[i + 1] == p + 1 and dominant[i]
        m = key.midi(p, dominant[i])
        out.append(m + 1 if rise6 and key.minor else m)
    return out


def realise(fig_sets, plan, ep, key: Key, prev: dict[int, int], bar0: int) -> list[Note] | None:
    """Every bar's chains at its root (a lap moves by the root step, a new chain joins on a chord tone nearest the
    part's last pitch); then each imitating follower: its leader's figure two beats later, a fourth / fifth away."""
    lines: dict[int, list[tuple[F, F, int]]] = {}   # voice -> (onset, dur, position)
    last_start, last_chain = {}, {}
    for b, fig in enumerate(plan):
        root = ep["roots"][2 * b]
        for v, ch in fig_sets[fig].items():
            if not isinstance(ch, tuple) or ch[0] == "imit":
                continue
            if last_chain.get(v) is ch:
                step = (root - ep["roots"][2 * (b - 1)]) % 7
                pos = last_start[v] + (step if step <= 3 else step - 7)
            else:
                opts = v1.starts(key, root, prev[v], ep["bands"][v], ch)
                if not opts:
                    return None
                pos = opts[0]
            t = (bar0 + b) * BAR
            for d, lv in zip(ch[1], ch[2]):
                lines.setdefault(v, []).append((t, d, pos + lv))
                t += d
            last_start[v], last_chain[v] = pos, ch
            prev[v] = key.midi(pos + ch[2][-1], False)
    for fig, sets in fig_sets.items():
        bars = [b for b, f in enumerate(plan) if f == fig]
        lo, hi = (bar0 + bars[0]) * BAR, (bar0 + bars[-1] + 1) * BAR
        for v, ch in sets.items():
            if isinstance(ch, tuple) and ch[0] == "imit":
                _tag, src, shift, octave = ch
                for t, d, p in [x for x in lines[src] if lo <= x[0] < hi]:
                    if t + HALF < hi:
                        lines.setdefault(v, []).append((t + HALF, min(d, hi - t - HALF), p + shift + 7 * octave))
    out = []
    for v, ln in lines.items():
        ln.sort()
        ps = midi_line(key, [p for _t, _d, p in ln],
                       [ep["roots"][min(len(ep["roots"]) - 1, int((t - bar0 * BAR) / HALF))] == 5 for t, _d, _p in ln])
        for (t, d, _p), m in zip(ln, ps):
            slack = (7, 5) if v == 2 else (3, 3)   # the pedal's compass reaches well past its planning band
            if not ep["bands"][v][0] - slack[0] <= m <= ep["bands"][v][1] + slack[1]:
                return None
            out.append(Note(pitch=m, onset=t, duration=d, voice=v, degree=1))
    return out


def lands(full, nxt) -> bool:
    return v1.lands(full, nxt)


def next_entry_voice(trace: Path, after_bar: int) -> int | None:
    for line in trace.read_text(encoding="utf-8").splitlines():
        m = re.match(r"L2 Entry\s+bar (\d+) \S+ \S+ voice=(\d+)", line)
        if m and int(m.group(1)) > after_bar:
            return int(m.group(2))
    return None


# ----------------------------------------------------------------------------------------------- search
def search(ep, key, bar0, plan, roles, prev, context, base, pools, used, nxt, rest_v, opened):
    """Per figure: leader + bass gated first, then the follower (imitation in the first figure, an independent
    complementary chain after), the resting part silent in the last figure."""
    fig_sets: dict[int, dict] = {}
    labels = []
    for fig in sorted(set(plan)):
        lead_v, foll_v, pedal_leads = roles[fig]
        rng = random.Random(2000 + len(used) * 31 + fig)
        lead_pool = pools["bass_lead"] if pedal_leads else pools["lead"]
        leads = [c for c in lead_pool if c[0] not in used and (pedal_leads or len(v1.families(c)) >= 2)
                 and (pedal_leads or v1.families(c)[0] not in opened[-1:])]
        rng.shuffle(leads)
        under = pools["foll"] if pedal_leads else pools["bass"]
        unders = [c for c in under if c[0] not in used]
        rng.shuffle(unders)
        ok = False
        width = 40 if fig != 1 else 80
        for lch in leads[:width]:
            for uch in unders[:30]:
                trial = {**fig_sets, fig: ({2: lch, lead_v: uch} if pedal_leads else {lead_v: lch, 2: uch})}
                part = realise(trial, [f for f in plan if f in trial], ep, key, dict(prev), bar0)
                why = "seat" if part is None else "unison" if unisons(part) else ""
                why = why or ("gate:" + ",".join(sorted({k[0] for k in hard(context + part) - base})))
                if why != "gate:":
                    TALLY[(ep["lo"], fig, "lead+under", why)] = TALLY.get((ep["lo"], fig, "lead+under", why), 0) + 1
                    continue
                for fch in follower_options(fig, plan, lead_v if not pedal_leads else 2, lch, pools, used, rest_v,
                                            foll_v, rng):
                    full_sets = {**trial, fig: {**trial[fig], **({} if fch is None else {foll_v: fch})}}
                    full = realise(full_sets, [f for f in plan if f in full_sets], ep, key, dict(prev), bar0)
                    if full is None or unisons(full) or (fig == max(plan) and not lands(full, nxt)):
                        continue
                    if hard(context + full) - base:
                        continue
                    fig_sets = full_sets
                    used.update((lch[0], uch[0]) + (() if fch is None or fch[0] == "imit" else (fch[0],)))
                    if not pedal_leads:
                        opened.append(v1.families(lch)[0])
                    follow = "rests" if fch is None else ("imitates" if fch[0] == "imit" else fch[0])
                    labels.append(f"{'ABC'[fig]}: {'PEDAL leads ' if pedal_leads else ''}lead {lch[0]} / "
                                  f"{'manual' if pedal_leads else 'bass'} {uch[0]} / follower {follow}")
                    ok = True
                    break
                if ok:
                    break
            if ok:
                break
        if not ok:
            print("FAIL", ep["lo"], "fig", fig, sorted(((v, k[2], k[3]) for k, v in TALLY.items() if k[0] == ep["lo"] and k[1] == fig), reverse=True)[:6])
            return None
    return realise(fig_sets, plan, ep, key, dict(prev), bar0), "; ".join(labels)


def follower_options(fig, plan, src, lch, pools, used, rest_v, foll_v, rng):
    """The follower's choices: none where it is the resting part in the last figure; an imitation of the leader in the
    first figure (four transpositions, two octaves); an independent complementary chain after."""
    if fig == max(plan) and foll_v == rest_v:
        return [None]
    if fig == 0:
        return [("imit", src, s, o) for s in IMITATE for o in (0, -1, 1)]
    own = [c for c in pools["foll"] if c[0] not in used
           and len(v1.attack_set(c) & v1.attack_set(lch)) / len(c[1]) <= 0.6]
    rng.shuffle(own)
    return own[:40]


def main(argv: list[str]) -> int:
    piece, stem, out_dir = Path(argv[0]), argv[1], Path(argv[2])
    name = piece.name
    notes = read_note(piece / f"{name}.note")
    lines = row_lines(stem)
    wins = windows(lines)
    cs = cells(lines)
    def keep(c): return span_ok(c) and not verbatim(c, wins)
    pools = {
        "lead": [c for c in chains(cs, min_dur=F(1, 16), max_notes=12, min_notes=8) if keep(c)],
        "foll": [c for c in chains(cs, min_dur=F(1, 16), max_notes=7, min_notes=4, stall=F(1, 4)) if keep(c)],
        "bass": [c for c in chains(cs + [(lab + "a", tuple(x * 2 for x in d), st) for lab, d, st in cs
                                     if sum(d, F(0)) <= HALF], min_dur=F(1, 8), max_notes=8, min_notes=3, stall=F(1, 2))
                 if max(c[2]) - min(c[2]) >= 3 and not verbatim(c, wins) and no_repeats(c)
                 and all(d % F(1, 8) == 0 for d in c[1])],   # the pedal: augmented cells too (quavers), a fourth's span
    }
    pools["bass_lead"] = [c for c in pools["bass"] if len(c[1]) >= 6]
    for k in pools:
        pools[k].sort(key=lambda c: (c[0], c[1], c[2]))
    print({k: len(v) for k, v in pools.items()})
    eps = v1.episodes(piece / f"{name}.trace")
    longest = max(range(len(eps)), key=lambda i: eps[i]["hi"] - eps[i]["lo"])
    used, opened, report = set(), [], []
    for i, ep in enumerate(eps):
        key = Key(ep["key"])
        bar0, n = ep["lo"] - 1, ep["hi"] - ep["lo"] + 1
        lo, hi = bar0 * BAR, (bar0 + n) * BAR
        context = [cut(x, lo) for x in notes if not (lo <= x.onset < hi) and lo - 2 * BAR <= x.onset < hi + 2 * BAR]
        base = hard(context)
        nxt = {v: min((x for x in notes if x.voice == v and x.onset >= hi), key=lambda x: x.onset, default=None)
               for v in (0, 1, 2)}
        prev = {v: max((x for x in notes if x.voice == v and x.onset < lo), key=lambda x: x.onset).pitch for v in (0, 1, 2)}
        entry = next_entry_voice(piece / f"{name}.trace", ep["hi"])
        a, b = (0, 1) if i % 2 == 0 else (1, 0)   # lawcheck: L028 the manuals alternate by episode count
        rest_v = entry if entry in (0, 1) else b
        plan = [0] * min(2, n - 1) + [1] * max(0, n - 1 - min(2, n - 1)) + [2]
        roles = {0: (a, b, False), 1: (b, a, i == longest), 2: (a if rest_v != a else b, rest_v, False)}
        if roles[2][0] == rest_v:
            roles[2] = (b, a, False)
        got = None
        for attempt in range(3):
            got = search(ep, key, bar0, plan, roles, prev, context, base, pools, used, nxt, rest_v, opened)
            if got is not None:
                break
            used.add(f"retry{i}.{attempt}")   # reshuffles the pools
        if got is None:
            report.append(f"bars {ep['lo']}-{ep['hi']}: NO clean episode -- original kept")
            continue
        new, labels = got
        notes = [cut(x, lo) for x in notes if not (lo <= x.onset < hi)] + new
        report.append(f"bars {ep['lo']}-{ep['hi']} ({ep['key']}), next entry in track {entry}, rests: track {rest_v} "
                      f"in the last bar; {labels}")
    out_dir.mkdir(parents=True, exist_ok=True)
    v1.write_note(sorted(notes, key=lambda x: (x.onset, x.voice, x.pitch)), out_dir / f"{name}.note")
    v1.write_mid(notes, piece / f"{name}.mid", out_dir / f"{name}.mid")
    (out_dir / "episodes.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
