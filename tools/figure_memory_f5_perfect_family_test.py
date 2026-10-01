"""M1.0 item F5 (figure_memory.md sec 2.1): the <= 2-beat perfect family over F4's reader -- the walk, the checker's
own metric-class predicate in two bands, each shown counting what it must count and REFUSING what it must refuse
(E007). Hand-built surfaces in 4/4 (a beat is a quarter, 1/4 of a whole note); the end-to-end run reads F4's
in-memory corpus.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f5_perfect_family as f5          # noqa: E402
import figure_memory_registration as fr               # noqa: E402
from figure_memory_f4_surface import Row, Surface, Voice   # noqa: E402
from figure_memory_f4_weak_attacks_test import HANDS, corpus_of   # noqa: E402

E = Fraction(1, 8)
ONE, TWO = f5.BANDS


def _surface(upper: list[tuple[Fraction, Fraction, int]], lower: list[tuple[Fraction, Fraction, int]]) -> Surface:
    return Surface(metre=(4, 4), upper=Voice([Row(*r) for r in upper], label="upper"),
                   lower=Voice([Row(*r) for r in lower], label="lower"), bars=Fraction(1))


def _two(t2: Fraction, upper: tuple[int, int], lower: tuple[int, int]) -> Surface:
    """Two verticals, at 0 and at t2, each voice holding its first note until t2."""
    return _surface([(Fraction(0), t2, upper[0]), (t2, E, upper[1])], [(Fraction(0), t2, lower[0]), (t2, E, lower[1])])


def _registration() -> dict:
    return fr.read().items[f5.NAME]


def check_similar_fifths_an_eighth_apart_are_an_adjacent_one_beat_pair() -> None:
    fam = f5.family(_two(E, (72, 74), (65, 67)))
    assert fam == {"walk": 2, ONE: {"pairs": 1, "arrivals": 1}, TWO: {"pairs": 0, "arrivals": 0}, "adjacent_similar": 1}


def check_similar_fifths_a_beat_and_a_half_apart_fall_in_the_second_band() -> None:
    fam = f5.family(_two(3 * E, (72, 74), (65, 67)))
    assert fam[ONE] == {"pairs": 0, "arrivals": 0} and fam[TWO] == {"pairs": 1, "arrivals": 1}
    assert fam["adjacent_similar"] == 0    # D013's walk pair is read in the one-beat band only


def check_contrary_octaves_are_the_partner_and_not_similar() -> None:
    fam = f5.family(_two(E, (72, 74), (60, 50)))
    assert fam[ONE]["pairs"] == 1 and fam["adjacent_similar"] == 0


def check_what_the_metric_class_refuses_is_never_counted() -> None:
    refused = (_two(3 * 2 * E, (72, 74), (65, 67)),    # three beats apart: past the reach
               _two(E, (72, 74), (65, 55)),            # contrary fifths
               _two(E, (72, 84), (60, 48)),            # an octave re-voiced: neither pitch class moved
               _two(E, (72, 74), (65, 65)))            # oblique
    for s in refused:
        fam = f5.family(s)
        assert fam[ONE]["pairs"] == fam[TWO]["pairs"] == 0, fam


def check_the_walk_reads_the_top_of_a_double_stop() -> None:
    upper = [(Fraction(0), E, 72), (Fraction(0), E, 76), (E, E, 74), (E, E, 78)]
    s = _surface(upper, [(Fraction(0), E, 69), (E, E, 71)])
    assert f5.walk(s) == [(Fraction(0), 76, 69), (E, 78, 71)] and f5.family(s)[ONE]["pairs"] == 1


def check_the_walk_skips_an_onset_where_one_voice_rests() -> None:
    s = _surface([(Fraction(0), E, 72), (E, E, 74), (2 * E, E, 76)], [(Fraction(0), E, 65), (2 * E, E, 69)])
    assert [v[0] for v in f5.walk(s)] == [Fraction(0), 2 * E]


def check_a_line_that_is_not_the_top_note_convention_is_refused() -> None:
    with pytest.raises(AssertionError, match="outlasts"):
        f5.top_line(Voice([Row(Fraction(0), 4 * E, 60), Row(2 * E, 2 * E, 62)], label="overlap"))
    with pytest.raises(AssertionError, match="end apart"):
        f5.top_line(Voice([Row(Fraction(0), 2 * E, 60), Row(Fraction(0), E, 64), Row(2 * E, E, 62)], label="split"))


def check_a_banded_or_foreign_prior_is_refused() -> None:
    reg = _registration()
    with pytest.raises(AssertionError, match="implements none"):
        f5.beside_prior({}, {**reg["prior"], "band": [40, 43]})
    with pytest.raises(AssertionError, match="beside its own population"):
        f5.measure(corpus=corpus_of(HANDS), registration={**reg, "prior": {**reg["prior"], "population": "fig3"}})


def check_the_item_stages_both_populations_and_quotes_the_prior_without_stopping() -> None:
    result = f5.measure(corpus=corpus_of(HANDS), registration=_registration())
    summary, rows = result.artefact["summary"], result.artefact["rows"]
    assert len(rows) == 15 + 19 and summary["read"]["bars"] == 30.0 and summary["sensitivity"]["post_hoc"] is True
    assert summary["read"][ONE]["pairs"] == 15 * rows[0][ONE]["pairs"]
    assert summary["read"]["per_100_bars"][TWO]["arrivals"] == pytest.approx(100 * rows[0][TWO]["arrivals"] / 2)
    assert len(result.checks) == 1 and not result.checks[0].stop and "41.6" in result.checks[0].label
    yaml.safe_dump(dict(result.artefact))    # plain YAML types only
