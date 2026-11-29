"""Tests for the woven middle statements VARIED (planner/entry_variation.py, weave_line.relevelled, paired_vary's
keep_rhythm; docs/Tier3_Design/toccata/toccata_implement.md S4a V, S4c items 0 and 3).

Each property ships the case it must REJECT: no slice varies nothing (byte-identical); an unknown slice is refused;
the exposition and a device entry are never varied; a slice that keeps every restatement whole varies nothing; a
varied line keeps its rhythm, its note count and its first level; the variants are distinct and RANKED, a beat note
moved ranking after an off-beat one; a NOT KEPT piece varies every middle statement's countersubjects, a LOCKED one
whose odds keep everything whole varies none; a relevelled line refuses levels that do not fit it.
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
from planner.entry_variation import complex_lines, departure, variation_line, vary_statements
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
_MIDDLE: tuple[int, ...] = (2, 4, 5)
_SLICE: str = "toccata_fugues"


class _Lines:
    """A tracer keeping its decision lines."""
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def _vary(seed: int, tracer: _Lines | None = None) -> list:
    return vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name=_SLICE, seed=seed, tracer=tracer or _Lines())


def _policy(monkeypatch: pytest.MonkeyPatch, locked: tuple[int, int], kept_whole: tuple[int, int] | None = None) -> None:
    rules = load_rules()
    variation = rules.variation if kept_whole is None else replace(rules.variation, kept_whole=kept_whole)
    patched = replace(rules, countersubject_locked=locked, variation=variation)
    monkeypatch.setattr(entry_variation, "load_rules", lambda _path: patched)


def check_no_slice_varies_nothing() -> None:
    assert vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name="", seed=1, tracer=_Lines()) is _ENTRIES


def check_an_unknown_slice_is_refused() -> None:
    with pytest.raises(AssertionError, match="names no mined slice"):
        vary_statements(entries=_ENTRIES, pair=_PAIR, slice_name="nonesuch", seed=1, tracer=_Lines())


def check_only_middle_statements_vary_and_some_do() -> None:
    runs = [_vary(s) for s in range(1, 21)]
    for out in runs:
        assert [e.bar for e in out] == [e.bar for e in _ENTRIES]
        assert all(out[i].varied is None for i in (0, 1)), "the exposition stays plain"
        assert out[3].varied and all(v[0] == tuple(_PAIR.subject_pitch_levels) for v in out[3].varied), (
            "the inversion varies its countersubject only (toccata_implement.md S4aa)")
    assert any(out[i].varied for out in runs for i in _MIDDLE), "no middle statement ever varied"


def check_each_variant_keeps_rhythm_count_and_first_level_and_varies_a_line() -> None:
    plain = [tuple(_PAIR.subject_pitch_levels), tuple(_PAIR.cs1_pitch_levels)]
    for seed in range(1, 21):
        for entry in (e for e in _vary(seed) if e.varied):
            assert len(set(entry.varied)) == len(entry.varied), "the variants are distinct"
            for variant in entry.varied:
                assert len(variant) == 2
                assert all(len(v) == len(p) and v[0] == 0 for v, p in zip(variant, plain))
                assert any(v != p for v, p in zip(variant, plain)), "a variant varies a line"
            assert variation_line(entry, _PAIR).startswith(f"L2 Variation bar {entry.bar} ")


def check_the_variants_are_ranked_fewest_beat_notes_moved_first() -> None:
    lines = complex_lines(_PAIR)
    for seed in range(1, 21):
        for entry in (e for e in _vary(seed) if e.varied):
            ranks = [departure(v, lines) for v in entry.varied]
            assert ranks == sorted(ranks)


def check_a_beat_note_moved_ranks_after_an_off_beat_one() -> None:
    """REJECT: moving the beat-2 note (onset 1/4) departs more than moving the off-beat second note (onset 1/8)."""
    lines = complex_lines(_PAIR)
    s, cs = tuple(_PAIR.subject_pitch_levels), tuple(_PAIR.cs1_pitch_levels)
    off_beat = ((0, 1) + s[2:], cs)
    on_beat = (s[:2] + (5,) + s[3:], cs)
    assert departure(off_beat, lines) == (0, 1)
    assert departure(on_beat, lines) == (1, 1)
    assert departure(off_beat, lines) < departure(on_beat, lines)


def check_the_draw_is_seeded() -> None:
    assert _vary(7) == _vary(7)


def check_a_not_kept_piece_varies_every_middle_statements_countersubject(monkeypatch: pytest.MonkeyPatch) -> None:
    _policy(monkeypatch, locked=(0, 1))
    tracer = _Lines()
    out = _vary(3, tracer)
    assert tracer.lines[0].startswith("L2 Countersubject: NOT KEPT")
    assert all(out[i].varied for i in _MIDDLE), "a NOT KEPT countersubject is never stated whole"
    assert all(any(v[1] != tuple(_PAIR.cs1_pitch_levels) for v in out[i].varied) for i in _MIDDLE)


def check_a_locked_piece_keeping_every_restatement_whole_varies_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: LOCKED, at kept-whole odds of 1 of 1, no statement varies (an inversion's countersubjects are offered
    varied beside the plain ones regardless: toccata_implement.md S4aa)."""
    _policy(monkeypatch, locked=(1, 1), kept_whole=(1, 1))
    tracer = _Lines()
    for seed in range(1, 11):
        assert all(e.varied is None for e in _vary(seed, tracer) if e.treatment != "inversion")
    assert tracer.lines[0].startswith("L2 Countersubject: LOCKED")


def check_vary_keeping_rhythm_keeps_every_value_and_no_lead() -> None:
    rules = load_rules()
    idea = Idea(levels=tuple(_PAIR.subject_pitch_levels), values=tuple(_DURATIONS))
    for seed in range(20):
        varied = vary(idea, rules, 1, "C", (4, 4), random.Random(seed), keep_rhythm=True)
        assert varied is None or (varied.values == idea.values and varied.lead == idea.lead)


def check_the_mined_countersubject_odds_are_read() -> None:
    hits, of = load_rules().countersubject_locked
    assert 0 < hits < of, "the nine fugues hold both policies (tools/research/toccata_countersubject.py)"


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
