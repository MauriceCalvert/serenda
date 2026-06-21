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
from pipeline.collect import (
    CountedTable, collapse_by_contour, mine_composer, score_against_others,
)
from pipeline.distinctiveness import ScoredFigure
from pipeline.emit import _source_id
from pipeline.render import RenderedGesture, write_audition_midi

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "corpus")
_OUT_DIR = os.path.join(_HERE, "out")
_COMPOSERS: Tuple[str, ...] = ("bach", "scarlatti", "handel", "vivaldi", "telemann")
_TOP = 8
# Lenient gate: small corpora (Vivaldi/Telemann) need a low recurrence floor.
_MIN_OCCURRENCES = 2
_MIN_PIECES = 2


def _contour_table(db_name: str) -> CountedTable:
    """Mine one composer's openings, collapsed to contour-keyed figures."""
    table, total = mine_composer(_CORPUS, db_name)
    return collapse_by_contour(table), total


def main() -> None:
    os.makedirs(_OUT_DIR, exist_ok=True)
    contours: Dict[str, CountedTable] = {
        composer: _contour_table(composer) for composer in _COMPOSERS
    }
    # denominator for the "% of pieces" cells: pieces that contributed any head.
    pieces: Dict[str, int] = {
        composer: len({occ.piece_id for figure in contours[composer][0].values()
                       for occ in figure.occurrences})
        for composer in _COMPOSERS
    }

    # Per composer: rank its contours by distinctiveness vs all the OTHERS pooled.
    distinctive: Dict[str, List[ScoredFigure]] = {}
    for composer in _COMPOSERS:
        others = [contours[c] for c in _COMPOSERS if c != composer]
        scored = score_against_others(
            contours[composer], others,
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
        cells = [f"{100.0 * s.own_count / total:.1f}" for s in distinctive[composer]]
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
            pct = 100.0 * s.own_count / total
            lines.append(
                f"  G{i + 1}: {pct:4.1f}% (self {s.own_count:<3d} / others {s.baseline_count:<4d}) "
                f"d={s.distinctiveness:+4.2f}  {figure.intervals}  {rhythm}  "
                f"(e.g. {_source_id(figure.example.source_file)})"
            )

    report = "\n".join(lines)
    print("\n" + report)
    with open(os.path.join(_OUT_DIR, "composer_gestures.md"), "w", encoding="utf-8") as handle:
        handle.write(report + "\n")
    print(f"\ntable -> out/composer_gestures.md")


if __name__ == "__main__":
    main()
