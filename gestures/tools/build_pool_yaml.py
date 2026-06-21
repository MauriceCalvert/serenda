"""Build a loader-valid head_gestures pool YAML from selected composers.

For each mined composer: rank its distinctive head contours (vs the other
Baroque composers), keep the top-N whose length and rhythm the generator can
actually admit -- note-count <= max_length, every duration in serenda's valid
note values {1/16,1/8,3/16,1/4,3/8,1/2,3/4} (>= the kopf min duration 1/16).
'serenda' contributes serenda's own head_gestures.yaml entries verbatim.

The result is fed to the generator via SERENDA_HEAD_GESTURES (gestures.py honours
that env), so a compose draws its kopfmotiv seeds from THIS pool instead of the
hand-authored vocabulary -- the A/B against the sérenda defaults.

    PYTHONPATH=. <venv>/python tools/build_pool_yaml.py --composers bach \
        --min 3 --max-length 5 --top 24 --out out/pool.head_gestures.yaml
"""
import argparse
import os
from fractions import Fraction
from typing import Dict, Tuple

import yaml

from pipeline.bridge import archetype, interval_types, rhythm_strings
from pipeline.collect import CountedTable, collapse_by_contour, mine_composer, score_against_others
from pipeline.constants import COMPOSERS

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "..", "corpus")
_HEAD_GESTURES = os.path.join(_HERE, "..", "..", "data", "subject_gestures", "head_gestures.yaml")
_VALID = {Fraction(1, 16), Fraction(1, 8), Fraction(3, 16),
          Fraction(1, 4), Fraction(3, 8), Fraction(1, 2), Fraction(3, 4)}


def _rhythm_ok(durations: Tuple[float, ...]) -> bool:
    return all(Fraction(d).limit_denominator(64) in _VALID for d in durations)


def _contour_table(db_name: str, lengths: Tuple[int, ...]) -> CountedTable:
    """Mine one composer's openings, collapsed to contour-keyed figures."""
    table, total = mine_composer(_CORPUS, db_name, lengths)
    return collapse_by_contour(table), total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--composers", nargs="+", required=True)
    parser.add_argument("--min", type=int, default=3)
    parser.add_argument("--max-length", type=int, default=5)
    parser.add_argument("--top", type=int, default=24)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    lengths = tuple(range(3, args.max_length + 1))
    selected = [c.replace("sérenda", "serenda") for c in args.composers]
    mined = [c for c in selected if c != "serenda"]
    for c in mined:
        assert c in COMPOSERS, f"unknown composer {c!r}; known: {COMPOSERS}"
    tables = {c: _contour_table(c, lengths) for c in set(COMPOSERS) | set(mined)}

    doc: Dict[str, dict] = {}
    for composer in mined:
        others = [tables[o] for o in COMPOSERS if o != composer]
        scored = score_against_others(tables[composer], others,
                                      min_occurrences=args.min, min_pieces=args.min)
        kept = 0
        for sf in scored:
            if kept >= args.top:
                break
            fig = sf.figure
            if len(fig.intervals) + 1 > args.max_length or not _rhythm_ok(fig.modal_durations):
                continue
            types, direction = interval_types(fig.intervals)
            entry = {
                "archetype": archetype(fig.intervals, types),
                "interval_types": list(types),
                "rhythm": rhythm_strings(fig.modal_durations),
            }
            if set(types) != {"hold"}:
                entry["force_direction"] = direction
            # Carry the mode habitat so the generator's affect/mode congruence
            # steer (2.3) can read it; the loader reads exactly this path.
            modes = fig.mode_distribution
            entry["provenance"] = {
                "habitat": {
                    "mode_distribution": {
                        "minor": modes.get("minor", 0),
                        "major": modes.get("major", 0),
                    },
                },
            }
            doc[f"{composer}_{entry['archetype']}_{kept:02d}"] = entry
            kept += 1

    if "serenda" in selected:
        with open(_HEAD_GESTURES, encoding="ascii") as handle:
            vocab = yaml.safe_load(handle)
        for name, gesture in vocab.items():
            if len(gesture["interval_types"]) + 1 <= args.max_length:
                doc[f"serenda_{name}"] = gesture

    assert doc, "empty pool -- loosen --min / raise --max-length / add composers"
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="ascii") as handle:
        handle.write("# MINED gesture pool -- build_pool_yaml.py; feed via SERENDA_HEAD_GESTURES.\n")
        yaml.safe_dump(doc, handle, sort_keys=False, default_flow_style=False, allow_unicode=False)
    print(f"wrote {len(doc)} gestures -> {os.path.normpath(args.out)}")


if __name__ == "__main__":
    main()
