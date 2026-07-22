"""Falsifiable validator for the gesture grammar mining (finding #118, D2).

UNIT tier (no corpus): the bar-level classifiers read contour/rhythm and key one
(tonal, rhythm) per bar. CORPUS tier (skipped when the gitignored DBs are absent):
mining recovers the proven contrapuntal ordering (Bach answers far more than
Telemann). The mining survives as standalone corpus tooling; the runtime grammar
loader (``gesture_stream.grammar``) went with the ear-rejected note-making layer.
"""

import os

import pytest

from analysis.gesture.gesture_grammar_figures import bar_rhythm, bar_tonal, bar_figures
from analysis.gesture.gesture_mine import mine_composer

_CORPUS = os.environ.get("SERENDA_CORPUS_DIR") or os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "gestures", "corpus")
_HAVE = (os.path.isfile(os.path.join(_CORPUS, "bach.db"))
         and os.path.isfile(os.path.join(_CORPUS, "telemann.db")))
_needs_corpus = pytest.mark.skipif(not _HAVE, reason=f"corpus DBs absent under {_CORPUS}")


def check_bar_tonal_reads_contour() -> None:
    assert bar_tonal([60, 62, 64]) == "scale_up"
    assert bar_tonal([64, 62, 60]) == "scale_down"
    assert bar_tonal([60, 60, 60]) == "repeat"
    assert bar_tonal([60, 67]) == "leap"


def check_bar_rhythm_reads_duration() -> None:
    assert bar_rhythm([(0.0, 0.0625)] * 4) == "run"
    assert bar_rhythm([(0.0, 0.5)]) == "sustain"
    assert bar_rhythm([]) is None


def check_bar_figures_keys_by_bar() -> None:
    """One (tonal, rhythm) per bar, keyed by bar number so conversation can align."""
    line = [(0.0, 60, 0.25, 1, 0.0), (0.25, 62, 0.25, 1, 1.0),
            (1.0, 67, 0.5, 2, 0.0)]
    figures = bar_figures(line)
    assert set(figures) == {1, 2} and all(len(v) == 2 for v in figures.values()), figures


@_needs_corpus
def check_corpus_mining_recovers_contrapuntal_ordering() -> None:
    """The proven signal: Bach's bass answers the melody far more than Telemann's
    (imitation degree Bach >> Telemann), and Bach reads contrapuntal (>=0.25)."""
    bach = mine_composer(os.path.join(_CORPUS, "bach.db"), "bach")
    telemann = mine_composer(os.path.join(_CORPUS, "telemann.db"), "telemann")
    assert bach["pieces"] >= 8 and telemann["pieces"] >= 8, (bach["pieces"], telemann["pieces"])
    assert bach["imitation"]["degree"] > telemann["imitation"]["degree"], (
        bach["imitation"], telemann["imitation"])
    assert bach["imitation"]["degree"] >= 0.25, bach["imitation"]
