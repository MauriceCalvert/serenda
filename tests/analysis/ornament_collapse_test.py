"""The ornament collapse COLLAPSES (finding #0235) -- and the reject fixtures it must not.

Pure over a note stream, so these need no corpus: the DBs are main-checkout only and a
corpus-backed test skips in a worktree, which is exactly where the work is done.

Every shape here is a REAL one, read from `canonical.db` before the pass was written:
BWV 772's `72 71 72 71` at 1/24+1/48 resolving to 72, BWV 783's `69 68` mordent at 1/32,
BWV 778's `47 48` trill at 1/32, BWV 774's octave drum `57 45 57` at 1/8, BWV 783's
arpeggio `76 80 76 73` at 1/8. The rejects are not invented adversaries -- they are the
material the corpus actually holds beside the ornaments.
"""
from fractions import Fraction

from analysis.io.ornament_collapse import SignedNote, beat_length, collapse_stream
from common.constants import ORNAMENT_MORDENT, ORNAMENT_TRILL

_SIXTEENTH = Fraction(1, 16)
_COMMON = (4, 4)


def _stream(pairs: list[tuple[Fraction, int]], *,
            start: Fraction = Fraction(0)) -> list[SignedNote]:
    """`(duration, pitch)` pairs laid end to end from `start`."""
    out: list[SignedNote] = []
    onset: Fraction = start
    for duration, pitch in pairs:
        out.append(SignedNote(onset=onset, duration=duration, pitch=pitch))
        onset += duration
    return out


def check_bwv772_bite_collapses_to_its_main_note() -> None:
    """BWV 772 bar 1 beat 4: 72 71 72 71 at 1/24+1/48 becomes one signed 72."""
    notes = _stream([(Fraction(1, 24), 72), (Fraction(1, 48), 71),
                     (Fraction(1, 48), 72), (Fraction(1, 24), 71),
                     (Fraction(1, 8), 72)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert refusals == (), refusals
    assert len(out) == 2, [(str(n.duration), n.pitch, n.ornament) for n in out]
    assert out[0].pitch == 72 and out[0].ornament == ORNAMENT_MORDENT
    # 1/24 + 1/48 + 1/48 + 1/24 = 1/8 -- and 1/8 is a duration the engine can compose.
    assert out[0].duration == Fraction(1, 8)
    assert out[1] == notes[-1], "the structural note after the bite must pass through"


def check_sustained_trill_collapses_and_is_signed_a_trill() -> None:
    """BWV 778's `47 48` alternation: a whole beat of it is a trill, not a mordent."""
    notes = _stream([(Fraction(1, 32), 47 + (i % 2)) for i in range(16)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert refusals == ()
    assert len(out) == 1 and out[0].pitch == 47
    assert out[0].duration == Fraction(1, 2)
    assert out[0].ornament == ORNAMENT_TRILL


def check_beat_splits_trill_from_mordent_not_note_count() -> None:
    """The same four-note shape is a mordent in 4/4 and a trill where the beat is shorter.

    Falsifies "the sign is chosen by counting notes": the note count is identical in both.
    """
    notes = _stream([(Fraction(1, 48), 60), (Fraction(1, 48), 59),
                     (Fraction(1, 48), 60), (Fraction(1, 48), 59)])
    in_common, _ = collapse_stream(notes=notes, metre=(4, 4))
    in_fast, _ = collapse_stream(notes=notes, metre=(3, 16))
    assert in_common[0].duration == Fraction(1, 12)
    assert in_common[0].ornament == ORNAMENT_MORDENT   # 1/12 < a 4/4 beat of 1/4
    assert in_fast[0].ornament == ORNAMENT_TRILL       # 1/12 >= a 3/16 beat of 1/16


def check_compound_metre_beat_is_the_dotted_unit() -> None:
    """9/8's beat is the dotted crotchet, so `is_compound_metre` must decide it (#0234)."""
    assert beat_length(metre=(9, 8)) == Fraction(3, 8)
    assert beat_length(metre=(3, 8)) == Fraction(1, 8), "simple triple 3/8 is NOT compound"
    assert beat_length(metre=(4, 4)) == Fraction(1, 4)


# ---------------------------------------------------------------- reject fixtures (E007)

def check_rejects_on_grid_thematic_alternation() -> None:
    """A stepwise alternation written ON the grid is theme, not ornament: it must survive.

    BWV 772's own subject is a stepwise turn, so a detector keyed on contour alone would
    eat the very material the miner exists to capture.
    """
    notes = _stream([(_SIXTEENTH, 60 + (i % 2)) for i in range(16)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert out == notes, "an on-grid alternation was collapsed; it is thematic material"
    assert refusals == ()


def check_rejects_bwv774_octave_drum() -> None:
    """BWV 774 bars 6-10: `57 45 57` in quavers. On-grid and an octave wide -- not an ornament."""
    notes = _stream([(Fraction(1, 8), p) for p in (57, 45, 57) * 4])
    out, refusals = collapse_stream(notes=notes, metre=(3, 8))
    assert out == notes and refusals == ()


def check_rejects_bwv783_arpeggio_figure() -> None:
    """BWV 783 bars 13-14: `76 80 76 73` in quavers, five times. Figuration, not decoration."""
    notes = _stream([(Fraction(1, 8), p) for p in (76, 80, 76, 73) * 5])
    out, refusals = collapse_stream(notes=notes, metre=(12, 8))
    assert out == notes and refusals == ()


def check_rejects_transposed_repetition() -> None:
    """A cell repeating at rising transposition levels is a sequence, never one ornament."""
    notes = _stream([(_SIXTEENTH, p)
                     for step in (0, 2, 4) for p in (60 + step, 62 + step)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert out == notes and refusals == ()


def check_refuses_a_sub_floor_run_that_leaps_away() -> None:
    """Sub-floor but NOT a decoration: served as a refusal, never collapsed to a guess.

    Matched on the CONTRACT -- notes untouched, one refusal, the pitches named -- not on one
    guard's wording. A rising arpeggio has no two-pitch alternation at all, so it is refused
    for that reason rather than for reach; both are refusals, and which fires first is not
    the promise this pass makes.
    """
    notes = _stream([(Fraction(1, 32), p) for p in (60, 67, 72, 76)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert out == notes, "a leaping sub-floor run must pass through uncollapsed"
    assert len(refusals) == 1 and "Left uncollapsed" in refusals[0]
    assert "[60, 67, 72, 76]" in refusals[0], refusals[0]


# ---------------------------------------------------------------------------
# COMPOUND ornaments (#0237): an approach figure running into an alternation.
# Every group below was read from canonical.db, where the pass REFUSED it.
# ---------------------------------------------------------------------------


def _compound(pitches: tuple[int, ...]) -> list[SignedNote]:
    return _stream([(Fraction(1, 32), p) for p in pitches])


def check_an_approach_into_a_trill_signs_the_note_the_alternation_is_on() -> None:
    """BWV 783 actuator 6633: one approach note into a 71/73 alternation. The sign belongs
    on 71 -- the note the alternation is ON -- and not on the 69 the group begins with,
    which is exactly why anchoring on the first pitch refused this shape."""
    notes = _compound((69, 71, 73, 71, 73, 71, 73))
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert refusals == (), refusals
    assert len(out) == 1 and out[0].pitch == 71, out
    assert out[0].onset == Fraction(0), "the sign must span the approach it subsumes"
    assert out[0].duration == Fraction(7, 32)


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


def check_round_trip_preserves_the_structural_pitch_and_span() -> None:
    """Criterion 5, stated honestly: pitch/onset/span round-trip, the written notes do NOT.

    `output.ornament_realise` re-expands a sign into strict 1/32s from the UPPER auxiliary,
    while the corpus wrote 1/24+1/48 from the MAIN note. A sign does not record how many
    alternations the player made, so a note-for-note round trip is impossible BY
    CONSTRUCTION, not by an omission here. What survives is what the engine reasons over.
    """
    notes = _stream([(Fraction(1, 24), 72), (Fraction(1, 48), 71),
                     (Fraction(1, 48), 72), (Fraction(1, 24), 71)])
    out, _ = collapse_stream(notes=notes, metre=_COMMON)
    assert len(out) == 1
    assert out[0].pitch == notes[0].pitch
    assert out[0].onset == notes[0].onset
    assert out[0].duration == sum((n.duration for n in notes), Fraction(0))
