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


def _bass(pitch: int, start: Fraction = _f(0), end: Fraction = _f(1)) -> Note:
    """A whole-slot sustained voice-1 note, so a fixture is TWO-voice. The monophonic exemption
    (`_monophonic`) scopes out a slot with only one voice -- a solo whose harmony is implied --
    so a fixture testing the two-voice fault path must sound a second voice. Chosen NOT to supply
    the tone each test asserts is missing, so the fault it checks still fires."""
    return a_note(pitch=pitch, onset=start, duration=end - start, voice=1)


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
        notes=_bar(60, 64, 67, 64) + [_bass(48)], grid=grid, metre=_METRE)  # + C bass: two-voice, B absent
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
    notes = _bar(72, 76, 72, 76) + [_bass(48)]        # C5 E5 C5 E5 over a C bass -- two-voice, root A absent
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


def check_a_bare_fifth_forgives_the_implied_third() -> None:
    """POSITIVE MUSICAL: since the operator's 2026-08-24 ruling the perfect third is
    omissible EVERYWHERE, as the perfect fifth already is -- the tonal line implies it
    (Bach omits the chordal third 11-18% of strict-2-voice windows, the root 0%). So a
    bare fifth -- C and G, never E -- states C major for this check: root present, third
    and perfect fifth both implied. This retires the pile of per-span third exemptions
    (retrieved / free-tail / episode) in favour of one rule -- root essential, third
    implied. The genuinely bad case (a missing ROOT) still faults; see the next test."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(60, 67, 60, 67)                       # C G C G -- E absent
    assert harmony.check_chord_stated(notes=notes, grid=grid, metre=_METRE) == []


def check_a_retrieved_span_is_exempt_from_chord_statement() -> None:
    """POSITIVE MUSICAL: a bar owned by a verbatim retrieved cadence gesture is real
    Bach, not generated harmony, so chord_not_stated is scoped out of it. A ROOTLESS bar
    (E G E G, C absent) that faults untouched is forgiven when its onset lies in a
    retrieved span -- and a bar OUTSIDE the span still faults, so the exemption is a
    scope, not a blanket relaxation. (Uses a rootless bar, not a bare fifth: since the
    2026-08-24 ruling a bare fifth no longer faults anywhere -- the third is implied.)"""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),
        a_slot(start=_f(1), end=_f(2), chord_pcs=_C_MAJ, root_pc=0),
    ))
    notes = _bar(64, 67, 64, 67) + [_bass(55)] + [       # slot 0: E G E G over a G bass -- two-voice, C absent
        a_note(pitch=p, onset=_f(1) + _f(i, 4), duration=_f(1, 4), voice=0)
        for i, p in enumerate((64, 67, 64, 67))]         # slot 1: same, C absent (retrieved-exempt)
    # Only slot 1 is inside the retrieved span; slot 0 still faults (rootless).
    faults = harmony.check_chord_stated(
        notes=notes, grid=grid, metre=_METRE, retrieved_spans=((_f(1), _f(2)),))
    assert [f.onset for f in faults] == [_f(0)], (
        "the retrieved slot is exempt; the ordinary slot still faults")


# --- the root and quality-fifth are essential; the third is implied --------

_D_DIM: frozenset[int] = frozenset({2, 5, 8})   # D dim: D F Ab (root + min3 + dim5)


def check_a_missing_root_still_faults() -> None:
    """NEGATIVE MUSICAL (must-reject, E007): the third and perfect fifth are implied, but
    the ROOT is the chord's identity and is essential EVERYWHERE. A rootless run -- E G E
    G, C absent -- states no C, so the chord heard is not the chord planned and it faults
    by name (Bach omits the root 0% of the time). This is the fault chord_not_stated
    exists to catch -- the harmonic plan abandoned, e.g. a V/V that plays tonic."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    faults = harmony.check_chord_stated(
        notes=_bar(64, 67, 64, 67) + [_bass(55)], grid=grid, metre=_METRE)  # E G E G over a G bass: two-voice, C absent
    assert len(faults) == 1
    assert faults[0].kind == "chord_not_stated"
    assert "but C never sounds" in faults[0].detail, faults[0].detail


def check_a_dim_chord_missing_its_dim_fifth_still_faults() -> None:
    """NEGATIVE MUSICAL (must-reject, E007): only the PERFECT third and PERFECT fifth are
    implied. A diminished chord's dim fifth NAMES its quality, so a slot sounding root +
    third but not the dim fifth still faults -- the exemption is at root+3/4 and root+7,
    never root+6. D dim (D F Ab): D F D F sounds, Ab absent -> faults."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_D_DIM, root_pc=2),))
    faults = harmony.check_chord_stated(
        notes=_bar(62, 65, 62, 65) + [_bass(50)], grid=grid, metre=_METRE)  # D F D F over a D bass: two-voice, Ab absent
    assert len(faults) == 1
    assert faults[0].kind == "chord_not_stated"
    assert "G#" in faults[0].detail, faults[0].detail


def check_a_monophonic_solo_slot_is_exempt() -> None:
    """POSITIVE MUSICAL (#0329, operator ruling 2026-08-25 option B): a slot where only ONE voice
    sounds -- a deliberately monophonic passage, a D.solo with its bass tacet -- states no chord,
    because a single line cannot sound a triad, only arpeggiate one over time. Its harmony is
    IMPLIED, so chord_not_stated is scoped out (as `check_rooted_arrivals` already exempts a
    monophonic arrival). Seed 9's V/V and V solo bars are this case.

    Falsifiable: the SAME rootless run without the exemption faults (see
    `check_a_missing_root_still_faults`, which sounds a second voice); it is the monophony, not
    the pitches, that this scopes out. A single-voice E G E G over a C-major slot -- root absent --
    is forgiven precisely because there is no second voice that could have stated the root."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    assert harmony.check_chord_stated(
        notes=_bar(64, 67, 64, 67), grid=grid, metre=_METRE) == [], (
        "a one-voice solo slot cannot state a triad, so its implied harmony is exempt")


# --- a structural arrival must be ROOTED ----------------------------------


def check_a_rooted_opening_passes() -> None:
    """POSITIVE TECHNICAL: root in the bass at bar 1 -- 'a piece in C starts
    with C'."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(67, 64, 60, 64) + _bar(48, 48, 48, 48, voice=1)
    assert harmony.check_rooted_arrivals(notes=notes, grid=grid) == []


def check_a_monophonic_dominant_opening_is_exempt() -> None:
    """POSITIVE MUSICAL (finding 0320): a solo subject entry opening on the DOMINANT
    (G alone, one voice) is not an unrooted arrival -- a single note is not a chord to
    root or invert. The fugue/invention subject enters monophonically, and a V-opening
    subject legitimately opens on the dominant; the tonic is planted by the cadence."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(67, 69, 62, 67, 64, 62, 60, 62)   # subject alone, opens on G4 (degree 5)
    assert harmony.check_rooted_arrivals(notes=notes, grid=grid) == []


def check_a_two_voice_dominant_bass_opening_still_faults() -> None:
    """NEGATIVE MUSICAL (must-reject): the monophonic exemption is voice-count-gated,
    NOT 'a dominant in the bass is fine'. Once a SECOND voice sounds at bar 1 the
    opening is a real chord, and G in the bass under it is an inverted arrival that
    still faults -- the exemption must not leak into genuine two-voice openings."""
    grid = a_grid(slots=(a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0),))
    notes = _bar(72, 76, 79, 76) + _bar(55, 55, 55, 55, voice=1)   # bass G3 under the chord
    faults = harmony.check_rooted_arrivals(notes=notes, grid=grid)
    assert len(faults) == 1
    assert faults[0].kind == "unrooted_arrival"
    assert "the lowest sounding note is G, not the root C" in faults[0].detail, (
        faults[0].detail)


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


def check_a_retrieved_span_is_exempt_from_rooting() -> None:
    """POSITIVE MUSICAL: an inverted arrival inside a retrieved-gesture span is not
    faulted -- the gesture's bass is real Bach's, seated on a grounded low tonic, not
    a rooting this engine chose. The piece START (also an arrival) is outside the span
    and its inverted bass still faults, proving the scope."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
        a_slot(start=_f(1), end=_f(2), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
    ))
    # both slots open on the third E in the bass (inverted)
    notes: list = []
    for i in (0, 1):
        notes.append(a_note(pitch=52, onset=_f(i), duration=_f(1), voice=1))
        notes.append(a_note(pitch=76, onset=_f(i), duration=_f(1), voice=0))
    faults = harmony.check_rooted_arrivals(
        notes=notes, grid=grid, cadences=(_f(1),), retrieved_spans=((_f(1), _f(2)),))
    assert {f.onset for f in faults} == {_f(0)}, (
        "the piece start still faults; the retrieved cadence at 1 is exempt")


def check_a_key_change_onset_is_not_an_arrival() -> None:
    """NEGATIVE TECHNICAL: the arrival set is the piece START plus the caller-named
    CADENCES -- a bare local_key change is NOT an arrival. Corpus (canonical.db
    BWV 772-786): a structural tonicisation onset plants the tonic in the bass only
    8% of the time; the key is confirmed rooted by its cadence, not its onset. So an
    inverted key-change onset must NOT fault, while the piece start and a NAMED
    cadence must. Falsifies the retired 'each key arrival' clause of 2026-08-07."""
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
        a_slot(start=_f(1), end=_f(2), chord_pcs=frozenset({7, 11, 2}), root_pc=7, local_key="G"),
        a_slot(start=_f(2), end=_f(3), chord_pcs=_C_MAJ, root_pc=0, local_key="C"),
    ))
    # every slot opens on its THIRD in the bass (all inverted)
    notes: list = []
    for i, third in enumerate((52, 59, 52)):
        notes.append(a_note(pitch=third, onset=_f(i), duration=_f(1), voice=1))
        notes.append(a_note(pitch=76, onset=_f(i), duration=_f(1), voice=0))

    # Without named cadences only the piece START is an arrival; the two key-change
    # onsets (to G at 1, back to C at 2) are NOT faulted despite their inverted bass.
    without = harmony.check_rooted_arrivals(notes=notes, grid=grid)
    assert {f.onset for f in without} == {_f(0)}, (
        "only the piece start is an arrival; key-change onsets are not"
    )
    # Naming the G onset as a cadence makes it -- and only it, plus the start -- fire.
    with_cad = harmony.check_rooted_arrivals(notes=notes, grid=grid, cadences=(_f(1),))
    assert {f.onset for f in with_cad} == {_f(0), _f(1)}, (
        "piece start plus the named cadence, not the un-named key change at 2"
    )
