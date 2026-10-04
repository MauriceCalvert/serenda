# lawcheck: M008 a measurement report: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""Aggregate `bach_episodes.json` per population into the step-2 answers (design_fortspinnung.md S1).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\bach_episodes_report.py [--kind middle|exposition|all]
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "fortspinnung"
POP_ORDER = ["wtc4", "wtc3", "sinfonias", "organ_trios", "trio_sonatas", "inventions"]


def q(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def qs(xs, fmt="{:.2f}"):
    if not xs:
        return "-"
    return "/".join(fmt.format(q(xs, p)) for p in (0.1, 0.5, 0.9))


def share(c: Counter, keys) -> str:
    tot = sum(c.values())
    return ", ".join(f"{k} {c.get(k, 0) / tot:.2f}" for k in keys) if tot else "-"


def mat_class(label: str) -> str:
    if label == "free":
        return "free"
    base = label.split("~")[0].split("+")[0]
    return base + ("(generic)" if label.endswith("+generic") else "")


def role_of(ep: dict, part: str) -> str:
    r = ep["roles"]
    return "leader" if int(part) == r["leader"] else "follower" if int(part) == r["follower"] else "other"


def report(results: list[dict], kind: str) -> list[str]:
    out: list[str] = []
    by_pop = defaultdict(list)
    for r in results:
        by_pop[r["pop"]].append(r)
    for pop in POP_ORDER + sorted(p for p in by_pop if p not in POP_ORDER):
        rs = by_pop.get(pop, [])
        if not rs:
            continue
        measured = [r for r in rs if "episodes" in r]
        skips = Counter(r["skip"].split(":")[0] for r in rs if "skip" in r)
        eps = [(r, e) for r in measured for e in r["episodes"] if kind == "all" or e["kind"] == kind]
        out.append(f"## {pop}: {len(rs)} movements, {len(measured)} measured, skipped {dict(skips)}; {len(eps)} {kind} "
                   f"episodes")
        if not eps:
            continue
        out.append(f"- entries per movement p10/50/90: {qs([len(r['entries']) for r in measured], '{:.0f}')}; subject "
                   f"bars {qs([r['subject_length_bars'] for r in measured])}; parts {Counter(r['parts'] for r in measured)}")
        ep_time = sum(e["bars"] for r in measured for e in r["episodes"] if e["kind"] in ("middle", "exposition"))
        tot = sum(e["hi"] for r in measured for e in r["episodes"] if e["kind"] == "coda") or 1
        out.append(f"- episode length bars p10/50/90: {qs([e['bars'] for _, e in eps])}")
        # material by role
        mats = defaultdict(Counter)
        for _, e in eps:
            for part, st in e["parts"].items():
                for lab, n in st["material"].items():
                    mats[role_of(e, part)][mat_class(lab)] += n
        keys = ["head", "head(generic)", "tail", "tail(generic)", "cs", "cs(generic)", "free"]
        for role in ("leader", "follower", "other"):
            out.append(f"- material {role}: {share(mats[role], keys)} (n={sum(mats[role].values())})")
        inv = Counter()
        for _, e in eps:
            for st in e["parts"].values():
                for lab, n in st["material"].items():
                    if lab != "free":
                        inv["inv" if "~inv" in lab else "direct"] += n
                        inv["dim" if "~dim" in lab else "aug" if "~aug" in lab else "at value"] += n
        out.append(f"- of matched notes: {share(inv, ['direct', 'inv'])}; {share(inv, ['at value', 'dim', 'aug'])}")
        # laps
        runs = [(role_of(e, part), run, e) for _, e in eps for part, rs_ in e["laps"].items() for run in rs_]
        with_laps = sum(1 for _, e in eps if any(e["laps"].values()))
        out.append(f"- episodes with a lap run (any part): {with_laps / len(eps):.2f}; runs {len(runs)}; by role "
                   f"{dict(Counter(r for r, _, _ in runs))}")
        if runs:
            r0 = runs
            unit_bars = Counter()
            for _, run, e in r0:
                bar = (e["hi"] - e["lo"]) / e["bars"]
                unit_bars[round(run["unit"] / bar, 3)] += 1
            out.append(f"- run unit (bars): {dict(sorted(unit_bars.items()))}; laps {dict(sorted(Counter(min(run['laps'], 6) for _, run, _ in r0).items()))} (6 = 6+)")
            steps = Counter(s for _, run, _ in r0 for s in run["steps"])
            out.append(f"- lap step (diatonic, signed): {dict(sorted(steps.items()))}")
            const = sum(1 for _, run, _ in r0 if len(set(run["steps"])) == 1)
            out.append(f"- constant-step runs {const / len(r0):.2f}; next after the run: "
                       f"{share(Counter(run['next'] for _, run, _ in r0), ['shrink', 'episode_end', 'other'])}")
            cover = defaultdict(list)
            for _, e in eps:
                span = e["hi"] - e["lo"]
                for part, rs_ in e["laps"].items():
                    cover[role_of(e, part)].append(sum(r["laps"] * r["unit"] for r in rs_) / span)
            out.append("- share of a part's episode time inside lap runs p10/50/90: " + "; ".join(
                f"{role} {qs(v)}" for role, v in sorted(cover.items())) + f"; runs per part per episode "
                f"{len(r0) / sum(len(e['laps']) for _, e in eps):.2f}")
            big = [run for _, run, _ in r0 if run["laps"] >= 3]
            out.append(f"- runs of >= 3 laps {len(big) / len(r0):.2f}; leader runs with >= 3 laps "
                       f"{sum(1 for r, run, _ in r0 if r == 'leader' and run['laps'] >= 3) / max(1, sum(1 for r, _, _ in r0 if r == 'leader')):.2f}")
        # imitation
        imit = [i for _, e in eps for i in e["imitation"]]
        with_imit = sum(1 for _, e in eps if e["imitation"])
        out.append(f"- episodes with imitation between parts: {with_imit / len(eps):.2f}; delay beats p10/50/90 "
                   f"{qs([i['delay_beats'] for i in imit])}; interval (diatonic mod 7) "
                   f"{dict(sorted(Counter(i['interval'] % 7 for i in imit).items()))}")
        # density, motion
        out.append(f"- leader/follower attack ratio p10/50/90: {qs([e['density_ratio'] for _, e in eps])}; per beat "
                   f"leader {qs([e['parts'][str(e['roles']['leader'])]['per_beat'] for _, e in eps])} follower "
                   f"{qs([e['parts'][str(e['roles']['follower'])]['per_beat'] for _, e in eps])}")
        out.append(f"- INTERLOCK (follower attacks struck with the leader) p10/50/90: {qs([e['interlock'] for _, e in eps if e.get('interlock') is not None])}")
        mot = Counter()
        for _, e in eps:
            mot.update(e["motion"])
        out.append(f"- leader vs follower motion: {share(mot, ['contrary', 'similar', 'oblique'])}")
        # other parts
        others = [(e, st) for _, e in eps for part, st in e["parts"].items() if role_of(e, part) == "other"]
        if others:
            holds = [h for _, st in others for h in st["holds_beats"]]
            out.append(f"- OTHER parts: sounding {qs([st['sounding'] for _, st in others])}; held(>=2 beats) "
                       f"{qs([st['held'] for _, st in others])}; attacks/beat {qs([st['per_beat'] for _, st in others])}; "
                       f"stepwise {qs([st['stepwise'] for _, st in others if st['stepwise'] is not None])}")
            out.append(f"- OTHER note lengths (beats) p10/50/90 {qs(holds)}; share >= 2 beats "
                       f"{sum(h >= 2 for h in holds) / max(1, len(holds)):.2f}; >= 4 beats {sum(h >= 4 for h in holds) / max(1, len(holds)):.2f}")
        fol = [st for _, e in eps for part, st in e["parts"].items() if role_of(e, part) == "follower"]
        out.append(f"- FOLLOWER: sounding {qs([st['sounding'] for st in fol])}; held {qs([st['held'] for st in fol])}; "
                   f"stepwise {qs([st['stepwise'] for st in fol if st['stepwise'] is not None])}")
        # suspensions
        sus = Counter()
        bars = sum(e["bars"] for _, e in eps)
        for _, e in eps:
            for part, n in e["suspensions"].items():
                sus[role_of(e, part)] += n
        out.append(f"- suspensions per episode bar: {sum(sus.values()) / bars:.2f}; by role {dict(sus)}")
        # harmony
        hs = Counter(s for _, e in eps for s in e["harmony"]["steps"] if s != 0)
        out.append(f"- root steps per half bar (non-zero, folded): step(+-1) {(hs[1] + hs[-1]) / max(1, sum(hs.values())):.2f}, "
                   f"third(+-2) {(hs[2] + hs[-2]) / max(1, sum(hs.values())):.2f}, fourth/fifth(+-3) "
                   f"{(hs[3] + hs[-3]) / max(1, sum(hs.values())):.2f}; held half bars "
                   f"{sum(1 for _, e in eps for s in e['harmony']['steps'] if s == 0) / max(1, sum(len(e['harmony']['steps']) for _, e in eps)):.2f}")
        kc = sum(1 for _, e in eps if e["harmony"]["key_from"] != e["harmony"]["key_to"])
        out.append(f"- episodes ending in another key: {kc / len(eps):.2f}")
        # thinning
        th = [(e["thinning"]["first_half"], e["thinning"]["last_quarter"]) for _, e in eps]
        rest = Counter()
        for _, e in eps:
            for part, b in e["thinning"]["longest_rest_beats"].items():
                if b >= 2:
                    rest[role_of(e, part)] += 1
        out.append(f"- parts sounding: first half {statistics.mean(a for a, _ in th):.2f}, last quarter "
                   f"{statistics.mean(b for _, b in th):.2f}; episodes with a part resting >= 2 beats "
                   f"{sum(1 for _, e in eps if any(b >= 2 for b in e['thinning']['longest_rest_beats'].values())) / len(eps):.2f} "
                   f"(by role {dict(rest)})")
        out.append("")
    return out


def main(argv: list[str]) -> int:
    kind = argv[argv.index("--kind") + 1] if "--kind" in argv else "middle"
    name = argv[argv.index("--json") + 1] if "--json" in argv else "bach_episodes.json"
    results = json.loads((OUT / name).read_text(encoding="utf-8"))
    lines = report(results, kind)
    (OUT / f"{Path(name).stem}_{kind}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
