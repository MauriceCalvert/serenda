# lawcheck: M008 a measurement script: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""OUR episodes on the same instrument as `bach_episodes.py`: the same segmentation (subject = the first part's notes
before the second part enters; entries = full statements; episodes = the gaps) and the same per-episode reads, over
`.note` files (offset,midi,duration,track,bar,beat,pitch). No tHarmony for ours: the harmony read is left out.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\our_episodes.py <label> <file.note> [<file.note> ...]
"""
from __future__ import annotations

import csv
import json
import math
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bach_episodes as be  # noqa: E402
from common.constants import NOTE_LETTERS  # noqa: E402


@dataclass(frozen=True)
class N:
    onset: Fraction
    end: Fraction
    midi: int
    pos: int


def pos_of(name: str) -> int:
    letter, rest = name[0], name[1:]
    octave = int(rest.lstrip("#b"))
    return octave * 7 + NOTE_LETTERS.index(letter)


def read_note(path: Path) -> tuple[dict, tuple[int, int]]:
    parts: dict[int, dict[Fraction, list[N]]] = {}
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)]
    for r in rows:
        on = Fraction(r["offset"]).limit_denominator(192)
        d = Fraction(r["duration"]).limit_denominator(192)
        parts.setdefault(int(r["track"]), {}).setdefault(on, []).append(N(on, on + d, int(r["midi"]), pos_of(r["pitch"])))
    out = {t: tuple(tuple(sorted(at, key=lambda x: -x.midi)) for _, at in sorted(ons.items())) for t, ons in sorted(parts.items())}
    return out, (4, 4)


def measure_file(path: Path, label: str) -> dict:
    parts, (num, den) = read_note(path)
    lines = be.lines_of(parts)
    first = {t: ln[0].onset for t, ln in lines.items()}
    lead = min(first, key=first.get)
    answer = min(v for t, v in first.items() if t != lead)
    subject = tuple(n for n in lines[lead] if n.onset < answer)
    bar, beat = Fraction(num, den), be.beat_of(num, den)
    length = answer - subject[0].onset
    found = be.entries(lines, subject)
    spans = []
    for onset, _o in found:
        if spans and onset <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], onset + length)
        else:
            spans.append([onset, onset + length])
    end = max(n.end for ln in lines.values() for n in ln)
    first_in, repeat_at = {}, None
    for onset, o in found:
        if o in first_in and repeat_at is None:
            repeat_at = onset
        first_in.setdefault(o, onset)
    cands = [t for t in (max(first_in.values()) if len(first_in) >= 2 else None, repeat_at) if t is not None]
    all_in = min(cands) if cands else None
    cs = tuple(n for n in lines[lead] if answer <= n.onset < answer + length)
    sources = {"head": subject[:math.ceil(len(subject) / 2)], "tail": subject[len(subject) // 2:], "cs": cs}
    units = [bar, bar / 2, beat]
    eps = []
    for lo, hi in [(a[1], b[0]) for a, b in zip(spans, spans[1:])] + [(spans[-1][1], end)]:
        if hi - lo < bar / 2:
            continue
        kind = "coda" if hi == end else ("exposition" if all_in is None or lo < all_in else "middle")
        mats = {o: be.material(be.inside(ln, lo, hi), sources) for o, ln in lines.items()}
        stats = {o: be.part_stats(ln, lo, hi, beat, mats[o]) for o, ln in lines.items()}
        order = sorted(stats, key=lambda o: -stats[o]["attacks"])
        leader, follower = order[0], order[1]
        susp = be.suspensions(lines, lo, hi, bar, num)
        eps.append({
            "lo": float(lo), "hi": float(hi), "bars": float((hi - lo) / bar), "kind": kind,
            "bar_from": float(lo / bar) + 1, "roles": {"leader": leader, "follower": follower, "others": order[2:]},
            "parts": stats, "density_ratio": stats[leader]["attacks"] / max(1, stats[follower]["attacks"]),
            "interlock": be.interlock(lines[follower], lines[leader], lo, hi),
            "laps": {o: be.lap_runs(ln, lo, hi, units) for o, ln in lines.items()},
            "imitation": be.imitations(lines, lo, hi, bar, beat),
            "motion": dict(be.motion(lines[leader], lines[follower], lo, hi)),
            "suspensions": {o: susp.get(o, 0) for o in lines},
            "harmony": {"steps": [], "key_from": None, "key_to": None},
            "thinning": be.thinning(lines, lo, hi, beat),
            "beat_grind": dict(be.beat_grind(lines, lo, hi, beat, bar / 2 if num % 2 == 0 else bar)),  # lawcheck: L028 a metre numerator's parity picks the strong-beat grid, as be.strong_beats
        })
    return {"movement": path.stem, "bwv": path.stem, "title": "", "pop": label, "metre": f"{num}/{den}",
            "parts": len(lines), "subject_notes": len(subject), "subject_length_bars": float(length / bar),
            "entries": [(float(o / bar) + 1, p) for o, p in found], "episodes": eps}


def main(argv: list[str]) -> int:
    label, files = argv[0], [Path(a) for a in argv[1:]]
    results = [measure_file(p, label) for p in files]
    out = be.OUT / f"our_episodes_{label}.json"
    out.write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
    for r in results:
        print(r["movement"], "subject notes", r["subject_notes"], "entries", len(r["entries"]),
              "episodes", [(round(e["bar_from"], 1), round(e["bars"], 1), e["kind"]) for e in r["episodes"]])
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
