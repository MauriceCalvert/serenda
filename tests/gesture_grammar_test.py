"""Falsifiable validator for the gesture grammar mining + loader (finding #118, D2).

UNIT tier (no corpus): the bar-level classifiers read contour/rhythm, the frozen
``ordered_preference`` curation is deterministic (count-desc, alphabet tiebreak, no
RNG), and the loader REJECTS every corrupt shape (unknown verb, negative count,
out-of-range imitation, missing voice) -- a validator that cannot fail proves
nothing. CORPUS tier (skipped when the gitignored DBs are absent): mining recovers
the proven contrapuntal ordering (Bach answers far more than Telemann).
"""

import os

import pytest
import yaml

from analysis.gesture_grammar_verbs import bar_rhythm, bar_tonal, bar_verbs
from analysis.gesture_mine import mine_composer
from gesture_stream.grammar import load_grammar, ordered_preference

_CORPUS = os.environ.get("SERENDA_CORPUS_DIR") or os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "gestures", "corpus")
_HAVE = (os.path.isfile(os.path.join(_CORPUS, "bach.db"))
         and os.path.isfile(os.path.join(_CORPUS, "telemann.db")))
_needs_corpus = pytest.mark.skipif(not _HAVE, reason=f"corpus DBs absent under {_CORPUS}")


def _valid_doc() -> dict:
    voice = {"tonal": {"scale_up": 5, "repeat": 2}, "rhythm": {"run": 4, "plain": 3}}
    succ = {"tonal": {"scale_up": {"repeat": 2}}, "rhythm": {"run": {"plain": 1}}}
    return {"composer": "test", "pieces": 3,
            "marginals": {"melody": voice, "bass": {"tonal": {"repeat": 9}, "rhythm": {"sustain": 9}}},
            "succession": {"melody": succ, "bass": succ},
            "conversation": {"run": {"plain": 2}},
            "imitation": {"degree": 0.5, "bass_sustain": 0.1}}


def _load(tmp_path, doc: dict):
    path = tmp_path / "g.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return load_grammar(str(path))


def check_bar_tonal_reads_contour() -> None:
    assert bar_tonal([60, 62, 64]) == "scale_up"
    assert bar_tonal([64, 62, 60]) == "scale_down"
    assert bar_tonal([60, 60, 60]) == "repeat"
    assert bar_tonal([60, 67]) == "leap"


def check_bar_rhythm_reads_duration() -> None:
    assert bar_rhythm([(0.0, 0.0625)] * 4) == "run"
    assert bar_rhythm([(0.0, 0.5)]) == "sustain"
    assert bar_rhythm([]) is None


def check_bar_verbs_keys_by_bar() -> None:
    """One (tonal, rhythm) per bar, keyed by bar number so conversation can align."""
    line = [(0.0, 60, 0.25, 1, 0.0), (0.25, 62, 0.25, 1, 1.0),
            (1.0, 67, 0.5, 2, 0.0)]
    verbs = bar_verbs(line)
    assert set(verbs) == {1, 2} and all(len(v) == 2 for v in verbs.values()), verbs


def check_ordered_preference_is_deterministic() -> None:
    """Descending count, ties broken by verb name -- no RNG, stable every call."""
    order = ordered_preference({"a": 1, "b": 3, "c": 3})
    assert order == ["b", "c", "a"], order
    assert ordered_preference({"x": 2, "y": 2}) == ["x", "y"]


def check_loader_accepts_a_valid_grammar(tmp_path) -> None:
    g = _load(tmp_path, _valid_doc())
    assert g.composer == "test" and g.pieces == 3 and g.imitation["degree"] == 0.5


def check_loader_rejects_unknown_verb(tmp_path) -> None:
    doc = _valid_doc()
    doc["marginals"]["melody"]["tonal"] = {"nonsense": 1}
    with pytest.raises(AssertionError):
        _load(tmp_path, doc)


def check_loader_rejects_negative_count(tmp_path) -> None:
    doc = _valid_doc()
    doc["marginals"]["melody"]["tonal"] = {"scale_up": -1}
    with pytest.raises(AssertionError):
        _load(tmp_path, doc)


def check_loader_rejects_out_of_range_imitation(tmp_path) -> None:
    doc = _valid_doc()
    doc["imitation"]["degree"] = 1.5
    with pytest.raises(AssertionError):
        _load(tmp_path, doc)


def check_loader_rejects_missing_voice(tmp_path) -> None:
    doc = _valid_doc()
    del doc["marginals"]["bass"]
    with pytest.raises((AssertionError, KeyError)):
        _load(tmp_path, doc)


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
