"""The two-tune detector, topics, rules and segments (docs/Tier3_Design/scarlatti_two_tunes.md S2-S3; `analysis.style`
two_tune_*) on hand-built right hands in C major, 3/8. Must-reject first: a trill, a scale with neighbours (the beat
note's partner a 2nd away), tunes struck together, crossing tunes, and a topic too short for its spacing."""
from __future__ import annotations

from fractions import Fraction

from analysis.pattern.pattern_points import UPPER, onsets
from analysis.style.two_tune_measures import two_tune_measures, upper_topics
from analysis.style.two_tune_rules import rule_of
from analysis.style.two_tune_runs import zigzag_runs
from analysis.style.two_tune_segments import segments
from analysis.style.two_tune_topics import min_notes, pieces, topics

_S16: int = 360                                     # a 16th, in ticks (ppq 1440)
_BAR: int = 6 * _S16                                # a 3/8 bar
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _midi(name: str) -> int:
    return 12 * (int(name[-1]) + 1) + _PC[name[0]] + (1 if "#" in name else 0)


def _hand(text: str, *, start: int = 0, step: int = _S16) -> list[tuple]:
    """Notes `C5 E5 ...`, one per *step* from *start*; `C4+E4` is a chord."""
    out: list[tuple] = []
    for i, token in enumerate(text.split()):
        tick = start + i * step
        for name in token.split("+"):
            out.append((UPPER, tick, tick + step, _midi(name), tick // _BAR + 1, Fraction(tick % _BAR, 2 * _S16) + 1))
    return out


def _topics(text: str, **kw) -> tuple:
    found = onsets(notes=_hand(text, **kw), keys=[(0, 0, False)])
    line = list(found)
    return topics(pieces(line, zigzag_runs(line)), bar_ticks=_BAR)


# --- must reject --------------------------------------------------------------------------------------------------

def check_a_trill_is_no_zigzag_run() -> None:
    line = list(onsets(notes=_hand("C5 D5 C5 D5 C5 D5 C5 D5"), keys=[(0, 0, False)]))
    assert zigzag_runs(line) == ()


def check_a_scale_with_neighbours_is_a_disguised_trill() -> None:
    # K18 b22's shape: the beat note's partner a 2nd below -- a rising scale with lower neighbours
    assert _topics("C4 B3 D4 C4 E4 D4 F4 E4 G4 F4 A4 G4") == ()


def check_tunes_struck_together_are_not_two_tunes() -> None:
    # K19 b28's shape: every other note a chord, so A and B strike together; no piece of three alone survives
    assert all(not t.qualifies for t in _topics("C5 E5+A4 D5 F5+B4 E5 G5+C5"))


def check_crossing_tunes_end_the_run() -> None:
    line = list(onsets(notes=_hand("G5 C5 F5 B4 C5 G5"), keys=[(0, 0, False)]))  # the lower tune climbs above
    assert all(hi < 5 for _lo, hi in zigzag_runs(line))


def check_a_tight_topic_needs_ten_notes() -> None:
    # his listening test: a 3rd apart, falling by step -- eight notes are not heard as two tunes, ten are
    assert not any(t.qualifies for t in _topics("G5 E5 F5 D5 E5 C5 D5 B4"))
    assert any(t.qualifies for t in _topics("G5 E5 F5 D5 E5 C5 D5 B4 C5 A4"))


def check_a_wide_topic_needs_five_notes() -> None:
    assert not any(t.qualifies for t in _topics("G5 G4 F5 F4"))
    assert any(t.qualifies for t in _topics("G5 B4 F5 A4 E5 G4"))
    assert (min_notes(2), min_notes(3), min_notes(4), min_notes(5), min_notes(7)) == (10, 8, 6, 5, 5)


# --- restatement ---------------------------------------------------------------------------------------------------

def check_restatements_join_into_one_topic() -> None:
    # K2 b14/16's pattern: a six-note figure a 3rd-4th apart, stated in a bar, restated two bars later
    found = onsets(notes=_hand("A5 D5 E5 C5 D5 A4") + _hand("A5 D5 E5 C5 D5 A4", start=2 * _BAR), keys=[(0, 0, False)])
    ts = topics(pieces(list(found), zigzag_runs(list(found))), bar_ticks=_BAR)
    assert len(ts) == 1 and ts[0].notes == 12 and ts[0].qualifies


def check_a_restatement_too_far_away_starts_its_own_topic() -> None:
    found = onsets(notes=_hand("A5 D5 E5 C5 D5 A4") + _hand("A5 D5 E5 C5 D5 A4", start=5 * _BAR), keys=[(0, 0, False)])
    assert len(topics(pieces(list(found), zigzag_runs(list(found))), bar_ticks=_BAR)) == 2


# --- rules and segments -----------------------------------------------------------------------------------------------

def check_each_rule_names_its_shape() -> None:
    chord = ["root", "third", "fifth", "root", "third", "fifth"]
    assert rule_of([28, 32, 30, 35, 32, 37], chord) == "arpeggio"            # K2 b3: two tunes up the chord
    assert rule_of([39, 37, 38, 36, 37, 35], ["third", "other", "other", "root", "other", "other"]) == "pair sequence"
    assert rule_of([32, 30, 33, 30, 34, 30], ["other", "third", "other", "third", "other", "third"]) == "pedal"
    assert rule_of([39, 31, 38, 29, 37, 27], ["other", "root", "other", "fifth", "other", "third"]) == "chord + stepping"
    assert rule_of([40, 30, 39, 31, 38, 33], ["other"] * 6) is None


def check_a_run_is_cut_where_its_rule_changes() -> None:
    lv = [28, 32, 30, 35, 32, 37, 36, 34, 35, 33, 34, 32]                  # an arpeggio, then a pair sequence
    roles = ["root", "fifth", "third", "root", "fifth", "third", "other", "other", "other", "other", "other", "other"]
    cut = segments(lv, roles)
    assert [name for _a, _b, name in cut] == ["arpeggio", "pair sequence"]


# --- the scorecard measures ---------------------------------------------------------------------------------------------

def check_the_measures_count_qualifying_topics() -> None:
    found = onsets(notes=_hand("C5 A5 B4 G5 A4 F5 G4 E5 F4 D5 E4 C5"), keys=[(0, 0, False)])
    m = two_tune_measures(found, num=3, den=8)
    assert m["two-tune topics"] == 1.0 and m["longest two-tune topic"] == 12.0 and m["two-tune bar share"] == 1.0
    assert len(upper_topics(found, num=3, den=8)) == 1
