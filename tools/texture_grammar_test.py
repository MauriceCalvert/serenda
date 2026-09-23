"""The S0 texture-grammar miner (tools/mine_texture_grammar.py and its texture_grammar_* table modules).

Falsifiers first (E007): every reader and validator here is shown REFUSING a malformed input -- the backoff
rule's counts, the press-point recipe, a staged run whose feats are not its movements, a runner rank outside
the piece -- and every pre-stated definition is pinned on a hand-built case whose answer is known (a tie that
is legal, a suspension, a rest; an arch; a non-trading piece; a late-shortening sign test). No corpus.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_texture_grammar as mtg  # noqa: E402
import nvoice_corpus as nc  # noqa: E402
import texture_grammar_anchor as anc  # noqa: E402
import texture_grammar_artic as ar  # noqa: E402
import texture_grammar_clock as clk  # noqa: E402
import texture_grammar_line as ln  # noqa: E402
import nvoice_rank as nr  # noqa: E402
import texture_grammar_roles as rl  # noqa: E402
import texture_grammar_stats as st  # noqa: E402

KEY = nc.MovementKey("BWV", "999", 1)


def _stream(source: int, notes: list[tuple[float, float, int]]) -> nc.Stream:
    """(offset, length, pitch) per note, monophonic; the sounding end is cut at the next onset."""
    ordered = sorted(notes)
    out = []
    for i, (off, length, pitch) in enumerate(ordered):
        following = ordered[i + 1][0] if i + 1 < len(ordered) else None
        end = off + length if following is None else min(off + length, following)
        out.append(nc.Note(off, end, pitch))
    return nc.Stream(source=source, notes=tuple(out), onsets=tuple(sorted({n.off for n in out})), chord_share=0.0,
                     overlap_share=0.0)


def _piece(streams: list[nc.Stream], metre: tuple[int, int] = (4, 4)) -> nc.NVoicePiece:
    bar_len = metre[0] / metre[1]
    unit = nc.currency_unit(streams)
    last = max(n.off for s in streams for n in s.notes)
    n_bars = int(last / bar_len + nc.EPS) + 1
    columns = [nc.voice_bars(s, bar_len, n_bars, unit) for s in streams]
    return nc.NVoicePiece(key=KEY, movement_id=1, family=nc.FAMILY_STREAMS, time_num=metre[0], time_den=metre[1],
                          bar_len=bar_len, unit=unit, n_bars=n_bars, voices=tuple(streams),
                          bars=tuple(tuple(columns[v][b] for v in range(len(streams))) for b in range(n_bars)),
                          bar_ranks=tuple(tuple(range(len(streams))) for _ in range(n_bars)))


def _runner(bars: int, base: int = 72) -> list[tuple[float, float, int]]:
    return [(b + i / 16, 1 / 16, base + (i % 4)) for b in range(bars) for i in range(16)]


def _c_major(bars: int) -> tuple[nc.ChordWindow, ...]:
    return tuple(nc.chord_window(float(b), 1.0, 0, "major") for b in range(bars))


# ---- statistics and the backoff rule -------------------------------------------------------------------------

def check_quantiles_interpolate_and_refuse_a_probability_outside_the_unit_interval() -> None:
    assert st.quantiles([1, 2, 3, 4, 5]) == [1.4, 3.0, 4.6]
    assert st.quantiles([]) is None
    with pytest.raises(AssertionError):
        st.quantiles([1, 2], (0.5, 1.5))


def check_share_refuses_a_part_larger_than_its_whole_and_reads_an_empty_whole_as_none() -> None:
    assert st.share(1, 3) == 0.333
    assert st.share(0, 0) is None
    for part, whole in ((4, 3), (-1, 3)):
        with pytest.raises(AssertionError):
            st.share(part, whole)


def check_the_exact_tests_reproduce_the_designs_quote_p_values() -> None:
    """sec 3.2 (revision 4): middle near vs far .087, middle non-generic .136, top non-generic .147."""
    assert round(st.fisher_greater(13, 91, 5, 76), 3) == 0.087
    assert round(st.fisher_greater(7, 91, 2, 76), 3) == 0.136
    assert round(st.fisher_greater(6, 61, 1, 41), 3) == 0.147
    assert st.binomial_upper(5, 5, 0.5) == pytest.approx(1 / 32)
    assert st.binomial_lower(0, 14, 0.34) == pytest.approx(0.66 ** 14)
    with pytest.raises(AssertionError):
        st.fisher_greater(5, 4, 0, 1)
    with pytest.raises(AssertionError):
        st.binomial_upper(6, 5, 0.5)


def check_overdispersion_is_undefined_for_one_piece_or_a_degenerate_rate() -> None:
    assert st.overdispersion([(1, 10)]) is None
    assert st.overdispersion([(0, 10), (0, 5)]) is None
    assert st.overdispersion([(5, 10), (5, 10)]) == 0.0
    with pytest.raises(AssertionError):
        st.overdispersion([(11, 10), (1, 10)])


def check_backoff_keeps_a_child_that_differs_and_uses_the_parent_for_one_that_does_not() -> None:
    counts = {("top", "trade"): {"C": 50, "H": 50}, ("top", "solo"): {"C": 0, "T": 40},
              ("bass", "trade"): {"C": 45, "H": 55}, ("bass", "solo"): {"C": 50, "H": 50}}
    cells = st.backoff(counts)
    assert cells[("top", "solo")].used == ("top", "solo") and cells[("top", "solo")].levels_dropped == 0
    assert cells[("bass", "solo")].levels_dropped >= 1
    record = st.backoff_record(cells, ("runner_seat", "device"))
    assert record["cells"]["bass|solo"]["chain"][0]["n"] == 100
    assert st.backoff_table({}, ("a",))["cells"] == {}


def check_backoff_refuses_malformed_counts() -> None:
    bad = ({("a",): {"C": 1}, ("a", "b"): {"C": 1}},          # keys of two widths
           {("a",): {"C": -1, "H": 2}},                         # a negative count
           {("a",): {"C": 0}},                                  # an empty cell
           {("a",): {"C": 1.5}},                                # a non-int count
           {(1,): {"C": 1}},                                    # a non-str key value
           {(): {"C": 1}},                                      # no conditioning value
           {})
    for counts in bad:
        with pytest.raises(AssertionError):
            st.backoff(counts)
    with pytest.raises(AssertionError):
        st.backoff_record(st.backoff({("a", "b"): {"C": 1}}), ("only_one_variable",))


# ---- clock --------------------------------------------------------------------------------------------------------

def check_turns_are_runs_of_one_lone_owner_broken_by_any_other_bar() -> None:
    states = [(0,), (0,), (), (0,), (1,), (1,), (0, 1), (1,)]
    assert clk.turns_of(states) == [clk.Turn(0, 0, 2), clk.Turn(0, 3, 1), clk.Turn(1, 4, 2), clk.Turn(1, 7, 1)]


def check_piece_clock_counts_adjacent_lone_pairs_either_side_of_the_press_point() -> None:
    top = _stream(1, _runner(2, 72) + [(b + i / 4, 1 / 4, 72) for b in (2, 3) for i in range(4)])
    bass = _stream(2, [(b + i / 4, 1 / 4, 48) for b in (0, 1) for i in range(4)]
                   + [(b + i / 16, 1 / 16, 48 + (i % 3)) for b in (2, 3) for i in range(16)])
    clock = clk.piece_clock(_piece([top, bass]), press=0.65)
    assert [len(clk.runner_states(_piece([top, bass]))[b]) for b in range(4)] == [1, 1, 1, 1]
    assert (clock.pairs, clock.changes) == (3, 1)
    assert clock.early == (1, 2) and clock.late == (0, 1)
    with pytest.raises(AssertionError):
        clk.piece_clock(_piece([top, bass]), press=1.0)


def _clock(label: str, changes: int, pairs: int, early: tuple[int, int], late: tuple[int, int]) -> clk.PieceClock:
    return clk.PieceClock(label=label, metre="4/4", n_bars=40, lone=(0,) * (pairs + 1), pairs=pairs, changes=changes,
                          early=early, late=late, quintiles=((0, 0),) * clk.QUINTILES,
                          turns=(clk.Turn(0, 0, 3), clk.Turn(1, 3, 1)))


def check_late_shortening_is_supported_only_by_a_one_sided_sign_test_across_pieces() -> None:
    later = [_clock(f"p{i}", 4, 10, (1, 6), (3, 4)) for i in range(5)]
    assert clk.late_shortening(later)["supported"] is True
    mixed = later[:3] + [_clock("q", 4, 10, (3, 6), (1, 4)), _clock("r", 4, 10, (3, 6), (1, 4))]
    verdict = clk.late_shortening(mixed)
    assert verdict["supported"] is False and verdict["per_piece_signs"] == {"late>early": 3, "late<early": 2}


# ---- roles ----------------------------------------------------------------------------------------------------------

def check_the_principal_is_the_bass_unless_it_runs_and_a_runner_rank_must_exist() -> None:
    assert rl.principal_rank(0, 3) == 2 and rl.principal_rank(1, 3) == 2 and rl.principal_rank(2, 3) == 0
    assert rl.klass_of(1, 0, 3) == nr.CLASS_SECONDARY and rl.klass_of(0, 2, 3) == nr.CLASS_PRINCIPAL
    assert rl.principal_rank(0, 2) == 1
    with pytest.raises(AssertionError):
        rl.principal_rank(3, 3)
    with pytest.raises(AssertionError):
        rl.secondary_roles([], 2)


# ---- articulation ---------------------------------------------------------------------------------------------------

def check_positions_are_heads_strong_beats_and_half_bar_window_starts() -> None:
    assert ar.bar_positions(4, 4) == ((0.0, "downbeat"), (0.5, "strong+window"))
    assert ar.bar_positions(3, 4) == ((0.0, "downbeat"),)   # an odd simple bar has ONE accent (086ab6a00)
    assert ar.bar_positions(3, 8) == ((0.0, "downbeat"),)
    assert ar.bar_positions(2, 4) == ((0.0, "downbeat"), (0.25, "window"))
    assert ar.bar_positions(9, 8) == ((0.0, "downbeat"), (0.375, "strong"), (0.75, "strong"))
    assert ar.bar_positions(12, 8) == ((0.0, "downbeat"), (0.375, "strong"), (0.75, "strong+window"), (1.125, "strong"))


def check_a_non_attack_is_a_rest_a_legal_tie_a_suspension_or_a_hold_into_the_new_chord() -> None:
    c_major, a_minor, g_major = nc.chord_window(0.0, 0.5, 0, "major"), nc.chord_window(0.5, 0.5, 9, "minor"), \
        nc.chord_window(0.5, 0.5, 7, "major")
    windows = (c_major, a_minor)
    held_e = _stream(1, [(0.0, 0.75, 64), (0.75, 0.25, 62)])
    assert ar.classify_non_attack(held_e, 0.5, c_major, a_minor, windows) == ar.STATE_TIE
    resting = _stream(1, [(0.0, 0.25, 64), (0.75, 0.25, 62)])
    assert ar.classify_non_attack(resting, 0.5, c_major, a_minor, windows) == ar.STATE_REST
    held_c = _stream(1, [(0.0, 0.75, 60), (0.75, 0.25, 59)])
    assert ar.classify_non_attack(held_c, 0.5, c_major, g_major, (c_major, g_major)) == ar.STATE_SUSPENSION
    held_g_over_g = _stream(1, [(0.0, 0.75, 55), (0.75, 0.25, 50)])
    e_minor = nc.chord_window(0.5, 0.5, 4, "minor")
    assert ar.classify_non_attack(held_g_over_g, 0.5, nc.chord_window(0.0, 0.5, 2, "minor"), e_minor,
                                  (e_minor,)) == ar.STATE_INTO_MEMBER


def check_articulation_counts_a_striking_bass_and_a_legal_hold_under_a_running_top() -> None:
    top = _stream(1, _runner(3))
    striking = _stream(2, [(b + i / 4, 1 / 4, 48) for b in range(3) for i in range(4)])
    studied = [rl.Studied(piece=_piece([top, striking]), labels={}, windows=_c_major(3))]
    counts = ar.articulation(studied, 2, ar.ATTACK_TOLERANCE, runner_attack_only=False)
    assert counts.attack[("top", "bass", nr.CLASS_PRINCIPAL, nc.ROLE_COMPANION, "downbeat")] == [2, 2]
    holding = _stream(2, [(float(b), 1.0, 48) for b in range(3)])
    studied = [rl.Studied(piece=_piece([top, holding]), labels={}, windows=_c_major(3))]
    counts = ar.articulation(studied, 2, ar.ATTACK_TOLERANCE, runner_attack_only=False)
    assert counts.non_attack[("top", "bass", nr.CLASS_PRINCIPAL, "strong+window")] == {ar.STATE_TIE: 2}
    assert counts.legal[("top", "bass", nr.CLASS_PRINCIPAL, nc.ROLE_HELD, ar.LEGAL_FULL, "tie_legal")] == [1, 3]


# ---- line and harmony ------------------------------------------------------------------------------------------------

def check_arc_shapes_follow_the_pre_stated_definition() -> None:
    assert ln.arc_shape([60, 61, 60])[0] == "level"
    assert ln.arc_shape([60, 62, 65])[0] == "rise"
    assert ln.arc_shape([65, 62, 60])[0] == "fall"
    assert ln.arc_shape([60, 66, 61])[0] == "arch"
    assert ln.arc_shape([66, 60, 65])[0] == "trough"
    assert ln.arc_shape([60, 66, 58, 64])[0] == "other"
    shape, net, reversal = ln.arc_shape([60, 66, 70, 64, 72])
    assert (shape, net, reversal) == ("other", 12, True)
    with pytest.raises(AssertionError):
        ln.arc_shape([60])


def check_q0_grams_and_the_generic_class() -> None:
    assert ln.size_class(0) == 0 and ln.size_class(-2) == -1 and ln.size_class(4) == 2 and ln.size_class(-7) == -3
    scale = ln.grams([60, 62, 64, 65, 67], [0.0, 0.0625, 0.125, 0.1875, 0.25])
    assert len(scale) == 1 and ln.generic(next(iter(scale)))
    turn = ln.grams([60, 62, 60, 62, 60], [0.0, 0.0625, 0.125, 0.1875, 0.25])
    assert not ln.generic(next(iter(turn)))
    repeats = ln.grams([60] * 5, [0.0, 0.0625, 0.125, 0.1875, 0.25])
    assert not ln.generic(next(iter(repeats)))
    with pytest.raises(AssertionError):
        ln.grams([60, 62], [0.0])


def check_member_roles_and_span_strata() -> None:
    g7 = nc.chord_window(0.0, 0.25, 7, "dom7")
    assert [ln.member_role(pc, g7) for pc in (7, 11, 2, 5, 0)] == ["root", "third", "fifth", "seventh", "non_chord"]
    assert ln.span_vs_bar(0.25, 1.0) == "under_half_bar" and ln.span_vs_bar(0.5, 1.0) == "half_bar_to_bar"
    assert ln.span_vs_bar(1.0, 1.0) == "bar_or_longer"
    assert ln.span_vs_gate(0.75) == "at_most_min_seventh_span" and ln.span_vs_gate(1.0) == "longer_than_min_seventh_span"
    tones = ln._tones(nc.chord_window(0.0, 1.0, 11, "halfdim7"))
    assert tones == {ln.TONE_SEVENTH: frozenset({9}), ln.TONE_ALTERED_FIFTH: frozenset({5})}
    assert ln.interval_class(0) == "repeat" and ln.interval_class(-3) == "third" and ln.interval_class(8) == "large"


# ---- the CLI's readers ------------------------------------------------------------------------------------------------

def check_the_press_point_is_read_from_the_recipes_and_a_malformed_recipe_is_refused(tmp_path: Path) -> None:
    good = tmp_path / "good.yaml"
    good.write_text("devices:\n  D.trade: {swap_halves_at: 0.65}\n", encoding="utf-8")
    assert mtg.press_share(good) == 0.65
    for name, text in (("missing.yaml", "devices:\n  D.trade: {swap_period_bars: 2}\n"),
                       ("not_share.yaml", "devices:\n  D.trade: {swap_halves_at: 3}\n"),
                       ("no_trade.yaml", "devices:\n  D.solo: {}\n"),
                       ("twice.yaml", "a:\n  D.trade: {swap_halves_at: 0.5}\nb:\n  D.trade: {swap_halves_at: 0.5}\n")):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        with pytest.raises(AssertionError):
            mtg.press_share(path)


# ---- fixtures for the table known-answer tests -----------------------------------------------------------------------

def _quarters(source: int, bars: Sequence[int], pitch: int, per_bar: int = 4) -> nc.Stream:
    """A voice striking `per_bar` quarters in each of `bars`: 3 or 4 of them is role C, 1 or 2 is role H."""
    return _stream(source, [(b + i / 4, 1 / 4, pitch) for b in bars for i in range(per_bar)])


def _trio() -> rl.Studied:
    """Two 4/4 bars, the top the lone R1 runner in both; bass C in both; middle H then C. Device on bar 1 only."""
    top = _stream(1, _runner(2, 72))
    middle = _stream(2, [(0.0, 1.0, 60)] + [(1 + i / 4, 1 / 4, 60) for i in range(4)])
    bass = _quarters(3, (0, 1), 48)
    return rl.Studied(piece=_piece([top, middle, bass]), labels={0: "D.trade"}, windows=_c_major(2))


# ---- clock: the turn ratio and the ONE non-trading class -------------------------------------------------------------

def _clock_turns(label: str, turns: Sequence[clk.Turn]) -> clk.PieceClock:
    return clk.PieceClock(label=label, metre="4/4", n_bars=40, lone=(0,), pairs=0, changes=0, early=(0, 0),
                          late=(0, 0), quintiles=((0, 0),) * clk.QUINTILES, turns=tuple(turns))


def check_the_turn_ratio_is_the_mean_top_tenure_over_the_mean_bass_tenure() -> None:
    """Top turns 4, 2 and 1 bars against bass turns 2 and 1: pooled means 7/3 and 3/2, so 1.56; medians 2 and
    1.5, so 1.33; per piece 3/2 = 1.5 and 1/1 = 1.0."""
    a = _clock_turns("a", [clk.Turn(0, 0, 4), clk.Turn(1, 4, 2), clk.Turn(0, 6, 2)])
    b = _clock_turns("b", [clk.Turn(0, 0, 1), clk.Turn(1, 1, 1)])
    ratio = clk.turn_ratio([a, b], 2)
    assert ratio["pooled_mean_ratio"] == 1.56 and ratio["pooled_median_ratio"] == 1.33
    assert ratio["per_piece_mean_ratio_q10_50_90"] == [1.05, 1.25, 1.45] and ratio["pieces_with_both"] == 2
    top_only = clk.turn_ratio([_clock_turns("c", [clk.Turn(0, 0, 3)])], 2)
    assert top_only["pooled_mean_ratio"] is None and top_only["pieces_with_both"] == 0


def check_the_non_trading_class_tests_every_population_against_the_design_populations_rate() -> None:
    """The design population d pools 20 changes over 60 pairs. A and B (10/20 each) are tested against the
    other pieces' 10/40 = .25: P(X <= 10 | 20, .25) = .9961, so they trade. STILL (0/20) is tested against
    20/40 = .5: P(X <= 0 | 20, .5) = 2^-20, so it does not. A piece OUTSIDE d keeps d's whole rate 20/60 =
    1/3: Z at 0/5 gives (2/3)^5 = .1317 and trades, Y at 0/12 gives (2/3)^12 = .0077 and does not. That
    outside-population reading is the whole point of the class (a lute piece is judged against the preludes)."""
    def clock(rows: list[tuple[str, int, int]]) -> dict[str, object]:
        return {"owner_change": {"changes": sum(c for _, c, _ in rows), "pairs": sum(n for _, _, n in rows)},
                "per_piece": [{"movement": m, "changes": c, "pairs": n} for m, c, n in rows]}
    results = {"d": {"clock": clock([("A", 10, 20), ("B", 10, 20), ("STILL", 0, 20)])},
               "other": {"clock": clock([("Z", 0, 5), ("Y", 0, 12)])}}
    out = mtg.non_trading_class(results, "d")
    assert out["design_population"] == "d" and out["reference_pooled"] == {"changes": 20, "pairs": 60}
    assert out["class"] == ["STILL", "Y"]
    by_movement = {row["movement"]: row for rows in out["by_population"].values() for row in rows}
    assert by_movement["A"]["reference_rate"] == 0.25 and by_movement["A"]["p_lower"] == 0.9961
    assert by_movement["STILL"]["reference_rate"] == 0.5 and by_movement["STILL"]["p_lower"] == 0.0
    assert by_movement["Z"]["reference_rate"] == 0.333 and by_movement["Z"]["p_lower"] == 0.1317
    assert by_movement["Y"]["p_lower"] == 0.0077


def check_the_clock_report_carries_no_second_non_trading_verdict() -> None:
    """The within-population test is deleted, not renamed: the report points at the one class instead."""
    assert not hasattr(clk, "non_trading"), "the clock's own non-trading test is the deleted duplicate"
    report = clk.clock_report([_trio().piece], 3, 0.65)
    assert "non_trading" not in report
    assert report["non_trading_class"].startswith("decided once for all N")
    assert report["late_shortening"]["negative_result"]["verdict"] == st.NEGATIVE_HOLDS


# ---- roles: secondaries by device, the middle palette, presence, entries ---------------------------------------------

def check_secondary_roles_are_conditioned_on_seat_principal_role_and_device_then_backed_off() -> None:
    """One bar per device: with a C bass principal under a top runner, the middle is H on the D.trade bar and C
    on the unlabelled one. Each cell holds one bar, so neither differs from its parent by 2 SE and both back
    off to the root's two bars (C .5 / H .5) -- the rule reported, not a minimum n imposed after the data."""
    table = rl.secondary_roles([_trio()], 3)
    assert table["variables"] == ["runner_seat", "principal_role", "device"]
    cells = table["cells"]
    assert sorted(cells) == ["top|C|D.trade", "top|C|none"]
    trade = cells["top|C|D.trade"]
    assert trade["n"] == 1 and trade["observed"] == {"H": 1.0}
    assert trade["used"] == "(all)" and trade["used_n"] == 2 and trade["distribution"] == {"C": 0.5, "H": 0.5}
    assert cells["top|C|none"]["observed"] == {"C": 1.0} and table["cells_backed_off"] == 2


def check_the_middle_palette_reads_only_bars_whose_lone_runner_is_the_top_over_a_c_bass() -> None:
    """Both bars of the trio qualify (top the only runner, bass C), and the middle is H then C."""
    table = rl.middle_given_top_runner_bass_companion([_trio()])
    expect = {"n": 2, "shares": {"C": 0.5, "H": 0.5}}
    assert table["4/4"] == expect and table["all_metres"] == expect and table[rl.PALETTE_CELL] == expect
    assert sorted(table) == ["4/4", "all_metres", rl.PALETTE_CELL]


def check_entry_offsets_split_at_zero_inside_bar_one_and_bar_two() -> None:
    """Top from the downbeat, middle from the second quarter of bar 1, bass only from bar 2."""
    top = _stream(1, _runner(2, 72))
    middle = _stream(2, [(0.25 + i / 4, 1 / 4, 60) for i in range(3)] + [(1.0, 1.0, 60)])
    bass = _quarters(3, (1,), 48)
    table = rl.entry_offsets([rl.Studied(piece=_piece([top, middle, bass]), labels={}, windows=_c_major(2))], 3)
    assert table["per_piece"] == [{"movement": "BWV 999.1", "metre": "4/4", "top": 0.0, "mid": 0.25, "bass": 1.0}]
    per_rank = table["per_rank"]
    assert (per_rank["top"]["at_zero"], per_rank["top"]["inside_bar_1"], per_rank["top"]["bar_2_or_later"]) == (1, 0, 0)
    assert (per_rank["mid"]["at_zero"], per_rank["mid"]["inside_bar_1"], per_rank["mid"]["bar_2_or_later"]) == (0, 1, 0)
    assert (per_rank["bass"]["at_zero"], per_rank["bass"]["inside_bar_1"], per_rank["bass"]["bar_2_or_later"]) == (0, 0, 1)
    assert per_rank["bass"]["bars_q10_50_90"] == [1.0, 1.0, 1.0]


def check_a_middle_rest_at_an_owner_change_refutes_the_rest_anchor_negative() -> None:
    """The trio's two bars hold no middle rest at all, so the negative holds on no evidence against it. Where
    the middle IS silent in the bar the owner changes into, the same record is staged REFUTED, not dropped."""
    quiet = rl.presence([_trio()])
    assert quiet["middle_rests_at_an_adjacent_lone_owner_change"] == {"at_change": 0, "rests": 0}
    assert quiet["negative_result"]["verdict"] == st.NEGATIVE_HOLDS
    top = _stream(1, _runner(2, 72) + [(2 + i / 4, 1 / 4, 72) for i in range(4)])
    middle = _quarters(2, (0, 1), 60)
    bass = _quarters(3, (0, 1), 48).notes + tuple(nc.Note(2 + i / 16, 2 + (i + 1) / 16, 48) for i in range(16))
    bass_stream = nc.Stream(source=3, notes=tuple(bass), onsets=tuple(sorted({n.off for n in bass})),
                            chord_share=0.0, overlap_share=0.0)
    piece = _piece([top, middle, bass_stream])
    assert [piece.runners(b) for b in range(3)] == [(0,), (0,), (2,)]
    assert piece.bars[2][1].onset_role == nc.ROLE_TACET
    loud = rl.presence([rl.Studied(piece=piece, labels={}, windows=_c_major(3))])
    assert loud["middle_rests_at_an_adjacent_lone_owner_change"] == {"at_change": 1, "rests": 1}
    assert loud["negative_result"]["verdict"] == st.NEGATIVE_REFUTED


# ---- articulation: the palette downbeat, co-attack, and the exchange reset -------------------------------------------

def check_the_downbeat_palette_counts_strict_attacks_and_reads_palette_metres_only() -> None:
    """The bass strikes both downbeats; the middle holds one note across both bars, so it attacks the first
    downbeat and not the second. A 6/8 piece is not a palette metre and contributes nothing at all."""
    top = _stream(1, _runner(2, 72))
    middle = _stream(2, [(0.0, 2.0, 60)])
    bass = _quarters(3, (0, 1), 48)
    table = ar.downbeat_attack_palette([rl.Studied(piece=_piece([top, middle, bass]), labels={}, windows=_c_major(2))], 3)
    assert table["top|bass|C"] == {"attacks": 2, "n": 2, "share": 1.0}
    assert table["top|mid|H"] == {"attacks": 1, "n": 2, "share": 0.5}
    compound = _piece([_stream(1, [(b * 0.75 + i / 16, 1 / 16, 72) for b in range(2) for i in range(12)]),
                       _stream(2, [(0.0, 1.5, 60)]), _stream(3, [(b * 0.75, 0.75, 48) for b in range(2)])], (6, 8))
    assert ar.downbeat_attack_palette([rl.Studied(piece=compound, labels={}, windows=_c_major(2))], 3) == {}


def check_co_attack_counts_shared_onsets_against_the_same_configurations_other_bars() -> None:
    """Two bars whose non-runners are both C: the middle strikes four quarters in each, the bass four then
    three. Observed 7 of 8. The other-bar baseline pairs bar 1's middle with bar 2's bass (3 of 4) and bar 2's
    middle with bar 1's bass (4 of 4), so 7 of 8 as well and the ratio is 1.0. Uniform chance is 4x4/16 plus
    4x3/16 over 8 = .219, and the union medians are 4/8 and 4/7."""
    top = _stream(1, _runner(2, 72))
    middle = _quarters(2, (0, 1), 60)
    bass = _stream(3, [(i / 4, 1 / 4, 48) for i in range(4)] + [(1 + i / 4, 1 / 4, 48) for i in range(3)])
    table = ar.co_attack([rl.Studied(piece=_piece([top, middle, bass]), labels={}, windows=_c_major(2))], 3)
    assert table["bars"] == 2 and table["observed"] == 0.875
    assert table["same_configuration_other_bar_baseline"] == 0.875 and table["ratio_observed_to_baseline"] == 1.0
    assert table["uniform_chance"] == 0.219 and table["union_over_sum_median"] == 0.536
    assert table["by_runner_seat"]["top"] == {"observed": 0.875, "baseline": 0.875, "attacks_upper": 8}
    with pytest.raises(AssertionError):
        ar.co_attack([], 2)


def _swap_trio() -> rl.Studied:
    """Four 4/4 bars: the top is the lone runner in bars 1-2, the bass in bars 3-4, the middle always C."""
    top = _stream(1, _runner(2, 72) + [(2 + b + i / 4, 1 / 4, 72) for b in range(2) for i in range(4)])
    middle = _quarters(2, (0, 1, 2, 3), 60)
    low = [(b + i / 4, 1 / 4, 48) for b in range(2) for i in range(4)]
    low += [(2 + b + i / 16, 1 / 16, 48 + (i % 3)) for b in range(2) for i in range(16)]
    piece = _piece([top, middle, _stream(3, low)])
    assert [piece.runners(b) for b in range(4)] == [(0,), (0,), (2,), (2,)], "the fixture must swap owner at bar 3"
    return rl.Studied(piece=piece, labels={}, windows=_c_major(4))


def check_the_hold_exchange_never_conditions_across_an_owner_change() -> None:
    """Bars 1-3 are read (the last bar is never read) and each has two positions, so the exchange sees six
    positions -- but the piece's FIRST downbeat has no chord window before it, so nothing is classed there and
    given_principal_state holds five rows. `given_previous_holders` holds THREE: bar 1's half bar has no
    classed position before it, and the first position of bar 3 is the first under a NEW owner, where
    `principal` and `secondary` name other voices than they did at the previous position. Without the owner
    reset that row would be counted, and the bass seat would hold two rows instead of one."""
    counts = ar.articulation([_swap_trio()], 3, ar.ATTACK_TOLERANCE, runner_attack_only=False)
    rows = {table: sum(sum(v.values()) for (name, _seat, _cond), v in counts.exchange.items() if name == table)
            for table in ("given_principal_state", "given_previous_holders")}
    assert rows == {"given_principal_state": 5, "given_previous_holders": 3}
    by_seat = {seat: sum(v.values()) for (name, seat, _cond), v in counts.exchange.items()
               if name == "given_previous_holders"}
    assert by_seat == {"top": 2, "bass": 1}


def check_the_live_state_carry_does_cross_an_owner_change_and_the_table_says_so() -> None:
    """Half of why the table is named `after_last_live_window_start_state`: the carry is one state per VOICE and
    survives the swap. The middle is a companion in every bar, and its row at the downbeat of bar 3 -- the first
    bar under the NEW owner -- conditions on its state at the previous window start, which was under the OLD
    one. Reset the carry at an owner change and that row is gone (bass|mid 2 -> 1). The two names this table
    carried before are refused by name: both claimed more than is read."""
    counts = ar.articulation([_swap_trio()], 3, ar.ATTACK_TOLERANCE, runner_attack_only=False)
    carry = counts.after_last_live_window_start_state
    assert carry[("bass", "mid", "after_attack")] == [2, 2], "the carry crossed the swap"
    assert carry[("top", "mid", "after_attack")] == [2, 2]
    record = ar.articulation_record(counts)
    assert "after_last_live_window_start_state" in record and "after_last_live_window_start_state_pooled" in record
    assert not [k for k in record if k in ("window_start_persistence", "window_start_persistence_pooled",
                                           "after_last_companion_state", "after_last_companion_state_pooled")], (
        "the two untrue names must be gone from the staged record")
    assert record["after_last_live_window_start_state"]["bass|mid|after_attack"] == {"attacks": 2, "n": 2,
                                                                                    "share": 1.0}


def check_a_strong_beat_that_is_not_a_chord_window_start_never_enters_the_carry() -> None:
    """The other half of the name, and the defect the second rename fixed. A 9/8 bar has three positions -- the
    downbeat (a window start) and beats 2 and 3 (strong, and no window, a triple bar having no half) -- and the
    carry is read and written at the FIRST only. The low voice strikes each downbeat and is silent by beat 2, so
    were beats 2-3 in the carry every row would read `after_rest`; they read `after_attack`. It is an H bar, not
    a C one, which is the other half of "live non-runner": name the table after C and it claims the wrong set.
    Beats 2-3 ARE counted by the other tables -- `never enters the CARRY` is not `is not read`. (The fixture was
    3/4 until 086ab6a00 ruled an odd simple bar has one accent: 3/4 no longer offers such a beat.)"""
    assert ar.bar_positions(9, 8) == ((0.0, ar.POS_DOWNBEAT), (0.375, ar.POS_STRONG), (0.75, ar.POS_STRONG)), (
        "the 9/8 fixture must offer strong beats that are not window starts")
    bar = 9 / 8
    top = _stream(1, [(bar * b + i / 16, 1 / 16, 72) for b in range(4) for i in range(18)])
    low = _stream(2, [(bar * b, 1 / 4, 60) for b in range(4)])
    piece = _piece([top, low], metre=(9, 8))
    assert [piece.runners(b) for b in range(4)] == [(0,)] * 4, "the top must be the lone runner in every bar"
    assert {piece.bars[b][1].role for b in range(4)} == {nc.ROLE_HELD}, "the carried voice is H, never C"
    windows = tuple(nc.chord_window(bar * b, bar, 0, "major") for b in range(-1, 4))
    counts = ar.articulation([rl.Studied(piece=piece, labels={}, windows=windows)], 2, ar.ATTACK_TOLERANCE,
                             runner_attack_only=False)
    assert dict(counts.after_last_live_window_start_state) == {("top", "bass", "after_attack"): [2, 2]}, (
        "bars 1-3 are read, so only the downbeats of bars 2 and 3 have a window start before them")
    assert counts.non_attack[("top", "bass", nr.CLASS_PRINCIPAL, ar.POS_STRONG)][ar.STATE_REST] == 6, (
        "the beat-2 and beat-3 rests of bars 1-3 are counted, and only kept out of the carry")


# ---- line: quotes, quality tones, approach, melodic profile ----------------------------------------------------------

def _scale_runner(bars: int, base: int) -> list[tuple[float, float, int]]:
    """Sixteen rising 16ths a bar: every four-interval window is one step in one direction, a GENERIC gram."""
    return [(b + i / 16, 1 / 16, base + 2 * i) for b in range(bars) for i in range(16)]


def check_q0_counts_a_companion_bar_that_shares_a_gram_with_the_runner_and_decides_nothing_without_a_far_window() -> None:
    """The bass strikes five rising 16ths in bar 2 -- one gram, generic -- and the top ran the same gram in
    bars 1 and 2, so near is 1 of 1 and its non-generic part 0. The piece is three bars, so no bar lies eight
    away: the far window is empty, the registered comparison is undefined, and the negative is staged as
    undecided rather than as a pass."""
    top = _stream(1, _scale_runner(3, 60))
    bass = _stream(2, [(1 + i / 16, 1 / 16, 48 + 2 * i) for i in range(5)])
    piece = _piece([top, bass])
    assert piece.bars[1][1].onset_role == nc.ROLE_COMPANION and piece.bars[1][0].onset_role == nc.ROLE_RUNNER
    table = ln.quotes_q0([rl.Studied(piece=piece, labels={}, windows=_c_major(3))], 2)
    cell = table["by_companion_rank"]["bass"]
    assert cell["near"] == {"hits": 1, "n": 1, "share": 1.0}
    assert cell["near_non_generic"] == {"hits": 0, "n": 1, "share": 0.0}
    assert cell["far_window"] == {"hits": 0, "n": 0, "share": None} and cell["near_at_most_far_window"] is None
    assert [r["verdict"] for r in table["negative_results"]] == [st.NEGATIVE_UNDECIDED]


def check_quality_tone_carriers_are_read_per_window_and_nobody_is_a_carrier() -> None:
    """Two bar-long dominant sevenths on G: the seventh is pc 5. The bass holds F in bar 1 and G in bar 2, and
    the top's figure touches neither, so bar 1's carrier is the bass (the principal under a top runner) and
    bar 2 has none. Both windows are a bar long, which is longer than MIN_SEVENTH_SPAN (3/4)."""
    top = _stream(1, _runner(2, 71))
    bass = _stream(2, [(0.0, 1.0, 65), (1.0, 1.0, 67)])
    windows = (nc.chord_window(0.0, 1.0, 7, "dom7"), nc.chord_window(1.0, 1.0, 7, "dom7"))
    table = ln.quality_carriers([rl.Studied(piece=_piece([top, bass]), labels={}, windows=windows)], 2)
    assert table["windows_by_span"]["all_windows"] == {"n": 2, "shares": {"bar_or_longer": 1.0}}
    assert table["windows_by_span"][ln.TONE_SEVENTH]["n"] == 2
    assert table["every_bar_by_rank"]["seventh|bar_or_longer"] == {"n": 2, "shares": {"bass": 0.5, "nobody": 0.5}}
    by_bar = table["lone_runner_bars_by_span_vs_bar"]["cells"]["seventh|bar_or_longer|top"]
    assert by_bar["n"] == 2 and by_bar["observed"] == {nr.CLASS_PRINCIPAL: 0.5, ln.NOBODY: 0.5}
    gate = table["lone_runner_bars_by_span_vs_min_seventh_span"]["cells"]
    assert sorted(gate) == ["seventh|longer_than_min_seventh_span|top"]


def check_the_approach_bound_reads_every_non_runner_onset_and_names_what_lies_beyond_an_octave() -> None:
    """Under a top runner the bass moves C-G (7) then G-C two octaves up (17). The first move re-enters after
    a quarter of silence, which is one 4/4 beat; the second follows its note with no gap."""
    top = _stream(1, _runner(1, 72))
    bass = _stream(2, [(0.0, 0.25, 60), (0.5, 0.25, 67), (0.75, 0.25, 84)])
    table = ln.approach([rl.Studied(piece=_piece([top, bass]), labels={}, windows=_c_major(1))], 2)
    every = table["principal|all"]
    assert every["n"] == 2 and every["q50_90_99"] == [12.0, 16.0, 16.9] and every["max"] == 17
    assert every["within_octave"] == 0.5 and every["beyond_octave"] == ["BWV 999.1 bar 1 bass: 17"]
    assert table["principal|re_entry_after_a_beat"]["n"] == 1
    assert "principal|into_held_bar" not in table


def check_the_melodic_profile_counts_one_voices_successive_onsets_by_bar_rank_and_role() -> None:
    """The bass strikes C, D, C an octave up: a step and a large leap. The top's rising 16ths give fifteen
    steps of two semitones each, all in one bar at one rank."""
    top = _stream(1, _scale_runner(1, 60))
    bass = _stream(2, [(0.0, 1 / 4, 48), (0.25, 1 / 4, 50), (0.5, 1 / 4, 60)])
    table = ln.melodic_profile([rl.Studied(piece=_piece([top, bass]), labels={}, windows=_c_major(1))], 2)
    assert table["cells"]["bass|C"]["n"] == 2
    assert table["cells"]["bass|C"]["observed"] == {"large": 0.5, "step": 0.5}
    assert table["cells"]["top|R"]["observed"] == {"step": 1.0} and table["cells"]["top|R"]["n"] == 15


# ---- the harmony anchor (the sec 4.3 negative S0 owed) ---------------------------------------------------------------

def _seams() -> anc.SeamRows:
    """Three bar-long windows: C tonic, C dominant, G tonic, with a key area starting at bar 3."""
    return anc.SeamRows(onsets=(0.0, 1.0, 2.0), local_keys=("C major", "C major", "G major"),
                        functions=("tonic", "dominant", "tonic"), key_area_start_bars=frozenset({3}))


def check_each_anchor_reads_the_second_bars_downbeat_the_way_the_probe_read_it() -> None:
    """Bar 1 has no row before it, so no key change and no arrival; bar 2 keeps the key and goes T -> D; bar 3
    changes key, arrives D -> T and starts a key area. Parity is read off the BAR NUMBER, so bars 1 and 3 are
    odd and only bar 1 starts a four-bar group."""
    seams = _seams()
    assert anc.anchors_at(seams, 0, 1.0) == {anc.ANCHOR_KEY_AREA: False, anc.ANCHOR_LOCAL_KEY: False,
                                             anc.ANCHOR_ARRIVAL: False, anc.ANCHOR_ODD_BAR: True,
                                             anc.ANCHOR_FOUR_GROUP: True}
    assert anc.anchors_at(seams, 1, 1.0) == {anc.ANCHOR_KEY_AREA: False, anc.ANCHOR_LOCAL_KEY: False,
                                             anc.ANCHOR_ARRIVAL: False, anc.ANCHOR_ODD_BAR: False,
                                             anc.ANCHOR_FOUR_GROUP: False}
    assert anc.anchors_at(seams, 2, 1.0) == {anc.ANCHOR_KEY_AREA: True, anc.ANCHOR_LOCAL_KEY: True,
                                             anc.ANCHOR_ARRIVAL: True, anc.ANCHOR_ODD_BAR: True,
                                             anc.ANCHOR_FOUR_GROUP: False}
    for bar_index, bar_len in ((-1, 1.0), (0, 0.0)):
        with pytest.raises(AssertionError):
            anc.anchors_at(seams, bar_index, bar_len)


def check_seam_rows_refuse_a_ragged_or_unordered_read() -> None:
    for onsets, keys, functions in (((0.0, 1.0), ("C major",), ("tonic", "tonic")),
                                    ((1.0, 0.0), ("C major", "C major"), ("tonic", "tonic"))):
        with pytest.raises(AssertionError):
            anc.SeamRows(onsets=onsets, local_keys=keys, functions=functions, key_area_start_bars=frozenset())


def _anchor_piece() -> nc.NVoicePiece:
    """Four 4/4 bars: the top runs in bars 1-2, the bass in bar 3, and the bass is silent in bar 4."""
    top = _stream(1, _runner(2, 72) + [(2 + b + i / 4, 1 / 4, 72) for b in range(2) for i in range(4)])
    low = [(b + i / 4, 1 / 4, 48) for b in range(2)for i in range(4)]
    low += [(2 + i / 16, 1 / 16, 48 + (i % 3)) for i in range(16)]
    piece = _piece([top, _stream(2, low)])
    assert [piece.runners(b) for b in range(4)] == [(0,), (0,), (1,), ()], "the fixture must swap then fall silent"
    return piece


def check_a_tacet_bar_breaks_the_trial_chain_and_the_runner_set_tenure() -> None:
    """Bars 1-2 hold one runner set, bar 3 another, and bar 4 has a silent voice: two trials (one of them a
    change), and tenures of two bars then one -- bar 4 is not tenure, it is a broken chain."""
    piece = _anchor_piece()
    trials = anc.piece_trials(piece, _seams())
    assert [changed for changed, _ in trials] == [False, True]
    assert anc.set_tenures(piece) == [2, 1]


def check_the_anchor_report_stages_its_verdict_and_refuses_a_piece_with_no_seam_rows() -> None:
    """One change in two trials. It falls on bar 3, which every anchor marks except the four-bar group, so no
    anchor separates a change from a non-change at this n and the negative holds."""
    piece = _anchor_piece()
    report = anc.anchor_report([piece], {piece.key: _seams()})
    assert report["pooled"] == {"changes": 1, "pairs": 2, "rate": 0.5}
    assert report["runner_set_tenure_bars_q10_50_90"] == [1.1, 1.5, 1.9]
    assert not any(cell["anchored"] for cell in report["by_anchor"].values())
    assert report["negative_result"]["verdict"] == st.NEGATIVE_HOLDS
    assert report["caveats"] == list(anc.CAVEATS)
    with pytest.raises(AssertionError):
        anc.anchor_report([piece], {})


# ---- negative results are records, and a record needs its evidence ---------------------------------------------------

def check_a_negative_result_carries_its_claim_method_evidence_and_verdict() -> None:
    record = st.negative_result("nothing is anchored", method="a Fisher test", evidence={"pooled": "1/2"},
                                holds=True, source="sec 4.3")
    assert record == {"negative_claim": "nothing is anchored", "method": "a Fisher test",
                      "evidence": {"pooled": "1/2"}, "verdict": st.NEGATIVE_HOLDS, "source": "sec 4.3"}
    assert st.negative_result("x", method="m", evidence={"n": 0}, holds=False, source="s")["verdict"] == st.NEGATIVE_REFUTED
    assert st.negative_result("x", method="m", evidence={"n": 0}, holds=None, source="s")["verdict"] == st.NEGATIVE_UNDECIDED
    for claim, method, evidence, source in (("", "m", {"n": 1}, "s"), ("c", "", {"n": 1}, "s"),
                                            ("c", "m", {}, "s"), ("c", "m", {"n": 1}, "")):
        with pytest.raises(AssertionError):
            st.negative_result(claim, method=method, evidence=evidence, holds=True, source=source)
