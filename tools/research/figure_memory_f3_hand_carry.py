"""figure_memory_f3_hand_carry -- F3, a hand's carry across a companion turn (figure_memory.md sec 2.1 F3).

The OWNER CHANGES are texture_2v's, read on texture_2v's own code path: the population through
`nvoice_corpus.load_population` (rank-ordered pieces, R1 runners), the lone-runner turns through
`texture_grammar_clock.turns_of(runner_states(piece))`, and a change is two ADJACENT turns -- the adjacent
lone-runner bar pair with two owners that `piece_clock` counts. Nothing restates the clock: the changes are held
equal, piece by piece, to texture_2v's committed `clock.yaml` (`reproduced`, a STOP), and F7 reads the same
changes from here (`owner_changes`, `texture_pieces`, `reproduced`).

At each change INTO hand X, out of hand Y, in X's turn's first bar b (every pitch is the bar table's top pitch at
an onset, `VoiceBar.pitches`):
  first      X's first running note: its first onset in b;
  OWN        |first - X's last RUNNING note before its companion turn| (its last onset in the latest bar before b
             in which X is an R1 runner); a change whose X never ran before has no OWN and is counted apart;
  OUTGOING   |first - Y's last running note| (its last onset in b - 1, where Y is the lone runner);
  SOUNDING   |first - X's last struck note before b|.
The decision (registered, A.0 R29): the carry across gaps stands iff OWN's median is below OUTGOING's, both over
the changes that have an OWN. Otherwise S3.1's premise fails, a design stop before M1.1 builds it (the registration's
`otherwise: design_stop`). That stop is M1.1's, not this run's: the check is REPORTED (stop=False) and the number is
committed either way -- only F1's and F4's reproductions stop M1.0 (sec 2.1 "Which stage needs what"). The owner-change
reproduction (`reproduced`) is a reproduction, and stops. Each statistic is a pure function of an NVoicePiece.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import figure_memory_registration as fr
import nvoice_corpus as nc
import texture_grammar_clock as clk
import texture_grammar_stats as st
from figure_memory_item import Corpus, ItemCheck, ItemResult
from mine_texture_grammar import TOPIC
from nvoice_rank import RANK_NAMES

NAME = "f3_hand_carry"
_CLOCK_TABLE = "clock"      # mine_texture_grammar stages its `clock` section as clock.yaml
DEFINITIONS: dict[str, str] = {
    "owner change": "tools/research/texture_grammar_clock.py:71-99 (runner_states, turns_of), :116-138 (piece_clock's change)",
    "running note": "tools/research/nvoice_piece.py:60-62 (R1 runners), tools/research/nvoice_voice_bar.py:41 (top pitch per onset)",
    "OWN": "docs/Tier3_Design/figure_memory.md:216",
    "OUTGOING": "docs/Tier3_Design/figure_memory.md:217",
    "SOUNDING (against the last sounding note)": "docs/Tier3_Design/figure_memory.md:218",
    "decision rule": "docs/Tier3_Design/figure_memory.md:219-220",
}


@dataclass(frozen=True)
class OwnerChange:
    outgoing: clk.Turn
    incoming: clk.Turn      # incoming.start is the 0-based bar the change lands on


def owner_changes(piece: nc.NVoicePiece) -> tuple[OwnerChange, ...]:
    """texture_2v's owner changes in one piece: two adjacent lone-runner turns of its clock (module docstring)."""
    turns = clk.turns_of(clk.runner_states(piece))
    return tuple(OwnerChange(x, y) for x, y in zip(turns, turns[1:]) if y.start == x.start + x.length)


def texture_pieces(corpus: Corpus, name: str) -> tuple[tuple[nc.NVoicePiece, ...], dict[str, object]]:
    """The population on texture_2v's reader, and the shared reader's refusal record for the same members."""
    read = corpus.population(name)
    pieces = nc.load_population(corpus.conn, nc.population(name))
    assert [p.key for p in pieces] == [m.key for m in read.movements], (
        f"{name}: texture_2v's reader reads {[p.key.label for p in pieces]}, the figure-memory reader "
        f"{[m.key.label for m in read.movements]} (refused {read.counts()['refused']}): owner changes would be read "
        f"on movements the refusal record does not describe. Register no refusal that removes a texture_2v member")
    return pieces, read.counts()


def committed_changes(path: Path, name: str) -> dict[str, int]:
    """texture_2v's committed owner changes per piece: `<name>.per_piece` of its clock.yaml, read defensively."""
    assert path.is_file(), f"{path} is missing; stage texture_2v first (tools\\research\\mine_texture_grammar.py)"
    staged = yaml.safe_load(path.read_text(encoding="utf-8"))
    block = staged.get(name) if isinstance(staged, dict) else None
    rows = block.get("per_piece") if isinstance(block, dict) else None
    assert isinstance(rows, list) and rows and all(
        isinstance(r, dict) and isinstance(r.get("movement"), str) and type(r.get("changes")) is int for r in rows), (
        f"{path} stages no `{name}.per_piece` rows of (movement, changes count); re-stage texture_2v "
        f"(tools\\research\\mine_texture_grammar.py)")
    committed = {r["movement"]: r["changes"] for r in rows}
    assert len(committed) == len(rows), f"{path}: `{name}.per_piece` names a movement twice; re-stage texture_2v"
    return committed


def reproduction(label: str, measured: Mapping[str, int], committed: Mapping[str, int]) -> ItemCheck:
    """STOP: the measured owner changes per piece are exactly the committed ones, piece for piece."""
    differing = {k: [measured.get(k), committed.get(k)] for k in sorted(measured.keys() | committed.keys())
                 if measured.get(k) != committed.get(k)}
    return ItemCheck(label=label, ok=not differing, stop=True,
                     detail=(f"measured {sum(measured.values())} over {len(measured)} pieces, committed "
                             f"{sum(committed.values())} over {len(committed)}; [measured, committed] where they "
                             f"differ: {differing or 'none'}"))


def reproduced(name: str, pieces: Sequence[nc.NVoicePiece]) -> ItemCheck:
    """The owner changes read here against texture_2v's committed clock.yaml (a STOP: F3's and F7's premise)."""
    path = nc.staged_dir(TOPIC[nc.population(name).voices]) / f"{_CLOCK_TABLE}.yaml"
    return reproduction(f"owner changes reproduce texture_2v {path.name} ({name})",
                        {p.key.label: len(owner_changes(p)) for p in pieces}, committed_changes(path, name))


def _last(piece: nc.NVoicePiece, rank: int, before: int, *, running: bool) -> tuple[int, int] | None:
    """(pitch, bar index) of the rank's last onset before bar `before`: in a bar it runs in, or any bar."""
    bars = [b for b in range(before) if piece.bars[b][rank].pitches and (not running or rank in piece.runners(b))]
    return (piece.bars[bars[-1]][rank].pitches[-1], bars[-1]) if bars else None


def hand_carry(piece: nc.NVoicePiece, change: OwnerChange) -> dict[str, object]:
    """One change's row (module docstring): the notes, and OWN / OUTGOING / SOUNDING in semitones."""
    x, y, b = change.incoming.owner, change.outgoing.owner, change.incoming.start
    assert x in piece.runners(b) and y in piece.runners(b - 1), f"{piece.key.label}: bar {b + 1} is no owner change"
    first, out = piece.bars[b][x].pitches[0], piece.bars[b - 1][y].pitches[-1]
    own, heard = _last(piece, x, b, running=True), _last(piece, x, b, running=False)
    names = RANK_NAMES[len(piece.voices)]
    row = {"movement": piece.key.as_triple(), "bar": b + 1, "incoming": names[x], "outgoing": names[y],
           "first": first, "outgoing_last": out, "outgoing_move": abs(first - out)}
    carried = {"own_last": None, "own_bar": None, "own": None} if own is None else {
        "own_last": own[0], "own_bar": own[1] + 1, "own": abs(first - own[0])}
    heard_row = {"sounding_last": None, "sounding": None} if heard is None else {
        "sounding_last": heard[0], "sounding": abs(first - heard[0])}
    return {**row, **carried, **heard_row}


def _spread(rows: Sequence[Mapping[str, object]], field: str) -> dict[str, object]:
    values = [r[field] for r in rows]
    return {"n": len(values), "median": statistics.median(values), "q10_50_90": st.quantiles(values)} if values else {"n": 0}


def _by_incoming(paired: Sequence[Mapping[str, object]], hands: Sequence[str]) -> dict[str, object]:
    """OWN and OUTGOING per incoming hand (top, bass): context beside the pooled decision, never a second one."""
    groups = {hand: [r for r in paired if r["incoming"] == hand] for hand in hands}
    return {hand: {"own": _spread(g, "own"), "outgoing_move": _spread(g, "outgoing_move")} for hand, g in groups.items()}


def decision(rows: Sequence[Mapping[str, object]], rule: Mapping[str, object]) -> tuple[dict[str, object], ItemCheck]:
    """The registered rule over the changes that have an OWN: its record, and its REPORTED check. A failed rule is
    `otherwise: design_stop` (the only outcome it implements): M1.1's stop, so M1.0 still commits the number."""
    assert rule["stands_iff"] == fr.F3_RULES[0], f"{NAME}: implements {fr.F3_RULES[0]} only, got {rule['stands_iff']}"
    assert rule["otherwise"] == fr.F3_OTHERWISE[0], f"{NAME}: implements {fr.F3_OTHERWISE[0]} only, got {rule['otherwise']}"
    paired = [r for r in rows if r["own"] is not None]
    assert paired, f"{NAME}: no owner change has an earlier running note of its incoming hand; the rule cannot be read"
    own, out = statistics.median(r["own"] for r in paired), statistics.median(r["outgoing_move"] for r in paired)
    stands = own < out
    verdict = "the carry across gaps stands" if stands else "S3.1's premise fails: a design stop before M1.1 builds it"
    record = {"rule": rule["stands_iff"], "changes": len(paired), "own_median": own, "outgoing_median": out,
              "stands": stands, "otherwise": rule["otherwise"]}
    return record, ItemCheck(label=f"decision rule {rule['stands_iff']}", ok=stands, stop=False,
                             detail=f"OWN median {own} st vs OUTGOING median {out} st over {len(paired)} owner "
                                    f"changes: {verdict}")


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    name = registration["populations"]["read"]
    pieces, counts = texture_pieces(corpus, name)
    rows = [hand_carry(p, c) for p in pieces for c in owner_changes(p)]
    record, decided = decision(rows, registration["decision_rule"])
    paired = [r for r in rows if r["own"] is not None]
    summary = {
        "population": counts, "owner_changes": len(rows), "with_own": len(paired),
        "without_own": [{"movement": list(r["movement"]), "bar": r["bar"]} for r in rows if r["own"] is None],
        "over_changes_with_own": {k: _spread(paired, k) for k in ("own", "outgoing_move", "sounding")},
        "outgoing_move_all_changes": _spread(rows, "outgoing_move"),
        "paired": {"own_below": sum(1 for r in paired if r["own"] < r["outgoing_move"]),
                   "equal": sum(1 for r in paired if r["own"] == r["outgoing_move"]),
                   "own_above": sum(1 for r in paired if r["own"] > r["outgoing_move"])},
        "by_incoming": _by_incoming(paired, RANK_NAMES[nc.population(name).voices]),
        "decision": record,
        "context": dict(registration["context"]),
    }
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows},
                      checks=(reproduced(name, pieces), decided))
