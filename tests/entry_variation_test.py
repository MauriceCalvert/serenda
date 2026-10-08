"""Tests for the woven middle statements VARIED (planner/entry_variation.py, weave_line.relevelled, paired_vary's
keep_rhythm; docs/Tier3_Design/toccata/toccata_implement.md S4a, V).

Each property ships the case it must REJECT: no slice varies nothing (byte-identical); an unknown slice is refused;
the exposition and a device entry are never varied; a slice that keeps every restatement whole varies nothing; a
varied line keeps its rhythm, its note count and its first level; a relevelled line refuses levels that do not fit it.
"""
import random
from dataclasses import replace
from fractions import Fraction as F

import pytest

from brief.brief_dump import brief_mapping
from common.domain_woven_idioms import WovenIdioms
from common.testing.dto_builders import a_brief, a_entry_spec, a_pair
from paired_ideas.paired_idea import Idea
from paired_ideas.paired_rules import load_rules
from paired_ideas.paired_vary import vary
from planner import entry_variation
from planner.entry_variation import variation_line, vary_statements
from weave.weave_line import WeaveLine, relevelled

_DURATIONS: list[F] = [F(1, 8), F(1, 8), F(1, 16), F(1, 16), F(1, 8), F(1, 8), F(1, 8), F(1, 4)]
_PAIR = a_pair(subject_degrees=[1, 3, 5, 3, 2, 1, 5, 1], subject_pitch_levels=[0, 2, 4, 2, 1, 0, -3, 0],
               subject_durations=_DURATIONS, answer_degrees=[5, 7, 2, 7, 6, 5, 2, 5], answer_durations=_DURATIONS,
               cs1_degrees=[3, 2, 1, 7, 1, 2, 3, 5], cs1_pitch_levels=[0, -1, -2, -3, -2, -1, 0, 2],
               cs1_durations=_DURATIONS)
_ENTRIES = [a_entry_spec(bar=1, cause="exposition"), a_entry_spec(bar=2, local_key="G", cause="exposition"),
            a_entry_spec(bar=5, local_key="Am", cause="arrival"),
            a_entry_spec(bar=8, local_key="F", treatment="inversion", cause="arrival"),
            a_entry_spec(bar=11, local_key="G", cause="trade"), a_entry_spec(bar=14, cause="arrival")]
_SLICE: str = "toccata_fugues"


def _varied_over_seeds(seeds: range) -> list[list]:
    return [vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name=_SLICE, seed=s) for s in seeds]


def check_no_slice_varies_nothing() -> None:
    assert vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name="", seed=1) is _ENTRIES


def check_an_unknown_slice_is_refused() -> None:
    with pytest.raises(AssertionError, match="names no mined slice"):
        vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name="nonesuch", seed=1)


def check_only_middle_statements_vary_and_some_do() -> None:
    runs = _varied_over_seeds(range(1, 21))
    for out in runs:
        assert [e.bar for e in out] == [e.bar for e in _ENTRIES]
        assert all(out[i].varied is None for i in (0, 1, 3)), "the exposition and the inversion stay plain"
    assert any(out[i].varied is not None for out in runs for i in (2, 4, 5)), "no middle statement ever varied"


def check_a_varied_line_keeps_rhythm_count_and_first_level() -> None:
    plain = [tuple(_PAIR.subject_pitch_levels), tuple(_PAIR.cs1_pitch_levels)]
    for out in _varied_over_seeds(range(1, 21)):
        for entry in (e for e in out if e.varied is not None):
            assert len(entry.varied) == 2
            assert all(len(v) == len(p) and v[0] == 0 for v, p in zip(entry.varied, plain))
            assert any(v != p for v, p in zip(entry.varied, plain)), "a varied entry varies a line"
            assert variation_line(entry, _PAIR).startswith(f"L2 Variation bar {entry.bar} ")


def check_the_draw_is_seeded() -> None:
    first = vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name=_SLICE, seed=7)
    assert first == vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name=_SLICE, seed=7)


def check_a_slice_keeping_every_restatement_whole_varies_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: the kept-whole odds govern; at 1 of 1 no statement varies."""
    rules = load_rules()
    whole = replace(rules, variation=replace(rules.variation, kept_whole=(1, 1)))
    monkeypatch.setattr(entry_variation, "load_rules", lambda _path: whole)
    for out in _varied_over_seeds(range(1, 11)):
        assert all(e.varied is None for e in out)


def check_vary_keeping_rhythm_keeps_every_value_and_no_lead() -> None:
    rules = load_rules()
    idea = Idea(levels=tuple(_PAIR.subject_pitch_levels), values=tuple(_DURATIONS))

    for seed in range(20):
        varied = vary(idea, rules, 1, "C", (4, 4), random.Random(seed), keep_rhythm=True)
        assert varied is None or (varied.values == idea.values and varied.lead == idea.lead)


def check_a_relevelled_line_derives_its_degrees_and_keeps_its_name() -> None:
    line = WeaveLine((1, 3, 5, 1), (F(1, 4),) * 4, (0, 2, 4, 0), "S")
    moved = relevelled(line, (0, 1, 4, -1))
    assert moved.degrees == (1, 2, 5, 7) and moved.name == "S" and moved.durations == line.durations


def check_a_relevelled_line_refuses_levels_that_do_not_fit() -> None:
    line = WeaveLine((1, 3, 5, 1), (F(1, 4),) * 4, (0, 2, 4, 0), "S")
    with pytest.raises(AssertionError, match="one level per note"):
        relevelled(line, (0, 1, 4))
    with pytest.raises(AssertionError, match="opening on 0"):
        relevelled(line, (1, 2, 4, 0))


def check_the_brief_file_keeps_the_woven_idioms_flat() -> None:
    """The `.brief` is READ AS INPUT, flat: the grouped record is written as its two keys, never as itself."""
    brief = replace(a_brief(), woven_idioms=WovenIdioms(episode_idiom="wtc4", restatement_variation=_SLICE))
    mapping = brief_mapping(brief)
    assert "woven_idioms" not in mapping
    assert (mapping["episode_idiom"], mapping["restatement_variation"]) == ("wtc4", _SLICE)
