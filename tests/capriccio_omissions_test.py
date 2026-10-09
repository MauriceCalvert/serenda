"""The toccata omissions (docs/Tier3_Design/toccata/toccata_implement.md S4c): the mined link rules, the walked
episodes' material, laps and return (items 2, 5, 6), the paired entries (item 7), the modulating episodes (item 4),
the capriccio body's links (item 9), the opening cell and the subject draw's rank (item 8).

Each property ships the case it must REJECT: no slice changes nothing; a malformed rules file is refused; a lap never
moves its first note nor makes a repeat; a return needs an earlier episode far enough before it; a pair needs room and
an arrival or ground entry; an arrival moves back only into a free episode of three bars, never the return; a varied
link keeps its half bar's pitches; a chromatic note has no place in the opening cell; a head unlike the cell ranks
after a like one; an opening cell of non-integers is refused.
"""
import random
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

import pytest

from assembly.opening_cell import opening_cell
from assembly.suite_plan import _parse_movement
from brief.brief_resolver_episode import resolve_development_keys, resolve_opening_cell
from composition_model.sectional_body import APPROACH_BARS, BodyArea, tonic_area
from imitative.imitative_journey import draw_route, invention_dwell
from imitative.imitative_journey_order import woven_transitions
from common.domain import Note
from common.domain_woven_idioms import WovenIdioms
from common.formation_load import load_formation
from common.imitative_parts import companion
from common.testing.dto_builders import a_brief, a_cadence_spec, a_entry_spec, a_episode_spec, a_pair
from paired_ideas.paired_rules import load_rules
from planner import entry_pairs, episode_variation, key_arrivals
from planner.entry_pairs import pair_entries
from planner.episode_variation import vary_episodes
from planner.key_arrivals import harmonic_journey
from planner.link_rules import EXACT, EXCURSION, VARIED, load_links, position
from planner.sequence_figure import Model, moved as _moved, realised, thinned as _thinned, turned as _turned
from planner.sequence_link_variation import built_breaks, models_line, plan_models, vary_body
from subject_head_rank import head_ranked, likeness, ranked_walk
from weave.weave_ep_authored import authored, bar_laps, lapped
from weave.weave_line import WeaveLine
from weave.weave_run_rank import RunMemory
from weave.weave_run_window import RunSpec

_SLICE: str = "toccata_fugues"
_DURS: list[F] = [F(1, 8)] * 8
_PAIR = a_pair(subject_degrees=[1, 3, 5, 3, 2, 1, 5, 1], subject_pitch_levels=[0, 2, 4, 2, 1, 0, -3, 0],
               subject_durations=_DURS, answer_degrees=[5, 7, 2, 7, 6, 5, 2, 5], answer_durations=_DURS,
               cs1_degrees=[3, 2, 1, 7, 1, 2, 3, 5], cs1_pitch_levels=[0, -1, -2, -3, -2, -1, 0, 2],
               cs1_durations=_DURS)


class _Lines:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


# --- the mined link rules ---------------------------------------------------------------------------------------

def check_the_mined_link_rules_load() -> None:
    rules = load_links()
    assert set(rules.by_link) == {"2", "3", "4+"} and all(rules.by_link[p][EXACT] > 0 for p in rules.by_link)
    assert rules.returns[0] > 0 and rules.return_gap_bars > 0 and set(rules.strikes_changed) <= {1, 2, 3}


def check_a_rules_file_of_another_schema_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "links.yaml"
    path.write_text("schema: something_else\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="not a toccata_sequence_links"):
        load_links(path)


def check_a_chains_first_unit_is_no_link() -> None:
    assert (position(2), position(3), position(9)) == ("2", "3", "4+")
    with pytest.raises(AssertionError, match="first link"):
        position(1)


# --- the walked episodes (items 2, 5, 6) ------------------------------------------------------------------------

def _episodes() -> list:
    return [a_episode_spec(start_bar=6, bars=3, from_key="C", to_key="C"),
            a_episode_spec(start_bar=14, bars=3, from_key="G", to_key="G"),
            a_episode_spec(start_bar=25, bars=3, from_key="Em", to_key="Em")]


def _vary(seed: int, episodes: list | None = None) -> list:
    return vary_episodes(episodes=episodes or _episodes(), pair=_PAIR, slice_name=_SLICE, seed=seed, tracer=_Lines())


def check_no_slice_plans_the_walk_as_before() -> None:
    eps = _episodes()
    assert vary_episodes(episodes=eps, pair=_PAIR, slice_name="", seed=1, tracer=_Lines()) is eps


def check_every_run_bar_draws_its_second_lap_and_some_vary() -> None:
    laps = [lap for s in range(1, 31) for ep in _vary(s) for lap in ep.laps]
    assert all(len(ep.laps) == ep.bars - 1 for ep in _vary(3))
    assert all((k == 0 and not j) or k in (1, 2, 3) for k, j in laps)
    assert any(k for k, _j in laps) and any(not k for k, _j in laps)


def check_the_material_varies_the_lines_keeping_their_length_and_first_level() -> None:
    plain = (tuple(_PAIR.subject_pitch_levels), tuple(_PAIR.cs1_pitch_levels))
    for ep in (e for s in range(1, 11) for e in _vary(s) if e.material is not None):
        assert all(len(m) == len(p) and m[0] == 0 for m, p in zip(ep.material, plain))
        assert ep.material != plain


def _returns_forced(monkeypatch: pytest.MonkeyPatch) -> None:
    links = load_links()
    monkeypatch.setattr(episode_variation, "load_links", lambda: replace(links, returns=(1, 1)))


def check_a_return_restates_the_first_long_episode_far_enough_before(monkeypatch: pytest.MonkeyPatch) -> None:
    _returns_forced(monkeypatch)
    out = _vary(5)
    assert [ep.returns for ep in out] == [None, None, 0]


def check_no_return_where_the_episodes_lie_too_close(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: an earlier episode ending under return_gap_bars before the last is never returned to."""
    _returns_forced(monkeypatch)
    close = [a_episode_spec(start_bar=6, bars=3, from_key="C", to_key="C"),
             a_episode_spec(start_bar=10, bars=3, from_key="C", to_key="C")]
    assert all(ep.returns is None for ep in _vary(5, close))


def check_a_lap_moves_its_strikes_to_the_lines_own_levels_never_the_first_nor_a_repeat() -> None:
    line = WeaveLine((1, 2, 3, 4), (F(1, 8),) * 4, (0, 1, 2, 3), "S")
    assert lapped(line, (1, True)).pitch_levels == (0, 1, 2, 1)
    assert lapped(line, (4, True)).pitch_levels[0] == 0
    moved = lapped(line, (2, False)).pitch_levels
    assert all(a != b for a, b in zip(moved, moved[1:])), "a varied lap makes no repeat"


def _frame(laps: tuple, returns: int | None = None) -> SimpleNamespace:
    return SimpleNamespace(ep=SimpleNamespace(laps=laps, returns=returns))


def check_a_planned_lap_is_offered_varied_then_plain_and_the_plain_departs() -> None:
    fr = _frame(((0, False), (2, True)))
    spec = RunSpec(F(0), (0, 1), False, 0)
    assert bar_laps(fr, 0) == (None,) and bar_laps(fr, 1) == ((2, True), None)
    assert (authored(fr, 1, spec, RunMemory(), (2, True)), authored(fr, 1, spec, RunMemory(), None)) == (0, 1)
    assert authored(fr, 0, spec, RunMemory(), None) == 0


def check_a_return_ranks_the_earlier_episodes_run_first_at_any_level() -> None:
    earlier = RunSpec(F(1, 2), (0, 2), True, 3)
    memory = RunMemory(episodes={0: (earlier, None)})
    fr = _frame(((0, False),), returns=0)
    assert authored(fr, 0, replace(earlier, level=5), memory, None) == 0
    assert authored(fr, 0, RunSpec(F(0), (0, 2), True, 3), memory, None) == 1


# --- the paired entries (item 7) and the modulating episodes (item 4) -------------------------------------------

_ENTRIES = [a_entry_spec(bar=b, cause="exposition") for b in (1, 2, 3, 4)] + [
    a_entry_spec(bar=5, cause="arrival"), a_entry_spec(bar=9, local_key="G", cause="panel_start"),
    a_entry_spec(bar=13, local_key="G", cause="arrival")]
_CADENCES = [a_cadence_spec(bar=17, bars=1, local_key="G"), a_cadence_spec(bar=20, bars=2)]
_FORMATION = load_formation("keyboard_4_woven")


def _paired(monkeypatch: pytest.MonkeyPatch, odds: tuple[int, int], entries: list | None = None) -> list:
    rules = load_rules()
    monkeypatch.setattr(entry_pairs, "load_rules", lambda _p: replace(rules, entry_pairs=odds))
    return pair_entries(entries=entries or _ENTRIES, cadences=_CADENCES, total_bars=21, formation=_FORMATION,
                        slice_name=_SLICE, seed=1, tracer=_Lines())


def check_an_arrival_or_ground_entry_with_room_is_paired_in_its_key(monkeypatch: pytest.MonkeyPatch) -> None:
    out = _paired(monkeypatch, (1, 1))
    partners = [e for e in out if e.cause == "pair"]
    assert [(e.bar, e.local_key) for e in partners] == [(6, "C"), (14, "G")], "never after the panel's entry"
    assert all(e.lead_voice == companion(_FORMATION, 0) and e.varied is None for e in partners)


def check_no_pair_without_room_or_at_zero_odds(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: an entry whose next entry leaves under a partner and a two-bar episode keeps no partner."""
    cramped = _ENTRIES[:5] + [a_entry_spec(bar=8, cause="trade")] + _ENTRIES[5:]
    assert [e.bar for e in _paired(monkeypatch, (1, 1), cramped) if e.cause == "pair"] == [14]
    assert not any(e.cause == "pair" for e in _paired(monkeypatch, (0, 1)))


def _journey(monkeypatch: pytest.MonkeyPatch, odds: tuple[int, int]) -> list:
    rules = load_rules()
    monkeypatch.setattr(key_arrivals, "load_rules", lambda _p: replace(rules, key_changes_from_episode=odds))
    journey = [(1, "C"), (9, "G"), (18, "Em"), (20, "C")]
    entries = _ENTRIES + [a_entry_spec(bar=18, local_key="Em", cause="arrival")]
    return harmonic_journey(key_journey=journey, entries=entries, cadences=_CADENCES, slice_name=_SLICE, seed=1,
                            tracer=_Lines())


def check_an_arrival_moves_a_bar_back_into_a_free_episode(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _journey(monkeypatch, (1, 1)) == [(1, "C"), (8, "G"), (18, "Em"), (20, "C")], (
        "G's episode 6-8 is free; Em's bar 17 is a cadence; the return never moves")


def check_no_arrival_moves_at_zero_odds_or_without_a_slice(monkeypatch: pytest.MonkeyPatch) -> None:
    journey = [(1, "C"), (9, "G"), (20, "C")]
    assert _journey(monkeypatch, (0, 1)) == [(1, "C"), (9, "G"), (18, "Em"), (20, "C")]
    assert harmonic_journey(key_journey=journey, entries=_ENTRIES, cadences=_CADENCES, slice_name="", seed=1,
                            tracer=_Lines()) is journey


# --- the capriccio body: short chains of changing models (item 9, S4d) -------------------------------------------

_HALF: F = F(1, 2)
_FIGURE = tuple((F(i, 16), F(1, 16), p) for i, p in enumerate([60, 64, 67, 72, 67, 64, 60, 59,
                                                               62, 65, 69, 74, 69, 65, 62, 60]))


_LAYOUTS: tuple[str, ...] = ("plain",) * 6 + ("exchanged",) * 8


def check_each_layout_group_starts_plain_and_its_models_change_in_short_chains() -> None:
    runs: list[int] = []
    kinds: set[str] = set()
    for s in range(40):
        models = plan_models(_LAYOUTS, load_links(), random.Random(s))
        assert len(models) == len(_LAYOUTS) and models[0] == Model() and models[6] == Model()
        run = 1
        for a, b in zip(models, models[1:]):
            run = run + 1 if a == b else (runs.append(run) or 1)
        kinds |= {k for m in models for k, on in (("r", m.turned and not m.away), ("h", m.thin), ("v", m.varied),
                                                   ("x", m.away)) if on}
    assert sum(runs) / len(runs) < 3, "a model is stated, restated once or twice, then changed"
    assert kinds == {"r", "h", "v", "x"}, "every break kind the body builds is drawn"


def check_the_mined_breaks_must_hold_every_built_kind() -> None:
    """REJECT: a rules file whose breaks lack a kind the body builds."""
    rules = load_links()
    with pytest.raises(AssertionError, match="lack a kind the body builds"):
        built_breaks(replace(rules, breaks={k: v for k, v in rules.breaks.items() if k != "rhythm"}))


def check_a_thinned_half_keeps_every_other_note_held_to_the_next() -> None:
    thinned = _thinned(_FIGURE, F(0), _HALF)
    assert [(o, d, p) for o, d, p in thinned[:4]] == [(F(i, 8), F(1, 8), p) for i, p in enumerate([60, 67, 67, 60])]
    assert thinned[4:] == _FIGURE[8:], "only the busiest half bar is thinned"


def check_a_model_turned_and_thinned_keeps_each_half_bars_pitches() -> None:
    out = realised(_FIGURE, Model(turned=True, thin=True, varied=((1, True),)), F(0), _HALF)
    assert len(out) == 12 and {p for o, _d, p in out if o < _HALF} <= {60, 64, 67, 72, 59}
    assert {p for o, _d, p in out if o >= _HALF} <= {62, 65, 69, 74, 60}


def check_a_varied_link_keeps_its_half_bars_pitches_and_makes_no_repeat() -> None:
    moved = _moved(_FIGURE, {7, 9}, F(0), _HALF)
    assert moved[0] == _FIGURE[0] and moved[7][2] in {60, 64, 67, 72} and moved[9][2] in {62, 65, 69, 74, 60}
    assert all(a[2] != b[2] for a, b in zip(moved, moved[1:]))


def check_an_excursion_turns_each_half_bar_back_keeping_the_rhythm() -> None:
    turned = _turned(_FIGURE, F(0), _HALF)
    assert [p for _o, _d, p in turned[:8]] == [59, 60, 64, 67, 72, 67, 64, 60]
    assert [(o, d) for o, d, _p in turned] == [(o, d) for o, d, _p in _FIGURE]


def check_the_body_is_the_models_own_without_a_slice() -> None:
    links = [{0: _FIGURE}]
    assert vary_body(links, figures=[0], layouts=("plain",), slice_name="", seed=1, start_bar=1, bar=F(1),
                     tracer=_Lines()) is links


def check_the_trace_marks_each_new_model() -> None:
    assert models_line((Model(), Model(), Model(turned=True), Model(turned=True, away=True))) == ". . | r | xr"


# --- the opening cell and the subject draw (item 8) -------------------------------------------------------------

def _n(pitch: int, sixteenth: int, voice: int) -> Note:
    return Note(pitch=pitch, onset=F(sixteenth, 32), duration=F(1, 32), voice=voice, degree=1, local_key="C")


def check_the_opening_cell_is_the_first_parts_first_beat_in_diatonic_steps() -> None:
    notes = [_n(p, i, 3) for i, p in enumerate([48, 52, 55, 59, 55, 52, 48, 47, 52])] + [_n(72, 3, 0)]
    assert opening_cell(notes, home_key="C", beat=F(1, 4)) == (2, 2, 2, -2, -2, -2, -1)


def check_a_chromatic_note_has_no_place_in_the_cell() -> None:
    notes = [_n(p, i, 0) for i, p in enumerate([60, 61, 62, 64])]
    assert opening_cell(notes, home_key="C", beat=F(1, 4)) == (1, 1)


def check_a_head_like_the_cell_ranks_before_an_unlike_one() -> None:
    cell = (2, 2, -1)
    assert likeness([0, 2, 4, 3], cell) == 6 and likeness([0, -1, -2, 0], cell) == 0
    pool = [{"stem": "unlike", "subject_pitch_levels": [0, -1, -2, 0]},
            {"stem": "like", "subject_pitch_levels": [0, 2, 4, 3]}]
    assert [r["stem"] for r in head_ranked(pool, cell=cell, start=0)] == ["like", "unlike"]
    assert head_ranked(pool, cell=(), start=1) is pool


def check_the_ranked_walk_starts_at_the_head_only_with_a_cell() -> None:
    pool = [{"subject_pitch_levels": [0, 1]}] * 3
    brief = a_brief()
    assert ranked_walk(pool, brief=replace(brief, woven_idioms=WovenIdioms(opening_cell=(1,))))[1] == 0
    assert ranked_walk(pool, brief=brief)[0] is pool


def check_an_opening_cell_of_non_integers_is_refused() -> None:
    assert resolve_opening_cell({}) == () and resolve_opening_cell({"opening_cell": [2, -1]}) == (2, -1)
    with pytest.raises(AssertionError, match="signed diatonic intervals"):
        resolve_opening_cell({"opening_cell": [2, "x"]})


def check_development_keys_is_the_draws_one_or_two() -> None:
    """S4e: 0 keeps the genre's route draw, 1 walks one development key, 2 the one-shorter route the woven
    development's conditioned draw pins (`driver_route`); REJECT anything else."""
    assert resolve_development_keys({}) == 0 and resolve_development_keys({"development_keys": 1}) == 1
    assert resolve_development_keys({"development_keys": 2}) == 2
    for bad in (3, -1, True, "1"):
        with pytest.raises(AssertionError, match="development_keys is 0"):
            resolve_development_keys({"development_keys": bad})


def check_a_one_key_development_leaves_the_expositions_dominant() -> None:
    """S4e (critique M2): with the dominant excluded, no seed's one-key route stays on it; REJECT: without the
    exclusion some seed does (the minor route `i v v i` the critique drew 32% of the time)."""
    def development(seed: int, exclude: frozenset[str]) -> str:
        return draw_route(dwell=invention_dwell(), home_mode="minor", exposition_labels=["i", "v"], tonic="i",
                          seed=seed, salt=0, route_lengths=(1,), transitions=woven_transitions()["minor"],
                          exclude=exclude)[2]
    assert all(development(s, frozenset({"v"})) != "v" for s in range(40))
    assert any(development(s, frozenset()) == "v" for s in range(40))


def check_the_imitation_idioms_toccata_body_is_the_tonic_and_the_approach() -> None:
    assert tonic_area(home="Dm", start_bar=9) == (BodyArea(key="Dm", start_bar=9, bars=3),)
    assert tonic_area(home="Dm", start_bar=9)[-1].bars >= APPROACH_BARS + 1, "a tonic bar before the approach"


def check_a_movement_names_where_its_head_comes_from_apart_from_its_brief() -> None:
    spec = _parse_movement({"genre": "fugue4", "head_from": "opening", "episode_idiom": "wtc4"}, "capriccio_fugue")
    assert spec.head_from == "opening" and "head_from" not in spec.overrides
