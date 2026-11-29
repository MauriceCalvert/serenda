# lawcheck: M008 a measurement report: one flat function per statistic block, cut apart they scatter away from the report they build
"""The PARTS census: crossing, fusion, lead rotation, homes and rests, per formation class, by body topology.

The measurement behind the parts-based N-voice core (operator ruling 2026-09-28: a voice is a PART bound
to an actuator, never its register rank; roles rotate over every part; order holds only within one
body). Definitions: `docs/Tier4_Specs/nvoice_parts_census.md`, fixed before the first run. The data is not
here: WHICH movements, in WHICH formation, with WHICH instruments is `data/selection/formations.yaml`;
WHICH actuator is WHICH part is the reviewed `data/selection/part_map.yaml`. No module of the census
names an instrument, a class or a composer (M011, M010).

  propose   read every formation member off its corpus and write the auto-proposed part map (a DRAFT for
            review) to data/mined/nvoice/parts_census/part_map_proposed.yaml
  census    measure every movement the REVIEWED part map does not refuse; write census.yaml + provenance

Every class is reported per composer (Bach is `canonical.db`; each legacy DB is one composer) and POOLED,
never pooled alone: pooling across composers for MINED values needs the operator's ruling
(`nvoice_readiness.md`, the R3.6 note). Lead is onset density only, and the report says so.

  .venv\\Scripts\\python.exe tools\\research\\nvoice_parts_census.py propose --corpus D:\\projects\\serenda\\corpus
  .venv\\Scripts\\python.exe tools\\research\\nvoice_parts_census.py census --corpus D:\\projects\\serenda\\corpus
"""
from __future__ import annotations

import argparse
import itertools
import math
import sqlite3
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable, Mapping, Sequence

import yaml

from analysis.io.corpus_reader import open_ro
from nvoice_formation import CensusParams, FormationClass, FormationMember, Formations
from nvoice_formation_load import FORMATIONS_FILE, load_formations
from nvoice_part_map import REVIEW_AUTO, PartMapEntry
from nvoice_part_map_load import PART_MAP_FILE, load_part_map
from nvoice_part_propose import propose
from nvoice_parts_address import PartsAddress
from nvoice_parts_fusion import FusionStats, fusion_stats
from nvoice_parts_homes import PartHome, part_home
from nvoice_parts_lead import MARKS, LeadStats, lead_stats
from nvoice_parts_pairs import PairStats, pair_stats
from nvoice_parts_piece import PAIR_AMBIGUOUS, PAIR_DISTINCT, PAIR_SHARED, PAIR_SHARED_SPLIT, build_piece
from nvoice_parts_source import SourceMovement, read_source
from nvoice_provenance import staged_dir
from analysis.io.corpus_provenance import stamp_of, to_json

TOPIC = "parts_census"
POOLED = "pooled"
TOPOLOGY_ORDER = (PAIR_DISTINCT, PAIR_SHARED_SPLIT, PAIR_SHARED, PAIR_AMBIGUOUS)
GAP_BUCKETS = ((0, 7, "homes within a fifth"), (8, 15, "homes a sixth to a tenth apart"), (16, 999, "homes further apart"))
QUANTILES = (0.1, 0.5, 0.9)
LEGACY_MOVEMENT_SEPARATOR = " - "
LEAD_CAVEAT = ("lead = the principal part with strictly the most onsets in the bar: onset density only, blind to a "
               "subject stated in long notes")


@dataclass(frozen=True)
class PairResult:
    stats: PairStats
    fusion: FusionStats
    home_gap: float


@dataclass(frozen=True)
class MovementResult:
    address: PartsAddress
    composer: str
    formation: str
    bars: int
    pairs: tuple[PairResult, ...]
    lead: LeadStats
    homes: tuple[PartHome, ...]
    part_names: tuple[str, ...]


# --- reading ------------------------------------------------------------------------------------------------------

def _connections(corpus: Path, addresses: Iterable[PartsAddress]) -> dict[str, sqlite3.Connection]:
    return {db: open_ro(str(corpus / f"{db}.db")) for db in sorted({a.db for a in addresses})}


def _measure(entry: PartMapEntry, source: SourceMovement, cls: FormationClass, p: CensusParams) -> MovementResult:
    assert source.metre is not None, f"{entry.address.label}: measured without a metre"
    piece = build_piece(entry, source.rows(), source.ppq, source.metre, source.metre_changes, source.composer,
                        cls.topology)
    homes = tuple(part_home(piece, i) for i in range(len(piece.parts)))
    pairs = tuple(PairResult(pair_stats(piece, a, b, p), fusion_stats(piece, a, b, p), abs(homes[a].home - homes[b].home))
                  for a, b in itertools.combinations(range(len(piece.parts)), 2))
    return MovementResult(entry.address, source.composer, cls.name, piece.n_bars, pairs, lead_stats(piece, p), homes,
                          tuple(part.name for part in piece.parts))


# --- aggregation ---------------------------------------------------------------------------------------------------

def _q(values: Sequence[float]) -> dict[str, float] | None:
    """Nearest-rank quantiles: the smallest value with at least q of the values at or below it."""
    if not values:
        return None
    ordered = sorted(values)
    return {f"p{round(q * 100)}": round(ordered[max(0, math.ceil(q * len(ordered)) - 1)], 3) for q in QUANTILES}


def _share(num: float, den: float) -> float | None:
    return round(num / den, 3) if den else None


def _crossing_block(pairs: Sequence[PairResult], p: CensusParams) -> dict[str, object]:
    crossings = [(c, c.beats_in_bar) for r in pairs for c in r.stats.crossings]
    lengths = [c.length_beats for c, _ in crossings]
    exchange = sum(1 for c, bpb in crossings if c.length_beats >= bpb)
    passing = sum(1 for c in lengths if c < 1)
    cued = [c for c, _ in crossings if c.asynchrony is not None]
    moved = [c for c, _ in crossings if c.contrary is not None]
    return {"count": len(crossings), "per_10_bars": _share(10 * len(crossings), sum(r.stats.both_bars for r in pairs)),
            "length_beats": _q(lengths), "passing_share": _share(passing, len(crossings)),
            "held_share": _share(len(crossings) - passing - exchange, len(crossings)),
            "exchange_share": _share(exchange, len(crossings)),
            "asynchronous_share": _share(sum(1 for c in cued if c.asynchrony >= p.cue_asynchrony_min), len(cued)),
            "contrary_share": _share(sum(1 for c in moved if c.contrary), len(moved)),
            "one_holds_share": _share(sum(1 for c, _ in crossings if c.one_holds), len(crossings))}


def _pair_block(pairs: Sequence[PairResult], p: CensusParams) -> dict[str, object]:
    both = sum(r.stats.both_time for r in pairs)
    eligible = sum(r.fusion.eligible_bars for r in pairs)
    spans = [s for r in pairs for s in r.fusion.spans]
    sustained = [s for s in spans if s >= p.sustained_fusion_bars]
    return {"pairs": len(pairs), "inversion_share": _share(sum(r.stats.inverted_time for r in pairs), both),
            "inversion_share_per_pair": _q([r.stats.inverted_time / r.stats.both_time for r in pairs if r.stats.both_time]),
            "within_octave_share": _share(sum(r.stats.octave_time for r in pairs), both),
            "unison_share": _share(sum(r.stats.unison_time for r in pairs), both),
            "crossings": _crossing_block(pairs, p),
            "fusion": {"eligible_bars": eligible, "fused_bar_share": _share(sum(r.fusion.fused_bars for r in pairs), eligible),
                       "doubled_bar_share": _share(sum(r.fusion.doubled_bars for r in pairs), eligible),
                       "sustained_spans_per_100_bars": _share(100 * len(sustained), eligible),
                       "longest_span": max(spans, default=0)}}


def _grouped(results: Sequence[MovementResult], key: Callable[[MovementResult, PairResult], str | None],
             p: CensusParams) -> dict[str, object]:
    groups: dict[str, list[PairResult]] = {}
    for m in results:
        for r in m.pairs:
            k = key(m, r)
            if k is not None:
                groups.setdefault(k, []).append(r)
    return {k: _pair_block(v, p) for k, v in groups.items()}


def _movement_share(rows: Sequence[PairResult]) -> tuple[float | None, float | None]:
    both, eligible = sum(r.stats.both_time for r in rows), sum(r.fusion.eligible_bars for r in rows)
    return (sum(r.stats.inverted_time for r in rows) / both if both else None,
            sum(r.fusion.fused_bars for r in rows) / eligible if eligible else None)


def _per_movement(results: Sequence[MovementResult]) -> dict[str, object]:
    """Movement-balanced figures beside the pooled ones: each movement's own share, then their quantiles, so a
    movement with thirteen parts (78 pairs) weighs what a trio (3 pairs) weighs."""
    out: dict[str, object] = {}
    for topo in TOPOLOGY_ORDER:
        shares = [_movement_share([r for r in m.pairs if r.stats.topology == topo]) for m in results]
        inverted = [i for i, _ in shares if i is not None]
        if inverted:
            out[topo] = {"movements": len(inverted), "inversion_share": _q(inverted),
                         "fused_bar_share": _q([f for _, f in shares if f is not None])}
    return out


def _gap_bucket(gap: float) -> str:
    return next(label for lo, hi, label in GAP_BUCKETS if lo <= round(gap) <= hi)


def _lead_block(results: Sequence[MovementResult], p: CensusParams, by_name: bool) -> dict[str, object]:
    bars = sum(m.bars for m in results)
    turns = [t.last_bar - t.first_bar + 1 for m in results for t in m.lead.turns]
    handoffs = [h for m in results for h in m.lead.handoffs]
    every = sum(1 for m in results if all(any(t.part == i and t.last_bar - t.first_bar + 1 >= p.tenure_bars
                                              for t in m.lead.turns) for i in m.lead.principal))
    led: dict[str, int] = {}
    for m in results:
        for lead in m.lead.leads:
            if lead is not None:
                led[m.part_names[lead]] = led.get(m.part_names[lead], 0) + 1
    return {"caveat": LEAD_CAVEAT, "shared_bar_share": _share(sum(1 for m in results for x in m.lead.leads if x is None), bars),
            "led_bar_share_by_part": {k: _share(v, bars) for k, v in sorted(led.items())} if by_name else None,
            "movements_where_every_part_holds_a_tenure": f"{every} of {len(results)}",
            "turn_bars": _q(turns), "tenure_bars": _q([t for t in turns if t >= p.tenure_bars]),
            "handoffs_per_10_bars": _share(10 * len(handoffs), bars),
            "handoff_marks": {k: _share(sum(1 for h in handoffs if k in h.marks), len(handoffs)) for k in MARKS},
            "unmarked_share": _share(sum(1 for h in handoffs if not h.marks), len(handoffs))}


def _homes_block(results: Sequence[MovementResult]) -> dict[str, object]:
    by: dict[str, list[PartHome]] = {}
    for m in results:
        for h in m.homes:
            by.setdefault(h.name, []).append(h)
    return {name: {"instruments": sorted({h.instrument for h in hs if h.instrument}), "home": _q([h.home for h in hs]),
                   "band_width": _q([h.band[1] - h.band[0] for h in hs]),
                   "compass_position": _q([h.position for h in hs if h.position is not None]),
                   "outside_compass_share": _q([h.outside_share for h in hs if h.outside_share is not None]),
                   "silent_bar_share": _q([h.silent_bar_share for h in hs]),
                   "rest_spans_per_movement": _q([float(h.rest_spans) for h in hs])} for name, hs in sorted(by.items())}


def _work(address: PartsAddress) -> str:
    """A canonical movement's work is its catalogue number; a legacy file's, the file name before ` - `
    (`... TWV42 - 3.Xantippe.mid`), the legacy corpus's own naming of one file per movement."""
    return address.key.number if address.key else address.file.split(LEGACY_MOVEMENT_SEPARATOR)[0]


def _scope(results: Sequence[MovementResult], cls: FormationClass, p: CensusParams) -> dict[str, object]:
    """A bind_all class names its lines by actuator ordinal, so nothing is pooled BY NAME there: no per-pair,
    per-part home or per-part lead block (`part_4` is a bass in one chorale and an alto in the next)."""
    by_name = not cls.bind_all
    block = {"movements": len(results), "works": len({_work(m.address) for m in results}),
             "bars": sum(m.bars for m in results), "clears_floor": len(results) >= p.floor_movements,
             "by_topology": _grouped(results, lambda m, r: r.stats.topology, p),
             "by_topology_per_movement": _per_movement(results),
             "distinct_by_home_gap": _grouped(results, lambda m, r: _gap_bucket(r.home_gap)
                                              if r.stats.topology == PAIR_DISTINCT else None, p),
             "lead": _lead_block(results, p, by_name), "homes": _homes_block(results) if by_name else None}
    if by_name:
        block["by_pair"] = _grouped(results, lambda m, r: f"{r.stats.a}~{r.stats.b}", p)
    return block


def _class_report(cls: FormationClass, results: Sequence[MovementResult], refused: Sequence[dict[str, str]],
                  p: CensusParams) -> dict[str, object]:
    composers = sorted({m.composer for m in results})
    scopes = {c: _scope([m for m in results if m.composer == c], cls, p) for c in composers}
    if len(composers) > 1:
        scopes[POOLED] = _scope(results, cls, p)
    return {"why": cls.why, "topology": cls.topology, "measured": len(results), "refused": list(refused), "scopes": scopes}


# --- the two commands ----------------------------------------------------------------------------------------------

def _proposal(source: SourceMovement, cls: FormationClass, member: FormationMember, formations: Formations) -> PartMapEntry:
    entry = propose(source.address, cls, member, source.actuators, source.programs, source.ppq, formations.params,
                    formations.keyboard_hints)
    if source.refusal and not entry.refused:
        entry = PartMapEntry(entry.address, entry.formation, entry.review, entry.parts, entry.dropped,
                             source.refusal, entry.flags, entry.note)
    return entry


def _clock_refusal(entry: PartMapEntry, source: SourceMovement, p: CensusParams) -> str:
    """A legacy PART placed further from its file's raw clock than one attack's tolerance is not measured."""
    stray = {mp.name: source.clock_stray[mp.actuator] for mp in entry.parts
             if source.clock_stray.get(mp.actuator, 0.0) > p.coincidence_tolerance}
    return f"clock: parts {sorted(stray)} stray up to {max(stray.values()):.3f} whole notes from the raw clock" if stray else ""


def drifted(entry: PartMapEntry, source: SourceMovement, cls: FormationClass, member: FormationMember,
            formations: Formations) -> bool:
    """A `review: auto` entry that no longer matches a fresh proposal: the census, and every reader of its gate,
    stops on it rather than measure an unreviewed map."""
    return entry.review == REVIEW_AUTO and _proposal(source, cls, member, formations).as_record() != entry.as_record()


def movement_refusal(entry: PartMapEntry, source: SourceMovement, p: CensusParams) -> str:
    """Why the census does not measure this movement: the map's refusal, the source's, or the legacy clock's; '' when
    it is measured. The ONE gate the census and the part-kinds calibration read (never copied)."""
    return entry.refused or source.refusal or _clock_refusal(entry, source, p)


def run_propose(corpus: Path, formations: Formations) -> list[PartMapEntry]:
    membership = formations.membership()
    conns = _connections(corpus, membership)
    return [_proposal(read_source(conns, a), cls, member, formations) for a, (cls, member) in membership.items()]


def run_census(corpus: Path, formations: Formations, part_map: Mapping[PartsAddress, PartMapEntry]) -> dict[str, object]:
    membership = formations.membership()
    missing = sorted(a.label for a in membership if a not in part_map)
    stray = sorted(a.label for a in part_map if a not in membership)
    assert not missing and not stray, (f"part map and formations disagree: unmapped {missing[:8]} ({len(missing)}), "
                                       f"mapped but in no formation {stray[:8]} ({len(stray)}); re-run `propose` and review")
    conns = _connections(corpus, membership)
    results: dict[str, list[MovementResult]] = {n: [] for n in formations.classes}
    refused: dict[str, list[dict[str, str]]] = {n: [] for n in formations.classes}
    drift = []
    for address, (cls, member) in sorted(membership.items(), key=lambda kv: (kv[1][0].name, kv[0].db, kv[0].label)):
        entry = part_map[address]
        assert entry.formation == cls.name, f"{address.label}: mapped as {entry.formation!r}, formations say {cls.name!r}"
        source = read_source(conns, address)
        if drifted(entry, source, cls, member, formations):
            drift.append(address.label)
            continue
        reason = movement_refusal(entry, source, formations.params)
        if reason:
            refused[cls.name].append({"movement": address.label, "reason": reason})
            continue
        results[cls.name].append(_measure(entry, source, cls, formations.params))
    assert not drift, (f"{len(drift)} `review: auto` entries no longer match the proposer ({drift[:6]}): the "
                       f"proposer, the formations or the pair relations (data/formations/_pair_relations.yaml: "
                       f"coincidence_tolerance, doubling_pc_share) changed under an unreviewed map. Re-run `propose` "
                       f"and re-review them")
    return {n: _class_report(formations.classes[n], results[n], refused[n], formations.params) for n in formations.classes}


def _write(out: Path, name: str, payload: object) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / name
    path.write_text(yaml.safe_dump(payload, sort_keys=False, width=120, allow_unicode=False), encoding="utf-8")
    return path


def _stamps(corpus: Path, dbs: Iterable[str]) -> dict[str, object]:
    return {db: to_json(stamp_of(open_ro(str(corpus / f"{db}.db")), str(corpus / f"{db}.db"))) for db in sorted(dbs)}


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="The parts census: propose a part map, or measure the reviewed one.")
    ap.add_argument("command", choices=("propose", "census"))
    ap.add_argument("--corpus", required=True, help="the MAIN checkout's corpus folder (the DBs are gitignored)")
    ns = ap.parse_args(argv)
    corpus = Path(ns.corpus)
    formations = load_formations(FORMATIONS_FILE)
    out = staged_dir(TOPIC)
    dbs = {a.db for a in formations.membership()}
    if ns.command == "propose":
        entries = run_propose(corpus, formations)
        path = _write(out, "part_map_proposed.yaml", {"schema": "nvoice_part_map/1",
                                                       "movements": [e.as_record() for e in entries]})
        flagged = sum(1 for e in entries if e.flags or e.refused)
        print(f"proposed {len(entries)} movements ({flagged} flagged or refused) -> {path}")
        return 0
    report = run_census(corpus, formations, load_part_map(PART_MAP_FILE))
    payload = {"schema": "nvoice_parts_census/1", "definitions": "docs/Tier4_Specs/nvoice_parts_census.md",
               "params": asdict(formations.params), "corpus": _stamps(corpus, dbs), "classes": report}
    path = _write(out, "census.yaml", payload)
    for name, block in report.items():
        print(f"{name:18} measured {block['measured']:4}  refused {len(block['refused']):3}  scopes {list(block['scopes'])}")
    print(f"-> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
