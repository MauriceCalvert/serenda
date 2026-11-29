"""Mine the device-schedule grammar for ONE SLICE from its discovery.

The slice IS the category. This module used to split a pooled discovery into five prelude
TYPES -- `imitative`, `solo_moto_perpetuo`, `fortspinnung`, `cadential_miniature`, `figural`
-- assigned by an if-chain over which core devices a piece contained. The operator ruled that
away on 2026-08-02 as nonsense, and it was:

  * the buckets were not categories of music but a truth table over the detector's own
    8-token vocabulary -- `imitative` meant "the detector emitted D.imitate";
  * the cascade was TOTAL with a remainder: `return "figural"` caught whatever the other four
    missed, so three of fifteen inventions were labelled by exclusion;
  * it was ORDER-DEPENDENT: of five inventions carrying D.solo, four also carried D.imitate
    and took that label because the line came first;
  * it was CLOSED -- no sixth bucket without editing Python, so no genre could be its own
    kind. A slice selected BY catalogue genre (`--genre invention`) came out labelled with
    prelude names, and would have overwritten the prelude-mined files it collided with:
    same filename, different music, no record of which slice.

So: one grammar per slice, named for the slice, stamped with the slice and the corpus.
Sub-families are DISCOVERED by the analysis workflows -- with members, exemplars and
adversarial verification -- rather than asserted by four predicates. `meta.type` carries the
slice name, which is what `device_schedule.device_schedule_grammar_load` reads.

Emits meta + schedule{start, transitions, span_bars} as FULL-EMPIRICAL mined bigram COUNTS
(incl START/END, not tidied) + R (the length knob) + members[] (each member's device PATH, for
the lambda fidelity dial). Real mined counts only; nothing invented.

`span_bars` is HOW LONG each device runs, measured by `extract_span_bars` on this slice, and it
OVERRIDES the shared authored `base_recipes.yaml` for this slice only -- a length mined from
fifteen inventions has no business re-sizing five prelude genres, which is the same collision
the five-way classifier caused with names. A device the pass declines to mine is simply absent
from the block and keeps its base recipe; the emitted comments say which and why.

  python tools/analysis/extract_type_grammars_cli.py --discovery <path> --name <slice>
      --out-dir <dir>                            # all three REQUIRED, no defaults

The discovery JSON and the DB must describe the SAME corpus: the members[] paths come from
the discovery while `bars` is read from the DB per piece_id, so the two are joined on that
id. Ids are NOT portable across corpus generations -- a canonical build assigns movement ids
afresh (spec S13), and a stale id resolves to a DIFFERENT movement rather than failing -- so
the join is gated on IDENTITY first (the discovery's corpus stamp) and only then on
MEMBERSHIP, and names what is wrong rather than mining a silent subset.

Reuses analysis.device.device_relations (DRY): the same parse_bars / _span / total_bars /
_CORE_DEV as the pooled relations pass, so the slice's schedule is exactly the pooled method
on that slice.
"""
from __future__ import annotations

import collections
import os
import sqlite3
from pathlib import Path

from analysis.device.device_bars import span, total_bars
from analysis.device.device_relations import _CORE_DEV
from analysis.device.discovery_io import read_discovery
from analysis.device.extract_span_bars import SpanMine, mine
from analysis.io.corpus_provenance import CorpusStamp
from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present

_REPO = Path(__file__).resolve().parents[3]   # src/analysis/device/ -> the checkout root
_DEFAULT_R = 0.90       # the length knob; the operator's dial, so this is only a start value

# There is deliberately NO default discovery path AND no default OUT-DIR. The out-dir default
# used to be `data/grammars/device_schedule/` -- the grammars composition executes at runtime --
# so a caller who forgot one keyword overwrote the composer. That is not a hazard to guard, it
# is a default to delete: a mine writes into its slice's own directory, which only the caller
# knows. (The discovery default went the same way and for the same reason: it named
# `analysis/discovery/bach_prelude/discovery_raw.json`, deleted with the corpus rebuild, so it
# could only ever name a path that cannot exist -- a silent trap, not a convenience (L021).)


def _core_path(piece: dict) -> list[str]:
    """The piece's core devices ordered by start bar (the schedule() linearisation)."""
    devs = [(d["name"].strip(), span(d)) for d in piece.get("devices", []) or []]
    devs = [(n, sp) for n, sp in devs if sp and n in _CORE_DEV]
    devs.sort(key=lambda x: x[1][0])
    return [n for n, _sp in devs]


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


def emit(slice_name: str, members: list[dict], *, stamp: CorpusStamp,
         spans: SpanMine) -> str:
    """Serialise the SLICE's grammar.yaml (hand-rolled flow YAML: exact, no dependency)."""
    paths = [m["path"] for m in members]
    start, trans = _bigrams(paths)
    modes = collections.Counter(m["mode"] for m in members)
    lines = [
        f"# Device-schedule grammar mined from the slice '{slice_name}'.",
        "# FULL-EMPIRICAL mined bigram counts (incl START/END). ONE executor consumes this.",
        "# start/transitions = raw counts; the walk normalises each row at sample time.",
        "#",
        "# The SLICE is the category. This file used to be one of five prelude TYPES assigned by",
        "# an if-chain over device presence -- `imitative` meant 'contains D.imitate' and nothing",
        "# more, `figural` was the else-branch, and a piece carrying both D.imitate and D.solo",
        "# took the first label the cascade tested. Five buckets over Bach is nonsense, and the",
        "# names collided across genres: a slice of inventions overwrote a slice of preludes,",
        "# same filename, different music, no record of which. The operator ruled it away",
        "# (2026-08-02). Sub-families are DISCOVERED, with evidence, by the analysis workflows.",
        "meta:",
        f"  type: {slice_name}",
        f"  slice: {slice_name}",
        f"  n_pieces: {len(members)}",
        f"  modes: {{major: {modes.get('major', 0)}, minor: {modes.get('minor', 0)}}}",
        "  corpus:",
        f"    schema: {stamp.schema}",
        f"    db_label: {stamp.db_label}",
        f"    derivations: [{', '.join(stamp.derivations)}]",
        "schedule:",
        f"  R: {_DEFAULT_R:.2f}          # length knob (repeatability), operator-tuneable",
        f"  start: {_yaml_map(start)}",
        "  transitions:",
    ]
    for pred in sorted(trans, key=lambda p: (p != "START", p)):
        lines.append(f"    {pred}: {_yaml_map(trans[pred])}")
    lines += [
        "# span_bars -- how long each device RUNS, measured on this slice (extract_span_bars).",
        "# It OVERRIDES base_recipes.yaml for this slice only: those eight numbers are authored,",
        "# shared with every other device-schedule genre, and re-sizing them from one slice's",
        "# measurement would repeat the classifier's collision in a different column. A device",
        "# absent below is one this pass declined to mine, and keeps its authored base recipe.",
        *spans.report,
        f"  span_bars: {_yaml_map(spans.spans)}",
    ]
    lines += [
        "# members[] -- each piece's device PATH, for the lambda fidelity dial",
        "# (lambda=0 rebuilds a member's degenerate schedule; lambda=1 = this aggregate).",
        "members:",
    ]
    for m in sorted(members, key=lambda x: x["piece_id"]):
        path = ", ".join(m["path"])
        lines.append(f"  - {{piece_id: {m['piece_id']}, mode: {m['mode']}, bars: {m['bars']}, path: [{path}]}}")
    return "\n".join(lines) + "\n"


def slice_members(*, pieces: list[dict], conn: sqlite3.Connection) -> list[dict]:
    """The slice's MEMBERS -- every discovery piece with a core device, with its DB bar count
    and its device path -- exactly as `build_grammar` hands them to the span mine. Public so a
    second reader of that mine's population (`tools/research/mine_panel_layout.py`) reads these members
    and not a copy of the rule that makes them (A007)."""
    members: list[dict] = []
    for p in pieces:
        path = _core_path(p)
        if not path:
            continue                                        # a piece with no core device: skip
        members.append({"piece_id": int(p["piece_id"]), "mode": str(p["mode"]),
                        "bars": total_bars(conn, p["piece_id"]), "path": path})
    return members


def build_grammar(*, discovery: Path, corpus_dir: str, db: str, out_dir: Path,
                  slice_name: str, base_spans: dict[str, int]) -> list[str]:
    """Mine ONE device-schedule grammar for the slice; return the summary.

    It used to partition the discovery into five prelude types by an if-chain over device
    presence, which is what the operator ruled away: the slice IS the category, named from
    the catalogue by whoever asked for it, and a closed five-way classifier cannot say
    "invention" -- it relabelled fifteen inventions with prelude names and would have
    overwritten the prelude-mined grammars they collided with.

    A heterogeneous slice is therefore mined as ONE aggregate, honestly. Where a slice
    really does hold sub-families, they are DISCOVERED by the analysis workflows -- with
    members, exemplars and adversarial verification -- not asserted by four predicates.

    `base_spans` comes from the COMPOSER (base_recipes.yaml) and is handed in rather than
    imported: nothing under src/analysis depends on src/device_schedule or
    src/composition_model, and the mine is not the place to start. It prices the devices this
    pass declines to mine while it solves the ground's residual (extract_span_bars); it is
    never emitted.
    """
    assert slice_name, "a mined grammar is named for its slice; there is no default"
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
    members: list[dict] = slice_members(pieces=pieces, conn=conn)
    conn.close()
    assert members, (
        f"slice {slice_name!r}: no piece in {discovery.name} carries a core device, so the "
        f"mine would write an empty schedule and report success")
    spans: SpanMine = mine(pieces=pieces, members=members, base_spans=base_spans)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{slice_name}.yaml"
    out.write_text(emit(slice_name, members, stamp=stamp, spans=spans), encoding="utf-8")
    return [f"  {slice_name:22s} {len(members):2d} pieces -> {_shown(out)}",
            *(line.lstrip("# ") for line in spans.report)]


def _shown(path: Path) -> str:
    """Repo-relative inside the checkout, absolute outside it.

    `--out-dir` is a free argument, and writing a regeneration to a SCRATCH dir so the
    before/after diff can be read before it replaces the live grammars is the sanctioned way
    to use it. `relative_to` throws on exactly that path, which turned a successful mine into
    a traceback after the first file was written -- a reporting line must not be able to fail
    a run whose work is already done.
    """
    return str(path.relative_to(_REPO)) if path.is_relative_to(_REPO) else str(path)
