"""Stage B sweep-plumbing fixtures: the per-bar CS motion floor, the layered brief's opening
degree, and the stretto strong-beat model now shared with theory.metre.
"""
from fractions import Fraction

from subject_generator.subject_dcp_statement_gate import cs_meets_onsets_per_bar


# --- step 3: the CS rhythmic-motion floor is PER BAR, not a total ----------------------

def check_cs_motion_floor_is_per_bar_not_total() -> None:
    """A 2-bar CS with a whole-note drone in bar 1 and four quarters in bar 2 totals five
    onsets -- past the old `>= 2 * bars` total floor -- but bar 1 has one onset, so the per-bar
    floor refuses it. A CS with two onsets in every bar is admitted."""
    h, q, w = Fraction(1, 2), Fraction(1, 4), Fraction(1)
    front_loaded: list[Fraction] = [w, q, q, q, q]   # bar1: {0}=1, bar2: {1,5/4,3/2,7/4}=4
    assert not cs_meets_onsets_per_bar(durations=front_loaded, metre=(4, 4), bars=2)
    even: list[Fraction] = [h, h, h, h]              # two onsets per bar
    assert cs_meets_onsets_per_bar(durations=even, metre=(4, 4), bars=2)
    # a single-bar drone (one whole note) is refused; the floor still catches the classic drone.
    assert not cs_meets_onsets_per_bar(durations=[w], metre=(4, 4), bars=1)


# --- step 4: the layered brief opens on the committed survivor's own degree ------------

def check_layer_one_opens_on_the_survivors_own_degree(monkeypatch) -> None:
    """The layered brief opens on the committed survivor's OWN opening degree (its first
    subject degree), not the sweep default of 1: a V-opening survivor layers, answers and
    certifies as the dominant-opening subject it is. The falsifier: layer_one built the brief
    without opening_degree, so every layered brief opened on 1. layer_cs2_on_survivor is
    spied and returns no pairs, so no solving happens -- only the wiring is under test."""
    from subject_generator import subject_dcp_bridge
    from subject_generator.subject_dcp_pool import layer_one
    captured: dict = {}

    def _spy(*, brief, subject, cs1, skeleton, distances, seed, limit):
        captured["opening_degree"] = brief.opening_degree
        return []

    monkeypatch.setattr(subject_dcp_bridge, "layer_cs2_on_survivor", _spy)
    v_row: dict = {
        "home_mode": "major",
        "subject_degrees": [5, 1, 7, 6, 5], "subject_durations": ["1/4"] * 5,
        "subject_pitch_levels": [0, -4, -2, -3, -4],
        "cs_degrees": [3, 2, 1, 7, 1], "cs_durations": ["1/4"] * 5,
        "cs_pitch_levels": [0, -1, -2, -3, -2],
        "harmonic_skeleton": ["I"],
    }
    n, survivors = layer_one(
        1000, v_row, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
        distances=(7, 7), limit=8)
    assert captured["opening_degree"] == 5, "a V-opening survivor layers with opening_degree 5"
    assert n == 0 and survivors == [], "the spy short-circuits the solve"


# --- step 7: the stretto shares theory.metre's strong-beat model ----------------------

def check_stretto_reads_the_metre_for_which_beats_are_strong() -> None:
    """The stretto asks theory.metre.is_strong_beat_onset which beats are strong, not a
    hard-coded table -- so it refuses a struck fourth (a stretto non-invertible dissonance) on a
    metrical ACCENT and tolerates the same fourth on a weak beat.

    In a 3/4 bar the accent is the downbeat ALONE. This test used to assert the opposite -- it
    was named `..._treats_third_beat_of_three_four_as_strong` and pinned beat 3 as strong -- which
    canonised a defect: `is_strong_beat_onset` ran a `% 2` alternation over the bar's beats, and
    in a 3-beat bar that restarts each bar and lands on its last beat, the upbeat into the next.
    Beats 2 AND 3 of 3/4 are weak."""
    from theory.metre import is_strong_beat_onset
    from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
    q, off, m = Fraction(1, 4), Fraction(1, 4), (3, 4)
    assert is_strong_beat_onset(Fraction(0), m), "beat 1 of 3/4 is the accent"
    assert not is_strong_beat_onset(Fraction(1, 4), m), "beat 2 of 3/4 (onset 1/4) is weak"
    assert not is_strong_beat_onset(Fraction(1, 2), m), "beat 3 of 3/4 (onset 1/2) is weak"
    # The answer is delayed a quarter, so its notes sound at 1/4, 1/2 and 3/4 -- beats 2 and 3 of
    # bar 1, then the downbeat of bar 2. A struck fourth on that downbeat rejects the offset.
    on_downbeat = evaluate_stretto_offset([1, 1, 1, 1], [q] * 4, [1, 1, 5, 3], [q] * 4, off, m, "C")
    assert not on_downbeat.viable, "a struck fourth on the bar-2 downbeat rejects the offset"
    # The SAME fourth on either weak beat of the triple bar is tolerated.
    for ans, beat in (([5, 1, 1, 3], 2), ([1, 5, 1, 3], 3)):
        weak = evaluate_stretto_offset([1, 1, 1, 1], [q] * 4, ans, [q] * 4, off, m, "C")
        assert weak.viable, f"the same fourth on beat {beat} of 3/4 is tolerated"
