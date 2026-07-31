"""DETECT acceptance: precision/recall of the deterministic detector vs the model discovery.

The label-level round-trip (item 3). Over a workset's committed decorated pieces, run DETECT and
compare its figure/device labels to a discovery JSON (ground truth) at BAR granularity per name
(the model mixes voiceless + voice-scoped labels, so voice is projected out). Reports per-name and
micro-averaged P/R; a rough detector fails visibly, not silently. Pure core (`evaluate`); the
__main__ shell loads + prints.

Both inputs are REQUIRED. They used to be resolved from a `--workset` name against the committed
`analysis/discovery/<workset>/` tree, which was deleted with the corpus rebuild (bach.db piece
ids), so a name-shaped default could only ever name a path that does not exist (L021).

  python tools/analysis/detect_eval.py --discovery <discovery.json> --decorated <dir>
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

import analysis
from analysis.device import discovery_io
from analysis.device.detect import detect_piece
from analysis.device.device_bars import parse_bars
from analysis.device.figure_mine import BIND

_CATS: tuple[str, ...] = ("figures", "devices")
_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def _bars_by_name(entries: list) -> dict:
    """{canonical name: {bars}} -- model figure names are canonicalised through the item-1 BIND
    (V.x.bariolage & kin -> F.osc_axis) so the rename is not scored as a mismatch."""
    out: dict = collections.defaultdict(set)
    for e in entries or []:
        out[BIND.get(e["name"].strip(), e["name"].strip())] |= parse_bars(e["bars"])
    return out


def _pr(tp: int, fp: int, fn: int) -> tuple:
    p = round(tp / (tp + fp), 2) if tp + fp else 0.0
    r = round(tp / (tp + fn), 2) if tp + fn else 0.0
    return p, r


def evaluate(model_pieces: list, decos: dict) -> dict:
    """Per-category, per-name and micro-averaged precision/recall of DETECT vs the model."""
    agg = {cat: collections.defaultdict(lambda: [0, 0, 0]) for cat in _CATS}    # name -> [tp,fp,fn]
    for mp in model_pieces:
        deco = decos.get(mp["piece_id"])
        if deco is None:
            continue
        det = detect_piece(deco)
        for cat in _CATS:
            dbn, mbn = _bars_by_name(det[cat]), _bars_by_name(mp.get(cat))
            for name in set(dbn) | set(mbn):
                a = agg[cat][name]
                a[0] += len(dbn[name] & mbn[name])
                a[1] += len(dbn[name] - mbn[name])
                a[2] += len(mbn[name] - dbn[name])
    return {cat: _summarise(names) for cat, names in agg.items()}


def _summarise(names: dict) -> dict:
    per = {n: {"precision": _pr(*v)[0], "recall": _pr(*v)[1], "tp": v[0], "fp": v[1], "fn": v[2]}
           for n, v in sorted(names.items())}
    tp = sum(v[0] for v in names.values())
    fp = sum(v[1] for v in names.values())
    fn = sum(v[2] for v in names.values())
    p, r = _pr(tp, fp, fn)
    return {"micro_precision": p, "micro_recall": r, "per_name": per}


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="DETECT precision/recall vs a discovery.")
    ap.add_argument("--discovery", type=Path, required=True,
                    help="discovery-schema JSON to score against (the ground truth)")
    ap.add_argument("--decorated", type=Path, required=True,
                    help="directory of decorated .txt pieces the discovery labelled")
    ap.add_argument("--name", default="detect_eval", help="label for the run dir")
    ns = ap.parse_args()
    _res = evaluate(discovery_io.load_discovery(ns.discovery),
                    discovery_io.load_decorated(ns.decorated))
    _out = _PKG / "runs" / ns.name / "detect_eval.json"
    _out.parent.mkdir(parents=True, exist_ok=True)
    _out.write_text(json.dumps(_res, indent=1), encoding="utf-8")
    for _cat in _CATS:
        _s = _res[_cat]
        print(f"{_cat}: micro P={_s['micro_precision']} R={_s['micro_recall']}")
        for _n, _v in _s["per_name"].items():
            print(f"  {_n:16s} P={_v['precision']} R={_v['recall']}  (tp={_v['tp']} fp={_v['fp']} fn={_v['fn']})")
