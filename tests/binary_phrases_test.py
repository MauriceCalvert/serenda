"""planner.binary_phrases + binary_phrases_load: the phrase plan's interior closes drawn and validated
(scarlatti_phrase_design.md S2.1, P1)."""
import copy

import pytest

from fractions import Fraction

from common.domain_figure_plan import FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from planner.binary_phrases import MIN_PHRASE_BARS, plan_phrases
from planner.phrase_material import bar_pairs, restate_figures
from planner.binary_phrases_load import load_binary_phrases, parse_binary_phrases

_STAMP: dict = {"schema": "canonical", "db_label": "scarlatti.db", "derivations": ["load@2.4.0@2026-10-08T22:55:43"]}
_RAW: dict = {
    "corpus_stamp": _STAMP, "population": 4, "gaps": [1, 2, 3, 4, 4, 5, 6, 8, 13],
    "interior": {"first": {"HC": 2, "PAC": 1, "IAC": 2, "DC": 0}, "middle": {"HC": 3, "PAC": 1, "IAC": 1, "DC": 0},
                 "last": {"HC": 1, "PAC": 3, "IAC": 0, "DC": 1}},
    "material": {"first": {"new": 1, "previous": 0, "earlier": 0}, "middle": {"new": 1, "previous": 0, "earlier": 0},
                 "last": {"new": 1, "previous": 0, "earlier": 0}},
    "rhyme": {"n": 4, "returns": 0},
    "texture": {h: {"phrases": 10, "chorded": 4, "start": {"opening": 2, "middle": 1, "approach": 1},
                    "persist": [0.5, 0.75, 1.0, 1.0]} for h in ("upper", "lower")},
    "contour": {"peak": [0.1, 0.25, 0.5], "range": {"1-4": [12, 15], "5-8": [17], "9-16": [19], "17+": [23]}},
    "leaps": {"after_leap": {"leaps": 57, "onsets": 100}, "after_step": {"leaps": 26, "onsets": 100}},
    "heads": {"new": 100, "reuse": 14, "reuse_first": 4, "reach_up": 7, "reach_down": 7, "unison": 0.667},
}


def _table(**changes: object):
    raw = copy.deepcopy(_RAW)
    raw.update(changes)
    return parse_binary_phrases(raw=raw, source="fixture")


def _closes(**kw):
    return plan_phrases(**kw).closes


def _phrases(closes, first: int, resolution: int) -> list[int]:
    bars = [first - 1, *(c.bar for c in closes if first <= c.bar <= resolution), resolution]
    return [b - a for a, b in zip(bars, bars[1:])]


def check_every_phrase_holds_music_before_its_close() -> None:
    """Every interior close resolves MIN_PHRASE_BARS or more after the previous boundary and leaves the structural
    stamp a phrase of its own: no close on a half's first bar, none abutting a stamp, never two in one bar."""
    halves = ((1, 24, 24), (25, 47, 48))
    for seed in range(1, 60):
        closes = _closes(table=_table(), halves=halves, seed=seed)
        for first, stamp, resolution in halves:
            inside = [c.bar for c in closes if first <= c.bar <= resolution]
            assert all(b <= stamp - MIN_PHRASE_BARS for b in inside), (seed, inside)
            assert all(g >= MIN_PHRASE_BARS for g in _phrases(closes, first, resolution)[:-1]), (seed, inside)


def check_the_plan_closes_about_as_often_as_the_sample_says() -> None:
    """MUST REJECT the overshoot stop (the first build: one long gap ended the half, C/1 drew 2 closes in 50 bars).
    Over a sample of median 4.5, a 47-bar body averages several closes per half."""
    counts = [len(_closes(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=s)) for s in range(1, 60)]
    assert sum(counts) / len(counts) >= 6, counts


def check_the_remainder_ends_a_half() -> None:
    """A sample of one gap tiles a half whose length it divides: closes every 5 bars, the remainder the last phrase."""
    closes = _closes(table=_table(gaps=[5]), halves=((1, 15, 15),), seed=3)
    assert [c.bar for c in closes] == [5, 10]


def check_a_half_too_short_for_a_phrase_gets_no_close() -> None:
    assert _closes(table=_table(gaps=[4, 5]), halves=((1, 4, 4),), seed=1) == ()


def check_the_type_follows_the_third_of_the_half() -> None:
    """A table whose first third measured only half closes and whose last only deceptive ones draws exactly that;
    every type the table offers is drawn somewhere."""
    table = _table(interior={"first": {"HC": 5, "PAC": 0, "IAC": 0, "DC": 0},
                             "middle": {"HC": 0, "PAC": 1, "IAC": 1, "DC": 0},
                             "last": {"HC": 0, "PAC": 0, "IAC": 0, "DC": 5}})
    seen: set[str] = set()
    for seed in range(1, 40):
        for c in _closes(table=table, halves=((1, 30, 30),), seed=seed):
            third = min(2, 3 * (c.bar - 1) // 29)
            assert c.kind in {0: {"HC"}, 1: {"PAC", "IAC"}, 2: {"DC"}}[third], (seed, c)
            seen.add(c.kind)
    assert seen == {"HC", "PAC", "IAC", "DC"}


def check_the_plan_is_a_pure_function_of_its_inputs() -> None:
    a = _closes(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=9)
    assert a == _closes(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=9)


def check_a_half_with_no_bar_of_music_is_refused() -> None:
    with pytest.raises(AssertionError, match="holds no bar of music"):
        _closes(table=_table(), halves=((10, 10, 10),), seed=1)


@pytest.mark.parametrize("mutate, match", [
    (lambda r: r.pop("population"), "population"),
    (lambda r: r.update(gaps=[3, 2, 5]), "ascend"),
    (lambda r: r.update(gaps=[]), "non-empty"),
    (lambda r: r.update(gaps=[2, -1]), "-1"),
    (lambda r: r["interior"].pop("last"), "last"),
    (lambda r: r["interior"].update(first={"HC": 0, "PAC": 0, "IAC": 0, "DC": 0}), "nothing measured"),
    (lambda r: r.update(rhyme={"n": 2, "returns": 3}), "returns <= n"),
    (lambda r: r["material"].pop("middle"), "middle"),
    (lambda r: r["texture"]["upper"].update(chorded=3), "one persistence per chorded phrase"),
    (lambda r: r["contour"].update(peak=[0.5, 0.2]), "ascending"),
    (lambda r: r["contour"]["range"].pop("17+"), "17"),
    (lambda r: r["leaps"]["after_leap"].update(leaps=101), "leaps <= onsets"),
    (lambda r: r["texture"]["lower"].update(persist=[0.5, 0.75, 1.0, 1.5]), r"\(0, 1\]"),
    (lambda r: r["texture"]["lower"].update(start={"opening": 1, "middle": 1, "approach": 1}), "count the chorded"),
    (lambda r: r["interior"].update(first={"HC": 1, "PAC": 1, "IAC": 1}), "DC"),
    (lambda r: r["interior"].update(first={"HC": 1, "PAC": 1, "IAC": 1, "DC": 0, "EC": 1}), "EC"),
    (lambda r: r.pop("heads"), "heads"),
    (lambda r: r["heads"].update(reuse=101), "reuse <= new"),
    (lambda r: r["heads"].update(reuse_first=15), "reuse_first <= reuse"),
    (lambda r: r["heads"].update(reach_up=0), "reach_up >= 1"),
    (lambda r: r["heads"].update(unison=1.0), r"\[0, 1\)"),
    (lambda r: r["heads"].pop("reach_down"), "reach_down"),
])
def check_the_loader_refuses_a_faulty_table(mutate, match) -> None:
    raw = copy.deepcopy(_RAW)
    mutate(raw)
    with pytest.raises(AssertionError, match=match):
        parse_binary_phrases(raw=raw, source="fixture")


def check_a_sample_with_no_phrase_length_is_refused() -> None:
    with pytest.raises(AssertionError, match="no phrase of"):
        _closes(table=_table(gaps=[0, 1, 1]), halves=((1, 24, 24),), seed=1)


@pytest.mark.parametrize("name", ["../inventions", "a/b", "a\\b", ".", ".."])
def check_a_slice_name_that_is_a_path_is_refused(name: str) -> None:
    with pytest.raises(AssertionError, match="one slice folder"):
        load_binary_phrases(slice_name=name)


def check_the_mined_table_loads() -> None:
    table = load_binary_phrases(slice_name="scarlatti_binary")
    last = dict(table.interior["last"])
    assert len(table.gaps) > 500 and last["PAC"] > last["HC"]


_RETURNS = {"first": {"new": 1, "previous": 1, "earlier": 1}, "middle": {"new": 1, "previous": 2, "earlier": 2},
            "last": {"new": 0, "previous": 1, "earlier": 3}}


def check_a_return_restates_its_source_s_length_and_close() -> None:
    """P2: a return keeps its source's length and close type, and restates an earlier INTERIOR phrase only."""
    seen = 0
    for seed in range(1, 60):
        plan = plan_phrases(table=_table(material=_RETURNS), halves=((1, 24, 24), (25, 47, 48)), seed=seed)
        for i, p in enumerate(plan.phrases):
            if p.source is None or p.close is None:
                continue
            s = plan.phrases[p.source]
            assert p.source < i and s.close is not None, (seed, i, p.source)
            assert (p.last - p.first, p.close.kind) == (s.last - s.first, s.close.kind), (seed, p, s)
            seen += 1
    assert seen > 30


def check_an_all_new_table_draws_no_return() -> None:
    """MUST REJECT a return the table never measured."""
    for seed in range(1, 30):
        assert all(p.source is None for p in plan_phrases(table=_table(), halves=((1, 24, 24), (25, 47, 48)),
                                                          seed=seed).phrases)


def check_the_rhyme_restates_the_first_half_s_last_phrase() -> None:
    """With the rhyme measured at every phrase, the second half's last phrase restates the first half's last one --
    its length exactly -- wherever the half has room for it."""
    rhymed = 0
    for seed in range(1, 30):
        plan = plan_phrases(table=_table(rhyme={"n": 4, "returns": 4}), halves=((1, 24, 24), (25, 47, 48)), seed=seed)
        last_a = next(p for p in plan.phrases if p.close is None)
        last_b = plan.phrases[-1]
        assert last_b.close is None and last_b.last == 46
        if last_b.source is not None:
            assert plan.phrases[last_b.source] is last_a and last_b.last - last_b.first == last_a.last - last_a.first
            rhymed += 1
    assert rhymed >= 25


def _figures(n: int) -> FigurePlan:
    e, q = Fraction(1, 8), Fraction(1, 4)
    cells = [(e, e, e), (e, e, e), (q, e), (q, e), (e, e, e), (e, e, e), (e, e, e)][:n]
    roles = ["state", FIGURE_RESTATE, "free", FIGURE_RESTATE, "state", "state", "free"][:n]
    return FigurePlan(roles=tuple(roles), cells=tuple(cells), shifts=tuple(1 if r == FIGURE_RESTATE else 0 for r in roles),
                      lower_cells=tuple((Fraction(3, 8),) for _ in range(n)))


def check_a_return_takes_its_source_bars_figures() -> None:
    """The return's bars take the source's cells; its first bar STATES (nothing before it in its span to restate),
    and the plan's own invariant holds (FigurePlan re-validates: a restated bar repeats the previous bar's rhythm)."""
    plan = restate_figures(plan=_figures(7), pairs=((4, 1), (5, 2)))
    assert plan.cells[4:6] == _figures(7).cells[1:3]
    assert plan.roles[4] == FIGURE_STATE and plan.shifts[4] == 0 and plan.roles[5] == "free"


def check_bar_pairs_refuses_a_return_of_another_length() -> None:
    from planner.binary_phrases import Phrase, PhraseClose, PhrasePlan
    bad = PhrasePlan(phrases=(Phrase(first=1, last=3, close=PhraseClose(bar=4, kind="PAC"), source=None),
                              Phrase(first=5, last=6, close=PhraseClose(bar=7, kind="PAC"), source=0)))
    with pytest.raises(AssertionError, match="keeps its source's length"):
        bar_pairs(bad)


def check_no_material_sounds_three_times_in_a_row() -> None:
    """MUST REJECT a third consecutive statement of one material (D019: Dm/6's chain of one-bar returns sounded one
    bar four times). Returns of the previous phrase at every turn: echoes pair, never triple."""
    table = _table(material={t: {"new": 1, "previous": 8, "earlier": 1} for t in ("first", "middle", "last")})
    for seed in range(1, 60):
        plan = plan_phrases(table=table, halves=((1, 30, 30), (31, 59, 60)), seed=seed)
        roots = []
        for p in plan.phrases:
            i = plan.phrases.index(p)
            while plan.phrases[i].source is not None:
                i = plan.phrases[i].source
            roots.append(i)
        assert all(not (a == b == c) for a, b, c in zip(roots, roots[1:], roots[2:])), (seed, roots)


def check_the_line_draws_follow_the_table() -> None:
    """P4: each span's arch takes a peak from the sample and half its band's range in scale steps; only FREE bars
    arpeggiate, at the after-leap rate after an arpeggio and the after-step rate otherwise."""
    from common.domain import FigurationSpec, GaitVariant
    from common.domain_figure_plan import FIGURE_FREE
    from planner.phrase_line import draw_arpeggios, span_variants
    table = _table()
    v = GaitVariant(motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0, peak_fraction=Fraction(1, 2),
                    peak_steps=4)
    fgs = [FigurationSpec(start_bar=1, bars=3, from_key="C", progression=(1, 5, 1)),
           FigurationSpec(start_bar=5, bars=6, from_key="C", progression=(1, 2, 3, 4, 5, 1))]
    for seed in range(1, 20):
        a, b = span_variants(figurations=fgs, variant=v, table=table, seed=seed)
        assert float(a.peak_fraction) in (0.1, 0.25, 0.5) and a.peak_steps == 4
        assert b.peak_steps == round(17 * 7 / 24)
    roles = tuple(["state", FIGURE_FREE, FIGURE_FREE, "state"] * 10)
    e = Fraction(1, 8)
    plan = FigurePlan(roles=roles, cells=((e, e, e),) * 40, shifts=(0,) * 40, lower_cells=((Fraction(3, 8),),) * 40)
    flags = draw_arpeggios(plan=plan, table=table, seed=3).arpeggios
    assert len(flags) == 40 and not any(f for f, r in zip(flags, roles) if r != FIGURE_FREE) and any(flags)

