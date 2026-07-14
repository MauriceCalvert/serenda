"""Device-analyser, Part 3 -- RELATIONS: turn the discovered vocabulary into a GRAMMAR.

Operator 2026-07-13. After Part 1 (decorate, device_probe.py) and Part 2 (discover
verbs/devices/rules), this reads the discovery output and extracts the RELATIONS a
device-scheduling composer needs -- grounded in the corpus, not invented:

  1. CHRONOLOGY  -- each item's mean position (0=open..1=close): the state->develop->close arc.
  2. HIERARCHY   -- device SPAN contains which verbs (device = a scheduler of verbs);
                    rules carry no span -> piece-wide GOVERNANCE.
  3. SCHEDULE    -- device->device transition probabilities (with START/END): what follows what.
  4. VERB-ORDER  -- each verb's mean RELATIVE position inside the devices that contain it.

Designed to fold into the banalyser harness (a new move alongside form_digest/opening):
pure, reads the Part-2 JSON, emits a `grammar` dict + a printable report. Deterministic.

  python -m analysis.device_relations analysis/prelude_devices/discovery/discovery_raw.json
"""
from __future__ import annotations

import collections
import json
import re
import sqlite3
import sys

_DB = r"D:\projects\Barok\barok\source\serenda\gestures\corpus\bach.db"
# The core (non-rare) devices/verbs the schedule is reported over; .x frontier items are
# kept in the data but excluded from the transition matrix so it is not noise-dominated.
_CORE_DEV = ("D.imitate", "D.trade", "D.modulate", "D.sequence.down", "D.sequence.up",
             "D.pedal", "D.solo", "D.close")


def parse_bars(s: object) -> set[int]:
    """The set of bar numbers a 'bars' string references (ranges a-b, lists, voice-prefixed)."""
    if not s:
        return set()
    out: set[int] = set()
    clean = re.sub(r"[A-Za-z]+\s*:", "", str(s))
    for tok in re.split(r"[;,]", clean):
        m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", tok)
        if m:
            out.update(range(int(m.group(1)), int(m.group(2)) + 1))
        elif tok.strip().isdigit():
            out.add(int(tok.strip()))
    return out


def total_bars(conn: sqlite3.Connection, pid: int) -> int:
    r = conn.execute("SELECT MAX(n.bar) FROM tNote n JOIN tTrack t ON n.track=t.ID "
                     "WHERE t.piece=:p", {"p": pid}).fetchone()
    return int(r[0]) if r and r[0] else 1


def _span(item: dict) -> "tuple[int, int] | None":
    bs = parse_bars(item.get("bars", ""))
    return (min(bs), max(bs)) if bs else None


def chronology(pieces: list[dict], conn: sqlite3.Connection) -> dict:
    pos: dict[str, list[float]] = collections.defaultdict(list)
    for p in pieces:
        tb = total_bars(conn, p["piece_id"])
        for cat in ("verbs", "devices"):
            for it in p.get(cat, []) or []:
                sp = _span(it)
                if sp:
                    pos[it["name"].strip()].append(sp[0] / tb)
    return {k: sum(v) / len(v) for k, v in pos.items() if len(v) >= 4}


def hierarchy(pieces: list[dict]) -> dict:
    contain: collections.Counter = collections.Counter()
    inside = free = 0
    for p in pieces:
        devs = [(d["name"].strip(), parse_bars(d.get("bars", ""))) for d in p.get("devices", []) or []]
        devs = [(n, s) for n, s in devs if s]
        for v in p.get("verbs", []) or []:
            vs = parse_bars(v.get("bars", ""))
            if not vs:
                continue
            hit = False
            for dn, ds in devs:
                if ds & vs:
                    contain[(dn, v["name"].strip())] += 1
                    hit = True
            inside, free = (inside + 1, free) if hit else (inside, free + 1)
    payload: dict[str, list] = collections.defaultdict(list)
    for (dn, vn), n in contain.most_common():
        payload[dn].append((vn, n))
    return {"contain_pct": round(100 * inside / (inside + free)) if inside + free else 0,
            "payload": {k: v[:6] for k, v in payload.items()}}


def schedule(pieces: list[dict]) -> dict:
    """Device->device bigrams over each piece's devices ordered by start bar (core devices
    only), bracketed by START/END. Returns per-predecessor successor probabilities."""
    bigram: collections.Counter = collections.Counter()
    from_ct: collections.Counter = collections.Counter()
    for p in pieces:
        devs = sorted(((d["name"].strip(), _span(d)) for d in p.get("devices", []) or []),
                      key=lambda x: (x[1][0] if x[1] else 1e9))
        seq = ["START"] + [n for n, s in devs if s and n in _CORE_DEV] + ["END"]
        for a, b in zip(seq, seq[1:]):
            bigram[(a, b)] += 1
            from_ct[a] += 1
    probs: dict[str, list] = {}
    for (a, b), n in bigram.items():
        probs.setdefault(a, []).append((b, round(n / from_ct[a], 2), n))
    return {a: sorted(v, key=lambda x: -x[1]) for a, v in probs.items()}


def verb_order(pieces: list[dict]) -> dict:
    """For each device type, each contained verb's mean RELATIVE position in the device
    span (0=device start, 1=device end) -- the order verbs unfold inside a device."""
    rel: dict[tuple, list[float]] = collections.defaultdict(list)
    for p in pieces:
        for d in p.get("devices", []) or []:
            dsp = _span(d)
            if not dsp or dsp[1] == dsp[0]:
                continue
            for v in p.get("verbs", []) or []:
                vs = parse_bars(v.get("bars", ""))
                inside = [b for b in vs if dsp[0] <= b <= dsp[1]]
                if inside:
                    rel[(d["name"].strip(), v["name"].strip())].append(
                        (min(inside) - dsp[0]) / (dsp[1] - dsp[0]))
    out: dict[str, list] = collections.defaultdict(list)
    for (dn, vn), xs in rel.items():
        if len(xs) >= 3:
            out[dn].append((vn, round(sum(xs) / len(xs), 2), len(xs)))
    return {k: sorted(v, key=lambda x: x[1]) for k, v in out.items()}


def grammar(pieces: list[dict]) -> dict:
    conn = sqlite3.connect(f"file:{_DB}?mode=ro", uri=True)
    rules = collections.Counter(r["name"].strip() for p in pieces for r in p.get("rules", []) or [])
    return {
        "chronology": chronology(pieces, conn),
        "hierarchy": hierarchy(pieces),
        "schedule": schedule(pieces),
        "verb_order": verb_order(pieces),
        "rules_global": rules.most_common(6),
    }


def report(g: dict) -> str:
    L = ["== SCHEDULE: device -> device (prob, n); START/END bracket the piece =="]
    for a in ["START", "D.imitate", "D.trade", "D.sequence.down", "D.pedal", "D.modulate",
              "D.solo", "D.close"]:
        if a in g["schedule"]:
            top = "  ".join(f"{b}={pr}" for b, pr, _ in g["schedule"][a][:4])
            L.append(f"  {a:16s} -> {top}")
    L.append("\n== VERB-ORDER within each device (mean rel-pos 0=start..1=end) ==")
    for dn in ("D.imitate", "D.trade", "D.sequence.down", "D.pedal", "D.close"):
        if dn in g["verb_order"]:
            seq = " -> ".join(f"{vn.replace('V.','')}@{pos}" for vn, pos, _ in g["verb_order"][dn])
            L.append(f"  {dn:16s}: {seq}")
    return "\n".join(L)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "analysis/prelude_devices/discovery/discovery_raw.json"
    pieces = json.load(open(path, encoding="utf-8"))
    g = grammar(pieces)
    print(report(g))
    out = path.replace("discovery_raw.json", "grammar.json")
    json.dump(g, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"\ngrammar written: {out}")
