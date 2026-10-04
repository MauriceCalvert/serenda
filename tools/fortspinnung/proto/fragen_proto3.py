# lawcheck: M008 a throwaway audition prototype (not engine code)
"""FRAGEN prototype v3 -- v2b refined on his ear ("quite bach-like") and Bob's read of it. No fallbacks: every figure
is built as designed or the episode is refused and reported.

- No ROCKING: a chain whose line swings back and forth by seconds (a-b-a-b) is never offered.
- STRONG BEATS ON THE CHORD: every note a part strikes on beat 1 or 3 is a tone of that half bar's planned chord.
- The PEDAL as Bach's organ-trio pedal (it never leads an episode, it leaps .36 of its intervals, never holds): every
  pedal chain leaps a fourth or more somewhere, and the pedal RESTS through the last bar before its own entry.
- JOINS: a part's figures are realised in order (an imitation included), so a new figure starts nearest the part's
  real last pitch; no part leaps more than a major sixth between two of its notes at a figure seam.
- Kept from v2b: multi-cell chains, imitation two beats later at a fourth / fifth in the first figure, the next
  entry's manual resting through the last bar, the harmonic minor alteration, no verbatim source, no unison.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\proto\\fragen_proto3.py <piece dir> <row stem> <out dir>
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import fragen_proto as v1  # noqa: E402
import fragen_proto2 as v2  # noqa: E402
from fragen_proto import BAR, Key, Note, cells, chains, cut, read_note, row_lines, unisons  # noqa: E402

HALF = BAR / 2
TALLY: dict = {}

from collections import Counter  # noqa: E402
from checker.pair_scope import formation_scope  # noqa: E402
from checker.piece_checker import check_piece  # noqa: E402
from common.constants import FULL_MIDI_RANGE  # noqa: E402
from common.constants_piece import PAIR_GATE_HARD_KINDS  # noqa: E402
from common.formation_load import load_formation  # noqa: E402

# The gate: the hard kinds AND the consecutive-perfects warnings (his "address the trace warnings", 2026-10-05), read
# under the organ trio's own pair scope (three players), as the compose's final check reads it.
_SCOPE = formation_scope(load_formation("organ_trio"))
_KINDS = frozenset(PAIR_GATE_HARD_KINDS) | {"metric_parallels", "beat_octaves"}


def hard(notes) -> Counter:
    faults = check_piece(notes=sorted(notes, key=lambda n: (n.onset, n.voice)), metre=(4, 4),
                         voice_ranges=dict.fromkeys({n.voice for n in notes}, FULL_MIDI_RANGE), pairs=_SCOPE)
    return Counter((f.kind, f.onset, tuple(f.voices)) for f in faults if f.kind in _KINDS)
JOIN = 9
# Imitation two beats later at Bach's episode intervals, as he ranks them: the fourth / fifth, the octave, the thirds
# and sixths (tools/fortspinnung/bach_episodes.py: the imitation interval, diatonic mod 7) -- (diatonic shift, octave).
IMITATIONS = ([(s, o) for s in (-3, -4, 3, 4) for o in (0, -1, 1)] + [(0, -1), (0, 1)]
              + [(s, o) for s in (-2, 2, -5, 5) for o in (0, -1, 1)])


def rocks(chain) -> bool:
    """A line swinging back and forth by seconds: three steps of +-1 alternating in sign (a-b-a-b)."""
    s = [b - a for a, b in zip(chain[2], chain[2][1:])]
    return any(abs(s[i]) == abs(s[i + 1]) == abs(s[i + 2]) == 1 and s[i] == -s[i + 1] == s[i + 2]
               for i in range(len(s) - 2))


def leaps(chain) -> bool:
    return any(abs(b - a) >= 3 for a, b in zip(chain[2], chain[2][1:]))


def chord_tone(pos: int, root: int) -> bool:
    return (pos - (root - 1)) % 7 in (0, 2, 4)   # lawcheck: L028 a degree on the seven-degree circle


def placement(key: Key, ep, b: int, prev_midi: int, v: int, chain) -> int | None:
    """The chain's first-note position for bar *b*: a chord tone of the bar's first root, the chain inside the part's
    band, its note on beat 3 (if any) a tone of the second half's chord -- nearest the part's last pitch."""
    roots = ep["roots"][2 * b], ep["roots"][min(len(ep["roots"]) - 1, 2 * b + 1)]
    starts, t = [], F(0)
    for d in chain[1]:
        starts.append(t)
        t += d
    mid = [lv for st, lv in zip(starts, chain[2]) if st == HALF]
    slack = (7, 5) if v == 2 else (3, 3)
    best = None
    for pos in range(0, 75):
        if not chord_tone(pos, roots[0]) or (mid and not chord_tone(pos + mid[0], roots[1])):
            continue
        ms = [key.midi(pos + lv, False) for lv in chain[2]]
        if not (ep["bands"][v][0] - slack[0] <= min(ms) and max(ms) <= ep["bands"][v][1] + slack[1]):
            continue
        dist = abs(ms[0] - prev_midi)
        if best is None or dist < best[0]:
            best = (dist, pos)
    return None if best is None or best[0] > JOIN else best[1]


def realise(fig_sets, plan, ep, key: Key, prev: dict[int, int], bar0: int) -> list[Note] | None:
    """Figure by figure: its chains bar by bar at the roots (a lap moves by the root step, a new chain joins on a
    chord tone nearest the part's last pitch), then its imitation; a figure's last pitches are the next figure's
    joins. Refused: a strong-beat note off the chord, a seam leap over a major sixth, a note out of band."""
    lines: dict[int, list[tuple[F, F, int]]] = {}
    last_start, last_chain = {}, {}
    for fig in sorted(set(f for f in plan if f in fig_sets)):
        bars = [b for b, f in enumerate(plan) if f == fig]
        lo, hi = (bar0 + bars[0]) * BAR, (bar0 + bars[-1] + 1) * BAR
        for b in bars:
            root = ep["roots"][2 * b]
            for v, ch in fig_sets[fig].items():
                if ch is None or ch[0] == "imit":
                    continue
                if last_chain.get(v) is ch:
                    step = (root - ep["roots"][2 * (b - 1)]) % 7
                    pos = last_start[v] + (step if step <= 3 else step - 7)
                else:
                    pos = placement(key, ep, b, prev[v], v, ch)
                    if pos is None:
                        return None
                t = (bar0 + b) * BAR
                for d, lv in zip(ch[1], ch[2]):
                    lines.setdefault(v, []).append((t, d, pos + lv))
                    t += d
                last_start[v], last_chain[v] = pos, ch
        for v, ch in fig_sets[fig].items():
            if ch is not None and ch[0] == "imit":
                _tag, src, shift, octave = ch
                for t, d, p in [x for x in lines[src] if lo <= x[0] < hi]:
                    if t + HALF < hi:
                        lines.setdefault(v, []).append((t + HALF, min(d, hi - t - HALF), p + shift + 7 * octave))
        for v, ln in lines.items():
            mine = sorted(x for x in ln if x[0] < hi)
            if mine:
                prev[v] = key.midi(mine[-1][2], False)
    out = []
    for v, ln in lines.items():
        ln.sort()
        ps = v2.midi_line(key, [p for _t, _d, p in ln],
                          [ep["roots"][min(len(ep["roots"]) - 1, int((t - bar0 * BAR) / HALF))] == 5 for t, _d, _p in ln])
        for i, ((t, d, p), m) in enumerate(zip(ln, ps)):
            slack = (7, 5) if v == 2 else (3, 3)
            if not ep["bands"][v][0] - slack[0] <= m <= ep["bands"][v][1] + slack[1]:
                return None
            offset = t - bar0 * BAR
            if offset % HALF == 0 and not chord_tone(p, ep["roots"][min(len(ep["roots"]) - 1, int(offset / HALF))]):  # lawcheck: L028 the half-bar grid
                return None
            if i and offset % HALF == 0 and abs(m - ps[i - 1]) > JOIN:   # lawcheck: L028 a seam: the half-bar grid
                return None
            out.append(Note(pitch=m, onset=t, duration=d, voice=v, degree=1))
    return out


def search(ep, key, bar0, plan, roles, prev, context, base, pools, used, nxt, rest_v, opened, attempt=0):
    """Per figure: the leader and the part under it gated first, then the follower (an imitation in the first figure,
    an independent complementary chain after); the resting part silent in the last figure."""
    fig_sets: dict[int, dict] = {}
    labels = []
    for fig in sorted(set(plan)):
        lead_v, foll_v = roles[fig]
        last = fig == max(plan)
        under_v = None if (last and rest_v == 2) else 2
        rng = random.Random(3000 + attempt * 7919 + len(used) * 31 + fig)
        here = {**prev, **figure_prev(fig_sets, plan, ep, key, prev, bar0)}
        def fits(c, v):   # the chain stands alone in this figure: a placement, its laps' strong beats, joins, band
            return realise({fig: {v: c}}, [f if f == fig else -1 for f in plan], ep, key, dict(here), bar0) is not None
        leads = [c for c in pools["lead"] if c[0] not in used and len(v1.families(c)) >= 2
                 and v1.families(c)[0] not in opened[-1:]]
        rng.shuffle(leads)
        leads = [c for c in leads[:600] if fits(c, lead_v)]
        unders = [c for c in pools["bass"] if c[0] not in used] if under_v is not None else [None]
        rng.shuffle(unders)
        unders = unders if under_v is None else [c for c in unders[:600] if fits(c, 2)]
        ok = False
        for lch in leads[:60]:
            for uch in unders[:30]:
                sets = {lead_v: lch} | ({} if uch is None else {2: uch})
                trial = {**fig_sets, fig: sets}
                part = realise(trial, plan, ep, key, dict(prev), bar0)
                if part is None or unisons(part) or (hard(context + part) - base):
                    TALLY[(ep["lo"], fig, "lead+under", "seat/beat/join" if part is None else "unison" if unisons(part) else "gate")] = TALLY.get((ep["lo"], fig, "lead+under", "seat/beat/join" if part is None else "unison" if unisons(part) else "gate"), 0) + 1
                    continue
                for fch in follower_options(fig, plan, lead_v, lch, pools, used, rest_v, foll_v, rng):
                    full_sets = {**trial, fig: {**sets, **({} if fch is None else {foll_v: fch})}}
                    full = realise(full_sets, plan, ep, key, dict(prev), bar0)
                    why = "seat/beat/join" if full is None else "unison" if unisons(full) else "landing" if (last and not v2.lands(full, nxt)) else "gate" if hard(context + full) - base else ""
                    if why:
                        TALLY[(ep["lo"], fig, "follower", why)] = TALLY.get((ep["lo"], fig, "follower", why), 0) + 1
                        continue
                    fig_sets = full_sets
                    used.update(x[0] for x in (lch, uch, fch) if x is not None and x[0] != "imit")
                    opened.append(v1.families(lch)[0])
                    follow = "rests" if fch is None else ("imitates" if fch[0] == "imit" else fch[0])
                    labels.append(f"{'ABC'[fig]}: lead track {lead_v} {lch[0]} / pedal "
                                  f"{'rests' if uch is None else uch[0]} / track {foll_v} {follow}")
                    ok = True
                    break
                if ok:
                    break
            if ok:
                break
        if not ok:
            print("FAIL", ep["lo"], "fig", fig, sorted(((v, k[2], k[3]) for k, v in TALLY.items() if k[0] == ep["lo"] and k[1] == fig), reverse=True))
            return None
    return realise(fig_sets, plan, ep, key, dict(prev), bar0), "; ".join(labels)


def figure_prev(fig_sets, plan, ep, key, prev, bar0) -> dict[int, int]:
    """Each part's last pitch after the figures already chosen (the joins a new figure starts from)."""
    if not fig_sets:
        return {}
    done = realise(fig_sets, plan, ep, key, dict(prev), bar0) or []
    out = {}
    for n in sorted(done, key=lambda x: x.onset):
        out[n.voice] = n.pitch
    return out


def follower_options(fig, plan, src, lch, pools, used, rest_v, foll_v, rng):
    """None where the follower is the resting manual in the last figure; an imitation of the leader in the first
    figure; an independent complementary chain otherwise."""
    if fig == max(plan) and foll_v == rest_v:
        return [None]
    if fig == 0:
        return [("imit", src, s, o) for s, o in IMITATIONS]
    own = [c for c in pools["foll"] if c[0] not in used
           and len(v1.attack_set(c) & v1.attack_set(lch)) / len(c[1]) <= 0.6]
    rng.shuffle(own)
    return own[:40]


def main(argv: list[str]) -> int:
    piece, stem, out_dir = Path(argv[0]), argv[1], Path(argv[2])
    name = piece.name
    notes = read_note(piece / f"{name}.note")
    lines = row_lines(stem)
    wins = v2.windows(lines)
    cs = cells(lines)
    def keep(c): return v2.span_ok(c) and not v2.verbatim(c, wins) and not rocks(c)
    pools = {
        "lead": [c for c in chains(cs, min_dur=F(1, 16), max_notes=12, min_notes=8) if keep(c)],
        "foll": [c for c in chains(cs, min_dur=F(1, 16), max_notes=7, min_notes=4, stall=F(1, 4)) if keep(c)],
        "bass": [c for c in chains(cs + [(lab + "a", tuple(x * 2 for x in d), st) for lab, d, st in cs
                                         if sum(d, F(0)) <= HALF], min_dur=F(1, 8), max_notes=8, min_notes=3,
                                   stall=F(1, 2))
                 if keep(c) and leaps(c) and v2.no_repeats(c) and all(d % F(1, 8) == 0 for d in c[1])],
    }
    for k in pools:
        pools[k].sort(key=lambda c: (c[0], c[1], c[2]))
    print({k: len(v) for k, v in pools.items()})
    eps = v1.episodes(piece / f"{name}.trace")
    used, opened, report = set(), [], []
    only = int(argv[3]) if len(argv) > 3 else None   # diagnosis: one episode, by its first bar
    for i, ep in enumerate(eps):
        if only is not None and ep["lo"] != only:
            continue
        key = Key(ep["key"])
        bar0, n = ep["lo"] - 1, ep["hi"] - ep["lo"] + 1
        lo, hi = bar0 * BAR, (bar0 + n) * BAR
        context = [cut(x, lo) for x in notes if not (lo <= x.onset < hi) and lo - 2 * BAR <= x.onset < hi + 2 * BAR]
        base = hard(context)
        nxt = {v: min((x for x in notes if x.voice == v and x.onset >= hi), key=lambda x: x.onset, default=None)
               for v in (0, 1, 2)}
        prev = {v: max((x for x in notes if x.voice == v and x.onset < lo), key=lambda x: x.onset).pitch for v in (0, 1, 2)}
        entry = v2.next_entry_voice(piece / f"{name}.trace", ep["hi"])
        a, b = (0, 1) if i % 2 == 0 else (1, 0)   # lawcheck: L028 the manuals alternate by episode count
        rest_v = entry if entry is not None else b
        plan = [0] * min(2, n - 1) + [1] * max(0, n - 1 - min(2, n - 1)) + [2]
        last_lead = b if rest_v == a else a
        roles = {0: (a, b), 1: (b, a), 2: (last_lead, a if last_lead == b else b)}
        got = None
        for attempt in range(10):   # the same design, its pools reshuffled
            got = search(ep, key, bar0, plan, roles, prev, context, base, pools, used, nxt, rest_v, opened)
            if got is not None:
                break
            used.add(f"reshuffle{i}.{attempt}")
        if got is None:
            report.append(f"bars {ep['lo']}-{ep['hi']}: REFUSED -- no figure set meets the rules (the old march sounds)")
            continue
        new, labels = got
        notes = [cut(x, lo) for x in notes if not (lo <= x.onset < hi)] + new
        report.append(f"bars {ep['lo']}-{ep['hi']} ({ep['key']}), next entry in track {entry}, resting in the last "
                      f"bar: track {rest_v}; {labels}")
    out_dir.mkdir(parents=True, exist_ok=True)
    v1.write_note(sorted(notes, key=lambda x: (x.onset, x.voice, x.pitch)), out_dir / f"{name}.note")
    v1.write_mid(notes, piece / f"{name}.mid", out_dir / f"{name}.mid")
    (out_dir / "episodes.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
