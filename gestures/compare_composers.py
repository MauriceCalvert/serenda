"""Per-composer DISTINCTIVE head gestures, for a recognise-the-composer-by-ear test.

For each composer we mine the opening gestures of all its pieces, dedupe by pitch
contour (so rhythm variants of one shape don't take separate slots), then rank by
DISTINCTIVENESS vs the other composers pooled -- frequent for this composer, rare
elsewhere. Generic Baroque currency (e.g. a plain (10,10) step pair everyone
uses) is thereby eliminated, leaving what actually identifies each composer.
Renders the top-N to <composer>.mid (C major, no silent bars) and prints a table.

    PYTHONPATH=. <barok-venv>/python compare_composers.py
"""
import os
from typing import Dict, List, Tuple

from pipeline.bridge import rhythm_strings
from pipeline.constants import HEAD_WINDOW_LENGTHS
from pipeline.corpus_io import open_corpus
from pipeline.distinctiveness import ScoredFigure, score
from pipeline.emit import _bwv
from pipeline.fastload import load_openings
from pipeline.mine import MinedFigure, mine_openings
from pipeline.quality import is_head_candidate
from pipeline.render import RenderedGesture, write_audition_midi

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "corpus")
_OUT_DIR = os.path.join(_HERE, "out")
_COMPOSERS: Tuple[str, ...] = ("bach", "scarlatti", "handel", "vivaldi", "telemann")
_TOP = 8
# Lenient gate: small corpora (Vivaldi/Telemann) need a low recurrence floor.
_MIN_OCCURRENCES = 2
_MIN_PIECES = 2


def _contourize(table: Dict[str, MinedFigure]) -> Dict[str, MinedFigure]:
    """Merge signatures sharing a pitch contour (intervals) into one figure,
    keyed by the contour, so rhythm variants of one shape collapse."""
    merged: Dict[str, MinedFigure] = {}
    for figure in table.values():
        if not is_head_candidate(figure.intervals):
            continue
        key = str(figure.intervals)
        target = merged.get(key)
        if target is None:
            target = MinedFigure(signature=key, intervals=figure.intervals)
            merged[key] = target
        target.occurrences.extend(figure.occurrences)
        target.clean_fine.update(figure.clean_fine)
        target.coarse.update(figure.coarse)
    return merged


def _pool(tables: List[Dict[str, MinedFigure]]) -> Tuple[Dict[str, MinedFigure], int]:
    """Pool several contour tables into one (summed), with total windows."""
    pooled: Dict[str, MinedFigure] = {}
    total = 0
    for table in tables:
        for key, figure in table.items():
            target = pooled.get(key)
            if target is None:
                target = MinedFigure(signature=key, intervals=figure.intervals)
                pooled[key] = target
            target.occurrences.extend(figure.occurrences)
            target.clean_fine.update(figure.clean_fine)
            target.coarse.update(figure.coarse)
            total += figure.count
    return pooled, total


def _mine_composer(db_name: str) -> Tuple[Dict[str, MinedFigure], int, int]:
    """Return (contour table, total windows, pieces mined with a key)."""
    open_corpus(os.path.join(_CORPUS, f"{db_name}.db"))
    openings = load_openings(None, max(HEAD_WINDOW_LENGTHS))
    table, total_windows, skipped = mine_openings(openings, HEAD_WINDOW_LENGTHS)
    return _contourize(table), total_windows, (len(openings) - skipped)


def main() -> None:
    os.makedirs(_OUT_DIR, exist_ok=True)
    contours: Dict[str, Dict[str, MinedFigure]] = {}
    windows: Dict[str, int] = {}
    pieces: Dict[str, int] = {}
    for composer in _COMPOSERS:
        contours[composer], windows[composer], pieces[composer] = _mine_composer(composer)

    # Per composer: rank its contours by distinctiveness vs all the OTHERS pooled.
    distinctive: Dict[str, List[ScoredFigure]] = {}
    for composer in _COMPOSERS:
        others = [contours[c] for c in _COMPOSERS if c != composer]
        others_table, others_total = _pool(others)
        scored = score(
            contours[composer], windows[composer], others_table, others_total,
            min_occurrences=_MIN_OCCURRENCES, min_pieces=_MIN_PIECES,
        )
        distinctive[composer] = scored[:_TOP]
        gestures = [
            RenderedGesture(label=f"{composer}#{i + 1}", intervals=s.figure.intervals, durations=s.figure.modal_durations)
            for i, s in enumerate(distinctive[composer])
        ]
        if gestures:
            write_audition_midi(gestures, _OUT_DIR, f"{composer}.mid")
        print(f"{composer}: wrote {len(gestures)} distinctive gestures -> out/{composer}.mid")

    lines: List[str] = []
    lines.append("Each composer's most DISTINCTIVE opening contours (frequent for them,")
    lines.append("rare among the other Baroque composers); deduped by contour.")
    lines.append("Cell = % of that composer's pieces opening with the gesture.")
    lines.append("")
    lines.append("| composer | pieces | " + " | ".join(f"G{i + 1}" for i in range(_TOP)) + " |")
    lines.append("|" + "---|" * (_TOP + 2))
    for composer in _COMPOSERS:
        total = pieces[composer]
        cells = [f"{100.0 * s.bach_count / total:.1f}" for s in distinctive[composer]]
        cells += [""] * (_TOP - len(cells))
        lines.append(f"| {composer} | {total} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("Legend (%=of pieces; d=log-odds distinctiveness vs other composers; "
                 "intervals in tenths of a scale degree):")
    for composer in _COMPOSERS:
        total = pieces[composer]
        lines.append(f"\n{composer} ({total} pieces):")
        for i, s in enumerate(distinctive[composer]):
            figure = s.figure
            rhythm = "-".join(rhythm_strings(figure.modal_durations))
            pct = 100.0 * s.bach_count / total
            lines.append(
                f"  G{i + 1}: {pct:4.1f}% (self {s.bach_count:<3d} / others {s.baseline_count:<4d}) "
                f"d={s.distinctiveness:+4.2f}  {figure.intervals}  {rhythm}  "
                f"(e.g. {_bwv(figure.example.source_file)})"
            )

    report = "\n".join(lines)
    print("\n" + report)
    with open(os.path.join(_OUT_DIR, "composer_gestures.md"), "w", encoding="utf-8") as handle:
        handle.write(report + "\n")
    print(f"\ntable -> out/composer_gestures.md")


if __name__ == "__main__":
    main()
