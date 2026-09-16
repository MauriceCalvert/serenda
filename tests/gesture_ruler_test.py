"""Falsifiable validator for the gesture ruler (finding #118, D1).

Two tiers. The UNIT tier (no corpus) proves the classifiers and statistics can
FAIL: a scale reads as ascent, identical distributions do NOT separate, disjoint
ones DO. The CORPUS tier (skipped when the gitignored corpus DBs are absent -- runs
in the main checkout) is the acceptance battery, on canonical.db since 2026-09-16
(it read the retired bach.db until then): MUST-FLAG Bach vs Telemann, MUST-NOT-FLAG
Bach vs itself, and ORDER. A validator that cannot fail proves nothing (workflow/README).

ORDER is asserted where canonical.db shows it (docs/Tier3_Design/gesture_floor.md S2).
The whole vector's separation SURVIVES a contour scramble there (LOO 85.8% real, 81.7%
scrambled, both p < 0.001): its rhythm histograms are duration shares, and a scramble
moves durations between slots without changing their shares. The order-borne half is
the TONAL histogram, whose separation collapses to chance (72.6% to 54.6%, p 0.002 to
0.378), so that is the collapse asserted; the whole vector keeps its weaker check.
"""

import os
import random

import pytest

from analysis.gesture import gesture_ruler
from analysis.gesture.gesture_features import shuffle_line
from analysis.gesture.gesture_stats import membership, separate
from analysis.gesture.gesture_figures import FEATURES, TONAL, rhythm_histogram, sequence_fraction, tonal_histogram
from analysis.gesture.gesture_stats import Region

_CORPUS = os.environ.get("SERENDA_CORPUS") or os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "corpus")
# Bach is canonical.db; bach.db is RETIRED and never analysed (CLAUDE.md).
_BACH = "canonical"
_HAVE = (os.path.isfile(os.path.join(_CORPUS, f"{_BACH}.db"))
         and os.path.isfile(os.path.join(_CORPUS, "telemann.db")))
_TONAL = [j for j, name in enumerate(FEATURES) if name[1:3] == "T_"]
_needs_corpus = pytest.mark.skipif(not _HAVE, reason=f"corpus DBs absent under {_CORPUS}")
_CACHE: dict = {}


def _line(midis: list[int], durs: list[float] | None = None) -> list:
    """A synthetic reduced line: on-beat notes, one per whole-note offset."""
    ds = durs if durs is not None else [0.25] * len(midis)
    return [(float(i), m, ds[i], i // 4 + 1, float(i % 4)) for i, m in enumerate(midis)]


def _cloud(center: float, n: int, rng: random.Random) -> list:
    """A region of n jittered vectors around a constant per-feature ``center``."""
    return [[center + rng.uniform(-0.5, 0.5) for _ in range(len(FEATURES))] for _ in range(n)]


def _region(name: str, scramble: int | None = None) -> list:
    key = (name, scramble)
    if key not in _CACHE:
        _CACHE[key] = gesture_ruler.region(gesture_ruler.corpus_db(_CORPUS, name), scramble)
    return _CACHE[key]


def check_tonal_classifier_reads_contour() -> None:
    """A scale reads as ascent, a static line as repeat, an alternating wide line
    as leap -- the classifier is not inert."""
    asc = tonal_histogram(_line([60, 62, 64, 65, 67, 69, 71]), 0)
    assert asc[TONAL.index("ascent")] == 1.0, asc
    rep = tonal_histogram(_line([60, 60, 60, 60, 60]), 0)
    assert rep[TONAL.index("repeat")] == 1.0, rep
    leap = tonal_histogram(_line([60, 67, 60, 67, 60, 67]), 0)
    assert leap[TONAL.index("leap")] == 1.0, leap


def check_rhythm_classifier_reads_duration() -> None:
    """A 16th line reads as run, a half-note line as sustain."""
    from analysis.gesture.gesture_figures import RHYTHM
    run = rhythm_histogram(_line([60] * 6, [0.0625] * 6))
    assert run[RHYTHM.index("run")] == 1.0, run
    sus = rhythm_histogram(_line([60] * 6, [0.5] * 6))
    assert sus[RHYTHM.index("sustain")] == 1.0, sus


def check_sequence_fraction_flags_a_repeated_cell() -> None:
    """A line whose interval cell repeats scores > 0; strictly-growing intervals
    (no repeat) score 0."""
    assert sequence_fraction(_line([60, 62, 64, 60, 62, 64, 60, 62, 64])) > 0.0
    assert sequence_fraction(_line([60, 61, 63, 66, 70, 75])) == 0.0


def check_shuffle_preserves_grid_and_values() -> None:
    """The order control keeps every time slot and the multiset of (midi,duration)
    -- it scrambles contour, nothing else."""
    line = _line([60, 64, 67, 72, 60, 55], [0.25, 0.125, 0.5, 0.0625, 0.25, 0.25])
    sh = shuffle_line(line, random.Random(3))
    assert [(o, b, be) for o, _m, _d, b, be in sh] == [(o, b, be) for o, _m, _d, b, be in line]
    assert sorted((m, d) for _o, m, d, _b, _be in sh) == sorted((m, d) for _o, m, d, _b, _be in line)


def check_identical_distributions_do_not_separate() -> None:
    """Two regions from the SAME distribution must read as chance (LOO ~ 0.5, high
    p) -- the must-not-flag rejection case, corpus-free."""
    rng = random.Random(1)
    _d, p, acc = separate(_cloud(0.0, 30, rng), _cloud(0.0, 30, rng), rng)
    assert 0.35 <= acc <= 0.65, acc
    assert p > 0.05, p


def check_disjoint_distributions_separate() -> None:
    """Two disjoint clouds must separate cleanly (LOO ~ 1.0, p ~ 0) -- proves the
    statistic can flag."""
    rng = random.Random(2)
    _d, p, acc = separate(_cloud(0.0, 30, rng), _cloud(10.0, 30, rng), rng)
    assert acc > 0.95 and p < 0.05, (acc, p)


def check_membership_ranks_the_matching_region_first() -> None:
    """A sample drawn from region X's distribution lands nearest X, not Y."""
    rng = random.Random(4)
    regions = {"X": _cloud(0.0, 30, rng), "Y": _cloud(10.0, 30, rng)}
    ranked = membership(_cloud(0.0, 20, rng), regions)
    assert ranked[0][0] == "X", ranked


@_needs_corpus
def check_corpus_must_flag_bach_vs_telemann() -> None:
    """Two real composers separate order-borne: small p, LOO well above chance."""
    _d, p, acc = separate(_region(_BACH), _region("telemann"), random.Random(1729))
    assert p < 0.05 and acc > 0.6, (p, acc)


@_needs_corpus
def check_corpus_must_not_flag_bach_vs_bach() -> None:
    """A composer does not separate from itself: the self-null LOO sits near 0.5."""
    mean_loo, _max_loo = gesture_ruler.null_split(_region(_BACH), random.Random(1729))
    assert mean_loo < 0.6, mean_loo


@_needs_corpus
def check_corpus_order_scramble_collapses_separation() -> None:
    """Contour-scramble weakens the whole vector's discrimination: the scrambled LOO
    drops below the real one."""
    rng = random.Random(1729)
    _d, _p, real = separate(_region(_BACH), _region("telemann"), rng)
    _ds, _ps, scrambled = separate(_region(_BACH, 1729), _region("telemann", 1729), rng)
    assert scrambled < real, (real, scrambled)


def _tonal(region: Region) -> Region:
    return [[row[j] for j in _TONAL] for row in region]


@_needs_corpus
def check_corpus_order_scramble_collapses_the_tonal_separation() -> None:
    """The decisive order test, on the order-borne half: Bach and Telemann separate on
    their tonal histograms, and contour-scrambled they no longer do."""
    _d, p_real, _acc = separate(_tonal(_region(_BACH)), _tonal(_region("telemann")),
                                random.Random(1729))
    _ds, p_scrambled, _accs = separate(_tonal(_region(_BACH, 1729)),
                                       _tonal(_region("telemann", 1729)), random.Random(1729))
    assert p_real < 0.05 < p_scrambled, (p_real, p_scrambled)
