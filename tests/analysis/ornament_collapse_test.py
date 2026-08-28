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
    """BWV 778's `47 48` alternation: a whole beat of it is a trill, not a mordent. Written
    in 1/32 in the corpus, but 1/32 is now a composable value (ef95fa76), so a sustained
    trill is an ornament only at a finer grain -- 24 x 1/48 spans the same half-note beat."""
    notes = _stream([(Fraction(1, 48), 47 + (i % 2)) for i in range(24)])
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
    notes = _stream([(Fraction(1, 48), p) for p in (60, 67, 72, 76)])
    out, refusals = collapse_stream(notes=notes, metre=_COMMON)
    assert out == notes, "a leaping sub-floor run must pass through uncollapsed"
    assert len(refusals) == 1 and "Left uncollapsed" in refusals[0]
    assert "[60, 67, 72, 76]" in refusals[0], refusals[0]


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
