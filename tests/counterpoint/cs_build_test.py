# Degree convention: 1-based (tonic=1, leading tone=7)

"""The constructed line countersubject (sg_engaging_subjects_solution.md 4.7): falsifiers (E007) and construction
guarantees.

Covers the figure-mine reader's must-reject fixtures (cs_build_table), the envelope's must-reject fixtures -- each
refusal set beside the admitted neighbour that proves the refusal is the rule's (cs_build_envelope, cs_build_clash)
-- the rhythm draw (cs_build_rhythm), the figure operations (cs_build_figure), the KEEP-MOVING obligation and its own
must-reject fixtures (cs_build_motion, #0498), the library sweep's re-strike cap (cs_build_state, R1 2026-09-29),
and the composer over composed subjects on
the real mine: deterministic, verified, below its subject, arriving on the tonic triad, and NOT plunging (the
plain-mode solve this replaces made 77-88% one-way countersubjects, 4.6).
"""
import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import HEAD_RHYTHM_CORPUS, LIBRARY_LINE_RESTRIKE_MAX
from common.domain import Subject
from counterpoint.cs_build_compose import compose_countersubject
from counterpoint.law_close import closing_chords
from theory.grid_harmony import triad_pcs
from counterpoint.cs_build_clash import FREE, Departure
from counterpoint.cs_build_envelope import admit, verify_line
from counterpoint.cs_build_figure import figure_moves
from counterpoint.cs_build_line import line_tones, subject_tones
from counterpoint.cs_build_motion import keeps_moving, pitches_sounded
from counterpoint.cs_build_rhythm import draw_rhythm
from counterpoint.cs_build_state import LineState
from counterpoint.cs_build_table import CsFigureTable, cs_figure_table, figure_table_for
from counterpoint.cs_build_tone import Tone
from counterpoint.gesture_class import schedule
from counterpoint.gesture_close import triad_degrees
from counterpoint.gesture_compose import compose_subject
from counterpoint.gesture_rhythm import RhythmSource
from counterpoint.subject_library_compose import compose_batch
from counterpoint.line_restrikes import restrikes
from counterpoint.span_windows import SpanWindow

# C major in the gate's seat: (diatonic position, MIDI).
_NOTE: dict[str, tuple[int, int]] = {
    "B3": (27, 59), "C4": (28, 60), "D4": (29, 62), "E4": (30, 64), "F4": (31, 65), "G4": (32, 67),
    "A4": (33, 69), "B4": (34, 71), "C5": (35, 72), "D5": (36, 74), "E5": (37, 76), "F5": (38, 77),
    "G5": (39, 79), "A5": (40, 81), "B5": (41, 83)}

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


# ---- cs_build_envelope and cs_build_clash: refusals beside their admitted neighbours -----------------------

def _admit(subject: list[Tone], prefix: list[Tone], cand: Tone, departure: Departure = FREE) -> Departure | None:
    return admit(subject=subject, prefix=prefix, cand=cand, departure=departure, metre=(4, 4))


def check_a_third_below_is_free_a_bare_fifth_owes_a_falling_step_and_a_note_above_is_refused() -> None:
    """F4 under C5 on the downbeat is a fifth, a struck fourth once the octave certification lifts the countersubject:
    an unprepared strong-beat dissonance the subject (which ends) cannot justify, so F4 owes an appoggiatura's falling
    step -- and a whole-bar F4, which nothing follows, cannot pay it."""
    subject = [_t(0, 16, "C5")]
    assert _admit(subject, [], _t(0, 4, "A4")) == FREE
    owed = _admit(subject, [], _t(0, 4, "F4"))
    assert owed is not None and owed.step and owed.down
    assert not verify_line(subject=subject, line=[_t(0, 16, "F4")], metre=(4, 4))
    assert _admit(subject, [], _t(0, 4, "D5")) is None


def check_a_weak_beat_dissonance_is_left_by_step_or_repeat_and_a_strong_one_it_steps_onto_by_step() -> None:
    """G4 on beat 2 under a held C5 is a fourth: no leap may leave it (a leap starts on a consonance), a repeat and a
    step may. F4 on beat 3, stepped onto, is an accented passing note that owes a step either way: D4 is refused and
    E4 admitted."""
    subject = [_t(0, 16, "C5")]
    line = [_t(0, 4, "A4"), _t(4, 4, "G4"), _t(8, 4, "F4"), _t(12, 4, "E4")]
    weak = _admit(subject, line[:1], line[1])
    assert weak is not None and not weak.step
    assert _admit(subject, line[:2], _t(8, 4, "G4"), weak) is not None
    assert _admit(subject, line[:2], _t(8, 4, "C4"), weak) is None
    strong = _admit(subject, line[:2], line[2], weak)
    assert strong is not None and strong.step and not strong.down
    assert _admit(subject, line[:3], _t(12, 4, "D4"), strong) is None
    assert verify_line(subject=subject, line=line, metre=(4, 4))


def check_a_countersubject_attacking_a_second_under_a_held_subject_must_step_away() -> None:
    """B4 struck under a held C5 is an exposed second: a repeat leaves it unresolved (refused), a step resolves it."""
    subject = [_t(0, 16, "C5")]
    prefix = [_t(0, 4, "A4"), _t(4, 4, "B4")]
    owed = _admit(subject, prefix[:1], prefix[1])
    assert owed is not None and owed.step and not owed.down
    assert _admit(subject, prefix, _t(8, 4, "B4"), owed) is None
    assert _admit(subject, prefix, _t(8, 4, "A4"), owed) is not None


def check_a_repeat_onto_a_strong_beat_dissonance_owes_a_falling_step() -> None:
    """F4 re-struck under C5 on beat 3 is a fourth when lifted, not approached by step: only a falling step (an
    appoggiatura) justifies it, so a rising step is refused and a falling one admitted."""
    subject = [_t(0, 8, "D5"), _t(8, 8, "C5")]
    prefix = [_t(0, 8, "F4"), _t(8, 4, "F4")]
    owed = _admit(subject, prefix[:1], prefix[1])
    assert owed is not None and owed.step and owed.down
    assert _admit(subject, prefix, _t(12, 4, "G4"), owed) is None
    assert _admit(subject, prefix, _t(12, 4, "E4"), owed) is not None


def check_a_departure_bound_refuses_a_wider_leap() -> None:
    bound = Departure(widest=5)
    assert bound.admits(_t(0, 4, "C5"), _t(4, 4, "G4")) and not bound.admits(_t(0, 4, "C5"), _t(4, 4, "F4"))
    assert FREE.meet(bound).meet(Departure(widest=3)) == Departure(widest=3)


def check_a_leap_onto_a_consonance_is_admitted_and_onto_a_fifth_refused() -> None:
    subject = [_t(0, 16, "C5")]
    prefix = [_t(0, 8, "A4")]
    assert _admit(subject, prefix, _t(8, 8, "E4")) == FREE
    assert _admit(subject, prefix, _t(8, 8, "F4")) is None


def check_parallel_octaves_are_refused_and_contrary_motion_admitted() -> None:
    subject = [_t(0, 8, "C5"), _t(8, 8, "D5")]
    prefix = [_t(0, 8, "C4")]
    assert _admit(subject, prefix, _t(8, 8, "D4")) is None
    assert _admit(subject, prefix, _t(8, 8, "B3")) == FREE


def check_parallel_fourths_are_refused_because_they_invert_to_fifths() -> None:
    """Every other rule admits B4 here: only the fourth class in similar motion refuses it; G4, in contrary motion,
    is admitted."""
    subject = [_t(0, 2, "C5"), _t(2, 2, "D5"), _t(4, 2, "E5"), _t(6, 2, "F5"), _t(8, 8, "G5")]
    prefix = [_t(0, 4, "A4")]
    assert _admit(subject, [], prefix[0]) == FREE
    assert _admit(subject, prefix, _t(4, 4, "B4")) is None
    assert _admit(subject, prefix, _t(4, 4, "G4")) == FREE


def check_a_subject_leaping_from_a_shared_dissonance_is_refused_only_when_the_countersubject_masks_it() -> None:
    """Both voices attack a fourth, B4 under E5 (5 semitones). The subject leaving by a third (3) or by a fourth (5,
    as far as B4 and so spared, the equidistant rule) is not masked; by a fifth (7), B4 is nearer than the
    resolution, the masked resolution the gate refuses."""
    prefix = [_t(0, 4, "A4")]
    for target, verdict in (("G5", True), ("A5", True), ("B5", False)):
        subject = [_t(0, 4, "C5"), _t(4, 4, "E5"), _t(8, 8, target)]
        assert (_admit(subject, prefix, _t(4, 4, "B4")) is not None) is verdict, target


def check_a_subject_leap_onto_a_dissonance_over_a_held_note_is_refused_or_owed() -> None:
    """The subject leaps up to G5 over a held A4: a seventh that the octave lift makes a literal second, attacked
    over a sustain and never resolved (it ends) -- refused. A held C4 meets it at a fifth, a fourth once lifted, on
    beat 3: a suspension that owes a falling step it cannot pay as the last note. A held E4 meets it at a third."""
    subject = [_t(0, 8, "C5"), _t(8, 8, "G5")]
    assert _admit(subject, [], _t(0, 16, "A4")) is None
    owed = _admit(subject, [], _t(0, 16, "C4"))
    assert owed is not None and owed.down
    assert not verify_line(subject=subject, line=[_t(0, 16, "C4")], metre=(4, 4))
    assert _admit(subject, [], _t(0, 16, "E4")) == FREE


# ---- cs_build_rhythm and cs_build_figure ------------------------------------------------------------

def check_the_rhythm_enters_on_the_downbeat_and_strikes_inside_its_beats(tmp_path: Path) -> None:
    table = _table(tmp_path)
    rng = random.Random(5)
    for _ in range(200):
        beats = draw_rhythm(subject_durations=_SUBJECT_RHYTHM, metre=(4, 4), n_bars=1, table=table, rng=rng)
        assert len(beats) == 4 and beats[0].onsets[:1] == (0,)
        assert all(4 * b <= onset < 4 * (b + 1) for b, beat in enumerate(beats) for onset in beat.onsets)
        assert all((beat.figure == "hold") == (not beat.onsets) for beat in beats)


def check_a_table_is_refused_for_a_metre_whose_beat_is_not_its_own(tmp_path: Path) -> None:
    """Each table is one beat's: the crotchet table cannot draw a 6/8 bar (its beat is a dotted crotchet), nor the
    compound table a 4/4 bar. Falsifiable: either would draw patterns of the wrong width without a word."""
    with pytest.raises(AssertionError, match="not the table of a"):
        draw_rhythm(subject_durations=(Fraction(3, 4),), metre=(6, 8), n_bars=1, table=_table(tmp_path),
                    rng=random.Random(1))
    with pytest.raises(AssertionError, match="not the table of a"):
        draw_rhythm(subject_durations=(Fraction(1),), metre=(4, 4), n_bars=1, table=cs_figure_table(compound=True),
                    rng=random.Random(1))


def check_a_metre_with_no_mined_beat_has_no_table() -> None:
    """The mine records the crotchet beat (x/4) and the dotted-crotchet beat (6/8, 9/8, 12/8); a half-note beat or a
    quaver beat has none, and says what to do."""
    for metre in ((2, 2), (5, 8), (3, 2), (7, 8)):
        with pytest.raises(AssertionError, match="neither"):
            figure_table_for(metre)


def check_a_compound_metre_draws_dotted_crotchet_beats_of_six_slots() -> None:
    """6/8 is two dotted-crotchet beats a bar and 12/8 four, each six 16th slots wide: the onsets stay inside the
    bar's 12 or 24 cells and the draw closes with the subject."""
    for metre, bars, cells in (((6, 8), 1, 12), ((12, 8), 1, 24), ((6, 8), 2, 24)):
        table = figure_table_for(metre)
        assert table.beat_slots == 6 and table.beats_in(metre) * 6 == cells // bars
        durations = (Fraction(metre[0] * bars, metre[1]),)
        beats = draw_rhythm(subject_durations=durations, metre=metre, n_bars=bars, table=table, rng=random.Random(3))
        assert len(beats) == table.beats_in(metre) * bars
        onsets = [onset for beat in beats for onset in beat.onsets]
        assert onsets[0] == 0 and all(0 <= onset < cells for onset in onsets), (metre, onsets)


def check_any_crotchet_beat_metre_draws_its_numerator_of_beats_per_bar(tmp_path: Path) -> None:
    """A 3/4 bar is three crotchet beats and a 2/4 bar is two: nothing in the draw knows about bars,
    so the metre decides only the beat COUNT."""
    table = _table(tmp_path)
    for metre, bars, expected in (((3, 4), 4, 12), ((2, 4), 3, 6), ((4, 4), 2, 8)):
        beats = draw_rhythm(subject_durations=(Fraction(metre[0] * bars, 4),), metre=metre,
                            n_bars=bars, table=table, rng=random.Random(3))
        assert len(beats) == expected, f"{metre} x {bars} bars gave {len(beats)} beats"
        assert beats[0].onsets[:1] == (0,), "the countersubject still enters on the downbeat"


def check_figure_operations_keep_their_shapes(tmp_path: Path) -> None:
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
    """The LIBRARY composer's subjects of one 1-bar sweep unit (counterpoint.subject_library_compose), the ones a
    line frame's countersubjects are constructed against. Each may end off the tonic triad (operator ruling E1);
    its countersubject still arrives on it."""
    return compose_batch(n=n, metre=(4, 4), n_bars=1, home_key=home_key, opening_degree=1, archetype="mixed",
                         seed=3000, rhythm=RhythmSource(name="inventions", metre=(4, 4)),
                         head_rhythm_policy=HEAD_RHYTHM_CORPUS)


def _still_capable_subjects(home_key: str, n: int = 24) -> list:
    """Subjects that CAN stand on one pitch through a half bar, for the keep-moving obligation: the CANONS'
    composer (counterpoint.gesture_compose, whose breath re-seats on the sounding chord tone), drawn as the
    sweep drew them before the library composer (class i of schedule(n) on Random(3000 + i)). The library
    composer never stands still -- R1 and its operations keep every seam moving -- so its subjects leave the
    obligation vacuous."""
    subjects = [compose_subject(cls=cls, metre=(4, 4), n_bars=1, home_key=home_key, opening_degree=1,
                                rng=random.Random(3000 + i), rhythm=RhythmSource(name="inventions", metre=(4, 4)),
                                arrival_degrees=triad_degrees(1), head_rhythm_policy=HEAD_RHYTHM_CORPUS)
                for i, cls in enumerate(schedule(n, "mixed"))]
    return [subject for subject in subjects if subject is not None]


def _compose(subject, seed: int):
    """The composer uncapped (restrike_max None, as the import path and the inversion counter-line call it; the
    library sweep's cap is tested on its own, check_every_constructed_line_at_the_library_cap_keeps_it), closing as
    the library calls it: the home chord or IV (V or I only where the subject's last note needs it)."""
    return compose_countersubject(subject=subject, arrival_degrees=triad_degrees(1), table=cs_figure_table(),
                                  rng=random.Random(seed), attempts=16, restrike_max=None, close_chords=_close(subject))


def _close(subject: Subject) -> frozenset[frozenset[int]]:
    """The library's closing chords for *subject* over a final tonic."""
    return closing_chords(key=subject.home_key, home=triad_pcs(subject.home_key, 1),
                          subject_pc=subject_tones(subject)[-1].midi % 12)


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
            assert verify_line(subject=subject_tones(subject), line=line_tones(positions, cells, key), metre=(4, 4))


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


def check_moves_into_a_beat_step_like_moves_inside_it_and_the_close_rarely_repeats() -> None:
    """THE falsifier of 4.7's hard stops: one note-motion mix makes every move, so the moves INTO a beat step about as
    often as the moves inside one (Bach: 75.2% against 75.0%). The first design's independent beat line made them 30%
    against 71%, and its nearest-chord-tone close repeated the previous note in 53% of lines. The envelope's former
    clash proxy, stricter than the gate, held them at 57% against 72% (#0418); its exact detector conditions (ruling 3)
    made them 78% against 78%."""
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


# ---- cs_build_motion: the keep-moving obligation (#0498) ---------------------------------------

# A subject standing on one pitch through the first half bar (C5 for two crotchets), then moving.
_STILL_SUBJECT: list[Tone] = [_t(0, 4, "C5"), _t(4, 4, "C5"), _t(8, 4, "D5"), _t(12, 4, "E5")]


def check_a_restruck_and_an_alternating_companion_sound_as_few_pitches_as_a_held_one() -> None:
    """PITCHES, not attacks: the distinction the mined `beat_attacks` table cannot make. Over the first
    half bar a companion that restrikes one pitch four times sounds ONE, one that alternates two
    pitches sounds TWO however often it repeats, and one that holds sounds one -- although the first
    two attack equally often. Three pitches is the obligation."""
    restruck: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "E4"), _t(4, 2, "E4"), _t(6, 2, "E4")]
    alternating: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "D4"), _t(4, 2, "E4"), _t(6, 2, "D4")]
    held: list[Tone] = [_t(0, 8, "E4")]
    three: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "D4"), _t(4, 2, "C4"), _t(6, 2, "D4")]
    assert pitches_sounded(restruck, 0, 8) == 1
    assert pitches_sounded(alternating, 0, 8) == 2
    assert pitches_sounded(held, 0, 8) == 1
    assert pitches_sounded(three, 0, 8) == 3


def check_a_companion_that_marks_time_under_a_still_subject_is_refused() -> None:
    """THE falsifier, and Bob's sentence: over the half bar the subject spends on one pitch the companion
    must sound at least three pitches. Bach x/4, 10 of the 11 such half bars in the countersubject mine.
    Two pitches -- his "two pitches in each voice and no motion in either" -- is refused; three passes."""
    limp: list[Tone] = [_t(0, 4, "E4"), _t(4, 4, "D4"), _t(8, 4, "C4"), _t(12, 4, "B3")]
    moving: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "D4"), _t(4, 4, "C4"), _t(8, 4, "D4"), _t(12, 4, "E4")]
    assert not keeps_moving(subject=_STILL_SUBJECT, line=limp, metre=(4, 4))
    assert keeps_moving(subject=_STILL_SUBJECT, line=moving, metre=(4, 4))


def check_a_two_note_alternation_is_refused_although_it_never_stops_moving() -> None:
    """The figure Bob named by name -- "the same two-note alternation, played twice" -- changes pitch
    three times over the half bar and sounds only two pitches, so counting CHANGES admits it and
    counting PITCHES refuses it. That choice is what separates this rule from a motion counter."""
    alternating: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "D4"), _t(4, 2, "E4"), _t(6, 2, "D4"),
                               _t(8, 4, "C4"), _t(12, 4, "B3")]
    assert not keeps_moving(subject=_STILL_SUBJECT, line=alternating, metre=(4, 4))


def check_the_obligation_is_vacuous_where_the_subject_itself_moves() -> None:
    """The rule is CONDITIONAL on the subject standing still, because the corpus says so: conditioned on
    the subject merely SLOWING (at most two pitches over an x/4 half bar) Bach's companion sounds three
    or more in only 26 of 37, and at the crotchet BEAT both voices stand still together in 33 of 135. So
    a companion holding one pitch through a half bar the subject moves through is admitted, not refused."""
    moving_subject: list[Tone] = [_t(0, 4, "C5"), _t(4, 4, "D5"), _t(8, 4, "C5"), _t(12, 4, "D5")]
    held_companion: list[Tone] = [_t(0, 8, "E4"), _t(8, 2, "E4"), _t(10, 2, "D4"), _t(12, 4, "C4")]
    assert keeps_moving(subject=moving_subject, line=held_companion, metre=(4, 4))


def check_a_metre_with_no_whole_half_bar_on_the_grid_is_refused() -> None:
    """FALSIFIABLE: the obligation is stated per HALF BAR, so a metre whose half bar is not a whole number
    of 16th cells is refused naming the rule, never measured over a rounded span."""
    with pytest.raises(AssertionError, match="no whole-cell half bar"):
        keeps_moving(subject=_STILL_SUBJECT, line=_STILL_SUBJECT, metre=(1, 32))


def check_every_constructed_line_keeps_moving() -> None:
    """The construction guarantee, on the subjects that can trip it: 6 of these 48 composed subjects stand
    on one pitch through a half bar, and against those the composer returned a stalling companion in 52 of
    240 draws -- better than one draw in five. It now returns none, and it costs NO yield: all 240 draws
    still build, because the obligation refuses a DRAFT and the composer simply draws again."""
    built: int = 0
    for key in ("C", "Am"):
        for i, subject in enumerate(_still_capable_subjects(key)):
            tones = subject_tones(subject)
            if all(pitches_sounded(tones, lo, lo + 8) > 1 for lo in (0, 8)):
                continue        # the obligation is vacuous where the subject moves in both half bars
            for seed in range(40):
                line = _compose(subject, seed * 131 + i)
                if line is None:
                    continue
                built += 1
                positions = [line.pitch_levels[j] + 28 + line.degrees[0] - 1 for j in range(len(line.degrees))]
                assert keeps_moving(subject=tones, metre=(4, 4),
                                    line=line_tones(positions, [int(d * 16) for d in line.durations], key))
    assert built >= 180, f"only {built} of 240 draws against a still-tailed subject built a countersubject"


# ---- THE CLOSE (2026-09-30, countersubject_close.md) --------------------------------------------------

def check_the_rhythm_closes_on_the_subjects_last_onset_and_then_holds(tmp_path: Path) -> None:
    """The line's last attack is the subject's last onset, whatever beat slot it falls on -- the downbeat of beat 4,
    or a dotted quaver's second semiquaver, which no mined beat ENDS on, so the beat is cut there -- and no beat after
    it strikes. FALSIFIER: the free last-beat draw ends on another slot in most draws."""
    table = _table(tmp_path)
    dotted = tuple(Fraction(v) for v in ("1/8", "1/8", "1/16", "1/16", "1/8", "1/4", "1/16", "3/16"))
    for rhythm, close in ((_SUBJECT_RHYTHM, 12), (dotted, 13)):
        rng = random.Random(4)
        for _ in range(100):
            beats = draw_rhythm(subject_durations=rhythm, metre=(4, 4), n_bars=1, table=table, rng=rng)
            onsets = [o for beat in beats for o in beat.onsets]
            assert onsets[-1] == close, (rhythm, onsets)


def check_a_whole_bar_subject_closes_on_its_downbeat(tmp_path: Path) -> None:
    beats = draw_rhythm(subject_durations=(Fraction(1),), metre=(4, 4), n_bars=1, table=_table(tmp_path),
                        rng=random.Random(8))
    assert beats[0].onsets == (0,) and all(not beat.onsets for beat in beats[1:])


def check_the_close_is_not_judged_by_the_keep_moving_obligation() -> None:
    """A subject ending on a minim stands on one pitch through the second half bar, and the companion holds its own
    last note with it: that is the close, admitted. The same stillness anywhere before the close is still refused."""
    subject: list[Tone] = [_t(0, 4, "C5"), _t(4, 4, "D5"), _t(8, 8, "E5")]
    closing: list[Tone] = [_t(0, 2, "E4"), _t(2, 2, "D4"), _t(4, 4, "B3"), _t(8, 8, "C4")]
    assert keeps_moving(subject=subject, line=closing, metre=(4, 4))
    assert not keeps_moving(subject=_STILL_SUBJECT, line=[_t(0, 8, "E4"), _t(8, 4, "D4"), _t(12, 4, "C4")],
                            metre=(4, 4))


def check_the_composer_refuses_every_draft_that_does_not_close() -> None:
    """FALSIFIER of the close check: with no chord allowed, a subject that composes a countersubject under the
    library's chords composes none."""
    subject = _subjects("C", n=4)[0]
    assert _compose(subject, 11) is not None
    assert compose_countersubject(subject=subject, arrival_degrees=triad_degrees(1), table=cs_figure_table(),
                                  rng=random.Random(11), attempts=16, restrike_max=None,
                                  close_chords=frozenset()) is None


def check_every_constructed_line_closes_with_its_subject() -> None:
    for key in ("C", "Am"):
        for i, subject in enumerate(_subjects(key)):
            line = _compose(subject, i)
            if line is None:
                continue
            assert line.durations[-1] == subject.durations[-1], "the line does not close with its subject"
            s_pc, c_pc = subject_tones(subject)[-1].midi % 12, line.midis[-1] % 12
            close = closing_chords(key=key, home=triad_pcs(key, 1), subject_pc=s_pc)
            assert s_pc != c_pc and any({s_pc, c_pc} <= chord for chord in close), (subject.degrees, line.degrees)


# ---- cs_build_state: the library sweep's re-strike cap (R1, 2026-09-29) ----------------------------------

def _line_under_held_c5(restrike_max: int | None) -> LineState:
    """A countersubject of four crotchets under a whole-bar C5: A4, a third below, may repeat freely in the
    envelope, so only the re-strike cap can refuse a repeat."""
    return LineState(subject=[_t(0, 16, "C5")], attacks=[0, 4, 8, 12], cells=[4, 4, 4, 4], key="C", metre=(4, 4),
                     span_windows=(SpanWindow(start=Fraction(0), end=Fraction(1), bound=7),),
                     restrike_max=restrike_max)


def check_place_refuses_the_second_restrike_at_one_and_admits_it_uncapped() -> None:
    """FALSIFIABLE: A4 A4 A4 re-strikes twice -- the cap of 1 refuses the third A4 and the uncapped line admits it,
    so the refusal is the cap's and not the envelope's."""
    a4: int = _NOTE["A4"][0]
    capped, uncapped = _line_under_held_c5(1), _line_under_held_c5(None)
    for line in (capped, uncapped):
        assert line.place(a4) and line.place(a4)
    assert not capped.place(a4), "the cap of 1 admitted a second re-strike"
    assert capped.positions == [a4, a4], "a refused placement must leave the line unchanged"
    assert uncapped.place(a4), "the uncapped line refused a repeat the envelope admits"


def check_undo_restores_the_restrike_count() -> None:
    """The count is recomputed from the positions, so undoing a re-strike frees the cap for another."""
    a4: int = _NOTE["A4"][0]
    line = _line_under_held_c5(1)
    assert line.place(a4) and line.place(a4)
    line.undo(1)
    assert line.place(a4), "undo left the undone re-strike counted"
    assert not line.place(a4)


def check_a_negative_restrike_cap_is_refused() -> None:
    with pytest.raises(AssertionError, match="re-strike cap"):
        _line_under_held_c5(-1)


def check_every_constructed_line_at_the_library_cap_keeps_it() -> None:
    """The construction guarantee over composed subjects: at LIBRARY_LINE_RESTRIKE_MAX no constructed line
    re-strikes more, counted on the exported levels and alteration by the sweep gate's own counter."""
    built: int = 0
    for key in ("C", "Am"):
        for i, subject in enumerate(_subjects(key)):
            line = compose_countersubject(subject=subject, arrival_degrees=triad_degrees(1),
                                          table=cs_figure_table(), rng=random.Random(i), attempts=16,
                                          restrike_max=LIBRARY_LINE_RESTRIKE_MAX, close_chords=_close(subject))
            if line is None:
                continue
            built += 1
            assert restrikes(line.pitch_levels, line.alteration) <= LIBRARY_LINE_RESTRIKE_MAX, line.pitch_levels
    assert built >= 24, f"only {built} of 48 subjects got a countersubject under the cap"
