"""The seed picks the METRE from the genre's available mined metres (operator 2026-08-19).

Metre stops being a hard-coded genre constant: a genre whose mined figure pool attests several
metres has the SEED draw one, intersected with the metres the corpus profiled a two-voice peer
rhythm for. A genre with no figure pool (a dance) keeps its declared metre. The render stack is
metre-completed for the drawn metres -- cadence templates, the beat-split and beam-unit tables.

Reject fixtures -- each FAILS on the pre-change behaviour or a wrong shortcut:

  * `check_palette_drops_the_unprofiled_metre` fails on a palette that offers every pool metre:
    8/4 is attested by one Adagio-sourced cell but below the peer-rhythm profiling floor, so the
    corpus cannot serve it (L021). A version without the peer-rhythm intersection would draw it.
  * `check_profiled_metres_excludes_8_4` fails if `profiled_metres` returned every metre named in
    the artefact (8/4 appears in its density rows) rather than only the PROFILED ones.
  * `check_a_dance_keeps_its_declared_metre` fails on a rule that seed-draws for every genre: a
    minuet is 3/4 by definition and has no figure pool to draw from.
  * `check_a_bad_declared_metre_is_rejected` fails on a resolver that trusts the genre file.
  * `check_a_metre_with_no_table_still_throws` fails on a blanket beat-split/beam default: a metre
    the tables do not cover must still refuse, not be served a guessed subdivision (A003).
  * `check_8_4_has_no_cadence_template` fails if the dead 8/4 cadences were left in the file.
"""
import pytest

from brief.brief_resolver_metre import resolve_metre
from cadence.cadence_template import load_cadence_template
from common.constants import CADENCE_TEMPLATES_PATH
from composition_model.device_schedule_metre_palette import mined_metres
from output.beam_units import level_step, primary_span
from output.rhythm_split import beat_length
from planner.peer_rhythm_source import profiled_metres

# The `prelude` genre's fields. Its figure pool is mined corpus-wide (finding 0330 Stage 2) for
# 8th/16th currency diversity, which makes the pool attest compound/half-note metres too; the ones
# not yet cleared are held back by `metre_exclude` (metre widening is Stage 3, one metre at a time).
# 6/8 and 3/8 are ENABLED (Stage 3, 2026-08-25 -- both have stampable finals; 3/8 a one-in-a-bar
# quick triple), so the composable palette is {2/4, 3/4, 4/4, 6/8, 3/8}. The stub mirrors the real
# genre YAML, exclude and all.
_MOTION = {"metre": [4, 4], "schedule_type": "motion_preludes",
           "metre_exclude": [[2, 2], [3, 2], [9, 8], [12, 8]]}
_ARCH = {"metre": [4, 4], "schedule_type": "preludes"}            # the `prelude_arch` genre's fields
_DANCE = {"metre": [3, 4]}                                        # a minuet: no figure pool


def check_mined_metres_are_the_pools_attested_metres() -> None:
    """Each figure pool's distinct source metres (all drawable, so none empties a later draw). The
    motion_preludes pool is promoted from the preludes slice's own vocabulary (prelude break plan
    A1, 2026-09-16; it was corpus-wide from finding 0330 Stage 2 until then), so it attests the
    metres Bach's PRELUDE figures carry; the `prelude` genre then holds the compound/half-note ones
    back with a metre_exclude ruling (metre widening is Stage 3)."""
    assert mined_metres("motion_preludes") == (
        (2, 2), (2, 4), (3, 4), (3, 8), (4, 4), (6, 8), (9, 8))
    assert mined_metres("preludes") == ((2, 2), (3, 4), (3, 8), (4, 4), (6, 8), (9, 8))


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
    """THE REJECT FIXTURE. Over many seeds the prelude draws only {2/4, 3/4, 4/4, 6/8, 3/8}. 8/4 is in
    the pool (`mined_metres` above) yet never drawn because the palette intersects with
    `profiled_metres`; the metres NOT yet cleared (2/2, 3/2, 9/8, 12/8) are dropped by the genre's
    `metre_exclude` ruling (Stage 3 enables them one at a time). 6/8 and 3/8 ARE enabled (both have
    stampable finals), so they -- and only they, among the compound/triple metres -- join the draw."""
    drawn = {resolve_metre(merged=_MOTION, seed=s) for s in range(1000, 1100)}
    assert drawn <= {(2, 4), (3, 4), (4, 4), (6, 8), (3, 8)}, f"drew an unsupported metre: {drawn}"
    assert {(6, 8), (3, 8)} <= drawn, "6/8 and 3/8 are enabled (Stage 3) and must appear in the draw"
    assert (8, 4) not in drawn
    assert (9, 8) not in drawn, "9/8 is still held back (wide bar, final throws at sub=1/16)"
    assert len(drawn) >= 2, "the seed must actually vary the metre, not sit on one"


def check_resolve_metre_is_deterministic() -> None:
    """A005: one salted draw, so the same (genre, seed) always yields the same metre."""
    for s in (1000, 1007, 1042, 1234):
        assert resolve_metre(merged=_MOTION, seed=s) == resolve_metre(merged=_MOTION, seed=s)


def check_a_dance_keeps_its_declared_metre() -> None:
    """A genre with no figure pool draws nothing: a minuet stays 3/4 for every seed. The rule is
    universal in mechanism but moves only genres the corpus gives a choice."""
    assert {resolve_metre(merged=_DANCE, seed=s) for s in range(1000, 1050)} == {(3, 4)}


def check_a_bad_declared_metre_is_rejected() -> None:
    """The fallback metre is validated defensively: a denominator a piece cannot carry throws,
    rather than silently reaching the composer."""
    with pytest.raises(AssertionError):
        resolve_metre(merged={"metre": [4, 3]}, seed=1000)   # denominator 3 not in {2, 4, 8}


def check_arch_pool_reaches_the_compound_metres() -> None:
    """prelude_arch's pool attests the compound metres, all profiled, so the universal rule
    reaches 6/8, 9/8 and simple-triple 3/8 -- not just the simple metres of `prelude`. (The
    genre then retires 9/8 by a ruling; that is the next fixture.)"""
    drawn = {resolve_metre(merged=_ARCH, seed=s) for s in range(1000, 1100)}
    assert {(3, 8), (6, 8), (9, 8)} <= drawn, f"missing a compound metre: {sorted(drawn)}"
    assert (8, 4) not in drawn


def check_metre_exclude_retires_a_metre() -> None:
    """THE OPERATOR RULING (2026-08-19): prelude_arch retires 9/8 (its wide bar breaks the pedal
    arpeggio). A `metre_exclude` on the merged genre drops it from the palette while the other
    compound metres stay -- so this is a targeted retirement, not the whole compound family."""
    arch_ruled = {**_ARCH, "metre_exclude": [[9, 8]]}
    drawn = {resolve_metre(merged=arch_ruled, seed=s) for s in range(1000, 1100)}
    assert (9, 8) not in drawn, "the metre_exclude ruling must retire 9/8"
    assert {(3, 8), (6, 8)} <= drawn, f"exclusion over-reached: {sorted(drawn)}"


def check_alla_breve_beat_is_floored() -> None:
    """The wide-beat tempo fix (operator 2026-08-19). A 2/2 (alla breve) beats in half-notes, so
    the per-bar density derivation left its HALF dragging at ~25/min; the floor lifts it to a
    walking ~32 (quarter 64). A /4 metre's slow TERM is untouched -- a 4/4 Grave keeps its slow
    beat, since the drag there is the term's intent, not a long beat."""
    from planner.tempo import derive_tempo_bpm
    assert derive_tempo_bpm("Andante", (2, 2), 16) == 64, "2/2 Andante must clear the beat floor"
    assert derive_tempo_bpm("Andante", (4, 4), 16) == 51, "the floor must not touch a /4 metre"
    assert derive_tempo_bpm("Grave", (4, 4), 16) < 40, "a 4/4 Grave must stay slow (term, not metre)"


def check_3_8_is_metre_complete_in_the_notation_tables() -> None:
    """3/8 (a prelude_arch metre) resolves in both notation tables the composer touches: one
    dotted-quarter beat to the bar, sixteenths breaking at the beat."""
    from fractions import Fraction
    assert beat_length((3, 8)) == Fraction(3, 8)
    assert primary_span((3, 8), Fraction(1, 8)) == Fraction(0)
    assert level_step((3, 8), 2) == Fraction(3, 8)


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
