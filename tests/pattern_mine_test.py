"""The context miner and the onset context (W4-01 Part B; `analysis.pattern.pattern_mine`, `pattern_context`): on
synthetic rows with a planted rule, and a hand-built movement. Must-reject first: a conjunction that only restates its
stronger item is subsumed; a rule seen in too few sonatas is dropped; a planted interaction is found although neither
of its items alone moves the rate."""
from __future__ import annotations

from fractions import Fraction

import numpy as np

from analysis.pattern.pattern_context import Annotations, Chord, features
from analysis.pattern.pattern_mine import matrix, measure, mine, wilson
from analysis.pattern.pattern_points import LOWER, UPPER, onsets

_RNG_SEED: int = 7


def _planted(n: int = 4000, sonatas: int = 20) -> tuple[list[dict[str, str]], np.ndarray, np.ndarray]:
    """Rows with features a, b, c (binary) and noise d (4 values); a chord is likely only where a EQUALS b (an
    interaction: a or b alone sits at the base rate), and likelier where c holds."""
    rng = np.random.default_rng(_RNG_SEED)
    a, b, c, d = (rng.integers(0, 2, n), rng.integers(0, 2, n), rng.integers(0, 2, n), rng.integers(0, 4, n))
    p = 0.05 + 0.5 * (a == b) + 0.1 * c
    y = rng.random(n) < np.clip(p, 0.01, 0.99)
    rows = [{"a": str(ai), "b": str(bi), "c": str(ci), "d": str(di)} for ai, bi, ci, di in zip(a, b, c, d)]
    return rows, y, rng.integers(0, sonatas, n)


def check_a_planted_interaction_is_found_and_its_halves_are_not_rules() -> None:
    rows, y, sonata = _planted()
    keys, x = matrix(rows)
    rules = mine(keys=keys, x=x, y=y, sonata=sonata, mask=np.ones(len(rows), bool), min_support=40, min_sonatas=5,
                 beam=50, margin=0.1)
    up = [r.items for r in rules if r.up]
    assert {up[0][:2], up[1][:2]} == {(("a", "0"), ("b", "0")), (("a", "1"), ("b", "1"))}
    assert not {(("a", "1"),), (("b", "1"),), (("a", "0"),), (("b", "0"),)} & set(up)
    assert not any(it[0] == "d" for r in rules for it in r.items if len(r.items) == 1)


def check_a_conjunction_that_only_restates_its_stronger_item_is_subsumed() -> None:
    """MUST-REJECT: a & b & d=0 is as strong as a & b (d is noise), so it is not a rule of its own."""
    rows, y, sonata = _planted()
    keys, x = matrix(rows)
    rules = mine(keys=keys, x=x, y=y, sonata=sonata, mask=np.ones(len(rows), bool), min_support=40, min_sonatas=5,
                 beam=50, margin=0.1)
    assert not any(set(r.items) >= {("a", "1"), ("b", "1"), ("d", "0")} for r in rules)


def check_a_rule_in_too_few_sonatas_is_dropped() -> None:
    """MUST-REJECT: every row of one sonata: the planted rule cannot reach 2 sonatas."""
    rows, y, _s = _planted()
    keys, x = matrix(rows)
    assert not mine(keys=keys, x=x, y=y, sonata=np.zeros(len(rows), int), mask=np.ones(len(rows), bool),
                    min_support=40, min_sonatas=2, beam=50, margin=0.1)


def check_measure_and_wilson() -> None:
    rows, y, sonata = _planted()
    keys, x = matrix(rows)
    rule = next(r for r in mine(keys=keys, x=x, y=y, sonata=sonata, mask=np.ones(len(rows), bool), min_support=40,
                                min_sonatas=5, beam=50, margin=0.1) if r.up)
    n, hits, lift = measure(rule, keys, x, y, np.ones(len(rows), bool))
    assert (n, hits) == (rule.n, rule.hits) and lift > 1.5
    lo, hi = wilson(50, 100)
    assert 0.40 < lo < 0.5 < hi < 0.60 and wilson(0, 0) == (0.0, 1.0)


# --- the onset context ----------------------------------------------------------------------------------------------

_E: int = 720


def _note(staff: int, tick: int, midi: int) -> tuple:
    return (staff, tick, tick + _E, midi, tick // (3 * _E) + 1, Fraction(tick % (3 * _E), _E) + 1)


def check_an_onset_s_context_reads_the_experts_layer() -> None:
    """3/8 in C: bar 1 I (C E G), bar 2 V7 with a PAC on bar 3's downbeat; the RH chord at bar 2's downbeat sits on a
    harmony change a bar before the cadence, its line the chord's third, the LH striking a single note under it."""
    notes = [_note(UPPER, 0, 72), _note(UPPER, _E, 74), _note(UPPER, 2 * _E, 76),
             _note(UPPER, 3 * _E, 71), _note(UPPER, 3 * _E, 67), _note(UPPER, 6 * _E, 72),
             _note(LOWER, 0, 48), _note(LOWER, 3 * _E, 43), _note(LOWER, 6 * _E, 48)]
    found = onsets(notes=notes, keys=[(0, 0, False)])
    ann = Annotations(chords=(Chord(0, 0, False, 0, 0, "M", "C.I{"), Chord(3 * _E, 0, False, 7, 7, "Mm7", "V7"),
                              Chord(6 * _E, 0, False, 0, 0, "M", "I|PAC}")),
                      cadences=((6 * _E, "PAC"),), phrases=((0, "{"), (6 * _E, "}")), metres=((0, 3, 8),),
                      home=(0, False))
    rows = features(found=found, annotations=ann, partner={})
    chord = next(i for i, o in enumerate(found) if o.chord)
    r = rows[chord]
    assert (r["metric"], r["harm_change"], r["degree"], r["chord_type"], r["line_role"]) == (
        "down", "True", "V", "Mm7", "third")
    assert (r["cad_next"], r["cad_type"], r["other_now"], r["key_rel"], r["partner"]) == (
        "1-2", "PAC", "single", "home", "none")
    assert rows[0]["motion_out"] == "step_up" and rows[0]["prev"] == "False"
