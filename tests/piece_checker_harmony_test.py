"""The notes against the PLANNED chord (operator ruling 2026-08-07).

Four per unit (E004) and a reject fixture per rule (E007). The negative-musical
fixtures are the real defect the ruling came from: a two-note oscillation over a
triad, and a tonic bar whose bass sits on the third.
"""

from fractions import Fraction

# Imported as a MODULE, never `from ... import check_chord_stated`: pytest.ini
# collects `check_*` functions, so importing a checker by name makes pytest try to
# run the production function as a test and fail on its keyword-only arguments.
from checker import piece_checker_harmony as harmony
from common.domain import Note
from common.testing.dto_builders import a_grid, a_note, a_slot

_f = Fraction

# The fixtures are one whole-note bar each, so the report reads in 4/4 bars.
_METRE: tuple[int, int] = (4, 4)

# C major and its seventh, as pitch classes.
_C_MAJ: frozenset[int] = frozenset({0, 4, 7})
_C_MAJ7: frozenset[int] = frozenset({0, 4, 7, 11})
_A_HALFDIM: frozenset[int] = frozenset({9, 0, 3, 7})   # A C Eb G


def _bar(*pitches: int, voice: int = 0) -> list[Note]:
    """One whole-note bar of even notes on `voice`, tiling it."""
    step = _f(1, len(pitches))
    return [a_note(pitch=p, onset=step * i, duration=step, voice=voice)
            for i, p in enumerate(pitches)]


# --- the chord must be STATED ---------------------------------------------


def check_a_fully_stated_triad_passes() -> None:
    """POSITIVE TECHNICAL: every planned tone sounds, so nothing is reported."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(60, 64, 67, 64)                      # C E G E
    assert harmony.check_chord_stated(notes=notes, grid=grid, metre=_METRE) == []


def check_a_missing_seventh_is_reported_by_name() -> None:
    """NEGATIVE TECHNICAL: the fault names the pitch class that never sounded.
    This is #0291 made falsifiable -- a drawn seventh that never reaches the
    page was previously found only by hand-diffing bytes."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ7, root_pc=0),))
    faults = harmony.check_chord_stated(
        notes=_bar(60, 64, 67, 64), grid=grid, metre=_METRE)
    assert len(faults) == 1
    assert faults[0].kind == "chord_not_stated"
    # By NAME, not by pitch class: the operator reads B, never 11.
    assert "but B never sounds" in faults[0].detail, faults[0].detail


def check_an_arpeggiated_seventh_counts_as_stated() -> None:
    """POSITIVE MUSICAL: two voices cannot sound four tones at once, so the rule
    reads the whole SLOT, not the downbeat. A seventh spread across the bar is
    stated -- otherwise the rule would be unsatisfiable in a two-voice texture."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ7, root_pc=0),))
    notes = _bar(60, 64, 67, 71)                      # C E G B, one at a time
    assert harmony.check_chord_stated(notes=notes, grid=grid, metre=_METRE) == []


def check_a_two_note_oscillation_is_rejected() -> None:
    """NEGATIVE MUSICAL: the defect itself -- bar 3 of the seed-1000 prelude,
    which rocks between the third and fifth of an A half-diminished and states
    neither the root nor the seventh. It has no parallels, no crossing and no
    chromatic note, so every other rule in the checker passes it."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_A_HALFDIM, root_pc=9),))
    notes = _bar(72, 76, 72, 76)                      # C5 E5 C5 E5
    faults = harmony.check_chord_stated(notes=notes, grid=grid, metre=_METRE)
    assert len(faults) == 1
    # Every missing tone named, in pitch-class order -- the root A among them.
    assert "but D# G A never sound" in faults[0].detail, faults[0].detail


def check_an_omitted_perfect_fifth_is_forgiven() -> None:
    """POSITIVE MUSICAL: root + third with no fifth -- C and E, never G -- states
    C major outright. The perfect fifth is redundant over the root, so a two-voice
    line spells a triad without sounding all three: an omitted fifth is no fault.
    This is the invention bar (i of A minor, root+third, fifth absent) that fired
    spuriously before the carve-out."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(60, 64, 60, 64)                      # C E C E -- G never sounds
    assert harmony.check_chord_stated(notes=notes, grid=grid, metre=_METRE) == []


def check_a_bare_fifth_missing_the_third_still_faults() -> None:
    """NEGATIVE MUSICAL: the carve-out forgives ONLY the fifth. A bare fifth --
    C and G, never E -- leaves major/minor undefined, so the missing THIRD is an
    essential hole and still faults by name. (Falsifies 'forgive the fifth' into
    'forgive everything'.)"""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    faults = harmony.check_chord_stated(
        notes=_bar(60, 67, 60, 67), grid=grid, metre=_METRE)   # C G C G -- E absent
    assert len(faults) == 1
    assert faults[0].kind == "chord_not_stated"
    assert "but E never sounds" in faults[0].detail, faults[0].detail


# --- a structural arrival must be ROOTED ----------------------------------


def check_a_rooted_opening_passes() -> None:
    """POSITIVE TECHNICAL: root in the bass at bar 1 -- 'a piece in C starts
    with C'."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(67, 64, 60, 64) + _bar(48, 48, 48, 48, voice=1)
    assert harmony.check_rooted_arrivals(notes=notes, grid=grid) == []


def check_the_third_in_the_bass_at_bar_one_is_rejected() -> None:
    """NEGATIVE MUSICAL: the operator's own case -- E3 under G4 opening a piece
    in C. The tonic is announced in first inversion and reads as its relative
    minor."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(67, 64, 60, 64) + _bar(52, 55, 53, 57, voice=1)   # bass E3 G3 F3 A3
    faults = harmony.check_rooted_arrivals(notes=notes, grid=grid)
    assert len(faults) == 1
    assert faults[0].kind == "unrooted_arrival"
    assert "the lowest sounding note is E, not the root C" in faults[0].detail, (
        faults[0].detail)


def check_an_interior_inversion_is_left_alone() -> None:
    """POSITIVE MUSICAL: the ruling is hard at STRUCTURAL points only. An
    inverted chord mid-phrase is real music -- 100% root position measured worse
    (campaign S5.15) -- so slot 2 is not an arrival and is not faulted."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
        a_slot(start=_f(1), end=_f(2), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
    ))
    rooted = _bar(67, 64, 60, 64) + _bar(48, 48, 48, 48, voice=1)
    inverted = [a_note(pitch=p, onset=_f(1) + o, duration=d, voice=v)
                for p, o, d, v in ((64, _f(0), _f(1), 1), (72, _f(0), _f(1), 0))]
    assert harmony.check_rooted_arrivals(notes=rooted + inverted, grid=grid) == []


def check_a_key_arrival_and_a_cadence_are_both_checked() -> None:
    """NEGATIVE TECHNICAL: the three structural kinds. The piece start and the
    key arrival come off the grid; a cadence is not derivable from it, so the
    driver names it -- and without that argument the cadence goes unchecked."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
        a_slot(start=_f(1), end=_f(2), chord_pcs=frozenset({7, 11, 2}), root_pc=7, local_key="G"),
        a_slot(start=_f(2), end=_f(3), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
    ))
    # every slot opens on its THIRD in the bass
    notes: list = []
    for i, third in enumerate((52, 59, 52)):
        notes.append(a_note(pitch=third, onset=_f(i), duration=_f(1), voice=1))
        notes.append(a_note(pitch=76, onset=_f(i), duration=_f(1), voice=0))

    without = harmony.check_rooted_arrivals(notes=notes, grid=grid)
    assert {f.onset for f in without} == {_f(0), _f(1), _f(2)}, (
        "piece start, key arrival to G, and key arrival back to C"
    )
    # The middle slot is a key arrival already; naming it as a cadence too must
    # not double-report it -- the arrival set is a set.
    with_cad = harmony.check_rooted_arrivals(notes=notes, grid=grid, cadences=(_f(1),))
    assert len(with_cad) == len(without)
