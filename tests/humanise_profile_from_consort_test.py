"""The consort DERIVES the humanise instrument (operator ruling 2026-08-24).

`--consort organ` must humanise as organ WITHOUT a matching `--humanise`: the consort's
per-voice `profile` is who plays, so `_effective_humanise_profile` takes the INSTRUMENT from
the consort and keeps only the STYLE from the caller's profile. This is the falsifiable unit
for that derivation (the compose-level proof is that `--consort recorder_duo` with no
`--humanise` now composes -- it was a hard profile-match failure before). The function reads
only the binding rows' profiles (a consort's `ConsortMix.profiles`, or the default binding's
since the parts core's K9b), so the fixture is that tuple.
"""
import pytest

from driver_scoring import _effective_humanise_profile


def check_consort_supplies_the_instrument_and_keeps_the_style() -> None:
    """The whole point: the default humanise 'harpsichord/baroque' beside an organ consort
    yields 'organ/baroque' -- organ from the consort, baroque (the style) from the caller.
    Falsifiable: the old code THREW here (harpsichord != organ) instead of deriving."""
    got = _effective_humanise_profile(
        profiles=("organ", "organ"), profile="harpsichord/baroque")
    assert got == "organ/baroque", got


def check_the_caller_still_owns_the_style() -> None:
    got = _effective_humanise_profile(
        profiles=("recorder_alto", "recorder_alto"),
        profile="harpsichord/cantabile")
    assert got == "recorder_alto/cantabile", got


def check_a_matching_humanise_is_a_no_op() -> None:
    """Passing the already-correct instrument changes nothing -- the derivation is idempotent,
    so the pre-consort convention (state the instrument yourself) still works."""
    got = _effective_humanise_profile(
        profiles=("organ", "organ"), profile="organ/baroque")
    assert got == "organ/baroque", got


def check_mechanical_render_derives_nothing() -> None:
    """A None profile is a mechanical render -- there is no humanisation to point anywhere."""
    assert _effective_humanise_profile(
        profiles=("organ",), profile=None) is None


def check_heterogeneous_consort_derives_one_spec_per_voice() -> None:
    """A consort whose voices are different instruments humanises each voice through its own
    (per-voice humanisation, ruling 2026-09-15; it was refused before that). Falsifiable: the old
    code threw here, and a derivation that picked one instrument for all would return a string."""
    got = _effective_humanise_profile(
        profiles=("violin", "cello"), profile="harpsichord/baroque")
    assert got == ("violin/baroque", "cello/baroque"), got


def check_a_shared_profile_stays_one_string() -> None:
    """Voices sharing one profile keep the single string (the byte-identical path), never a tuple
    of equal specs -- the normal form the sidecar and the engine rely on."""
    got = _effective_humanise_profile(
        profiles=("recorder_alto", "recorder_alto", "recorder_alto"),
        profile="harpsichord/baroque")
    assert got == "recorder_alto/baroque", got


def check_a_bare_style_is_the_callers_whole_choice() -> None:
    """The caller supplies only the style, so a bare style (the API default) derives the same spec as an
    "instrument/style" whose instrument half is never read."""
    assert _effective_humanise_profile(profiles=("organ", "organ"), profile="cantabile") == "organ/cantabile"


def check_a_profile_naming_no_style_is_refused() -> None:
    """Must-reject: an empty style would load no style file, so the humaniser would run on the instrument's
    defaults under a misleading name."""
    with pytest.raises(AssertionError, match="names no style"):
        _effective_humanise_profile(profiles=("organ",), profile="organ/")

def check_a_no_consort_explicit_instrument_style_is_taken_verbatim() -> None:
    """With no consort, an explicit \"instrument/style\" stays the caller's, verbatim (design S2.1, S9.3); only a bare
    style takes the default binding's row instrument (the parts core's K9b)."""
    import dataclasses

    from brief.brief_resolver import resolve
    from driver_resolve import _resolve_scoring
    from driver_scoring import AFFECTS_DIR, GENRES_DIR
    from tests.genre_fixture import a_composable_genre
    resolved = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                       brief={"genre": a_composable_genre(), "home_key": "C", "seed": 1})
    # Every composable roster genre now names a consort, so the no-consort path is reached by a resolved brief with
    # its consort (and layout) dropped: the default binding is then read for its voice count.
    brief = dataclasses.replace(resolved, consort=None, consort_layout=None)
    assert brief.consort is None, "fixture: the brief names no consort"
    assert _resolve_scoring(brief=brief, humanise_profile="organ/cantabile")[2] == "organ/cantabile"
    assert _resolve_scoring(brief=brief, humanise_profile="cantabile")[2] == "harpsichord/cantabile"
