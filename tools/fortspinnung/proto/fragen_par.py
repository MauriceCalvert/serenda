# lawcheck: M008 a throwaway audition prototype (not engine code)
"""FRAGEN prototype v3, PARALLEL: each episode's ATTEMPTS (the same design, its pools shuffled by the attempt's seed)
run on 16 workers at once; the lowest-numbered attempt that succeeds is taken (deterministic). Episodes run in order
(each joins from the one before). A refused episode prints every attempt's refusal tally.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\proto\\fragen_par.py <piece dir> <row stem> <out dir> [episode first bar]
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "src", "."]
import fragen_proto as v1  # noqa: E402
import fragen_proto2 as v2  # noqa: E402
import fragen_proto3 as v3  # noqa: E402

WORKERS = 16
ATTEMPTS = 16
_POOLS: dict = {}


def _init(stem: str) -> None:
    lines = v1.row_lines(stem)
    wins = v2.windows(lines)
    cs = v1.cells(lines)
    def keep(c): return v2.span_ok(c) and not v2.verbatim(c, wins) and not v3.rocks(c)
    _POOLS["lead"] = sorted((c for c in v1.chains(cs, min_dur=F(1, 16), max_notes=12, min_notes=8) if keep(c)),
                            key=lambda c: (c[0], c[1], c[2]))
    _POOLS["foll"] = sorted((c for c in v1.chains(cs, min_dur=F(1, 16), max_notes=7, min_notes=4, stall=F(1, 4))
                             if keep(c)), key=lambda c: (c[0], c[1], c[2]))
    _POOLS["bass"] = sorted((c for c in v1.chains(
        cs + [(lab + "a", tuple(x * 2 for x in d), st) for lab, d, st in cs if sum(d, F(0)) <= v3.HALF],
        min_dur=F(1, 8), max_notes=8, min_notes=3, stall=F(1, 2))
        if keep(c) and v3.leaps(c) and v2.no_repeats(c) and all(d % F(1, 8) == 0 for d in c[1])),
        key=lambda c: (c[0], c[1], c[2]))


def _attempt(args):
    ep, key_name, bar0, plan, roles, prev, context, base, used, nxt, rest_v, opened, attempt = args
    v3.TALLY.clear()
    got = v3.search(ep, v1.Key(key_name), bar0, plan, roles, dict(prev), context, base, _POOLS, set(used), nxt,
                    rest_v, list(opened), attempt=attempt)
    return attempt, got, dict(v3.TALLY)


def main(argv: list[str]) -> int:
    piece, stem, out_dir = Path(argv[0]), argv[1], Path(argv[2])
    only = int(argv[3]) if len(argv) > 3 else None
    name = piece.name
    notes = v1.read_note(piece / f"{name}.note")
    eps = v1.episodes(piece / f"{name}.trace")
    used, opened, report = set(), [], []
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_init, initargs=(stem,)) as pool:
        for i, ep in enumerate(eps):
            if only is not None and ep["lo"] != only:
                continue
            bar0, n = ep["lo"] - 1, ep["hi"] - ep["lo"] + 1
            lo, hi = bar0 * v1.BAR, (bar0 + n) * v1.BAR
            context = [v1.cut(x, lo) for x in notes if not (lo <= x.onset < hi) and lo - 2 * v1.BAR <= x.onset < hi + 2 * v1.BAR]
            base = v3.hard(context)
            nxt = {v: min((x for x in notes if x.voice == v and x.onset >= hi), key=lambda x: x.onset, default=None)
                   for v in (0, 1, 2)}
            prev = {v: max((x for x in notes if x.voice == v and x.onset < lo), key=lambda x: x.onset).pitch for v in (0, 1, 2)}
            entry = v2.next_entry_voice(piece / f"{name}.trace", ep["hi"])
            a, b = (0, 1) if i % 2 == 0 else (1, 0)   # lawcheck: L028 the manuals alternate by episode count
            rest_v = entry if entry is not None else b
            plan = [0] * min(2, n - 1) + [1] * max(0, n - 1 - min(2, n - 1)) + [2]
            last_lead = b if rest_v == a else a
            roles = {0: (a, b), 1: (b, a), 2: (last_lead, a if last_lead == b else b)}
            jobs = [(ep, ep["key"], bar0, plan, roles, prev, context, base, frozenset(used), nxt, rest_v, tuple(opened), k)
                    for k in range(ATTEMPTS)]
            results = sorted(pool.map(_attempt, jobs), key=lambda r: r[0])
            win = next((r for r in results if r[1] is not None), None)
            if win is None:
                tally: dict = {}
                for _k, _g, t in results:
                    for key, count in t.items():
                        tally[key[1:]] = tally.get(key[1:], 0) + count
                worst = sorted(((c, k) for k, c in tally.items()), reverse=True)[:6]
                report.append(f"bars {ep['lo']}-{ep['hi']}: REFUSED in all {ATTEMPTS} attempts -- (figure, stage, "
                              f"cause): {worst}")
                continue
            attempt, (new, labels), _t = win
            # the winner's choices enter the memory, as the serial search's do
            for lab in labels.split("; "):
                for part in lab.split(" / "):
                    tok = part.split()[-1]
                    if "+" in tok:
                        used.add(tok)
            opened.extend(v1.families((tok, None, None))[0] for tok in
                          [lab.split(" / ")[0].split()[-1] for lab in labels.split("; ")])
            notes = [v1.cut(x, lo) for x in notes if not (lo <= x.onset < hi)] + new
            report.append(f"bars {ep['lo']}-{ep['hi']} ({ep['key']}) [attempt {attempt}], next entry in track {entry}, "
                          f"resting in the last bar: track {rest_v}; {labels}")
            print(report[-1][:110], flush=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    v1.write_note(sorted(notes, key=lambda x: (x.onset, x.voice, x.pitch)), out_dir / f"{name}.note")
    v1.write_mid(notes, piece / f"{name}.mid", out_dir / f"{name}.mid")
    (out_dir / "episodes.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(r[:300] for r in report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
