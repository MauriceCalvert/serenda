"""Per-composer top head gestures, for a recognise-the-composer-by-ear test.

For each composer, mine the opening gestures of ALL its pieces (uniform across
composers -- not Bach-imitative-only -- so the comparison is fair), take the 8
most FREQUENT (after the junk gate), and render them to <composer>.mid (C major,
no silent bars). Also prints a table: row per composer, columns G1..G8, cells =
occurrence counts; plus a legend mapping each cell to its gesture shape.

    PYTHONPATH=. <barok-venv>/python compare_composers.py
"""
import os
from typing import Dict, List, Tuple

from pipeline.bridge import rhythm_strings
from pipeline.constants import HEAD_WINDOW_LENGTHS
from pipeline.corpus_io import open_corpus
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


def _composer_top(db_name: str) -> Tuple[List[MinedFigure], int]:
    """Return (top-8 figures by frequency, number of pieces mined with a key)."""
    open_corpus(os.path.join(_CORPUS, f"{db_name}.db"))
    openings = load_openings(None, max(HEAD_WINDOW_LENGTHS))
    table, _total, skipped = mine_openings(openings, HEAD_WINDOW_LENGTHS)
    total_pieces = len(openings) - skipped
    figures = [f for f in table.values() if is_head_candidate(f.intervals)]
    figures.sort(key=lambda f: (f.count, f.num_pieces), reverse=True)
    return figures[:_TOP], total_pieces


def main() -> None:
    os.makedirs(_OUT_DIR, exist_ok=True)
    results: Dict[str, List[MinedFigure]] = {}
    pieces: Dict[str, int] = {}
    for composer in _COMPOSERS:
        figures, total_pieces = _composer_top(composer)
        results[composer] = figures
        pieces[composer] = total_pieces
        gestures = [
            RenderedGesture(label=f"{composer}#{i + 1}", intervals=f.intervals, durations=f.modal_durations)
            for i, f in enumerate(figures)
        ]
        write_audition_midi(gestures, _OUT_DIR, f"{composer}.mid")
        print(f"{composer}: wrote {len(figures)} gestures -> out/{composer}.mid")

    # Cells = % of that composer's pieces opening with the gesture (count == #pieces
    # for a signature), so corpora of different sizes compare fairly.
    lines: List[str] = []
    lines.append("Normalised: each cell = % of that composer's pieces that open with the gesture.")
    lines.append("")
    lines.append("| composer | pieces | " + " | ".join(f"G{i + 1}" for i in range(_TOP)) + " |")
    lines.append("|" + "---|" * (_TOP + 2))
    for composer in _COMPOSERS:
        total = pieces[composer]
        cells = [f"{100.0 * f.count / total:.1f}" for f in results[composer]]
        cells += [""] * (_TOP - len(cells))
        lines.append(f"| {composer} | {total} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("Legend (gesture shape per cell; %=of pieces; intervals in tenths of a scale degree):")
    for composer in _COMPOSERS:
        total = pieces[composer]
        lines.append(f"\n{composer} ({total} pieces):")
        for i, f in enumerate(results[composer]):
            rhythm = "-".join(rhythm_strings(f.modal_durations))
            pct = 100.0 * f.count / total
            lines.append(
                f"  G{i + 1}: {pct:4.1f}% ({f.count:<3d}/{total}) "
                f"{f.intervals}  {rhythm}  (e.g. {_bwv(f.example.source_file)})"
            )

    report = "\n".join(lines)
    print("\n" + report)
    with open(os.path.join(_OUT_DIR, "composer_gestures.md"), "w", encoding="utf-8") as handle:
        handle.write(report + "\n")
    print(f"\ntable -> out/composer_gestures.md")


if __name__ == "__main__":
    main()
