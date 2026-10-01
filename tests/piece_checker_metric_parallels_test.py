"""Falsifiable fixtures for the metric class and its checker kind `metric_parallels`
(`checker.piece_checker_beat_octaves`, docs/Tier4_Specs/metric_parallels.md).

The rule: sample each voice pair on the BEAT grid and on the beat's first SUBDIVISION grid (half a
simple beat, a third of a compound one), both phased on the bar lines. A grid pair -- two points
exactly one step apart, both voices sounding at both -- is in the CLASS when both voices changed
pitch CLASS and it is D013's similar perfect (the spine) or contrary octaves (the partner). One
member per (voice pair, ARRIVAL) -- the two notes sounding at t2. The class is
`find_pair_metric_parallels` (the seat prices it); the KIND reports the class minus every arrival
D013 (`parallel_perfect`, from whatever vertical precedes it on its common-offset walk) or W4 (a
beat-grid octave pair) already reports.

Every fixture is authored from that rule, none taken from composed output (E008), and every one pins
an exact count.

REJECT halves (E007): the MUST-REPORT shapes each carry an intervening vertical (or a stagger, or
contrary motion) that D013 cannot see, so a checker without the kind reports none of them; the 3/8,
6/8, 2/2, 9/8 and 12/8 shapes fail a grid that read the wrong beat or subdivision (a simple-metre
halving of a dotted beat misses the 9/8 and 12/8 pairs). The SIBLING-ONLY shapes fail a kind that
did not subtract D013's and W4's reports (it would count 1, not 0) and, through the class count of
exactly 1, a walk that emitted a beat member and a subdivision member for one arrival. The ARRIVAL
shapes fail a kind keyed on its own grid pair's adjacency on D013's walk, or on t2 alone: it
reports again an arrival D013 names from a re-struck or off-grid note, or W4 names at the next
beat, and counts twice an arrival sampled at a subdivision and again at the beat. The NEVER
shapes fail a class that tested direction loosely (contrary fifths), dropped the pitch-class clause
(the oblique leap, the octave drop, the crossed fifth), sampled off-phase spans, chained across a
rest, or paired points two steps apart. The tier pins fail a kind left untiered or leaked into a gate.
"""
from fractions import Fraction

import pytest

from checker.piece_checker import PieceFault, PieceSpan
# Aliased: pytest's python_functions = check_* would otherwise collect the imported function.

from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults
from checker.piece_checker_beat_octaves import (
    KIND as W4_KIND,
    METRIC_KIND,
    find_pair_metric_parallels,
    is_metric_parallel_pair,
    metric_fault,
    metric_members,
)
from checker.piece_checker_faults import MetricMember
from common.constants_piece import (
    PAIR_GATE_HARD_KINDS,
    PIECE_CADENCE_SCOPED_KINDS,
    PIECE_ERROR_KINDS,
    PIECE_FAULT_KINDS,
    PIECE_WARNING_KINDS,
    SUBJECT_CLASS_HARD_KINDS,
    TWO_VOICE_HARD_ERROR_KINDS,
)
from common.domain import Note

D013_KIND: str = "parallel_perfect"
W: Fraction = Fraction(1)
H: Fraction = Fraction(1, 2)
Q: Fraction = Fraction(1, 4)
E: Fraction = Fraction(1, 8)
S: Fraction = Fraction(1, 16)


def _n(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _voices(upper: list[tuple[int, Fraction, Fraction]],
            lower: list[tuple[int, Fraction, Fraction]]) -> list[Note]:
    return ([_n(p, o, d, 0) for p, o, d in upper] + [_n(p, o, d, 1) for p, o, d in lower])


def _class(notes: list[Note], metre: tuple[int, int]) -> list[PieceFault]:
    return find_pair_metric_parallels([n for n in notes if n.voice == 0],
                                      [n for n in notes if n.voice == 1], metre=metre)


def _count(notes: list[Note], metre: tuple[int, int], kind: str) -> int:
    return sum(1 for f in _check_piece(notes=notes, metre=metre) if f.kind == kind)


def _kind(notes: list[Note], metre: tuple[int, int]) -> list[PieceFault]:
    return [f for f in _check_piece(notes=notes, metre=metre) if f.kind == METRIC_KIND]


def _counts(notes: list[Note], metre: tuple[int, int]) -> dict[str, int]:
    """The class, the kind and the two siblings' counts, one fixture's whole partition."""
    return {"class": len(_class(notes, metre)), "kind": len(_kind(notes, metre)),
            "d013": _count(notes, metre, D013_KIND), "w4": _count(notes, metre, W4_KIND)}


# ---------------------------------------------------------------------------
# Must report, exactly once
# ---------------------------------------------------------------------------


def _beat_fifths_3_8() -> list[Note]:
    """Prelude Bb_1 bar 6: A5/D3 on beat 2 -> F5/A#2 on beat 3 of 3/8, the upper voice passing
    through G5 on the sixteenth between (a vertical D013 walks through)."""
    return _voices([(81, E, S), (79, E + S, S), (77, Q, E)], [(50, E, E), (46, Q, E)])


def check_beat_fifths_in_3_8_are_reported_once() -> None:
    notes: list[Note] = _beat_fifths_3_8()
    assert _counts(notes, (3, 8)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}
    assert [(f.onset, f.voices, f.detail) for f in _kind(notes, (3, 8))] == [
        (Q, (0, 1), "fifths on consecutive beats (similar): A5/D3 -> F5/A#2")]


def check_staggered_subdivision_octaves_in_4_4_are_reported_once() -> None:
    """Prelude Bb_3 bar 14: G4/G3 -> F4/F3 an eighth apart, the upper voice moving a sixteenth
    early -- D013 reads G4/G3 -> F4/G3 -> F4/F3 and sees no pair."""
    notes: list[Note] = _voices([(67, Fraction(0), S), (65, S, 3 * S)],
                                [(55, Fraction(0), E), (53, E, E)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}
    assert [(f.onset, f.detail) for f in _kind(notes, (4, 4))] == [
        (E, "octaves/unisons on consecutive subdivisions (similar): G4/G3 -> F4/F3")]


def check_subdivision_fifths_in_6_8_are_reported_once() -> None:
    """Arch F_1007 bar 8: F5/A#2 -> E5/A2 an eighth apart in 6/8 (its subdivision), through G5."""
    notes: list[Note] = _voices([(77, Fraction(0), S), (79, S, S), (76, E, E)],
                                [(46, Fraction(0), E), (45, E, E)])
    assert _counts(notes, (6, 8)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}


def check_contrary_subdivision_octaves_in_4_4_are_reported_once() -> None:
    """Prelude Bb_3 bar 2: F5/F2 -> A4/A2, contrary, on consecutive eighths off the beat. D013
    exempts contrary motion, so the adjacency changes nothing: there is nothing to subtract."""
    notes: list[Note] = _voices([(77, Fraction(0), E), (69, E, E)],
                                [(41, Fraction(0), E), (45, E, E)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}
    assert [f.detail for f in _kind(notes, (4, 4))] == [
        "octaves/unisons on consecutive subdivisions (contrary): F5/F2 -> A4/A2"]


def check_a_quarter_note_subdivision_pair_in_2_2_is_reported_once() -> None:
    """2/2 subdivides its minim beat into quarters: D5/G4 -> C5/F4 a quarter apart, through E5."""
    notes: list[Note] = _voices([(74, Fraction(0), E), (76, E, E), (72, Q, Q)],
                                [(67, Fraction(0), Q), (65, Q, Q)])
    assert _counts(notes, (2, 2)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}
    assert [f.onset for f in _kind(notes, (2, 2))] == [Q]


def check_the_9_8_and_12_8_subdivisions_are_the_eighth() -> None:
    """D5/G4 -> C5/F4 on the second and third eighths of the first dotted beat, through E5. A
    halved dotted beat (3/16) would sample 3/16 and 3/8 and miss it."""
    notes: list[Note] = _voices([(74, E, S), (76, E + S, S), (72, Q, E)],
                                [(67, E, E), (65, Q, E)])
    for metre in ((9, 8), (12, 8)):
        assert _counts(notes, metre) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}, metre
        assert [f.onset for f in _kind(notes, metre)] == [Q], metre


# ---------------------------------------------------------------------------
# Reported by a sibling only: the class counts 1, the kind 0
# ---------------------------------------------------------------------------


def check_a_beat_grid_similar_octave_is_w4_s() -> None:
    """C5/C4 -> E5/E4 on beats 1-2 through a passing D5: W4 reports it; the beat member and the
    subdivision member arriving at beat 2 are ONE class member."""
    notes: list[Note] = _voices([(72, Fraction(0), 3 * S), (74, 3 * S, S), (76, Q, Q)],
                                [(60, Fraction(0), Q), (64, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 0, "w4": 1}
    assert [f.detail for f in _class(notes, (4, 4))] == [
        "octaves/unisons on consecutive beats (similar): C5/C4 -> E5/E4"], "the beat grid is named"


def check_a_beat_grid_contrary_octave_is_w4_s() -> None:
    """B4/B3 -> F#5/F#3 on beats 1-2, contrary: the partner, and W4 reports it."""
    notes: list[Note] = _voices([(71, Fraction(0), Q), (78, Q, Q)], [(59, Fraction(0), Q), (54, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 0, "w4": 1}


def check_an_adjacent_similar_fifth_is_d013_s() -> None:
    """D5/G4 -> C5/F4 on beats 1-2 with no vertical between: consecutive on D013's walk."""
    notes: list[Note] = _voices([(74, Fraction(0), Q), (72, Q, Q)], [(67, Fraction(0), Q), (65, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 1, "w4": 0}


def check_a_quarter_note_parallel_octave_is_one_d013_line_and_one_w4_line() -> None:
    """C5/C4 -> D5/D4 on beats 1-2: D013 reports it, W4 reports it, the kind does not -- and the
    class holds it once."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, Q, Q)], [(60, Fraction(0), Q), (62, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 1, "w4": 1}


# ---------------------------------------------------------------------------
# The event is the ARRIVAL: a sibling reporting it from another vertical, or a second grid point
# sampling it, is still one event (the partition's reject halves)
# ---------------------------------------------------------------------------


def check_an_arrival_d013_names_from_a_re_struck_note_is_d013_s() -> None:
    """Invention C_1000 bar 32's shape: E5/A3 on beat 1 -> D5/G3 on beat 2, the upper voice through A4
    and back to E5 while A3 is RE-STRUCK. D013 names E5/A3 -> D5/G3 from the re-struck vertical; the
    beat pair's own two verticals are not consecutive on its walk. A kind keyed on that adjacency
    reports the one arrival a second time (1, not 0)."""
    notes: list[Note] = _voices([(76, Fraction(0), S), (69, S, E), (76, 3 * S, S), (74, Q, Q)],
                                [(57, Fraction(0), 3 * S), (57, 3 * S, S), (55, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 1, "w4": 0}


def check_an_arrival_d013_names_from_an_off_grid_octave_leap_is_d013_s() -> None:
    """C5 over F3 on beat 1 -> D5/G3 on beat 2, the bass leaping F3 -> F2 on the fourth sixteenth,
    off both grids. D013 names C5/F2 -> D5/G3 into the same arrival the grids reach from C5/F3."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, Q, Q)],
                                [(53, Fraction(0), 3 * S), (41, 3 * S, S), (55, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 1, "w4": 0}
    assert [f.detail for f in _class(notes, (4, 4))] == [
        "fifths on consecutive beats (similar): C5/F3 -> D5/G3"], "the beat grid names the member"


def check_an_arrival_d013_names_is_d013_s_whichever_grid_pair_reaches_it() -> None:
    """The bass leaps F3 -> F2 ON the subdivision: the subdivision pair C5/F2 -> D5/G3 is D013's own
    pair, the beat pair C5/F3 -> D5/G3 is not. One arrival, one member, and D013 names it -- a rule
    that asked only the member's naming (beat) pair would report it (1, not 0)."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, Q, Q)],
                                [(53, Fraction(0), E), (41, E, E), (55, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 1, "w4": 0}


def check_an_arrival_held_from_a_subdivision_to_the_beat_is_one_member() -> None:
    """C5/F3 -> D5/G3 an eighth apart, through B4, and D5/G3 held to beat 2: the subdivision pair and
    the beat pair C5/F3 -> D5/G3 are one motion into one arrival. It is named once, at the
    subdivision where it is first sampled; a walk keyed on t2 alone reports it twice."""
    notes: list[Note] = _voices([(72, Fraction(0), S), (71, S, S), (74, E, 3 * E)],
                                [(53, Fraction(0), E), (55, E, 3 * E)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 1, "d013": 0, "w4": 0}
    assert [(f.onset, f.detail) for f in _kind(notes, (4, 4))] == [
        (E, "fifths on consecutive subdivisions (similar): C5/F3 -> D5/G3")]


def check_an_arrival_w4_names_at_the_next_beat_is_w4_s() -> None:
    """C5/C4 -> D5/D4 an eighth apart, through B4, and D5/D4 held to beat 2, where W4 names the beat
    pair C5/C4 -> D5/D4. The subdivision member is that same arrival: the kind stays silent (a rule
    keyed on W4's t2 reports it at the eighth, 1 not 0)."""
    notes: list[Note] = _voices([(72, Fraction(0), S), (71, S, S), (74, E, 3 * E)],
                                [(60, Fraction(0), E), (62, E, 3 * E)])
    assert _counts(notes, (4, 4)) == {"class": 1, "kind": 0, "d013": 0, "w4": 1}


# ---------------------------------------------------------------------------
# Never in the class
# ---------------------------------------------------------------------------


def check_an_oblique_octave_leap_over_a_held_note_is_not_in_the_class() -> None:
    """C5 held over C4 -> C3: W4's oblique octave, a pitch-class-static re-voicing."""
    notes: list[Note] = _voices([(72, Fraction(0), H)], [(60, Fraction(0), Q), (48, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 0, "w4": 1}


def check_a_held_perfect_is_not_in_the_class() -> None:
    notes: list[Note] = _voices([(72, Fraction(0), H)], [(65, Fraction(0), H)])
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 0, "w4": 0}


def check_contrary_fifths_are_not_in_the_class() -> None:
    """C5/F4 -> D5/G3: a fifth into a fifth, the upper voice up, the lower down."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, Q, Q)], [(65, Fraction(0), Q), (55, Q, Q)])
    assert is_metric_parallel_pair(a1=72, b1=65, a2=74, b2=55) is False
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 0, "w4": 0}


def check_a_pitch_class_static_similar_octave_drop_is_not_in_the_class() -> None:
    """C5/C4 -> C4/C3: both voices drop an octave -- D013 and W4 both report it; the class does not."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (60, Q, Q)], [(60, Fraction(0), Q), (48, Q, Q)])
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 1, "w4": 1}


def check_a_crossed_fifth_moving_one_pitch_class_is_not_in_the_class() -> None:
    """C4 under G4 (crossed) -> C3 over F2: D013 hears a fifth into a fifth by `abs`, but the upper
    voice only dropped an octave -- one pitch class moved."""
    notes: list[Note] = _voices([(60, Fraction(0), Q), (48, Q, Q)], [(67, Fraction(0), Q), (41, Q, Q)])
    assert is_metric_parallel_pair(a1=60, b1=67, a2=48, b2=41) is False
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 1, "w4": 0}


def check_an_off_phase_one_beat_octave_is_not_in_the_class() -> None:
    """C_1004 bar 8 / BWV 879 bar 7: C5/C4 on the second sixteenth of 3/8 -> B4/B3 one beat later,
    on the fourth -- off both grids' phase (a second-then-octave vertical sits on the beat between)."""
    notes: list[Note] = _voices(
        [(69, Fraction(0), S), (72, S, S), (74, 2 * S, S), (71, 3 * S, S), (67, 4 * S, S)],
        [(53, Fraction(0), S), (60, S, 2 * S), (59, 3 * S, S), (64, 4 * S, S)])
    assert _counts(notes, (3, 8)) == {"class": 0, "kind": 0, "d013": 0, "w4": 0}


def check_a_perfect_then_a_rest_then_a_perfect_is_not_in_the_class() -> None:
    """C5/C4 on beat 1, the upper voice silent on beat 2, D5/D4 on beat 3: the open points break
    both grids' chains. (D013's common-offset walk has no vertical at the rest, so its two
    offsets are consecutive and IT reports the pair -- the class is not needed there.)"""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, H, Q)], [(60, Fraction(0), H), (62, H, Q)])
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 1, "w4": 0}


def check_a_same_class_pair_two_grid_steps_apart_is_not_in_the_class() -> None:
    """C5/C4, A4/C4, D5/D4 on beats 1-2-3: the two octaves are two beats (four eighths) apart."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (69, Q, Q), (74, H, Q)],
                                [(60, Fraction(0), H), (62, H, Q)])
    assert _counts(notes, (4, 4)) == {"class": 0, "kind": 0, "d013": 0, "w4": 0}


# ---------------------------------------------------------------------------
# The authority's contract
# ---------------------------------------------------------------------------


def check_the_kind_is_a_subset_of_the_class() -> None:
    """One walk: every reported fault is a class member at the same arrival, voices and detail."""
    notes: list[Note] = _beat_fifths_3_8()
    klass: list[tuple[Fraction, tuple[int, ...], str]] = [
        (f.onset, f.voices, f.detail) for f in _class(notes, (3, 8))]
    assert [(f.onset, f.voices, f.detail) for f in _kind(notes, (3, 8))] == klass
    assert all(f.severity == "error" for f in _class(notes, (3, 8))), (
        "a seat counts raw faults; only check_piece tiers")


def check_the_record_carries_t1_the_grid_and_the_four_notes() -> None:
    """`metric_members`, the class's one home, returns the member as a record: the 3/8 beat fifths
    A5/D3 (beat 2, 1/8) -> F5/A#2 (beat 3, 1/4), unreported, its fault the kind's."""
    notes: list[Note] = _beat_fifths_3_8()
    members: list[MetricMember] = metric_members([n for n in notes if n.voice == 0],
                                                 [n for n in notes if n.voice == 1], metre=(3, 8), va=0, vb=1)
    assert [(m.t1, m.t2, m.grid, m.step, m.va, m.vb, m.a1.pitch, m.b1.pitch, m.a2.pitch, m.b2.pitch, m.reported)
            for m in members] == [(E, Q, "beat", E, 0, 1, 81, 50, 77, 46, False)]
    assert [metric_fault(m) for m in members] == _class(notes, (3, 8))


def check_a_reported_member_is_in_the_class_and_out_of_the_kind() -> None:
    """C5/C4 -> D5/D4 on beats 1-2: D013 already reports the arrival, so the one member is flagged
    `reported` -- the class (1) and the kind (0) differ by exactly that flag."""
    notes: list[Note] = _voices([(72, Fraction(0), Q), (74, Q, Q)], [(60, Fraction(0), Q), (62, Q, Q)])
    members: list[MetricMember] = metric_members([n for n in notes if n.voice == 0],
                                                 [n for n in notes if n.voice == 1], metre=(4, 4), va=0, vb=1)
    assert [m.reported for m in members] == [True]
    assert _counts(notes, (4, 4))["kind"] == 0


def check_a_member_off_its_grid_step_is_refused() -> None:
    """A record whose t2 - t1 is not its grid's step is no grid pair (MUST REJECT)."""
    a: Note = _n(72, Fraction(0), Q, 0)
    b: Note = _n(60, Fraction(0), Q, 1)
    with pytest.raises(AssertionError, match="not one beat"):
        MetricMember(t1=Fraction(0), t2=H, grid="beat", step=Q, va=0, vb=1, a1=a, b1=b, a2=a, b2=b,
                     reported=False)
    with pytest.raises(AssertionError, match="not beat or subdivision"):
        MetricMember(t1=Fraction(0), t2=Q, grid="bar", step=Q, va=0, vb=1, a1=a, b1=b, a2=a, b2=b,
                     reported=False)


def check_the_metre_is_required() -> None:
    notes: list[Note] = _beat_fifths_3_8()
    with pytest.raises(TypeError):
        find_pair_metric_parallels([n for n in notes if n.voice == 0],  # type: ignore[call-arg]
                                   [n for n in notes if n.voice == 1])


def check_an_empty_voice_has_no_member() -> None:
    upper: list[Note] = [_n(72, Fraction(0), Q, 0), _n(74, Q, Q, 0)]
    assert find_pair_metric_parallels(upper, [], metre=(4, 4)) == []
    assert find_pair_metric_parallels([], upper, metre=(4, 4)) == []


def check_a_note_with_no_duration_is_refused() -> None:
    upper: list[Note] = [_n(72, Fraction(0), Fraction(0), 0)]
    lower: list[Note] = [_n(60, Fraction(0), Q, 1)]
    with pytest.raises(AssertionError, match="no duration"):
        find_pair_metric_parallels(upper, lower, metre=(4, 4))


def check_three_voices_name_the_parallel_pair() -> None:
    """Voices 0 and 2 move in staggered subdivision octaves; voice 1 holds a third above voice 2."""
    notes: list[Note] = [_n(67, Fraction(0), S, 0), _n(65, S, 3 * S, 0),
                         _n(59, Fraction(0), Q, 1),
                         _n(55, Fraction(0), E, 2), _n(53, E, E, 2)]
    assert [(f.onset, f.voices) for f in _kind(notes, (4, 4))] == [(E, (0, 2))]


# ---------------------------------------------------------------------------
# The tier
# ---------------------------------------------------------------------------


def check_metric_parallels_is_a_warning_with_or_without_spans() -> None:
    notes: list[Note] = _beat_fifths_3_8()
    bare: list[PieceFault] = _kind(notes, (3, 8))
    cadence: list[PieceFault] = [f for f in _check_piece(
        notes=notes, metre=(3, 8), spans=[PieceSpan(name="cadence@1", start=Fraction(0), end=W)])
        if f.kind == METRIC_KIND]
    assert len(bare) == 1 and bare[0].severity == "warning"
    assert len(cadence) == 1 and cadence[0].severity == "warning", "never cadence-scoped"


def check_metric_parallels_is_tiered_and_enters_no_gate() -> None:
    assert METRIC_KIND in PIECE_FAULT_KINDS and METRIC_KIND in PIECE_WARNING_KINDS
    for gate in (PIECE_ERROR_KINDS, PIECE_CADENCE_SCOPED_KINDS, TWO_VOICE_HARD_ERROR_KINDS,
                 PAIR_GATE_HARD_KINDS, SUBJECT_CLASS_HARD_KINDS):
        assert METRIC_KIND not in gate, gate
