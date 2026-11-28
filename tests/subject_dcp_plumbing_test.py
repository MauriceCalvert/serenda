"""Stage B sweep-plumbing fixtures: the per-bar CS motion floor, the layered brief's opening
degree, and the stretto strong-beat model now shared with theory.metre.
"""
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_statement_gate import cs_meets_onsets_per_bar


# --- step 3: the CS rhythmic-motion floor is PER BAR, not a total ----------------------

def check_cs_motion_floor_is_per_bar_not_total() -> None:
    """A 2-bar CS with a whole-note drone in bar 1 and four quarters in bar 2 totals five
    onsets -- past the old `>= 2 * bars` total floor -- but bar 1 has one onset, so the per-bar
    floor refuses it. A CS with two onsets in every bar is admitted."""
    h, q, w = Fraction(1, 2), Fraction(1, 4), Fraction(1)
    front_loaded: list[Fraction] = [w, q, q, q, q]   # bar1: {0}=1, bar2: {1,5/4,3/2,7/4}=4
    assert not cs_meets_onsets_per_bar(durations=front_loaded, metre=(4, 4), bars=2, close_onset=Fraction(7, 4))
    even: list[Fraction] = [h, h, h, h]              # two onsets per bar
    assert cs_meets_onsets_per_bar(durations=even, metre=(4, 4), bars=2, close_onset=Fraction(7, 4))
    # a single-bar drone (one whole note) is refused; the floor still catches the classic drone.
    assert not cs_meets_onsets_per_bar(durations=[w], metre=(4, 4), bars=1, close_onset=Fraction(3, 4))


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

    def _spy(*, brief, restrike_max, develop_phrasing: bool, **kwargs: object) -> list:
        captured["opening_degree"] = brief.opening_degree
        captured["restrike_max"] = restrike_max
        captured["develop_phrasing"] = develop_phrasing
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
        distances=(7, 7), limit=8, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
        develop_phrasing=True)
    assert captured["develop_phrasing"] is True
    assert captured["opening_degree"] == 5, "a V-opening survivor layers with opening_degree 5"
    assert captured["restrike_max"] == LIBRARY_LINE_RESTRIKE_MAX, "the layered solve lost the sweep's cap"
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
    lead, lead_pl = [1, 1, 1, 1], [0, 0, 0, 0]
    on_downbeat = evaluate_stretto_offset(
        lead, lead_pl, [q] * 4, [1, 1, 5, 3], [0, 0, 4, 2], [q] * 4, off, m, "C")
    assert on_downbeat.dissonance_cost == 1, "a struck fourth on the bar-2 downbeat is COSTED, not counted consonant"
    # The SAME fourth on either weak beat of the triple bar counts as consonant: the metre decides.
    for ans, ans_pl, beat in (
            ([5, 1, 1, 3], [0, 3, 3, 5], 2), ([1, 5, 1, 3], [0, 4, 7, 9], 3)):
        weak = evaluate_stretto_offset(
            lead, lead_pl, [q] * 4, ans, ans_pl, [q] * 4, off, m, "C")
        assert weak.viable, f"the same fourth on beat {beat} of 3/4 is tolerated"
        assert weak.quality > on_downbeat.quality, f"the fourth on beat {beat} is weak, so it costs nothing"


# --- #0519: the contour reaches the gate, and only the DIRECTION gate can move ---------

def check_every_consonance_set_is_closed_under_interval_inversion() -> None:
    """The gate's classification must not depend on which voice the seat puts on top.

    A stretto does not fix the lower voice, and the realised interval is `abs(a - b)`, so
    displacing either voice by an octave maps a class `c` to `12 - c`. Every set the verdict
    reads is therefore required to be closed under that map -- which is what makes the
    consonance half of the gate invariant to the register seat, and leaves the melodic
    direction (which #0519 fixed) as the only thing the seat could corrupt. Falsifiable:
    adding the perfect fourth (5) to the strong-beat set without its inversion (7), or
    dropping either, fails here."""
    from subject_generator.subject_checker_voices import INVERTIBLE_CONSONANCE_ST
    from subject_generator.subject_checker_suspension import (
        LOWER_SUSPENSION_ST,
        UPPER_SUSPENSION_ST,
    )
    from common.constants import PIECE_RUB_SEMITONE_CLASSES
    from subject_generator.subject_dcp_stretto import WEAK_CONSONANCE_ST, _TRITONE_ST
    for name, classes in (
        ("INVERTIBLE_CONSONANCE_ST", INVERTIBLE_CONSONANCE_ST),
        ("WEAK_CONSONANCE_ST", WEAK_CONSONANCE_ST),
        ("PIECE_RUB_SEMITONE_CLASSES", PIECE_RUB_SEMITONE_CLASSES),
        ("tritone", frozenset({_TRITONE_ST})),
        ("the suspension pair", UPPER_SUSPENSION_ST | LOWER_SUSPENSION_ST),
    ):
        missing = {c for c in classes if (12 - c) % 12 not in classes}
        assert not missing, f"{name} is not closed under c -> 12 - c; {sorted(missing)} unpaired"
    # #0511 correction 3: the two halves must be each other's INVERSION, not merely a closed
    # union -- the 7-6 (upper) and the 2-3 (lower) are one figure seen from either side.
    # Falsifiable: admitting the 9-8 (class 2 with the UPPER voice suspended) by adding 2 to
    # UPPER_SUSPENSION_ST, or the perfect fourth by adding 5 there, fails here.
    assert LOWER_SUSPENSION_ST == {(12 - c) % 12 for c in UPPER_SUSPENSION_ST}, (
        f"{sorted(LOWER_SUSPENSION_ST)} is not the inversion of "
        f"{sorted(UPPER_SUSPENSION_ST)}; a certificate would be false in half the "
        f"arrangements it covers"
    )
    assert not (UPPER_SUSPENSION_ST | LOWER_SUSPENSION_ST) & INVERTIBLE_CONSONANCE_ST, (
        "a consonance cannot be the dissonance a suspension sounds"
    )


def check_realised_direction_is_the_composed_direction() -> None:
    """The quantity `detect_parallel_faults` consumes is the composed contour's direction.

    `compute_interval_sequence` derives dir_a / dir_b from consecutive MIDI. The old realiser
    folded a line back into a 14-semitone window, so a composed step DOWN out of that window
    arrived as a leap UP and the parallel test read the wrong direction (#0519). A plain
    descending scale must now report dir = -1 at every point after the first."""
    from fractions import Fraction as F
    from subject_generator.subject_checker_voices import (
        CHECKER_CS_REGISTER, CHECKER_LEAD_REGISTER, build_voice_events,
        compute_interval_sequence, find_common_offsets,
    )
    degrees, levels = [5, 4, 3, 2, 1, 7, 6, 5], [0, -1, -2, -3, -4, -5, -6, -7]
    durations = [F(1, 8)] * 8
    lead = build_voice_events(
        degrees=degrees, pitch_levels=levels, durations=durations, onset_offset=F(0),
        key="Am", reference_reg=CHECKER_LEAD_REGISTER)
    low = build_voice_events(
        degrees=degrees, pitch_levels=levels, durations=durations, onset_offset=F(0),
        key="Am", reference_reg=CHECKER_CS_REGISTER)
    points = compute_interval_sequence(
        events_a=lead, events_b=low,
        common_offsets=find_common_offsets(events_a=lead, events_b=low))
    assert len(points) == 8, points
    assert all(p.dir_a == -1 and p.dir_b == -1 for p in points[1:]), (
        [(p.dir_a, p.dir_b) for p in points]
    )


def check_a_scale_strettoed_against_itself_is_refused_as_lockstep() -> None:
    """#0509 end to end: a scalar subject delayed by a whole number of its own note values
    cannot do anything but move in lockstep -- at check point k the follower sounds note k
    and the leader note k+n of the same run, so the diatonic interval is n steps throughout.
    It is arithmetic, not luck, and the certifier must refuse the offset.

    Note the semitone class does NOT give it away: a two-octave-plus-a-second chain
    alternates 25 and 26 semitones, classes 1 and 2, so `detect_parallel_faults` (which
    keys on the PERFECT classes) sees nothing at all."""
    from fractions import Fraction as F
    from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
    degrees, levels = [1, 2, 3, 4, 5, 6, 7, 1], [0, 1, 2, 3, 4, 5, 6, 7]
    durations = [F(1, 8)] * 8
    r = evaluate_stretto_offset(
        leader_degrees=degrees, leader_pitch_levels=levels, leader_durations=durations,
        follower_degrees=degrees, follower_pitch_levels=levels, follower_durations=durations,
        offset=F(1, 8), metre=(4, 4), key="C")
    assert not r.viable, (
        "a scale strettoed against itself one note value later is doubling, not counterpoint"
    )


# --- #0511: the strong-beat gate admits a prepared SUSPENSION, and only that ------------

def _sus(events: list, positions: list[int]):
    """One hand-built line in the pair of readings `admits_suspension` takes."""
    from subject_generator.subject_checker_suspension import SuspensionVoice
    return SuspensionVoice(events=events, positions=positions)


def _ev(onset, end, degree: int, midi: int):
    """One sounding event. Fractions in, so the fixtures read as the music they are."""
    from common.domain import VoiceEvent
    return VoiceEvent(onset=onset, end=end, degree=degree, midi=midi)


def check_the_gate_admits_a_prepared_seven_six_and_its_inversion_only() -> None:
    """#0511: the ONE figure the strong-beat gate admits is a prepared suspension -- the 7-6
    held by the upper voice, and its inversion the 2-3 held by the lower. Every neighbouring
    shape must still be refused, and each refusal below is one of the adversarial review's
    three corrections made falsifiable.

    The upper line holds C5 (diatonic position 35) across the check point at 1/4 and resolves
    to B4 (34); the lower strikes D3 there, a compound minor seventh below -- class 10. It was
    prepared: at the upper voice's own attack the lower sounded C3, an octave below it."""
    from fractions import Fraction as F
    from subject_generator.subject_checker_suspension import admits_suspension
    held = _sus([_ev(F(0), F(1, 2), 1, 72), _ev(F(1, 2), F(1), 7, 71)], [35, 34])
    struck = _sus([_ev(F(0), F(1, 4), 1, 48), _ev(F(1, 4), F(1, 2), 2, 50)], [21, 22])
    assert admits_suspension(
        leader=held, follower=struck, onset=F(1, 4), interval_st=10, resolve_by=F(1)), (
        "a prepared 7-6 held by the upper voice IS the figure the ruling admits")
    # the same figure seen from the other side: the LOWER voice holds D3 and resolves to C3
    # under an upper voice that strikes a major second above it -- class 2, the 2-3.
    low_held = _sus([_ev(F(0), F(1, 2), 2, 50), _ev(F(1, 2), F(1), 1, 48)], [22, 21])
    high_struck = _sus([_ev(F(0), F(1, 4), 1, 62), _ev(F(1, 4), F(1, 2), 2, 52)], [29, 23])
    assert admits_suspension(
        leader=high_struck, follower=low_held, onset=F(1, 4), interval_st=2, resolve_by=F(1)), (
        "the 2-3 is the 7-6 inverted, and is admitted with it")

    # REFUSED 1 -- correction 1: a bare perfect fifth or fourth is not a suspendable
    # dissonance however the voices move. INVERTIBLE_CONSONANCE_ST excludes 5 and 7 for
    # INVERTIBILITY, not for dissonance, and an admission hung on the whole strong-beat gate
    # would send them into the weak branch that counts them CONSONANT.
    for midi, klass in ((53, 7), (55, 5)):
        perfect = _sus([_ev(F(0), F(1, 4), 1, 48), _ev(F(1, 4), F(1, 2), 4, midi)], [21, 24])
        assert not admits_suspension(
            leader=held, follower=perfect, onset=F(1, 4), interval_st=klass, resolve_by=F(1)), (
            f"class {klass} is a perfect interval, not a suspension, however it is held")

    # REFUSED 2 -- correction 3: the wrong voice holds it. Class 1/2 asks the LOWER voice and
    # class 10/11 the UPPER; the other arrangement is the 9-8 and the 7-8, which abandon the
    # dissonance instead of resolving it.
    ninth = _sus([_ev(F(0), F(1, 4), 1, 48), _ev(F(1, 4), F(1, 2), 7, 59)], [21, 27])
    assert not admits_suspension(
        leader=held, follower=ninth, onset=F(1, 4), interval_st=1, resolve_by=F(1)), (
        "a 9-8 is the upper voice holding class 1/2; that face is NOT admitted")
    assert not admits_suspension(
        leader=_sus([_ev(F(0), F(1, 4), 1, 72), _ev(F(1, 4), F(1, 2), 1, 72)], [35, 35]),
        follower=low_held, onset=F(1, 4), interval_st=10, resolve_by=F(1)), (
        "a seventh the LOWER voice abandons downward resolves nothing")

    # REFUSED 3 -- correction 4: the held note was itself a dissonance when it was struck, so
    # nothing prepared it. Same sustain, same downward step, no preparation.
    unprepared = _sus([_ev(F(0), F(1, 4), 2, 50), _ev(F(1, 4), F(1, 2), 2, 50)], [22, 22])
    assert not admits_suspension(
        leader=held, follower=unprepared, onset=F(1, 4), interval_st=10, resolve_by=F(1)), (
        "a dissonance struck as a dissonance is an appoggiatura, not a suspension")

    # REFUSED 4 -- the ruling's own boundary: a SUSTAIN that resolves anywhere but one
    # diatonic step DOWN, and a note with no successor to resolve to.
    for positions, why in (
        ([35, 36], "a step UP is not a resolution"),
        ([35, 33], "a leap down is not a resolution"),
    ):
        assert not admits_suspension(
            leader=_sus([_ev(F(0), F(1, 2), 1, 72), _ev(F(1, 2), F(1), 2, 74)], positions),
            follower=struck, onset=F(1, 4), interval_st=10, resolve_by=F(1)), why
    assert not admits_suspension(
        leader=_sus([_ev(F(0), F(1), 1, 72)], [35]),
        follower=struck, onset=F(1, 4), interval_st=10, resolve_by=F(1)), (
        "the line's last note has no contiguous successor to resolve to")
    # and a note STRUCK at the check point is an appoggiatura, whatever it resolves to.
    assert not admits_suspension(
        leader=_sus([_ev(F(0), F(1, 4), 1, 72), _ev(F(1, 4), F(1, 2), 1, 72),
                     _ev(F(1, 2), F(1), 7, 71)], [35, 35, 34]),
        follower=struck, onset=F(1, 4), interval_st=10, resolve_by=F(1)), (
        "a fresh strike is not a sustain, so it is not a suspension")

    # REFUSED 5 -- W7: the resolution comes too LATE. The same prepared 7-6, but the next
    # strong beat falls where the upper voice only then steps down: a dissonance held until
    # the next accent is not a suspension (Bach: 0 of 53 two-voice suspensions).
    assert not admits_suspension(
        leader=held, follower=struck, onset=F(1, 4), interval_st=10, resolve_by=F(1, 2)), (
        "a resolution struck AT the next strong beat is late; the figure must resolve before it")


def check_a_suspension_makes_the_offset_viable_end_to_end() -> None:
    """#0511 through `evaluate_stretto_offset`: the same 7-6, composed.

    The leader sounds C5 as a half note from beat 2 into beat 3 and resolves to B4; the
    follower enters a quarter later on C3 (the octave that PREPARES the C) and strikes D3 on
    beat 3 -- the strong beat. On master that compound seventh rejected the whole offset; it
    is now costed on the weak branch, and quality 2/3 clears the 3/5 floor.

    Each falsifier below removes exactly one of the figure's three conditions and the offset
    must go back to being refused."""
    from fractions import Fraction as F
    from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
    q, h = F(1, 4), F(1, 2)

    def run(ld, lp, ldur, fd, fp):
        return evaluate_stretto_offset(
            leader_degrees=ld, leader_pitch_levels=lp, leader_durations=ldur,
            follower_degrees=fd, follower_pitch_levels=fp, follower_durations=[q, q, q],
            offset=q, metre=(4, 4), key="C")

    held = run([1, 1, 7], [0, 0, -1], [q, h, q], [1, 2, 5], [0, 1, 4])
    assert held.viable, "a prepared 7-6 on the strong beat no longer rejects the offset"
    assert held.quality == F(2, 3), (
        f"the suspension is COSTED, not counted consonant; got {held.quality}")
    assert not run([1, 1, 1, 7], [0, 0, 0, -1], [q, q, q, q], [1, 2, 5], [0, 1, 4]).viable, (
        "struck on the beat instead of held over: no sustain, no suspension")
    assert not run([1, 1, 2], [0, 0, 1], [q, h, q], [1, 2, 5], [0, 1, 4]).viable, (
        "resolving UP by step is not a resolution")
    fifth = run([1, 1, 7], [0, 0, -1], [q, h, q], [1, 4, 5], [0, 3, 4])
    assert fifth.viable and fifth.dissonance_cost == 1 and fifth.consonant_count == 2, (
        f"a bare perfect fifth on the strong beat is COSTED (a point with no consonance), not rejected: {fifth}")
    assert not run([1, 1, 7], [0, 0, -1], [q, h, q], [2, 2, 5], [0, 0, 3]).viable, (
        "the held C is a seventh at its own attack too, so nothing prepared it")


def check_a_note_struck_at_the_point_is_no_suspension_even_when_it_is_consonant() -> None:
    """`_is_suspension`'s own contract, isolated: the SUSTAIN is a condition in its own right.

    Through `admits_suspension` this clause cannot be seen -- a note struck AT the check point
    is by construction dissonant at its own attack (its attack interval IS the check point's),
    so the preparation test refuses it anyway and mutating the sustain guard away changes
    nothing observable. Here the helper is called directly with a partner that is an octave
    below throughout, so the struck note IS consonant at its attack and only the sustain guard
    can refuse it. Held over instead, the same note is a suspension."""
    from fractions import Fraction as F
    from subject_generator.subject_checker_suspension import _is_suspension
    partner = _sus([_ev(F(0), F(1), 1, 48)], [21])
    struck = _sus([_ev(F(0), F(1, 4), 1, 72), _ev(F(1, 4), F(1, 2), 1, 72),
                   _ev(F(1, 2), F(1), 7, 71)], [35, 35, 34])
    assert not _is_suspension(voice=struck, other=partner, onset=F(1, 4), resolve_by=F(1)), (
        "a note attacked AT the point is an appoggiatura however consonant its attack was")
    held = _sus([_ev(F(0), F(1, 2), 1, 72), _ev(F(1, 2), F(1), 7, 71)], [35, 34])
    assert _is_suspension(voice=held, other=partner, onset=F(1, 4), resolve_by=F(1)), (
        "held over from a consonance and resolving down a step, it is the figure")


def check_a_strong_beat_tritone_still_rejects_but_a_perfect_fourth_or_fifth_is_costed() -> None:
    """MUST-REJECT: a tritone (and any other strong-beat dissonance) on an accent rejects the offset. A perfect
    fourth or fifth there is only costed: no consonant point, one unit of cost."""
    from subject_generator.subject_dcp_stretto_points import _check_verdict
    assert _check_verdict(is_strong=True, interval_st=6, suspended=False) == (True, 0, 0)
    assert _check_verdict(is_strong=True, interval_st=1, suspended=False) == (True, 0, 0)
    assert _check_verdict(is_strong=True, interval_st=7, suspended=False) == (False, 0, 1)
    assert _check_verdict(is_strong=True, interval_st=5, suspended=False) == (False, 0, 1)
    assert _check_verdict(is_strong=True, interval_st=4, suspended=False) == (False, 1, 0)


def check_a_stretto_judges_the_accent_neither_voice_strikes() -> None:
    """W7: the check points are ATTACK onsets, so a vertical both voices HOLD across a strong
    beat was never judged. MUST-REJECT: both lines strike on beat 2 and hold through beat 3 on a
    seventh (C5 over D4) that nothing prepared. The same hold on a sixth (C5 over E4) passes, and
    so does an offset with no unstruck accent at all."""
    from fractions import Fraction as F
    from subject_generator.subject_dcp_stretto_points import held_accent_rejects

    def line(first_midi: int, held_midi: int) -> object:
        return _sus([_ev(F(0), F(1, 4), 1, first_midi), _ev(F(1, 4), F(3, 4), 2, held_midi),
                     _ev(F(3, 4), F(1), 1, first_midi)], [0, 1, 0])

    upper = line(74, 72)
    assert held_accent_rejects(leader=upper, follower=line(60, 62), metre=(4, 4)), (
        "a seventh held by both voices across beat 3 is an unjudged strong-beat dissonance")
    assert not held_accent_rejects(leader=upper, follower=line(60, 64), metre=(4, 4)), (
        "a sixth held across beat 3 is an invertible consonance")
    struck = _sus([_ev(F(k, 4), F(k + 1, 4), 1, 60) for k in range(4)], [0, 0, 0, 0])
    assert not held_accent_rejects(leader=upper, follower=struck, metre=(4, 4)), (
        "beat 3 is struck by the follower, so the attack-point gate owns it")


def check_a_bar_filled_by_the_close_is_not_judged_by_the_motion_floor() -> None:
    """THE CLOSE (2026-09-30): a subject whose last note fills bar 2 leaves its countersubject one note there, held
    with it by construction; the floor does not judge that bar. The same line against a subject whose last note
    starts inside bar 2 leaves bar 2 judged, and one onset there is refused (the falsifier)."""
    q = Fraction(1, 4)
    line = [q, q, q, q, Fraction(1)]
    assert cs_meets_onsets_per_bar(durations=line, metre=(4, 4), bars=2, close_onset=Fraction(1))
    assert not cs_meets_onsets_per_bar(durations=line, metre=(4, 4), bars=2, close_onset=Fraction(3, 2))
