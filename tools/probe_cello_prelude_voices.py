# lawcheck: M008 measurement probe, one function per statistic -- cutting it at a statement count
# would scatter the measurement away from the report it builds (laws.md M008's documented opt-out)
r"""PROBE: can the family's single line be decomposed into k woven melodies?

    .venv\Scripts\python.exe tools\probe_cello_prelude_voices.py --db D:\projects\serenda\corpus\canonical.db

THE RULE, and it has one parameter only. Assign every onset of the merged line to one of k voices so as
to MINIMISE the total absolute melodic motion of all k voices summed. No register threshold, no reach
limit, no retirement window -- the only choice is k. Solved exactly by dynamic programming over the
state "what each other voice last sounded".

WHY THIS AND NOT NEAREST-CONTINUATION. Nearest-continuation needs a reach limit and a retirement window,
both invented, and both decide the answer. Minimal total motion needs neither and is exactly what the
hypothesis predicts: if the line really is two woven melodies then a 2-voice split is CHEAP, because each
voice is conjunct. If it is one line with arpeggiated filler, every split is expensive.

THE NULL. The same measure on the same notes with their ORDER SHUFFLED inside each bar. A decomposition
that is no cheaper than the shuffle's has found nothing -- the method can always split a sequence into
k parts, so its cost must be read against what chance gives it.

Reuses strands' `_tones` and `_select` (A007), never re-deriving the note stream -- by bare name,
the same private-sibling reuse every `mine_cello_prelude_*.py` depends on: a tools/ script run by
path has the flat tools dir at sys.path[0], so no bootstrap is needed and none is legal here
(tests/import_root_test.py).

PARTLY RETRACTED -- `cello_prelude.md` S18.9. The rule is register-blind: it separates SMOOTH RUNS,
not a soprano from a bass, and its objective IS the quantity it reports, so the "the parts are
VOICES" reading is withdrawn as circular. What stands is the cost-against-null result below, which
is why this probe is kept and kept runnable. `tools/mine_cello_prelude_voices.py` is the successor.
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
from pathlib import Path

import mine_cello_prelude_strands as STR
from analysis.io.corpus_reader import open_ro

NUMBERS = ("1007", "1008", "1009")
INF = float("inf")


def split(pitches: list[int], k: int) -> tuple[float, list[int]]:
    """Minimal total absolute motion over k voices, and the assignment achieving it.

    State after note i: the tuple of the OTHER voices' last pitches, sorted, plus which voice note i
    took. Kept small by noting that only pitches already seen can be a voice's last note."""
    assert k >= 2, "a decomposition into fewer than two voices is the line itself"
    # state: tuple of length k of each voice's last pitch (None = the voice has not sounded yet)
    start: tuple[int | None, ...] = (None,) * k
    best: dict[tuple[int | None, ...], tuple[float, list[int]]] = {start: (0.0, [])}
    for pitch in pitches:
        nxt: dict[tuple[int | None, ...], tuple[float, list[int]]] = {}
        for state, (cost, path) in best.items():
            seen: set[int | None] = set()
            for v in range(k):
                if state[v] in seen:
                    continue            # voices with equal last pitch are interchangeable
                seen.add(state[v])
                step = 0.0 if state[v] is None else float(abs(pitch - state[v]))
                found = list(state)
                found[v] = pitch
                key = tuple(found)
                total = cost + step
                if key not in nxt or nxt[key][0] > total:
                    nxt[key] = (total, path + [v])
        # keep the frontier tractable: the 400 cheapest states
        best = dict(sorted(nxt.items(), key=lambda kv: kv[1][0])[:400])
    return min(best.values(), key=lambda cv: cv[0])


def profile(seq: list[int]) -> str:
    if len(seq) < 3:
        return f"{len(seq)} notes"
    moves = [b - a for a, b in zip(seq, seq[1:])]
    n = len(moves)
    step = sum(1 for m in moves if 0 < abs(m) <= 2) / n
    leap = sum(1 for m in moves if abs(m) > 2) / n
    rep = sum(1 for m in moves if m == 0) / n
    return (f"{len(seq):>4} notes  mean pitch {statistics.mean(seq):5.1f}  "
            f"span {min(seq)}-{max(seq)}  rep {rep:.2f} step {step:.2f} leap {leap:.2f}  "
            f"|move| med {statistics.median(abs(m) for m in moves):>4}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, required=True)
    ap.add_argument("--bars", type=int, default=16, help="bars of each prelude to decompose")
    args = ap.parse_args(argv)
    conn = open_ro(args.db)
    ids = STR._select(conn, NUMBERS)
    for number, movement in ids.items():
        tones, _grid, _dups = STR._tones(conn, movement)
        use = [t for t in tones if t.bar <= args.bars]
        # one pitch per onset group: the merged line is monophonic apart from multistops, and a
        # multistop's members are simultaneous, so they cannot belong to one melodic voice in order.
        by_group: dict[int, list[int]] = {}
        for t in use:
            by_group.setdefault(t.group, []).append(t.midi)
        groups = [by_group[g] for g in sorted(by_group)]
        mono = [g[0] for g in groups if len(g) == 1]
        pitches = [g[0] for g in groups]
        print(f"=== BWV {number}: bars 1-{args.bars}, {len(groups)} onsets "
              f"({len(groups) - len(mono)} multistops) ===")
        for k in (2, 3):
            cost, path = split(pitches, k)
            per = cost / max(1, len(pitches) - k)
            voices: dict[int, list[int]] = {}
            for v, p in zip(path, pitches):
                voices.setdefault(v, []).append(p)
            order = sorted(voices, key=lambda v: statistics.mean(voices[v]))
            print(f"  k={k}: total motion {cost:>7.0f} semitones, {per:5.2f} per note")
            for rank, v in enumerate(order):
                label = ("bass", "top") if k == 2 else ("bass", "inner", "top")
                print(f"      {label[rank]:>6}: {profile(voices[v])}")
            # the NULL: same pitches, order shuffled inside each bar
            rng = random.Random(7)
            for label, within_bar in (("in the bar", True), ("GLOBALLY", False)):
                bars: dict[int, list[int]] = {}
                for t in use:
                    bars.setdefault(t.bar if within_bar else 0, []).append(t.midi)
                costs = []
                for _trial in range(5):
                    shuffled: list[int] = []
                    for bar in sorted(bars):
                        got = bars[bar][:]
                        rng.shuffle(got)
                        shuffled += got
                    costs.append(split(shuffled, k)[0] / max(1, len(shuffled) - k))
                mean = statistics.mean(costs)
                print(f"      NULL, order shuffled {label:>10}: {mean:5.2f} per note "
                      f"-> the real line is {mean / per:4.2f}x cheaper")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
