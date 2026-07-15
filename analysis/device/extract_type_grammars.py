"""Extract per-TYPE device-schedule grammars from the pooled discovery (operator 2026-07-14).

The 54-prelude pool is not one form: it splits by core device-set into 5 prelude TYPES. This
partitions the discovery and emits one grammar.yaml per type -- meta + schedule{start,
transitions} as FULL-EMPIRICAL mined bigram COUNTS (incl START/END, not tidied) + a per-type
default R (the length knob) + members[] (each member's device PATH, for the lambda fidelity
dial). ONE executor consumes these. Real mined counts only; nothing invented.

  python -m analysis.device.extract_type_grammars       # -> data/grammars/device_schedule/<type>.yaml

Reuses analysis.device.device_relations (DRY): the same parse_bars / _span / total_bars / _CORE_DEV as
the pooled relations pass, so a per-type schedule is exactly the pooled method on that slice.
"""
from __future__ import annotations

import collections
import json
import os
import sqlite3
from pathlib import Path

from analysis.device.device_relations import _CORE_DEV, _span, parse_bars, total_bars
from analysis.io.worksets import default_corpus

_HERE = Path(__file__).resolve().parent          # analysis/device/
_PKG = _HERE.parent                              # analysis/
_REPO = _HERE.parents[1]                          # <repo root>
_DISCOVERY = _PKG / "discovery" / "bach_prelude" / "discovery_raw.json"
# Runtime location: the composer (src/device_schedule) reads its grammars from data/, not
# from the analysis tree. This tool is the data-generation step (like build_samples).
_OUT_DIR = _REPO / "data" / "grammars" / "device_schedule"
# bach.db resolved via the shared corpus resolver (SERENDA_CORPUS or <repo>/gestures/corpus).
_DB = os.path.join(default_corpus(), "bach.db")

# The 5 starting types (operator 2026-07-14: "a good starting point, refine later"). A priority
# cascade over the core device-set gives a clean partition; each row's default R is the length
# knob (mined-tuneable / ear-tuneable -- R is the operator's knob, so this is a sane default).
_TYPE_DEFAULT_R: dict[str, float] = {
    "imitative": 0.90,
    "solo_moto_perpetuo": 0.90,
    "fortspinnung": 0.90,
    "cadential_miniature": 0.30,   # miniatures are short by construction
    "figural": 0.90,
}


def _core_path(piece: dict) -> list[str]:
    """The piece's core devices ordered by start bar (the schedule() linearisation)."""
    devs = [(d["name"].strip(), _span(d)) for d in piece.get("devices", []) or []]
    devs = [(n, sp) for n, sp in devs if sp and n in _CORE_DEV]
    devs.sort(key=lambda x: x[1][0])
    return [n for n, _sp in devs]


def classify(path: list[str]) -> str:
    """Priority cascade over the core device-set -> one of the 5 types."""
    ds = set(path)
    if "D.imitate" in ds:
        return "imitative"
    if "D.solo" in ds:
        return "solo_moto_perpetuo"
    if len(ds) <= 2:
        return "cadential_miniature"
    if {"D.sequence.down", "D.trade"} <= ds:
        return "fortspinnung"
    return "figural"


def _bigrams(paths: list[list[str]]) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    """START distribution + per-predecessor successor COUNTS (incl END), bracketing each path."""
    start: collections.Counter = collections.Counter()
    trans: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for path in paths:
        seq = ["START"] + path + ["END"]
        start[seq[1]] += 1
        for a, b in zip(seq[1:], seq[2:]):   # predecessor -> successor, over the real devices
            trans[a][b] += 1
    return dict(start), {a: dict(c) for a, c in trans.items()}


def _yaml_map(counts: dict[str, int]) -> str:
    """A one-line YAML flow map, descending by count then name (deterministic)."""
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return "{" + ", ".join(f"{k}: {v}" for k, v in items) + "}"


def emit(type_name: str, members: list[dict]) -> str:
    """Serialise a type's grammar.yaml (hand-rolled flow YAML: exact, no dependency)."""
    paths = [m["path"] for m in members]
    start, trans = _bigrams(paths)
    modes = collections.Counter(m["mode"] for m in members)
    lines: list[str] = []
    lines.append(f"# Device-schedule grammar -- prelude type '{type_name}'.")
    lines.append("# FULL-EMPIRICAL mined bigram counts (incl START/END). ONE executor consumes this.")
    lines.append("# start/transitions = raw counts; the walk normalises each row at sample time.")
    lines.append("meta:")
    lines.append(f"  type: {type_name}")
    lines.append(f"  n_pieces: {len(members)}")
    lines.append(f"  modes: {{major: {modes.get('major', 0)}, minor: {modes.get('minor', 0)}}}")
    lines.append("schedule:")
    lines.append(f"  R: {_TYPE_DEFAULT_R[type_name]:.2f}          # length knob (repeatability), operator-tuneable")
    lines.append(f"  start: {_yaml_map(start)}")
    lines.append("  transitions:")
    for pred in sorted(trans, key=lambda p: (p != "START", p)):
        lines.append(f"    {pred}: {_yaml_map(trans[pred])}")
    lines.append("# members[] -- each piece's device PATH, for the lambda fidelity dial")
    lines.append("# (lambda=0 rebuilds a member's degenerate schedule; lambda=1 = this aggregate).")
    lines.append("members:")
    for m in sorted(members, key=lambda x: x["piece_id"]):
        path = ", ".join(m["path"])
        lines.append(f"  - {{piece_id: {m['piece_id']}, mode: {m['mode']}, bars: {m['bars']}, path: [{path}]}}")
    return "\n".join(lines) + "\n"


def _run() -> list[str]:
    assert _DISCOVERY.is_file(), f"discovery not found: {_DISCOVERY} -- run the analyser first"
    pieces = json.loads(_DISCOVERY.read_text(encoding="utf-8"))
    conn = sqlite3.connect(f"file:{_DB}?mode=ro", uri=True)
    by_type: dict[str, list[dict]] = collections.defaultdict(list)
    for p in pieces:
        path = _core_path(p)
        if not path:
            continue                                        # a piece with no core device: skip
        member = {"piece_id": int(p["piece_id"]), "mode": str(p["mode"]),
                  "bars": total_bars(conn, p["piece_id"]), "path": path}
        by_type[classify(path)].append(member)
    conn.close()
    _OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary: list[str] = []
    for type_name in sorted(by_type):
        out = _OUT_DIR / f"{type_name}.yaml"
        out.write_text(emit(type_name, by_type[type_name]), encoding="utf-8")
        summary.append(f"  {type_name:22s} {len(by_type[type_name]):2d} pieces -> {out.relative_to(_REPO)}")
    return summary


def main() -> list[str]:
    return _run()


if __name__ == "__main__":
    for _line in main():
        print(_line)
