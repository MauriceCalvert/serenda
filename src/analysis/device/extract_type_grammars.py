"""Extract per-TYPE device-schedule grammars from the pooled discovery (operator 2026-07-14).

The 54-prelude pool is not one form: it splits by core device-set into 5 prelude TYPES. This
partitions the discovery and emits one grammar.yaml per type -- meta + schedule{start,
transitions} as FULL-EMPIRICAL mined bigram COUNTS (incl START/END, not tidied) + a per-type
default R (the length knob) + members[] (each member's device PATH, for the lambda fidelity
dial). ONE executor consumes these. Real mined counts only; nothing invented.

  python tools/analysis/extract_type_grammars_cli.py --discovery <path>   # REQUIRED, no default
                                                        # -> data/grammars/device_schedule/<type>.yaml
  python tools/analysis/extract_type_grammars_cli.py --db canonical.db --discovery <path>

The discovery JSON and the DB must describe the SAME corpus: the members[] paths come from
the discovery while `bars` is read from the DB per piece_id, so the two are joined on that
id. Ids are NOT portable across corpus generations -- a canonical build assigns movement ids
afresh (spec S13), and a stale id resolves to a DIFFERENT movement rather than failing -- so
the join is gated on IDENTITY first (the discovery's corpus stamp) and only then on
MEMBERSHIP, and names what is wrong rather than mining a silent subset.

Reuses analysis.device.device_relations (DRY): the same parse_bars / _span / total_bars / _CORE_DEV as
the pooled relations pass, so a per-type schedule is exactly the pooled method on that slice.
"""
from __future__ import annotations

import collections
import os
from pathlib import Path

from analysis.device.device_bars import span, total_bars
from analysis.device.device_relations import _CORE_DEV
from analysis.device.discovery_io import read_discovery
from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present

_HERE = Path(__file__).resolve().parent          # analysis/device/
_REPO = _HERE.parents[2]                          # <repo root> (src/analysis/device/)
# There is deliberately NO default discovery path. It used to be
# `analysis/discovery/bach_prelude/discovery_raw.json`, which was deleted with the corpus
# rebuild: those piece ids addressed the retired bach.db, so the default could only name a
# path that can never exist -- a silent trap, not a convenience (L021). The caller names it.
# Runtime location: the composer (src/device_schedule) reads its grammars from data/, not
# from the analysis tree. This tool is the data-generation step (like build_samples).
_DEFAULT_OUT_DIR = _REPO / "data" / "grammars" / "device_schedule"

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
    devs = [(d["name"].strip(), span(d)) for d in piece.get("devices", []) or []]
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
    lines = [
        f"# Device-schedule grammar -- prelude type '{type_name}'.",
        "# FULL-EMPIRICAL mined bigram counts (incl START/END). ONE executor consumes this.",
        "# start/transitions = raw counts; the walk normalises each row at sample time.",
        "meta:",
        f"  type: {type_name}",
        f"  n_pieces: {len(members)}",
        f"  modes: {{major: {modes.get('major', 0)}, minor: {modes.get('minor', 0)}}}",
        "schedule:",
        f"  R: {_TYPE_DEFAULT_R[type_name]:.2f}          # length knob (repeatability), operator-tuneable",
        f"  start: {_yaml_map(start)}",
        "  transitions:",
    ]
    for pred in sorted(trans, key=lambda p: (p != "START", p)):
        lines.append(f"    {pred}: {_yaml_map(trans[pred])}")
    lines += [
        "# members[] -- each piece's device PATH, for the lambda fidelity dial",
        "# (lambda=0 rebuilds a member's degenerate schedule; lambda=1 = this aggregate).",
        "members:",
    ]
    for m in sorted(members, key=lambda x: x["piece_id"]):
        path = ", ".join(m["path"])
        lines.append(f"  - {{piece_id: {m['piece_id']}, mode: {m['mode']}, bars: {m['bars']}, path: [{path}]}}")
    return "\n".join(lines) + "\n"


def build_grammars(*, discovery: Path, corpus_dir: str, db: str, out_dir: Path) -> list[str]:
    """Partition `discovery` by type and write one grammar.yaml per type; return the summary."""
    stamp, pieces = read_discovery(discovery)
    conn = open_ro(os.path.join(corpus_dir, db))
    # The join is discovery.piece_id -> DB, and IDENTITY is checked before membership: on
    # canonical every stale id RESOLVES (the committed members span 45..1877, vMovement spans
    # 1..1976), so membership alone would mine a wrong answer rather than fail (#0204). The
    # stamp the discovery carries is what makes that detectable; an unstamped one is refused
    # here, which is why this reads through `read_discovery` rather than `json.loads`.
    assert_pieces_present(conn, [int(p["piece_id"]) for p in pieces],
                          db_label=db, source=f"discovery {discovery.name}",
                          artefact=stamp)
    by_type: dict[str, list[dict]] = collections.defaultdict(list)
    for p in pieces:
        path = _core_path(p)
        if not path:
            continue                                        # a piece with no core device: skip
        member = {"piece_id": int(p["piece_id"]), "mode": str(p["mode"]),
                  "bars": total_bars(conn, p["piece_id"]), "path": path}
        by_type[classify(path)].append(member)
    conn.close()
    out_dir.mkdir(parents=True, exist_ok=True)
    summary: list[str] = []
    for type_name in sorted(by_type):
        out = out_dir / f"{type_name}.yaml"
        out.write_text(emit(type_name, by_type[type_name]), encoding="utf-8")
        summary.append(f"  {type_name:22s} {len(by_type[type_name]):2d} pieces -> {_shown(out)}")
    return summary


def _shown(path: Path) -> str:
    """Repo-relative inside the checkout, absolute outside it.

    `--out-dir` is a free argument, and writing a regeneration to a SCRATCH dir so the
    before/after diff can be read before it replaces the live grammars is the sanctioned way
    to use it. `relative_to` throws on exactly that path, which turned a successful mine into
    a traceback after the first file was written -- a reporting line must not be able to fail
    a run whose work is already done.
    """
    return str(path.relative_to(_REPO)) if path.is_relative_to(_REPO) else str(path)
