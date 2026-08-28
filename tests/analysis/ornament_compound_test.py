"""COMPOUND ornaments: an approach figure running into an alternation (#0237).

Split from `ornament_collapse_test` at the M008 cap (precedent #0210). That module owns the
SIMPLE ornaments -- where the whole group alternates, so the sign sits on its first note --
and the trill/mordent choice. This one owns the case that anchor could not name: an approach
figure (a slide, an Anschlag) running INTO the alternation, whose main note is one the group
ARRIVES at.

Every group's SHAPE was read from `canonical.db`, where the pass REFUSED it before this rule.
The stream builder is restated rather than shared: four lines, and each battery stays
readable without an import hop.

The corpus wrote these groups in demisemiquavers (1/32), but 1/32 became a COMPOSABLE value
on 2026-08-03 (ef95fa76), so it is no longer an ornament grain: the ornament classifier is
membership in `VALID_DURATIONS`, not a magnitude. The fixtures therefore use a genuinely
uncomposable grain (1/48) to exercise the compound-ornament LOGIC (#0237); the shapes are the
corpus's, the grain is the finer one at which they are still an ornament.
"""
from fractions import Fraction

from analysis.io.ornament_collapse import SignedNote, collapse_stream

_COMMON = (4, 4)
_SUB_FLOOR = Fraction(1, 48)   # off the composed grid, so an ornament grain (not 1/32, now score)


def _compound(pitches: tuple[int, ...]) -> list[SignedNote]:
    """A sub-floor run of `pitches` laid end to end -- how every measured ornament is written."""
    out: list[SignedNote] = []
    onset: Fraction = Fraction(0)
    for pitch in pitches:
        out.append(SignedNote(onset=onset, duration=_SUB_FLOOR, pitch=pitch))
        onset += _SUB_FLOOR
    return out


def check_an_approach_into_a_trill_signs_the_note_the_alternation_is_on() -> None:
    """BWV 783 actuator 6633: one approach note into a 71/73 alternation. The sign belongs
    on 71 -- the note the alternation is ON -- and not on the 69 the group begins with,
    which is exactly why anchoring on the first pitch refused this shape."""
    notes = _compound((69, 71, 73, 71, 73, 71, 73))
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert refusals == (), refusals
    assert len(out) == 1 and out[0].pitch == 71, out
    assert out[0].onset == Fraction(0), "the sign must span the approach it subsumes"
    assert out[0].duration == 7 * _SUB_FLOOR   # 7 notes end to end


def check_a_two_note_approach_is_subsumed_too() -> None:
    """BWV 774 actuator 6615: `73 71 69` into a 71/73 alternation."""
    notes = _compound((73, 71, 69, 71, 73, 71, 73, 71, 73))
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert refusals == () and len(out) == 1 and out[0].pitch == 71, (out, refusals)


def check_the_other_two_measured_compounds_resolve() -> None:
    """BWV 780 (`72` into 74/75) and BWV 786 (`74` into 76/77). Both name the LOWER of the
    alternating pair, which is the written note of a trill."""
    for pitches, main in (((72, 74, 75, 74, 75, 74, 75, 74), 74),
                          ((74, 76, 77, 76, 77), 76)):
        out, refusals = collapse_stream(notes=_compound(pitches), metre=_COMMON)
        assert refusals == () and len(out) == 1 and out[0].pitch == main, (pitches, out)


def check_a_simple_ornament_still_signs_its_first_note() -> None:
    """The generalisation must not move the cases that already worked: where the WHOLE run
    alternates, the alternation starts at note 1 and the old answer stands."""
    out, refusals = collapse_stream(notes=_compound((72, 71, 72, 71)), metre=_COMMON)
    assert refusals == () and out[0].pitch == 72, out


def check_a_sub_floor_arpeggio_is_still_spared() -> None:
    """THE REJECT FIXTURE this finding demands. Widening the reach to a third would have
    swallowed BWV 783's `76 80 76 73` figure; keying on the ALTERNATION instead leaves it
    untouched, because it has no two-pitch suffix at all."""
    notes = _compound((76, 80, 76, 73) * 3)
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert out == notes, "an arpeggio must survive the compound-ornament rule"
    assert len(refusals) == 1


def check_a_three_note_turn_is_refused_not_guessed() -> None:
    """`76 74 73` and `72 71 69`, both refused in the live corpus. Two notes do not make an
    alternation, and a rule that accepted them would name a shape it cannot see."""
    for pitches in ((76, 74, 73), (72, 71, 69)):
        out, refusals = collapse_stream(notes=_compound(pitches), metre=_COMMON)
        assert out == _compound(pitches), pitches
        assert len(refusals) == 1 and "do not decorate it" in refusals[0]


def check_one_cycle_is_not_an_alternation() -> None:
    """Two full cycles are required of the ALTERNATION path. The approach here puts the
    first pitch out of reach, so the run reaches that path; its `60 62 60` tail is a single
    cycle -- a turn or a passing step -- and accepting it would let any sub-floor wiggle
    name a note it does not decorate."""
    out, refusals = collapse_stream(notes=_compound((64, 60, 62, 60)), metre=_COMMON)
    assert len(out) == 4 and len(refusals) == 1, (out, refusals)


def check_the_first_pitch_anchor_still_wins_where_it_works() -> None:
    """`60 62 60` on its own is within reach of its first note, so it collapses exactly as
    before -- the alternation path is never consulted. This is the additivity guarantee:
    nothing this pass used to collapse can change its answer."""
    out, refusals = collapse_stream(notes=_compound((60, 62, 60)), metre=_COMMON)
    assert refusals == () and len(out) == 1 and out[0].pitch == 60, (out, refusals)


def check_an_approach_that_leaps_out_of_reach_is_still_refused() -> None:
    """The reach test moved to the MAIN note; it did not go away. An approach a fourth below
    the note the alternation is on is not decorating it."""
    out, refusals = collapse_stream(
        notes=_compound((64, 71, 73, 71, 73)), metre=_COMMON)
    assert len(out) == 5, "a distant approach must pass through uncollapsed"
    assert len(refusals) == 1 and "do not decorate it" in refusals[0]
