"""Turn mined contour figures into the vocab/*_gestures.yaml documents.

A contour that recurs in >=2 composers is partitioned into shared_gestures.yaml
(carrying a per-composer count map); a contour unique to one composer goes to
that composer's file. Best-N by recurrence. The fields the melody-core /
Fortspinnung head loaders read are archetype/notes/intervals_raw/rhythm; the rest
(shape/habitat/occurrences/count/composers) is listenable provenance.
"""
from collections import Counter
from typing import Dict, Iterable, List, Tuple

from corpus.pipeline.bridge import archetype, interval_types, rhythm_strings
from corpus.pipeline.constants import INTERVAL_TENTHS
from corpus.pipeline.mine import MinedFigure


def _shape(intervals: Tuple[int, ...]) -> List[str]:
    """Per-step contour: '+1' (up a degree), '-2', '+0+1st' (chromatic move)."""
    out: List[str] = []
    for raw in intervals:
        degrees = round(raw / INTERVAL_TENTHS)
        semitones = raw - degrees * INTERVAL_TENTHS
        out.append(f"{degrees:+d}" if semitones == 0 else f"{degrees:+d}{semitones:+d}st")
    return out


def _basename(source_file: str) -> str:
    return source_file.replace("\\", "/").rsplit("/", 1)[-1]


def _archetype(intervals: Tuple[int, ...]) -> str:
    types, _ = interval_types(intervals)
    return archetype(intervals, types)


def _figure_dict(figure: MinedFigure) -> Dict:
    """The shared body of a vocab entry (no name / no composers map)."""
    modes = figure.mode_distribution
    keys = Counter(occ.tonic for occ in figure.occurrences)
    return {
        "archetype": _archetype(figure.intervals),
        "notes": len(figure.intervals) + 1,
        "shape": _shape(figure.intervals),
        "intervals_raw": list(figure.intervals),
        "rhythm": rhythm_strings(figure.modal_durations),
        "rhythm_notated": figure.rhythm_is_notated,
        "count": figure.count,
        "habitat": {
            "mode": {m: c for m, c in sorted(modes.items()) if c},
            "keys": dict(sorted(keys.items(), key=lambda kv: (-kv[1], kv[0]))),
        },
        "occurrences": [
            {"piece": _basename(occ.source_file), "key": occ.tonic, "mode": occ.mode}
            for occ in figure.examples
        ],
    }


def _merge(figures: Iterable[MinedFigure]) -> MinedFigure:
    """One figure carrying every composer's occurrences of a shared contour."""
    figures = list(figures)
    merged = MinedFigure(signature=figures[0].signature, intervals=figures[0].intervals)
    for figure in figures:
        merged.occurrences.extend(figure.occurrences)
        merged.clean_fine.update(figure.clean_fine)
        merged.coarse.update(figure.coarse)
    return merged


def partition(per_composer: Dict[str, List[MinedFigure]], top: int) -> Tuple[Dict[str, Dict], Dict]:
    """Split contours into per-composer (unique) vs shared (>=2 composers).

    Returns ({composer: yaml-doc}, shared-yaml-doc), each ranked by recurrence.
    """
    by_contour: Dict[Tuple[int, ...], Dict[str, MinedFigure]] = {}
    for composer, figures in per_composer.items():
        for figure in figures:
            by_contour.setdefault(figure.intervals, {})[composer] = figure

    unique: Dict[str, List[MinedFigure]] = {c: [] for c in per_composer}
    shared: List[Dict[str, MinedFigure]] = []
    for holders in by_contour.values():
        if len(holders) >= 2:
            shared.append(holders)
        else:
            [(composer, figure)] = holders.items()
            unique[composer].append(figure)

    composer_docs: Dict[str, Dict] = {}
    for composer, figures in unique.items():
        ranked = sorted(figures, key=lambda f: (-f.count, f.intervals))[:top]
        composer_docs[composer] = {
            f"{composer}_{_archetype(f.intervals)}_{len(f.intervals) + 1}n_{i:03d}": _figure_dict(f)
            for i, f in enumerate(ranked)
        }

    shared_doc: Dict[str, Dict] = {}
    ranked_shared = sorted(shared, key=lambda h: -sum(f.count for f in h.values()))[:top]
    for i, holders in enumerate(ranked_shared):
        merged = _merge(holders.values())
        entry = {"composers": {c: f.count for c, f in sorted(holders.items())}}
        entry.update(_figure_dict(merged))
        shared_doc[f"shared_{_archetype(merged.intervals)}_{len(merged.intervals) + 1}n_{i:03d}"] = entry
    return composer_docs, shared_doc
