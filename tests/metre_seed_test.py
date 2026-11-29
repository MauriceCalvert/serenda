"""The seed picks the METRE from the genre's available mined metres (operator 2026-08-19).

Metre stops being a hard-coded genre constant: a genre whose mined figure pool attests several
metres has the SEED draw one, intersected with the metres the corpus profiled a two-voice peer
rhythm for, less any `metre_exclude` ruling -- and, for a piece that closes on a retrieved Bach
final, narrowed to the metres that final can be drawn in for the piece's mode, running note value
and voice count (`cadence.final_coverage`). A genre with no figure pool (a dance) keeps its declared
metre. The render stack is metre-completed for the drawn metres -- cadence templates, the
beat-split and beam-unit tables.

Reject fixtures -- each FAILS on the pre-change behaviour or a wrong shortcut:

  * `check_palette_drops_the_unprofiled_metre` fails on a palette that offers every pool metre:
    the retired corpus-wide pool attests 8/4 from one Adagio-sourced cell, below the peer-rhythm
    profiling floor, so the corpus cannot serve it (L021).
  * `check_profiled_metres_excludes_8_4` fails if `profiled_metres` returned every metre named in
    the artefact (8/4 appears in its density rows) rather than only the PROFILED ones.
  * `check_a_minor_piece_is_offered_only_metres_it_can_close_in` fails on the mode-blind palette
    that crashed the Em seed-34 prelude: at three voices it offers 2/2, where only a major close exists.
  * `check_the_close_filter_follows_the_voice_count` fails on a palette judged at two voices only.
  * `check_a_declared_metre_with_no_close_is_refused_at_resolve` fails on a resolver that passes a
    declared metre through unexamined and leaves the final to throw mid-plan.
  * `check_a_dance_keeps_its_declared_metre` fails on a rule that seed-draws for every genre: a
    minuet is 3/4 by definition and has no figure pool to draw from.
  * `check_a_bad_declared_metre_is_rejected` fails on a resolver that trusts the genre file.
  * `check_a_metre_with_no_table_still_throws` fails on a blanket beat-split/beam default: a metre
    the tables do not cover must still refuse, not be served a guessed subdivision (A003).
  * `check_8_4_has_no_cadence_template` fails if the dead 8/4 cadences were left in the file.
  * `check_a_brief_stated_metre_is_pinned` fails on the pre-#0478 resolver, which read the stated
    metre only as the no-pool fallback and let the seed re-draw over it.
  * `check_a_brief_metre_outside_the_palette_is_refused` fails on a pin that falls back to the draw
    instead of refusing (L021), and on one that skips the palette's close filter.
"""
from fractions import Fraction

import pytest

from brief.brief_resolver_metre import metre_palette, resolve_metre
from cadence.cadence_template import load_cadence_template
from common.constants import CADENCE_TEMPLATES_PATH
from composition_model.device_schedule_metre_palette import mined_metres
from output.beam_units import level_step, primary_span
from output.rhythm_split import beat_length
from planner.peer_rhythm_source import profiled_metres
from theory.metre import beat_length as theory_beat_length
from theory.metre_beats import beat_onsets_in_range

_SIXTEENTH: Fraction = Fraction(1, 16)
# The stub genre fields, one per pool. `_MOTION` mirrors the `prelude` genre (motion_preludes pool,
# no exclusion ruling); `_ARCH` the `prelude_arch` genre; `_CORPUS_WIDE` the retired corpus-wide pool
# no genre reads, kept because it still attests the unprofiled 8/4; `_DANCE` a minuet (no pool).
_MOTION = {"metre": [4, 4], "schedule_type": "motion_preludes", "metre_exclude": []}
_ARCH = {"metre": [4, 4], "schedule_type": "preludes"}
_CORPUS_WIDE = {"metre": [4, 4], "schedule_type": "corpus_wide"}
_DANCE = {"metre": [3, 4]}
_ALL_PRELUDE_METRES = ((2, 2), (2, 4), (3, 4), (3, 8), (4, 4), (6, 8), (9, 8))
_COMPOUND_SIXTEENTHS = (12, 16)


def _draw(merged: dict, seed: int, *, mode: str = "major", surface: Fraction | None = _SIXTEENTH,
          voices: int = 2, brief: dict | None = None) -> tuple[int, int]:
    return resolve_metre(merged=merged, brief=brief or {}, seed=seed, mode=mode,
                         final_surface=surface, voice_count=voices, authentic_frame=False)


def _palette(merged: dict, *, mode: str, surface: Fraction | None = _SIXTEENTH,
             voices: int = 2) -> tuple[tuple[int, int], ...]:
    return metre_palette(merged=merged, mode=mode, final_surface=surface, voice_count=voices,
                         authentic_frame=False)


def check_mined_metres_are_the_pools_attested_metres() -> None:
    """Each figure pool's distinct source metres (all drawable, so none empties a later draw). The
    motion_preludes pool is promoted from the preludes slice's own vocabulary (prelude break plan
    A1, 2026-09-16; it was corpus-wide from finding 0330 Stage 2 until then), so it attests the
    metres Bach's PRELUDE figures carry -- no 3/2, no 12/8."""
    assert mined_metres("motion_preludes") == _ALL_PRELUDE_METRES + (_COMPOUND_SIXTEENTHS,)
    assert mined_metres("preludes") == ((2, 2), (3, 4), (3, 8), (4, 4), (6, 8), (9, 8), _COMPOUND_SIXTEENTHS)


def check_a_genre_with_no_pool_mines_no_metre() -> None:
    """An empty or unknown schedule_type names no cell pool, so it attests no metre and the
    caller keeps the declared metre."""
    assert mined_metres("") == ()
    assert mined_metres("no_such_slice") == ()


def check_profiled_metres_excludes_8_4() -> None:
    """THE CORPUS FLOOR. 8/4 has only 35 two-voice bars (below the profiling floor), so the peer
    rhythm mine drops it -- it is not a metre a spun_dialogue genre can render (L021). The
    credible new metres are all present."""
    prof = profiled_metres()
    assert (8, 4) not in prof, "8/4 is below the peer-rhythm floor and must not be profiled"
    for m in ((2, 4), (3, 4), (4, 4), (2, 2), (3, 8), (6, 8), (9, 8)):
        assert m in prof, f"{m} is a profiled corpus metre and must be offerable"


def check_palette_drops_the_unprofiled_metre() -> None:
    """THE REJECT FIXTURE for the profile. The corpus-wide pool attests 8/4 (`mined_metres`), yet it
    is never drawn because the palette intersects with `profiled_metres`. Asked with no close
    (`final_surface` None) so the peer-rhythm intersection alone decides."""
    assert (8, 4) in mined_metres("corpus_wide")
    drawn = {_draw(_CORPUS_WIDE, s, surface=None) for s in range(1000, 1200)}
    assert (8, 4) not in drawn
    assert len(drawn) >= 2, "the seed must actually vary the metre, not sit on one"


def check_a_major_piece_is_offered_the_whole_prelude_pool() -> None:
    """POSITIVE: every prelude metre has a major two-voice close at a 16th surface, so a major
    prelude's palette is the whole pool -- 2/2 and 9/8 included now that the close's surface filter
    admits Bach's broadened closes (they were excluded as UNACHIEVABLE from 2026-08-25)."""
    assert _palette(_MOTION, mode="major") == _ALL_PRELUDE_METRES + (_COMPOUND_SIXTEENTHS,)
    drawn = {_draw(_MOTION, s) for s in range(1000, 1200)}
    assert drawn == {*_ALL_PRELUDE_METRES, _COMPOUND_SIXTEENTHS}, f"a palette metre is never drawn: {sorted(drawn)}"


def check_a_minor_piece_is_offered_only_metres_it_can_close_in() -> None:
    """THE REJECT FIXTURE for the close (the Em seed-34 crash). At two voices every prelude metre now
    closes in minor (the 2026-10-09 finals pool holds a minor 9/8 close), 2/4 (the seed-34 metre) among
    them. At three voices 2/2 closes in NEITHER mode since b63d36b1f (2026-11-23) held the multi-voice close to the
    final's own key contract too (`cadence_retrieval._no_unwarranted_chromatic`): Bach's three-voice 2/2 finals carry
    a chromatic it does not name, so a three-voice prelude is never offered 2/2 -- a palette that offers it and
    a final that throws is the crash this fixture guards."""
    assert _palette(_MOTION, mode="minor") == _ALL_PRELUDE_METRES
    assert (2, 2) not in _palette(_MOTION, mode="major", voices=3)
    assert (2, 2) not in _palette(_MOTION, mode="minor", voices=3)
    drawn = {_draw(_MOTION, s, mode="minor", voices=3) for s in range(1000, 1200)}
    assert (2, 2) not in drawn
    assert (2, 4) in {_draw(_MOTION, s, mode="minor") for s in range(1000, 1200)}


def check_the_close_filter_follows_the_voice_count() -> None:
    """REJECT: the vocabulary thins with voices -- every prelude metre closes in minor at two voices,
    but at three there is no minor 2/2 or 9/8 close, so a three-voice minor prelude is offered
    {2/4, 3/4, 3/8, 4/4, 6/8}."""
    assert _palette(_MOTION, mode="minor", voices=3) == ((2, 4), (3, 4), (3, 8), (4, 4), (6, 8))


def check_a_form_with_no_retrieved_close_is_not_narrowed() -> None:
    """A piece that closes on a template (or on nothing) draws no Bach final, so the close filter
    does not apply: a minor palette keeps 9/8. Proves the narrowing above is the close's."""
    assert (9, 8) in _palette(_MOTION, mode="minor", surface=None)


def check_a_declared_metre_with_no_close_is_refused_at_resolve() -> None:
    """REJECT: a genre with no pool whose declared metre has no Bach final (5/4) is refused by the
    resolver, naming the gap -- not passed through for the final to throw mid-plan. The same
    declared metre is kept when the Form draws no retrieved final."""
    with pytest.raises(AssertionError, match="no metre this genre can render"):
        _draw({"metre": [5, 4]}, 1000)
    assert _draw({"metre": [5, 4]}, 1000, surface=None) == (5, 4)


def check_resolve_metre_is_deterministic() -> None:
    """A005: one salted draw, so the same (genre, seed, close) always yields the same metre."""
    for s in (1000, 1007, 1042, 1234):
        assert _draw(_MOTION, s) == _draw(_MOTION, s)
        assert _draw(_MOTION, s, mode="minor") == _draw(_MOTION, s, mode="minor")


def check_a_brief_stated_metre_is_pinned() -> None:
    """#0478. A `.brief` names the metre its compose drew, and a re-compose must reproduce the
    piece. Seed 1000 draws something else from the motion pool, and every seed must yield the
    pinned metre instead -- the draw is not consulted at all."""
    drawn_without = {_draw(_MOTION, s) for s in range(1000, 1050)}
    assert len(drawn_without) > 1, "the fixture needs a pool the seed really varies"
    for metre in ((3, 4), (6, 8), (2, 2)):
        pinned = {_draw(_MOTION, s, brief={"metre": list(metre)}) for s in range(1000, 1050)}
        assert pinned == {metre}, f"brief pinned {metre}, resolver gave {sorted(pinned)}"


def check_a_brief_metre_outside_the_palette_is_refused() -> None:
    """THE REJECT FIXTURE for the pin. 8/4 is attested by the corpus-wide pool and dropped by the
    peer-rhythm profile; 9/8 is a pool metre with no minor three-voice close. Neither may be served
    by falling back to the draw -- a stated metre is pinned or refused (L021)."""
    with pytest.raises(AssertionError, match="cannot compose in"):
        _draw(_CORPUS_WIDE, 1000, surface=None, brief={"metre": [8, 4]})
    with pytest.raises(AssertionError, match="cannot compose in"):
        _draw(_MOTION, 1000, mode="minor", voices=3, brief={"metre": [9, 8]})


def check_a_dance_keeps_its_declared_metre() -> None:
    """A genre with no figure pool draws nothing: a minuet stays 3/4 for every seed. The rule is
    universal in mechanism but moves only genres the corpus gives a choice."""
    assert {_draw(_DANCE, s, surface=None) for s in range(1000, 1050)} == {(3, 4)}


def check_a_bad_declared_metre_is_rejected() -> None:
    """The declared metre is validated defensively: a denominator a piece cannot carry throws,
    rather than silently reaching the composer."""
    with pytest.raises(AssertionError):
        _draw({"metre": [4, 3]}, 1000)   # denominator 3 not in {2, 4, 8}


def check_arch_pool_reaches_the_compound_metres() -> None:
    """prelude_arch's pool attests the compound metres, all profiled, so the universal rule
    reaches 6/8, 9/8 and simple-triple 3/8 -- not just the simple metres."""
    drawn = {_draw(_ARCH, s) for s in range(1000, 1100)}
    assert {(3, 8), (6, 8), (9, 8)} <= drawn, f"missing a compound metre: {sorted(drawn)}"
    assert (8, 4) not in drawn


def check_metre_exclude_retires_a_metre() -> None:
    """AN OPERATOR RULING (the praeludium's 3/8, prelude_break_plan.md B1a). A `metre_exclude`
    on the merged genre drops that metre from the palette while the other compound and triple
    metres stay -- a targeted retirement, not a whole family."""
    ruled = {**_ARCH, "metre_exclude": [[3, 8]]}
    drawn = {_draw(ruled, s) for s in range(1000, 1100)}
    assert (3, 8) not in drawn, "the metre_exclude ruling must retire 3/8"
    assert {(6, 8), (9, 8)} <= drawn, f"exclusion over-reached: {sorted(drawn)}"


def check_alla_breve_beat_is_floored() -> None:
    """The wide-beat tempo fix (operator 2026-08-19). A 2/2 (alla breve) beats in half-notes, so
    the density derivation left its HALF dragging at ~25/min; the floor lifts it to a walking ~32
    (quarter 64). A /4 metre's slow TERM is untouched -- a 4/4 Grave keeps its slow beat, since the
    drag there is the term's intent, not a long beat.

    The 4/4 Andante expectation moved 51 -> 59 with #0486 (operator ruling 2026-09-21): a simple
    metre counts its density per QUARTER, not per bar. This test's own claim is unaffected -- 59 is
    the density reading, NOT the floor, and the floor still touches only /2. 2/2 is unchanged at 64
    because the floor was already holding it above its derived value."""
    from planner.tempo import derive_tempo_bpm
    assert derive_tempo_bpm("Andante", (2, 2), 16) == 64, "2/2 Andante must clear the beat floor"
    assert derive_tempo_bpm("Andante", (4, 4), 16) == 59, "the floor must not touch a /4 metre"
    assert derive_tempo_bpm("Grave", (4, 4), 16) < 40, "a 4/4 Grave must stay slow (term, not metre)"


def check_a_compound_beat_does_not_drag_as_the_bar_gains_beats() -> None:
    """REJECT the per-bar reading for compound metres (operator ear 2026-09-17: the 6/8 and 9/8 flacs
    "half speed" against 4/4). Counted over the whole bar, Andante sixteenths beat dotted-quarter=56 in
    3/8, 40 in 6/8, 32 in 9/8. Counted over one dotted-quarter beat, every compound metre takes the
    one-beat 3/8's ear-approved pace (quarter 84) -- and 3/8 itself and every simple metre are
    unchanged."""
    from planner.tempo import derive_tempo_bpm
    one_beat = derive_tempo_bpm("Andante", (3, 8), 16)
    assert one_beat == 84, "3/8 is the approved anchor and must not move"
    for metre in ((6, 8), (9, 8), (12, 8)):
        assert derive_tempo_bpm("Andante", metre, 16) == one_beat, metre
    assert derive_tempo_bpm("Grave", (6, 8), 16) == derive_tempo_bpm("Grave", (3, 8), 16)
    # #0486 (operator ruling 2026-09-21): a simple metre counts per QUARTER, not per bar, so these
    # two are now EQUAL where they used to be 59 and 73 -- the same music barred two ways, one
    # speed. Every compound assertion above is untouched by that change, which is the point: the
    # ruling was deliberately narrow, and this test is what proves compound did not move with it.
    assert derive_tempo_bpm("Andante", (3, 4), 16) == 59, "3/4 keeps the ear-approved 59"
    assert derive_tempo_bpm("Andante", (2, 4), 16) == 59, "2/4 is the same surface, so the same 59"


def check_3_8_is_metre_complete_in_the_notation_tables() -> None:
    """3/8 (a prelude and prelude_arch metre) resolves in both notation tables the composer
    touches: SIMPLE TRIPLE, so THREE eighth beats to the bar (#0476, 2026-09-21 -- the notated
    beat is the denominator unit; a compound numerator is 6, 9 or 12), while the BEAM tables
    still give it one primary group from the barline and no within-bar sixteenth break. The
    split reveals the eighth; the beam still spans the bar. Those are different questions and
    they are answered by different tables."""
    assert beat_length((3, 8)) == Fraction(1, 8)
    assert beat_length((6, 8)) == Fraction(3, 8), "a TRUE compound metre keeps its dotted beat"
    assert primary_span((3, 8), Fraction(1, 8)) == Fraction(0)
    assert level_step((3, 8), 2) == Fraction(3, 8)


def check_the_notation_beat_is_the_theory_beat_on_every_composable_metre() -> None:
    """THE ANTI-FORK GUARD for #0476. `output.rhythm_split.beat_length` (the notated-value
    split, and the beam grouper's beat) now DELEGATES to `theory.metre.beat_length` (the
    one beat, via `theory.metre_beats`), so this passes by construction today --
    it exists to fail the moment someone restates the formula here and the two drift again,
    which is exactly how 3/8 came to be read two ways with nothing catching it. The same holds
    for `theory.metre_beats.beat_onsets_in_range` (the beat grid
    W4's beat-octave rule samples): it restated the formula with its own compound group until W4,
    and its step must stay the theory beat on every metre."""
    for metre in _ALL_PRELUDE_METRES + ((12, 8), (3, 2), _COMPOUND_SIXTEENTHS):
        assert beat_length(metre) == theory_beat_length(metre), (
            f"{metre[0]}/{metre[1]}: the notation layer says {beat_length(metre)} and theory "
            f"says {theory_beat_length(metre)} -- one beat authority, not two (#0476)")
        grid: list[Fraction] = beat_onsets_in_range(
            start=Fraction(0), end=Fraction(2 * metre[0], metre[1]), metre=metre)
        steps: set[Fraction] = {b - a for a, b in zip(grid, grid[1:])}
        assert steps == {theory_beat_length(metre)}, (
            f"{metre[0]}/{metre[1]}: the beat grid steps by {sorted(steps)} and theory's beat is "
            f"{theory_beat_length(metre)} -- one beat authority, not two (#0476)")


def check_a_metre_with_no_table_still_throws() -> None:
    """THE REJECT FIXTURE for the tables. Adding 3/8 must not become a blanket default: a metre
    the tables do not cover (5/8) still refuses rather than guessing a subdivision (A003)."""
    with pytest.raises(AssertionError):
        beat_length((5, 8))
    with pytest.raises(AssertionError):
        primary_span((5, 8), 0)


def check_new_metre_cadence_templates_load() -> None:
    """The final-PAC menu is metre-complete for the credible new metres: cadenza_finale (both
    modes) at 2/4 and 9/8, and the major-only cadenza_piana/grande, load and self-validate
    (durations sum to the phrase, the suspension split lands on a legal value)."""
    for metre in ((2, 4), (2, 2), (9, 8)):
        for name in ("cadenza_finale", "cadenza_piana", "cadenza_grande", "cadenza_composta"):
            load_cadence_template(CADENCE_TEMPLATES_PATH, name, metre)


def check_8_4_has_no_cadence_template() -> None:
    """THE REJECT FIXTURE for the excluded metre. 8/4 is not offered (no peer rhythm), so its
    dead cadences were removed -- loading one throws, guarding against re-adding cruft."""
    with pytest.raises(AssertionError):
        load_cadence_template(CADENCE_TEMPLATES_PATH, "cadenza_finale", (8, 4))


def check_a_genre_without_a_figure_pool_cannot_pin_compound_sixteenths() -> None:
    with pytest.raises(AssertionError, match="genre figure pool"):
        _draw({"metre": [12, 16]}, 1002, surface=None, brief={"metre": [12, 16]})


def check_18_16_is_not_available_without_a_corpus_profile() -> None:
    with pytest.raises(AssertionError, match="cannot compose in"):
        _draw(_MOTION, 1002, brief={"metre": [18, 16]})
