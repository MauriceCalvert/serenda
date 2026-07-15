"""Pure mining core: discovery labels + decorated pieces -> verb recipes + evidence (item 1).

Each verb LABEL scopes the bars/voice; `verb_shapes.classify` PARTITIONS the notes and returns
what it agrees is that verb (the isolation). Aggregated over the workset -> the mined recipes and
the falsifiability evidence (self-keep, confusion, coverage, subdivision). Pure; the IO shell is
`mine_verb_recipes`. `V.x.bariolage` & kin bind to `V.osc_axis` (schema 1a); other `.x` verbs are
residue, counted for coverage but not recipe'd.
"""
from __future__ import annotations

import collections

from analysis.device import verb_gates, verb_recipes
from analysis.device.decorated_read import DecoratedPiece
from analysis.device.device_bars import parse_voice_bars
from analysis.device.verb_shapes import classify

CORE: tuple[str, ...] = ("V.arpeggio", "V.scale", "V.trill", "V.osc_axis", "V.turn",
                         "V.neighbour", "V.hold", "V.suspension", "V.subject")
_BIND: dict[str, str] = {"V.x.bariolage": "V.osc_axis", "V.x.osc-brokenint": "V.osc_axis",
                         "V.x.brokenthird-return-16": "V.osc_axis"}


def _cell_toks(deco: DecoratedPiece, voice: "str | None", bar: int) -> list:
    """The (voice, toks) lines a cell selects: one voice, or all voices when voiceless."""
    bardata = deco.bars.get(bar, {})
    if voice:
        return [(voice, bardata[voice])] if voice in bardata else []
    return list(bardata.items())


def _attribute(deco: DecoratedPiece, voice: "str | None", bar: int) -> tuple:
    """Classify every voice-line of a cell -> [(predicted_verb, run)] + the voice-specified note
    total (0 when voiceless -- gate 1 counts voice-specified cells only)."""
    attributed: list = []
    total = 0
    for _vc, toks in _cell_toks(deco, voice, bar):
        for pv, runs in classify(tuple(toks)).items():
            attributed += [(pv, r) for r in runs]
        if voice:
            total += len(toks)
    return attributed, total


def _collect(pieces: list, decos: dict) -> dict:
    """Aggregate over the workset (all mutation local here; _attribute is pure)."""
    runs = collections.defaultdict(list)
    pcs = collections.defaultdict(set)
    cells: collections.Counter = collections.Counter()
    keep = collections.defaultdict(lambda: [0, 0])
    conf = collections.defaultdict(collections.Counter)
    residue: collections.Counter = collections.Counter()
    for p in pieces:
        deco = decos.get(p["piece_id"])
        if deco is None:
            continue
        for v in (p.get("verbs") or []):
            resolved = _BIND.get(v["name"].strip(), v["name"].strip())
            for voice, bar in parse_voice_bars(v.get("bars")):
                if resolved not in CORE:
                    residue[resolved] += 1
                    continue
                attributed, total = _attribute(deco, voice, bar)
                got = [r for pv, r in attributed if pv == resolved]
                runs[resolved] += got
                pcs[resolved].add(p["piece_id"])
                cells[resolved] += 1
                if voice:                                    # gate 1 counts voice-specified cells
                    keep[resolved][1] += 1                    # a labelled cell
                    keep[resolved][0] += 1 if got else 0      # the classifier found the verb in it
                    for pv, r in attributed:
                        conf[resolved][pv] += len(r)          # note-level confusion (selectivity)
    return {"runs": runs, "pcs": pcs, "cells": cells, "keep": keep, "conf": conf, "residue": residue}


def _assemble(acc: dict, piece_mode: dict) -> tuple:
    """Per-verb recipe + evidence from the accumulator (read-only over acc)."""
    recipes, evidence = {}, {}
    for verb in CORE:
        r, pcs = acc["runs"][verb], acc["pcs"][verb]
        n_info = {"cells": acc["cells"][verb], "pieces": len(pcs), "runs": len(r),
                  "notes": sum(len(x) for x in r),
                  "maj": sum(piece_mode.get(pid) == "major" for pid in pcs),
                  "min": sum(piece_mode.get(pid) == "minor" for pid in pcs)}
        recipes[verb] = verb_recipes.build(verb, r, n_info, verb_gates.MIN_CELLS)
        found, cells = acc["keep"][verb]
        has_filter = verb != "V.subject"                      # subject has no shape-predicate (S3)
        recall = round(verb_gates.self_keep(found, cells), 2) if has_filter else None
        evidence[verb] = {"self_keep_recall": recall, "self_keep_cells": cells,
                          "passes": None if recall is None else recall >= verb_gates.MIN_SELF_KEEP,
                          "confusion": verb_gates.confusion(acc["conf"][verb])}
    return recipes, evidence


def _coverage(acc: dict) -> dict:
    covered = sum(acc["cells"][v] for v in CORE)
    residue = dict(acc["residue"].most_common())
    total = covered + sum(residue.values())
    return {"covered_cells": covered, "residue_cells": total - covered,
            "coverage_pct": round(100 * covered / total) if total else 0, "residue_verbs": residue}


def _subdivision(decos: dict) -> dict:
    """Per-piece dominant figuration subdivision (the multimodality currency is relative to)."""
    hist: collections.Counter = collections.Counter()
    for deco in decos.values():
        d = collections.Counter(t.rhy_denom for b in deco.bars.values()
                                for toks in b.values() for t in toks if t.rhy_denom >= 8)
        if d:
            hist[d.most_common(1)[0][0]] += 1
    return dict(hist.most_common())


def mine(pieces: list, decos: dict) -> tuple:
    """The item-1 deliverable: (recipes, evidence)."""
    piece_mode = {p["piece_id"]: p.get("mode") for p in pieces}
    acc = _collect(pieces, decos)
    recipes, evidence = _assemble(acc, piece_mode)
    evidence["_global"] = {"coverage": _coverage(acc), "subdivision_pieces": _subdivision(decos),
                           "note": "currency is subdivision-relative; condition it on the target "
                                   "piece's dominant subdivision (see subdivision_pieces)."}
    return recipes, evidence
