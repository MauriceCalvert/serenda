"""Device-analyser, Part 3 -- RELATIONS: turn the discovered vocabulary into a GRAMMAR.

Operator 2026-07-13. After Part 1 (decorate, device_probe.py) and Part 2 (discover
figures/devices/rules), this reads the discovery output and extracts the RELATIONS a
device-scheduling composer needs -- grounded in the corpus, not invented:

  1. CHRONOLOGY  -- each item's mean position (0=open..1=close): the state->develop->close arc.
  2. HIERARCHY   -- device SPAN contains which figures (device = a scheduler of figures);
                    rules carry no span -> piece-wide GOVERNANCE.
  3. SCHEDULE    -- device->device transition probabilities (with START/END): what follows what.
  4. FIGURE-ORDER  -- each figure's mean RELATIVE position inside the devices that contain it.

The pure computation half of the banalyser Part-3 move (the CLI, work-set/corpus resolution, and
the printable report live in the sibling `device_relations_cli.py`, run as
`python -m analysis.device.device_relations_cli`). Pure over the Part-2 discovery JSON:
`grammar(pieces, conn)` emits the grammar dict. Deterministic. The corpus connection is passed IN
(the CLI resolves it via `analysis.io.worksets`, exactly as `run.py` -- never a hardcoded DB path).
"""
from __future__ import annotations

import collections
import sqlite3

from analysis.device.device_bars import parse_bars, span, total_bars

# The core (non-rare) devices/figures the schedule is reported over; .x frontier items are
# kept in the data but excluded from the transition matrix so it is not noise-dominated.
_CORE_DEV = ("D.imitate", "D.trade", "D.modulate", "D.sequence.down", "D.sequence.up",
             "D.pedal", "D.solo", "D.close")


def chronology(pieces: list[dict], conn: sqlite3.Connection) -> dict:
    pos: dict[str, list[float]] = collections.defaultdict(list)
    for p in pieces:
        tb = total_bars(conn, p["piece_id"])
        for cat in ("figures", "devices"):
            for it in p.get(cat, []) or []:
                sp = span(it)
                if sp:
                    pos[it["name"].strip()].append(sp[0] / tb)
    return {k: sum(v) / len(v) for k, v in pos.items() if len(v) >= 4}


def hierarchy(pieces: list[dict]) -> dict:
    contain: collections.Counter = collections.Counter()
    inside = free = 0
    for p in pieces:
        devs = [(d["name"].strip(), s) for d in p.get("devices", []) or []
                if (s := parse_bars(d.get("bars", "")))]
        for v in p.get("figures", []) or []:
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
    bigram, from_ct = collections.Counter(), collections.Counter()
    for p in pieces:
        devs = sorted(((d["name"].strip(), span(d)) for d in p.get("devices", []) or []),
                      key=lambda x: (x[1][0] if x[1] else 1e9))
        seq = ["START"] + [n for n, s in devs if s and n in _CORE_DEV] + ["END"]
        for a, b in zip(seq, seq[1:]):
            bigram[(a, b)] += 1
            from_ct[a] += 1
    probs: dict[str, list] = {}
    for (a, b), n in bigram.items():
        probs.setdefault(a, []).append((b, round(n / from_ct[a], 2), n))
    return {a: sorted(v, key=lambda x: -x[1]) for a, v in probs.items()}


def figure_order(pieces: list[dict]) -> dict:
    """For each device type, each contained figure's mean RELATIVE position in the device
    span (0=device start, 1=device end) -- the order figures unfold inside a device."""
    rel: dict[tuple, list[float]] = collections.defaultdict(list)
    for p in pieces:
        for d in p.get("devices", []) or []:
            dsp = span(d)
            if not dsp or dsp[1] == dsp[0]:
                continue
            for v in p.get("figures", []) or []:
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


def grammar(pieces: list[dict], conn: sqlite3.Connection) -> dict:
    """The device grammar (chronology/hierarchy/schedule/figure_order/rules) over `pieces`, using an
    already-open corpus connection (the harness resolves + opens it; no hardcoded DB path)."""
    rules = collections.Counter(r["name"].strip() for p in pieces for r in p.get("rules", []) or [])
    return {
        "chronology": chronology(pieces, conn),
        "hierarchy": hierarchy(pieces),
        "schedule": schedule(pieces),
        "figure_order": figure_order(pieces),
        "rules_global": rules.most_common(6),
    }


