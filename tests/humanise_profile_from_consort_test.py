"""The consort DERIVES the humanise instrument (operator ruling 2026-08-24).

`--consort organ` must humanise as organ WITHOUT a matching `--humanise`: the consort's
per-voice `profile` is who plays, so `_effective_humanise_profile` takes the INSTRUMENT from
the consort and keeps only the STYLE from the caller's profile. This is the falsifiable unit
for that derivation (the compose-level proof is that `--consort baroque_recorder_duo` with no
`--humanise` now composes -- it was a hard profile-match failure before). The function reads
only `consort_mix.profiles`, so a minimal stand-in with that attribute is the fixture.
"""

from types import SimpleNamespace

from driver_scoring import _effective_humanise_profile


def _mix(profiles: list[str]) -> SimpleNamespace:
    """A stand-in ConsortMix: `_effective_humanise_profile` touches only `.profiles`."""
    return SimpleNamespace(profiles=tuple(profiles))


def check_consort_supplies_the_instrument_and_keeps_the_style() -> None:
    """The whole point: the default humanise 'harpsichord/baroque' beside an organ consort
    yields 'organ/baroque' -- organ from the consort, baroque (the style) from the caller.
    Falsifiable: the old code THREW here (harpsichord != organ) instead of deriving."""
    got = _effective_humanise_profile(
        consort_mix=_mix(["organ", "organ"]), profile="harpsichord/baroque")
    assert got == "organ/baroque", got


def check_the_caller_still_owns_the_style() -> None:
    got = _effective_humanise_profile(
        consort_mix=_mix(["recorder_alto", "recorder_alto"]),
        profile="harpsichord/cantabile")
    assert got == "recorder_alto/cantabile", got


def check_a_matching_humanise_is_a_no_op() -> None:
    """Passing the already-correct instrument changes nothing -- the derivation is idempotent,
    so the pre-consort convention (state the instrument yourself) still works."""
    got = _effective_humanise_profile(
        consort_mix=_mix(["organ", "organ"]), profile="organ/baroque")
    assert got == "organ/baroque", got


def check_mechanical_render_derives_nothing() -> None:
    """A None profile is a mechanical render -- there is no humanisation to point anywhere."""
    assert _effective_humanise_profile(
        consort_mix=_mix(["organ"]), profile=None) is None


def check_heterogeneous_consort_derives_one_spec_per_voice() -> None:
    """A consort whose voices are different instruments humanises each voice through its own
    (per-voice humanisation, ruling 2026-09-15; it was refused before that). Falsifiable: the old
    code threw here, and a derivation that picked one instrument for all would return a string."""
    got = _effective_humanise_profile(
        consort_mix=_mix(["violin", "cello"]), profile="harpsichord/baroque")
    assert got == ("violin/baroque", "cello/baroque"), got


def check_a_shared_profile_stays_one_string() -> None:
    """Voices sharing one profile keep the single string (the byte-identical path), never a tuple
    of equal specs -- the normal form the sidecar and the engine rely on."""
    got = _effective_humanise_profile(
        consort_mix=_mix(["recorder_alto", "recorder_alto", "recorder_alto"]),
        profile="harpsichord/baroque")
    assert got == "recorder_alto/baroque", got
