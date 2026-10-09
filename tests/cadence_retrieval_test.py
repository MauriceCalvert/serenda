"""Tests for the corpus final-cadence retrieval (cadence_retrieval).

Every filter ships with an entry it must REJECT: a validator that never fails
proves nothing. The positive draws read the real committed vocabulary
(data/cadences/bach_finals.json) -- the retrieval's contract is over that data.

A final is stored two ways: the per-actuator VOICES (the source of BOTH the two-voice close -- its
two landing voices, #0394 -- and a three-or-more-voice close) and the sounding VERTICALS (a projection
of the same window, kept as the readable artefact). `_entry()` builds a fake entry from hi/lo pairs --
carrying both -- for the two-voice filters; the N-voice path is tested against the real vocabulary and
small hand-built voice lists. The reductions themselves are tested in cadence_finals_geometry_test.py.
"""

from fractions import Fraction

# #0481: a retrieved final is filtered for a legal whole-octave SEAT in the piece's compasses, so
# every draw now states them. These are a two-hand keyboard's BODY compass (both hands unioned,
# what the checker gates on) -- wide, so these vocabulary invariants keep testing the vocabulary
# rather than the instrument. `check_a_narrow_compass_...` below is where the seat itself is tested.
_TONIC_PC: int = 0                       # C: the draw is tested on its own vocabulary, any key does
_KEYBOARD_BODY: tuple[int, int] = (29, 89)


def _compasses(voice_count: int) -> tuple[tuple[int, int], ...]:
    return (_KEYBOARD_BODY,) * voice_count


import pytest

from cadence import cadence_retrieval as cr
from cadence import cadence_retrieval_voices as crv
from cadence import finals_surface as fs
from cadence.finals_geometry import (
    identified_verticals,
    pair_distinctness,
    strata_from_window,
    verticals as _mk_verticals,
)
from theory.metre import bar_length

_SIXTEENTH: Fraction = Fraction(1, 16)
# A final's own running note value, from the currency of the body it closes: the surface a draw "for
# its own slice" asks at. The 8th class is 8th-or-slower and the 32nd class 32nd-or-faster; each is
# asked at its named value, which classifies back to it.
_CURRENCY_VALUE: dict[str, Fraction] = {
    "8th": Fraction(1, 8), "16th": _SIXTEENTH, "16th_triplet": Fraction(1, 24), "32nd": Fraction(1, 32)}


def _own_surface(entry: dict) -> Fraction | None:
    """The running note value of the body `entry` closes, or None for a final with no measured body."""
    body: str | None = entry["body_currency"]
    return None if body is None else _CURRENCY_VALUE[body]


def _entry(**over: object) -> dict:
    """A minimal appropriate 4/4-major-running entry; override one field to make it inappropriate.
    The default hi/lo are grid-clean half-note pairs closing on the tonic (pc 0). They are the
    entry's two true VOICES -- which is what `cr._two_voice_lines(entry)` reads (#0352, #0394) -- and its
    VERTICALS are the projection of the same window, stored beside them as the real miner does."""
    hi: list = list(over.pop("hi", [[0.0, 0.5, 72], [0.5, 0.5, 72]]))
    lo: list = list(over.pop("lo", [[0.0, 0.5, 48], [0.5, 0.5, 48]]))
    verts = _mk_verticals([tuple(n) for n in hi] + [tuple(n) for n in lo])
    base: dict = {
        "mode": "major", "metre": [4, 4], "subdivision": 0.0625, "bars": 2,
        "body_currency": "16th",
        "tonic_pc": 0, "final_pc_lo": 0, "final_pc_hi": 0,
        "distinctness": 1.0, "hi_range": 14,
        "verticals": [[o, s, list(p)] for o, s, p in verts],
        "voices": [[list(n) for n in hi], [list(n) for n in lo]],
    }
    base.update(over)
    return base


def _lines2(entry: dict) -> tuple:
    """The entry's two-voice close (the draw's own reading); every `_entry()` fixture has a pair."""
    lines = cr._two_voice_lines(entry)
    assert lines is not None, "the fixture has no two-voice pair to read"
    return lines


# --- the appropriateness filter, each clause falsified ---------------------


def check_a_fitting_entry_is_appropriate() -> None:
    """POSITIVE: the baseline entry passes every clause."""
    assert cr._appropriate(_entry(), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_mode_rejected() -> None:
    assert not cr._appropriate(
        _entry(mode="minor"), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_metre_rejected() -> None:
    assert not cr._appropriate(
        _entry(metre=[3, 4]), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_a_close_written_for_a_slower_body_is_rejected() -> None:
    """A close Bach wrote after an 8th body -- a chorale, an aria, a tutti -- ruptures a 16th texture
    (operator ruling 2026-08-21), whatever its own window does."""
    assert not cr._appropriate(
        _entry(body_currency="8th"), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_a_close_written_for_a_faster_body_is_rejected() -> None:
    """A close from a 32nd capriccio belongs to a faster piece: its body is not the piece's."""
    assert not cr._appropriate(
        _entry(body_currency="32nd"), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_a_final_with_no_measured_body_is_rejected() -> None:
    """A movement with nothing before its closing window has no body to match -- never appropriate."""
    assert not cr._appropriate(
        _entry(body_currency=None), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_a_broadened_close_after_a_matching_body_is_appropriate() -> None:
    """POSITIVE, the Em seed-34 regression: Bach's close after a 16th body HOLDS its arrival, so the
    window's median note is an 8th or slower (all nine minor 2/4 finals). The old median ceiling
    (1.5x the surface) refused every one; the body test ignores the median."""
    assert cr._appropriate(
        _entry(subdivision=0.25), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


# --- RUNNING: the stamped lines keep the surface, falsified -----------------

# A bar of sixteenths up to a held tonic, and its bass in eighths: the running close.
_RUN_16: list = [[i / 16, 1 / 16, 72 + i % 3] for i in range(16)] + [[1.0, 1.0, 72]]
_BASS_8: list = [[i / 8, 1 / 8, 48 + 7 * (i % 2)] for i in range(8)] + [[1.0, 1.0, 48]]


def check_a_running_close_keeps_the_surface() -> None:
    """POSITIVE: sixteenths running into a held arrival -- the arrival broadens, the motion runs."""
    assert fs.keeps_running(_lines2(_entry(hi=_RUN_16, lo=_BASS_8)), subdivision=_SIXTEENTH)


def check_a_close_whose_motion_stops_is_rejected() -> None:
    """REJECT: both stamped lines move in half notes into the arrival -- homophony after a 16th body,
    the rupture itself (the baseline fixture's lines)."""
    assert not fs.keeps_running(_lines2(_entry()), subdivision=_SIXTEENTH)


def check_a_close_running_faster_into_the_cadence_keeps_the_surface() -> None:
    """POSITIVE: a written-out 32nd turn into the cadence (BWV 817/828/831) is still running motion,
    so stamped lines FASTER than the piece's surface keep it."""
    turn: list = ([[i / 16, 1 / 16, 74] for i in range(8)]
                  + [[0.5 + i / 32, 1 / 32, 72 + i % 2] for i in range(8)] + [[1.0, 1.0, 72]])
    assert fs.keeps_running(_lines2(_entry(hi=turn, lo=_BASS_8)), subdivision=_SIXTEENTH)


def check_running_is_judged_on_the_stamped_lines_not_the_window() -> None:
    """REJECT, the chorale-prelude trap: an INNER voice runs sixteenths while the soprano and bass move
    in half notes. The window as a whole runs; the two landing voices a two-voice piece stamps do not,
    and those are what the ear hears -- so the drawn pair is refused."""
    entry = _entry(voices=[
        [[0.0, 0.5, 72], [0.5, 0.5, 71], [1.0, 1.0, 72]],                  # soprano
        [[i / 16, 1 / 16, 64 + i % 3] for i in range(16)] + [[1.0, 1.0, 67]],  # inner: sixteenths
        [[0.0, 0.5, 48], [0.5, 0.5, 43], [1.0, 1.0, 48]],                  # bass
    ])
    window: list = [n for line in cr._voices_frac(entry) for n in line]
    assert fs.keeps_running((tuple(window),), subdivision=_SIXTEENTH), "the whole window does run"
    lines = _lines2(entry)
    assert len(lines) == 2 and [m for _o, _d, m in lines[1]] == [48, 43, 48], lines
    assert not fs.keeps_running(lines, subdivision=_SIXTEENTH)


def check_an_unmeasured_vocabulary_entry_throws() -> None:
    """A vocabulary predating the surface mine is refused loudly, never read as 'no match'."""
    stale = _entry()
    del stale["body_currency"]
    with pytest.raises(AssertionError, match="extract_bach_finals"):
        cr._appropriate(stale, mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_unrooted_close_rejected() -> None:
    assert not cr._appropriate(
        _entry(final_pc_lo=7), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_non_octave_top_rejected_for_two_voices() -> None:
    """A two-voice close wants the bare OCTAVE: the top voice not on the tonic (an inner/third
    close) is out."""
    assert not cr._appropriate(
        _entry(final_pc_hi=4), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_monophonic_slice_rejected() -> None:
    assert not cr._appropriate(
        _entry(distinctness=0.1), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_plunging_soprano_rejected() -> None:
    """A HI line ranging over three octaves is a thick-texture reduction, not a soprano -- rejected."""
    assert not cr._appropriate(
        _entry(hi_range=40), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


# --- the fit filter (leap / unison), falsified -----------------------------


def check_lines_fit_accepts_the_baseline_octave_close() -> None:
    """POSITIVE: distinct voices an octave apart with no wild leap -- a proper close."""
    assert cr._lines_fit(_lines2(_entry()))


def check_unison_run_final_is_unfit() -> None:
    """Adjacent lines collapsing to a UNISON run (hi == lo at the same onsets) render as a
    parallel_perfect run of unisons -- rejected."""
    assert not cr._lines_fit(_lines2(_entry(
        hi=[[0.0, 0.5, 60], [0.5, 0.5, 59]], lo=[[0.0, 0.5, 60], [0.5, 0.5, 59]])))


def check_unplayable_internal_leap_final_is_unfit() -> None:
    """A voice with an unsingably wide internal leap (a low pedal jumping to a high trill)
    -- rejected at the draw."""
    assert not cr._lines_fit(_lines2(_entry(lo=[[0.0, 0.5, 41], [0.5, 0.5, 70]])))


def check_unwarranted_chromatic_final_is_unfit() -> None:
    """A tone non-diatonic to the final's key that does NOT resolve by semitone is an unwarranted
    chromatic against the piece grid (#0310-class) -- rejected at the two-voice draw. F#5 (pc 6,
    chromatic to C major) leaping to C5 has no semitone resolution."""
    lines = _lines2(_entry(hi=[[0.0, 0.25, 66], [0.25, 0.25, 72], [0.5, 0.5, 72]]))
    assert not cr._no_unwarranted_chromatic(lines, mode="major", tonic_pc=0)


def check_figural_chromatic_final_is_fit() -> None:
    """A non-diatonic tone that RESOLVES by semitone is figural and kept: F#5 stepping to G5."""
    lines = _lines2(_entry(hi=[[0.0, 0.25, 66], [0.25, 0.25, 67], [0.5, 0.5, 72]]))
    assert cr._no_unwarranted_chromatic(lines, mode="major", tonic_pc=0)


def check_minor_final_keeps_its_own_raised_seventh() -> None:
    """A minor final's raised 7th is the key's own tone (`grid_harmony_warrant.key_contract_licit`, the
    contract the deployment gate reads too): B4 in C minor LEAPING to G4 is fit, no resolution needed."""
    lines = _lines2(_entry(mode="minor", hi=[[0.0, 0.25, 71], [0.25, 0.25, 67], [0.5, 0.5, 72]]))
    assert cr._no_unwarranted_chromatic(lines, mode="minor", tonic_pc=0)


def check_minor_final_rejects_a_tone_of_none_of_its_forms() -> None:
    """MUST REJECT in minor: C#5 (pc 1 in C minor, a tone of none of its scale forms) leaping to G4."""
    lines = _lines2(_entry(mode="minor", hi=[[0.0, 0.25, 73], [0.25, 0.25, 67], [0.5, 0.5, 72]]))
    assert not cr._no_unwarranted_chromatic(lines, mode="minor", tonic_pc=0)


# --- STAMPABILITY (the 1/32 grid), falsified -------------------------------


def check_offgrid_ornament_note_not_stampable_but_appropriate() -> None:
    """A final carrying a sub-1/32 note (a written-out trill at 1/64) is APPROPRIATE
    (right mode/metre/rhythm/close) yet not STAMPABLE on the 1/32 grid -- the two are
    separate (D008/L006). This is the Am seed-1004 crash. The draw passes over it;
    `_appropriate` still accepts it."""
    offgrid = _entry(hi=[[0.0, Fraction(1, 64), 72],
                         [Fraction(1, 64), 0.5 - Fraction(1, 64), 72], [0.5, 0.5, 72]])
    assert not cr._composable_on_grid(_lines2(offgrid))
    assert cr._appropriate(offgrid, mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_offgrid_onset_not_stampable() -> None:
    """An on-grid duration but an off-grid ONSET (1/64) is not stampable either:
    _validate asserts both onset and duration on the grid."""
    offgrid = _entry(lo=[[0.0, 0.5, 48], [Fraction(1, 64), 0.5, 48]])
    assert not cr._composable_on_grid(_lines2(offgrid))


# --- the LANDING filter, falsified -----------------------------------------


def check_broadened_final_lands() -> None:
    """POSITIVE: the baseline half-note octave close is held far longer than the
    sixteenth surface -- it broadens, so it lands."""
    assert cr._lands(_lines2(_entry()), metre=(4, 4), subdivision=_SIXTEENTH, bars=2)


def check_non_arrival_final_does_not_land() -> None:
    """A resolving octave held only ONE surface note (a sixteenth) is the figuration
    running through the barline, not a cadence -- rejected. end = bl*bars = 2.0; the
    octave onsets at 1.9375 and is held 0.0625 == the surface, so it does NOT broaden."""
    non_arrival = _entry(
        hi=[[1.875, 0.0625, 72], [1.9375, 0.0625, 72]],
        lo=[[1.875, 0.0625, 48], [1.9375, 0.0625, 48]])
    assert not cr._lands(_lines2(non_arrival), metre=(4, 4), subdivision=_SIXTEENTH, bars=2)


def check_a_final_held_just_over_the_surface_lands() -> None:
    """The line is STRICT broadening: held one sixteenth == surface fails, held two
    (an eighth) passes. Octave onsets at 1.875, held 0.125 > 0.0625."""
    eighth = _entry(
        hi=[[1.8125, 0.0625, 72], [1.875, 0.125, 72]],
        lo=[[1.8125, 0.0625, 48], [1.875, 0.125, 48]])
    assert cr._lands(_lines2(eighth), metre=(4, 4), subdivision=_SIXTEENTH, bars=2)



def check_a_close_whose_voices_sound_through_passes() -> None:
    """POSITIVE: the baseline close has both voices sounding from the window's first bar."""
    assert cr._sounds_through(_lines2(_entry()), metre=(4, 4), bars=2)


def check_a_voice_silent_until_the_last_downbeat_is_refused() -> None:
    """A treble that first strikes AT the last downbeat (1.0 of a 2-bar 4/4 window) arrives from nowhere onto the
    closing chord -- the BWV 207/6 ritornello's sparse close (dcml_programme.md S6) -- refused."""
    late = (((Fraction(1), Fraction(1), 72),), ((Fraction(0), Fraction(2), 48),))
    assert not cr._sounds_through(late, metre=(4, 4), bars=2)


def check_a_voice_entering_just_before_the_last_downbeat_passes() -> None:
    """The line is STRICT: a pickup one sixteenth before the last downbeat already sounds through."""
    pickup = (((Fraction(15, 16), Fraction(1, 16), 71), (Fraction(1), Fraction(1), 72)),
              ((Fraction(0), Fraction(2), 48),))
    assert cr._sounds_through(pickup, metre=(4, 4), bars=2)


def check_a_one_bar_window_always_sounds_through() -> None:
    """A one-bar window has no earlier bar to sound in: it passes whatever its onsets."""
    one = (((Fraction(1, 2), Fraction(1, 2), 72),), ((Fraction(0), Fraction(1), 48),))
    assert cr._sounds_through(one, metre=(4, 4), bars=1)


# --- the two-voice PAIR (#0394), falsified ----------------------------------


def check_a_distinct_landing_pair_is_drawable() -> None:
    """POSITIVE: the baseline entry's two voices sound together throughout -- a genuine pair."""
    entry = _entry()
    assert cr._pair_is_distinct(entry, _lines2(entry))


def check_a_pair_silent_for_most_of_the_window_is_not_distinct() -> None:
    """Must reject what the stored distinctness cannot see. An inner voice fills the bass's silence,
    so every vertical is distinct (stored 1.0) and `_appropriate` admits it -- but the bass that lands
    the close enters only at 3/4 of the window, so the pair the draw would stamp is one line for
    two of its three attacks (BWV 639's shape, a one-voice bar)."""
    entry = _entry(voices=[
        [[0.0, 1.0, 72], [1.0, 1.0, 72]],   # soprano
        [[0.0, 1.5, 60]],                   # inner voice, sounding under the soprano until 1.5
        [[1.5, 0.5, 48]],                   # bass, entering at 1.5 to land the close
    ])
    assert cr._appropriate(entry, mode="major", metre=(4, 4), subdivision=_SIXTEENTH)
    lines = _lines2(entry)
    assert [m for _o, _d, m in lines[1]] == [48], lines
    assert not cr._pair_is_distinct(entry, lines)


def check_a_one_voice_resolution_is_passed_over() -> None:
    """Must reject: the bass stops before the last attack and one hand sounds the whole final
    sonority, so there is no two-voice close to read -- the walk passes over it."""
    entry = _entry(voices=[
        [[0.0, 1.0, 72], [0.5, 0.5, 60]],
        [[0.0, 0.5, 48]],
    ])
    assert cr._two_voice_lines(entry) is None


def _strata_keep_to_one_voice(entry: dict) -> bool:
    """True where the window-wide n=2 strata never change voice: at every attack the top sample is
    one voice's note and the bottom sample one voice's note (`strata_from_window`'s own choice, the
    first and last of the identified vertical)."""
    voices = cr._voices_frac(entry)
    window: list = [note for line in voices for note in line]
    owner: list[int] = [k for k, line in enumerate(voices) for _note in line]
    tops: set[int] = set()
    bottoms: set[int] = set()
    for _onset, _span, pitched in identified_verticals(window):
        tops.add(owner[pitched[0][1]])
        bottoms.add(owner[pitched[-1][1]])
    return len(tops) == 1 and len(bottoms) == 1 and tops != bottoms


def check_landing_voices_are_the_strata_on_every_unspliced_final() -> None:
    """The byte-identity contract over the real vocabulary: wherever the strata never change voice,
    the landing voices ARE the strata and the drawn pair's distinctness IS the stored one -- so no
    such final's draw, verdict or seed map can move."""
    unspliced = [e for e in cr._library() if _strata_keep_to_one_voice(e)]
    assert unspliced, "no unspliced final in the vocabulary -- the identity contract is vacuous"
    for e in unspliced:
        voices = cr._voices_frac(e)
        strata = strata_from_window([note for line in voices for note in line], 2)
        assert cr._two_voice_lines(e) == strata, (e["bwv"], e["movement_id"])
        assert abs(pair_distinctness(voices, strata) - e["distinctness"]) <= 0.0005 + 1e-9, (
            e["bwv"], e["movement_id"])


def check_the_vocabulary_holds_appropriate_finals_the_strata_splice() -> None:
    """The landing reading is EXERCISED, not dead: at least one final appropriate for its own slice
    has strata that change voice, and there the two readings differ."""
    spliced = [
        e for e in cr._library()
        if _own_surface(e) is not None
        and cr._appropriate(e, mode=e["mode"], metre=tuple(e["metre"]),
                            subdivision=_own_surface(e))
        and not _strata_keep_to_one_voice(e)
        and cr._two_voice_lines(e) is not None
        and cr._two_voice_lines(e) != strata_from_window(
            [note for line in cr._voices_frac(e) for note in line], 2)
    ]
    assert spliced, "no appropriate spliced final -- the landing reading is vacuous"


# --- vocabulary invariants (the real data) ---------------------------------


def check_vocabulary_has_appropriate_non_arrival_finals() -> None:
    """The LANDING skip is EXERCISED, not dead: the committed vocabulary contains at least
    one final that is appropriate for its own slice yet runs through the barline without
    broadening. If this ever hits zero the skip is vacuous -- but the guard stays."""
    non_arrival_appropriate = [
        e for e in cr._library()
        if _own_surface(e) is not None
        and cr._appropriate(e, mode=e["mode"], metre=tuple(e["metre"]),
                            subdivision=_own_surface(e))
        and cr._two_voice_lines(e) is not None
        and not cr._lands(cr._two_voice_lines(e), metre=tuple(e["metre"]),
                          subdivision=_own_surface(e), bars=e["bars"])
    ]
    assert non_arrival_appropriate, "no appropriate-but-non-arrival final -- LANDING skip is vacuous"


def check_draw_never_returns_a_non_arrival_final() -> None:
    """Vocabulary invariant: over every (mode, metre) slice, no variant ever draws a two-voice
    final that runs through the barline -- the walk always lands on a broadening final."""
    slices = {(e["mode"], tuple(e["metre"])) for e in cr._library()}
    for mode, metre in slices:
        for variant in range(0, 30, 7):
            try:
                final = cr.draw_retrieved_final(one_body=None, 
                    mode=mode, metre=metre, subdivision=_SIXTEENTH, variant=variant, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)
            except AssertionError:
                continue  # no landing fit for this slice -- a throw, not a non-arrival draw
            end = bar_length(metre=metre) * final.bars
            held = end - max(final.hi[-1][0], final.lo[-1][0])
            assert held > _SIXTEENTH, (mode, metre, variant, held)


def check_draws_a_rooted_octave_major_final() -> None:
    """POSITIVE: a 4/4 major two-voice running draw ends BOTH voices on the tonic."""
    final = cr.draw_retrieved_final(one_body=None, 
        mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)
    assert final.bars in (2, 3)
    assert final.hi[-1][2] % 12 == final.source_tonic_pc
    assert final.lo[-1][2] % 12 == final.source_tonic_pc


def check_draw_is_deterministic() -> None:
    """Same brief + variant -> same final (A005)."""
    a = cr.draw_retrieved_final(one_body=None, 
        mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)
    b = cr.draw_retrieved_final(one_body=None, 
        mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)
    assert a.bwv == b.bwv and a.lines == b.lines


def check_no_fitting_final_throws() -> None:
    """No fallback (L030): an unsatisfiable request throws, never degrades."""
    with pytest.raises(AssertionError):
        cr.draw_retrieved_final(one_body=None, 
            mode="major", metre=(5, 4), subdivision=_SIXTEENTH, variant=0, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)


def check_draw_never_returns_offgrid_final() -> None:
    """Vocabulary invariant: for the Am minor 4/4 1/16 slice (the crash repro), the two-voice draw
    returns a final whose every onset and duration lands on the 1/32 grid, for every variant."""
    from common.constants_duration import LEGAL_GRID
    for variant in range(40):
        final = cr.draw_retrieved_final(one_body=None, 
            mode="minor", metre=(4, 4), subdivision=_SIXTEENTH, variant=variant, voice_count=2,
            tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)
        for onset, dur, _m in (*final.hi, *final.lo):
            assert (onset / LEGAL_GRID).denominator == 1, (onset, variant)
            assert (dur / LEGAL_GRID).denominator == 1, (dur, variant)


def check_vocabulary_has_appropriate_offgrid_finals() -> None:
    """The STAMPABILITY skip is EXERCISED: the committed vocabulary contains at least one final
    appropriate for its own slice yet not stampable (an ornament finer than 1/32)."""
    offgrid_appropriate = [
        e for e in cr._library()
        if cr._two_voice_lines(e) is not None
        and not cr._composable_on_grid(cr._two_voice_lines(e))
        and _own_surface(e) is not None
        and cr._appropriate(e, mode=e["mode"], metre=tuple(e["metre"]),
                            subdivision=_own_surface(e))
    ]
    assert offgrid_appropriate, "no appropriate-but-off-grid final -- skip is vacuous"


# --- the N-voice path (voices, reduction, full close) ----------------------


def _voice(*notes: tuple) -> tuple:
    """A voice line as Fraction (onset, dur, midi) tuples."""
    return tuple((Fraction(o), Fraction(d), m) for o, d, m in notes)


def check_strictly_monophonic_rejects_overlap() -> None:
    """A voice with two notes sounding at once (a keyboard/organ actuator) is not a monophonic
    line and cannot ride a consort instrument."""
    poly = _voice((0, 1, 60), (Fraction(1, 2), 1, 64))   # the second attacks before the first ends
    assert not crv._strictly_monophonic((poly,))
    mono = _voice((0, Fraction(1, 2), 60), (Fraction(1, 2), Fraction(1, 2), 64))
    assert crv._strictly_monophonic((mono,))


def check_reduce_keeps_soprano_bass_and_middle() -> None:
    """Reducing a four-voice close to three keeps the top and bottom voices and the inner voice
    nearest the middle register (dropping the other inner)."""
    v_top = _voice((0, 1, 84))
    v_upper_mid = _voice((0, 1, 74))     # nearer the top
    v_lower_mid = _voice((0, 1, 64))     # nearer the middle of [84, 48]
    v_bass = _voice((0, 1, 48))
    reduced = crv._reduce_to_n_voices([v_top, v_upper_mid, v_lower_mid, v_bass], 3)
    assert reduced[0] == v_top and reduced[-1] == v_bass
    assert reduced[1] == v_lower_mid       # 66 is the midpoint of 84 and 48; 64 is nearer than 74


def check_full_close_needs_every_voice_sounding() -> None:
    """A close is FULL only when every voice sounds at the bass resolution: a top voice that
    resolved early and rests before the barline fails the check (a thin close)."""
    tonic = 0
    full = (_voice((0, 1, 72)), _voice((0, 1, 67)), _voice((0, 1, 48)))       # all hold C-G-C
    assert crv._closes_rooted_triad(full, mode="major", tonic_pc=tonic)
    top_rests = (_voice((0, Fraction(1, 2), 72)),                             # top rests at 1/2..
                 _voice((0, 1, 67)), _voice((0, 1, 48)))                      # bass resolves at 0? no
    # anchor the bass late so the top's rest is exposed
    top_rests = (_voice((0, Fraction(1, 2), 72)),
                 _voice((Fraction(1, 2), Fraction(1, 2), 67)),
                 _voice((Fraction(1, 2), Fraction(1, 2), 48)))
    assert not crv._closes_rooted_triad(top_rests, mode="major", tonic_pc=tonic)


def check_close_must_root_on_the_tonic() -> None:
    """The bass must land on the tonic: a close whose bass resolves to the dominant is rejected."""
    on_dominant = (_voice((0, 1, 72)), _voice((0, 1, 67)), _voice((0, 1, 55)))  # bass G, not C
    assert not crv._closes_rooted_triad(on_dominant, mode="major", tonic_pc=0)


def check_three_voice_draw_is_a_real_rooted_full_close() -> None:
    """POSITIVE over the real vocabulary: a 4/4 major three-voice draw returns three coherent voice
    lines whose bass resolves to the tonic with every voice sounding at the close."""
    final = cr.draw_retrieved_final(one_body=None, 
        mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0, voice_count=3,
            tonic_pc=_TONIC_PC, compasses=_compasses(3), authentic_frame=False)
    assert len(final.lines) == 3
    assert crv._closes_rooted_triad(final.lines, mode="major", tonic_pc=final.source_tonic_pc)


def check_three_voice_draw_is_deterministic() -> None:
    a = cr.draw_retrieved_final(one_body=None, 
        mode="minor", metre=(4, 4), subdivision=_SIXTEENTH, variant=5, voice_count=3,
            tonic_pc=_TONIC_PC, compasses=_compasses(3), authentic_frame=False)
    b = cr.draw_retrieved_final(one_body=None, 
        mode="minor", metre=(4, 4), subdivision=_SIXTEENTH, variant=5, voice_count=3,
            tonic_pc=_TONIC_PC, compasses=_compasses(3), authentic_frame=False)
    assert a.bwv == b.bwv and a.lines == b.lines


# --- the compound closes re-barred into their sibling metres (his ruling (a1), 2026-10-02) ---

def check_the_pool_holds_the_rebarred_closes_each_its_own_two_bars() -> None:
    """The pool is the natives plus the re-barred compound closes, and a re-barred close is CUT to two
    bars of its target metre -- every note inside them -- never a native window relabelled (a 12/8 window
    restated as 6/8 would run four 6/8 bars)."""
    views = [e for e in cr._library() if "rebarred_from" in e]
    assert views, "the re-barred compound closes are missing from the pool"
    family = {(3, 8), (6, 8), (12, 8)}
    for e in views:
        metre, source = tuple(e["metre"]), tuple(e["rebarred_from"])
        assert metre in family and source in family and metre != source, (e["bwv"], metre, source)
        assert e["bars"] == 2, (e["bwv"], e["bars"])
        span = 2 * bar_length(metre=metre)
        assert all(Fraction(o) + Fraction(d) <= span for v in e["voices"] for o, d, _m in v), (e["bwv"], metre)


def check_a_rebarred_close_in_its_own_metre_is_refused(tmp_path) -> None:
    """REJECT: a re-barred file whose entry carries its movement's own metre is a native duplicated, not
    a re-barring -- the pool refuses it and names the miner to rerun."""
    native = tmp_path / "natives.json"
    native.write_text('{"finals": [{"metre": [6, 8]}]}', encoding="ascii")
    bad = tmp_path / "rebarred.json"
    bad.write_text('{"finals": [{"metre": [6, 8], "rebarred_from": [6, 8]}]}', encoding="ascii")
    with pytest.raises(AssertionError, match="extract_bach_finals_rebarred"):
        cr._library.__wrapped__(native, bad)


# --- where the re-barred closes are read (his ruling (a1), narrowed 2026-10-02 night) ----------------------------

def _widens(*, mode: str, metre: tuple[int, int]) -> bool:
    from cadence.cadence_line_sources import line_source
    from cadence.cadence_line_walks import widens
    return widens(source=line_source(voice_count=2, one_body=False), mode=mode, metre=metre, subdivision=_SIXTEENTH, voice_count=2,
                  tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False)


def check_a_slice_whose_natives_vary_never_reads_the_rebarred_closes() -> None:
    """REJECT the displacement Bob refused (praeludium G/3, prelude Bb/15): major 6/8 at a 16th surface walks several
    seatable natives, so it is not widened, and every seed draws exactly the natives-only draw."""
    assert not _widens(mode="major", metre=(6, 8))
    for variant in range(0, 12):
        drawn = cr.draw_retrieved_final(one_body=None, mode="major", metre=(6, 8), subdivision=_SIXTEENTH, variant=variant,
                                        voice_count=2, tonic_pc=_TONIC_PC, compasses=_compasses(2),
                                        authentic_frame=False)
        native = cr.draw_outer_frame(mode="major", metre=(6, 8), subdivision=_SIXTEENTH, variant=variant,
                                     tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False,
                                     widened=False)
        assert (drawn.bwv, drawn.lines) == (native.bwv, native.lines), variant


def check_a_slice_of_one_native_reads_the_rebarred_closes() -> None:
    """Minor 6/8 at a 16th surface holds ONE native (BWV 997, B_006's only close): it cannot vary, so the walk reads
    the widened vocabulary, and the seeds now reach re-barred closes too."""
    natives = list(cr.outer_frame_finals(mode="minor", metre=(6, 8), subdivision=_SIXTEENTH, variant=0,
                                         authentic_frame=False, widened=False))
    assert len(natives) == 1, [f.bwv for f in natives]
    assert _widens(mode="minor", metre=(6, 8))
    drawn = {cr.draw_retrieved_final(one_body=None, mode="minor", metre=(6, 8), subdivision=_SIXTEENTH, variant=v, voice_count=2,
                                     tonic_pc=_TONIC_PC, compasses=_compasses(2), authentic_frame=False).bwv
             for v in range(0, 24)}
    assert len(drawn) >= 2, drawn
