# Degree convention: 1-based (tonic=1, leading tone=7)

"""The constructed line countersubject (sg_engaging_subjects_solution.md 4.7): falsifiers (E007) and construction
guarantees.

Covers the figure-mine reader's must-reject fixtures (cs_build_table), the envelope's must-reject fixtures -- each
refusal set beside the admitted neighbour that proves the refusal is the rule's (cs_build_envelope) -- the rhythm
draw (cs_build_rhythm), the figure verbs (cs_build_figure), and the composer over composed subjects on the real
mine: deterministic, verified, below its subject, arriving on the tonic triad, and NOT plunging (the plain-mode solve
this replaces made 77-88% one-way countersubjects, 4.6).
"""
import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import HEAD_RHYTHM_CORPUS
from counterpoint.cs_build_compose import compose_countersubject
from counterpoint.cs_build_envelope import Tone, admit, verify_line
from counterpoint.cs_build_figure import figure_moves
from counterpoint.cs_build_line import line_tones, subject_tones
from counterpoint.cs_build_rhythm import draw_rhythm
from counterpoint.cs_build_table import CsFigureTable, cs_figure_table
from counterpoint.gesture_close import triad_degrees
from counterpoint.gesture_compose import compose_batch
from counterpoint.gesture_rhythm import RhythmSource

# C major in the gate's seat: (diatonic position, MIDI).
_NOTE: dict[str, tuple[int, int]] = {
    "B3": (27, 59), "C4": (28, 60), "D4": (29, 62), "E4": (30, 64), "F4": (31, 65), "G4": (32, 67),
    "A4": (33, 69), "B4": (34, 71), "C5": (35, 72), "D5": (36, 74), "E5": (37, 76), "F5": (38, 77),
    "G5": (39, 79)}

_FIXTURE: dict = {
    "beat_attacks": {b: [1, 2, 3, 1, 1] for b in range(5)},
    "beat_patterns": {1: {"1000": 5, "0010": 1}, 2: {"1010": 4, "0101": 1}, 3: {"1011": 2, "0111": 1},
                      4: {"1111": 3}},
    "figures_by_attacks": {0: {"hold": 3, "rest": 1}, 1: {"single": 5},
                           2: {"two-step": 3, "two-leap": 2, "repeat": 1},
                           3: {"run": 2, "turn": 2, "arpeggio": 1, "mixed": 1}, 4: {"run": 1, "turn": 1, "mixed": 1}},
    "strong_attack_verticals": {"unison-octave": 3, "third": 48, "sixth": 28, "fifth": 6, "fourth": 5,
                                "second-seventh": 5, "tritone": 4},
    "note_moves": {"repeat": 4, "step": 75, "leap": 21},
    "note_turns": {"continue": 48, "turn": 52},
    "leap_sizes": {2: 46, 3: 21, 4: 17, 5: 8, 6: 3, 7: 3},
}
_SUBJECT_RHYTHM: tuple[Fraction, ...] = tuple(Fraction(v) for v in ("1/8", "1/8", "1/16", "1/16", "1/8", "1/4",
                                                                     "1/4"))


def _t(onset: int, cells: int, name: str) -> Tone:
    pos, midi = _NOTE[name]
    return Tone(onset=onset, cells=cells, pos=pos, midi=midi)


def _table(tmp_path: Path, **changes: object) -> CsFigureTable:
    doc: dict = {**_FIXTURE, **changes}
    path: Path = tmp_path / f"figures_{len(list(tmp_path.iterdir()))}.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return cs_figure_table(path)


# ---- cs_build_table: the reader's must-reject fixtures ------------------------------------------

def check_the_fixture_table_loads(tmp_path: Path) -> None:
    table = _table(tmp_path)
    assert table.beat_patterns[2] == {(0, 2): 4, (1, 3): 1}
    assert table.leap_sizes[7] == 3


def check_a_pattern_striking_the_wrong_number_of_slots_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="striking 1 slots"):
        _table(tmp_path, beat_patterns={**_FIXTURE["beat_patterns"], 1: {"1100": 2}})


def check_an_unquoted_pattern_is_refused(tmp_path: Path) -> None:
    """YAML reads 1000 unquoted as an integer: the reader refuses it rather than guess the slots."""
    with pytest.raises(AssertionError, match="quoted"):
        _table(tmp_path, beat_patterns={**_FIXTURE["beat_patterns"], 1: {1000: 5}})


def check_a_negative_count_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="non-negative"):
        _table(tmp_path, note_moves={"repeat": 4, "step": -1, "leap": 21})


def check_a_missing_block_is_refused(tmp_path: Path) -> None:
    doc = {k: v for k, v in _FIXTURE.items() if k != "leap_sizes"}
    path = tmp_path / "no_leaps.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    with pytest.raises(AssertionError, match="leap_sizes"):
        cs_figure_table(path)


def check_an_unknown_figure_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="some of"):
        _table(tmp_path, figures_by_attacks={**_FIXTURE["figures_by_attacks"], 3: {"trill": 2}})


# ---- cs_build_envelope: refusals beside their admitted neighbours ---------------------------------

def check_a_third_below_is_admitted_and_a_fifth_or_a_note_above_refused() -> None:
    subject = [_t(0, 16, "C5")]
    assert admit(subject=subject, prefix=[], cand=_t(0, 4, "A4"), forced_step=False) is False
    assert admit(subject=subject, prefix=[], cand=_t(0, 4, "F4"), forced_step=False) is None
    assert admit(subject=subject, prefix=[], cand=_t(0, 4, "D5"), forced_step=False) is None


def check_a_passing_dissonance_forces_a_step_and_a_leap_out_of_it_is_refused() -> None:
    subject = [_t(0, 16, "C5")]
    line = [_t(0, 4, "A4"), _t(4, 4, "G4"), _t(8, 4, "F4"), _t(12, 4, "E4")]
    assert admit(subject=subject, prefix=line[:1], cand=line[1], forced_step=False) is True
    assert verify_line(subject=subject, line=line)
    assert admit(subject=subject, prefix=line[:2], cand=_t(8, 4, "D4"), forced_step=True) is None


def check_a_leap_onto_a_consonance_is_admitted_and_onto_a_fifth_refused() -> None:
    subject = [_t(0, 16, "C5")]
    prefix = [_t(0, 8, "A4")]
    assert admit(subject=subject, prefix=prefix, cand=_t(8, 8, "E4"), forced_step=False) is False
    assert admit(subject=subject, prefix=prefix, cand=_t(8, 8, "F4"), forced_step=False) is None


def check_parallel_octaves_are_refused_and_contrary_motion_admitted() -> None:
    subject = [_t(0, 8, "C5"), _t(8, 8, "D5")]
    prefix = [_t(0, 8, "C4")]
    assert admit(subject=subject, prefix=prefix, cand=_t(8, 8, "D4"), forced_step=False) is None
    assert admit(subject=subject, prefix=prefix, cand=_t(8, 8, "B3"), forced_step=False) is False


def check_parallel_fourths_are_refused_because_they_invert_to_fifths() -> None:
    """Every other rule admits B4 here (the subject's E5 and F5 are passing notes, B4 is approached by step):
    only the fourth class in similar motion refuses it; G4, in contrary motion, is admitted."""
    subject = [_t(0, 2, "C5"), _t(2, 2, "D5"), _t(4, 2, "E5"), _t(6, 2, "F5"), _t(8, 8, "G5")]
    prefix = [_t(0, 4, "A4")]
    assert admit(subject=subject, prefix=[], cand=prefix[0], forced_step=False) is False
    assert admit(subject=subject, prefix=prefix, cand=_t(4, 4, "B4"), forced_step=False) is None
    assert admit(subject=subject, prefix=prefix, cand=_t(4, 4, "G4"), forced_step=False) is False


def check_both_voices_attacking_a_dissonance_need_the_subject_to_leave_it_by_step() -> None:
    """Where both voices attack a fourth, the countersubject's passing note justifies it and the subject must only
    LEAVE it by step: E5, leapt into from C5, stepping down to D5 admits the passing B4; the same E5 leaping on to G5
    refuses it (a masked resolution in one orientation or the other)."""
    prefix = [_t(0, 4, "A4")]
    stepping = [_t(0, 4, "C5"), _t(4, 4, "E5"), _t(8, 8, "D5")]
    leaping = [_t(0, 4, "C5"), _t(4, 4, "E5"), _t(8, 8, "G5")]
    assert admit(subject=stepping, prefix=prefix, cand=_t(4, 4, "B4"), forced_step=False) is True
    assert admit(subject=leaping, prefix=prefix, cand=_t(4, 4, "B4"), forced_step=False) is None


def check_a_subject_leap_onto_a_dissonance_over_a_held_note_is_refused() -> None:
    """The subject leaps up to G5 over a held A4 -- a seventh no voice treats; a held C4 meets it at a fifth, also
    refused; a held E4 meets it at a third and is admitted."""
    subject = [_t(0, 8, "C5"), _t(8, 8, "G5")]
    assert admit(subject=subject, prefix=[], cand=_t(0, 16, "A4"), forced_step=False) is None
    assert admit(subject=subject, prefix=[], cand=_t(0, 16, "C4"), forced_step=False) is None
    assert admit(subject=subject, prefix=[], cand=_t(0, 16, "E4"), forced_step=False) is False


# ---- cs_build_rhythm and cs_build_figure ------------------------------------------------------------

def check_the_rhythm_enters_on_the_downbeat_and_strikes_inside_its_beats(tmp_path: Path) -> None:
    table = _table(tmp_path)
    rng = random.Random(5)
    for _ in range(200):
        beats = draw_rhythm(subject_durations=_SUBJECT_RHYTHM, metre=(4, 4), n_bars=1, table=table, rng=rng)
        assert len(beats) == 4 and beats[0].onsets[:1] == (0,)
        assert all(4 * b <= onset < 4 * (b + 1) for b, beat in enumerate(beats) for onset in beat.onsets)
        assert all((beat.figure == "hold") == (not beat.onsets) for beat in beats)


def check_a_metre_without_mined_beat_patterns_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="4/4 crotchet beat"):
        draw_rhythm(subject_durations=(Fraction(3, 4),), metre=(3, 4), n_bars=1, table=_table(tmp_path),
                    rng=random.Random(1))


def check_figure_verbs_keep_their_shapes(tmp_path: Path) -> None:
    table = _table(tmp_path)
    rng = random.Random(9)
    for _ in range(100):
        turn, turn_mirror = figure_moves(figure="turn", attacks=4, incoming=1, table=table, rng=rng)
        assert any(a != b for a, b in zip(turn, turn[1:])) and turn_mirror == tuple(-m for m in turn)
        run = figure_moves(figure="run", attacks=4, incoming=-1, table=table, rng=rng)[0]
        assert len(set(run)) == 1 and abs(run[0]) == 1
        leap = figure_moves(figure="two-leap", attacks=2, incoming=0, table=table, rng=rng)[0]
        assert 2 <= abs(leap[0]) <= 6
        mixed = figure_moves(figure="mixed", attacks=4, incoming=1, table=table, rng=rng)[0]
        assert {abs(m) == 1 for m in mixed} == {True, False}
    assert figure_moves(figure="single", attacks=1, incoming=1, table=table, rng=rng) == [()]


# ---- cs_build_compose: the composer on the real mine ------------------------------------------------

def _subjects(home_key: str, n: int = 24) -> list:
    return compose_batch(n=n, metre=(4, 4), n_bars=1, home_key=home_key, opening_degree=1, archetype="mixed",
                         seed=3000, rhythm=RhythmSource(name="inventions", metre=(4, 4)),
                         arrival_degrees=triad_degrees(1), head_rhythm_policy=HEAD_RHYTHM_CORPUS)


def _compose(subject, seed: int):
    return compose_countersubject(subject=subject, arrival_degrees=triad_degrees(1), table=cs_figure_table(),
                                  rng=random.Random(seed), attempts=16)


def check_the_composer_is_deterministic() -> None:
    subject = _subjects("C", n=4)[0]
    assert _compose(subject, 11) == _compose(subject, 11)


def check_constructed_lines_verify_fill_the_bar_and_arrive() -> None:
    for key in ("C", "Am"):
        built = [(s, line) for i, s in enumerate(_subjects(key)) if (line := _compose(s, i)) is not None]
        assert len(built) >= 12, f"only {len(built)} of 24 {key} subjects got a countersubject"
        for subject, line in built:
            assert sum(line.durations) == Fraction(1) and line.degrees[-1] in {1, 3, 5}
            positions = [line.pitch_levels[i] + 28 + line.degrees[0] - 1 for i in range(len(line.degrees))]
            cells = [int(d * 16) for d in line.durations]
            assert verify_line(subject=subject_tones(subject), line=line_tones(positions, cells, key))


def check_constructed_countersubjects_do_not_plunge() -> None:
    """THE falsifier of 4.6's refutation: the plain-mode solve's countersubjects moved one way in 77-88% of lines
    and kept direction in 95% of consecutive moves. Bach's move one way in 4-14% and keep direction in 45-48%."""
    lines = [line for key in ("C", "Am") for i, s in enumerate(_subjects(key)) if (line := _compose(s, i))]
    one_way = runs = pairs = 0
    for line in lines:
        signs = [b - a > 0 for a, b in zip(line.pitch_levels, line.pitch_levels[1:]) if b != a]
        one_way += bool(signs) and len(set(signs)) == 1
        runs += sum(x == y for x, y in zip(signs, signs[1:]))
        pairs += max(len(signs) - 1, 0)
    assert one_way / len(lines) < 0.3, f"{one_way} of {len(lines)} lines move one way"
    assert runs / pairs < 0.65, f"{runs / pairs:.0%} of consecutive moves keep direction"


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="#0418: moves into a beat step 57% against 72% inside one; landed unmet by operator "
                          "ruling 2026-09-16. strict: this marker fails the day the gap closes -- remove it then.")
def check_moves_into_a_beat_step_like_moves_inside_it_and_the_close_rarely_repeats() -> None:
    """THE falsifier of 4.7's hard stops: one note-motion mix makes every move, so the moves INTO a beat step about as
    often as the moves inside one (Bach: 75.2% against 75.0%). The first design's independent beat line made them 30%
    against 71%, and its nearest-chord-tone close repeated the previous note in 53% of lines."""
    lines = [line for key in ("C", "Am") for i, s in enumerate(_subjects(key)) if (line := _compose(s, i))]
    tally = {"entry": [0, 0], "inside": [0, 0]}
    close_repeats = 0
    for line in lines:
        cells = [sum(int(d * 16) for d in line.durations[:i]) for i in range(len(line.durations))]
        for i in range(len(line.pitch_levels) - 2):
            where = "entry" if cells[i + 1] // 4 > cells[i] // 4 else "inside"
            tally[where][0] += abs(line.pitch_levels[i + 1] - line.pitch_levels[i]) == 1
            tally[where][1] += 1
        close_repeats += line.pitch_levels[-1] == line.pitch_levels[-2]
    entry, inside = (steps / n for steps, n in tally.values())
    assert inside - entry <= 0.15, f"moves into a beat step {entry:.0%}, moves inside one {inside:.0%}"
    assert close_repeats / len(lines) <= 0.15, f"{close_repeats} of {len(lines)} lines close on a repeat"
