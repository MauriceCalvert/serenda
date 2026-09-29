"""Per-voice humanisation: each voice phrased by the instrument that plays it (ruling 2026-09-15).

docs/Tier3_Design/consort_hand_binding.md section 3. A flute voice and a harpsichord voice get their
own profiles; one profile for every voice -- given bare or as a mapping -- is the single-profile pass
unchanged; profiles that would put one ensemble on two tempo arches, a mapping missing a sounding
voice, and a per-voice spec that is not in normal form are refused.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.formation_load import load_formation
from common.testing.dto_builders import a_note
from common.testing.service_builders import a_profile
from driver import humanise_events_and_articulation_from_sidecar
from driver_scoring import _effective_humanise_profile
from humanisation.analysis import PhraseSpan
from humanisation.engine import HumanisedNote, humanise_with_articulation
from humanisation.profile import HumanisationProfile
from humanisation.voice_profiles import profile_groups

_FLUTE: HumanisationProfile = a_profile(instrument="flute_concert")
_HARPSICHORD: HumanisationProfile = a_profile(instrument="harpsichord")
_FLUTE_WINDOW: tuple[int, int] = (44, 108)
_HARPSICHORD_WINDOW: tuple[int, int] = (62, 74)

# Two bars of 4/4: a wide, leaping melody in voice 0 (so its dynamic relief is wide) over a slow
# voice-1 bass.
_MELODY: tuple[int, ...] = (60, 67, 72, 79, 84, 91, 86, 81, 76, 72, 69, 64, 62, 67, 74, 60)
_NOTES = [
    a_note(pitch=p, onset=Fraction(i, 8), duration=Fraction(1, 8), voice=0)
    for i, p in enumerate(_MELODY)
] + [
    a_note(pitch=p, onset=Fraction(i, 2), duration=Fraction(1, 2), voice=1)
    for i, p in enumerate((48, 43, 45, 41))
]
_BASE: dict[int, int] = {0: 84, 1: 72}
_PHRASES: list[PhraseSpan] = [PhraseSpan(start=0.0, end=2.0, is_cadential=True)]
# The two players the fixture's voices sit on (the replay resolves the style's melody on the piece's formation).
_DUO = load_formation("duo_2")


def _run(profile: object) -> tuple[list[HumanisedNote], dict]:
    return humanise_with_articulation(
        notes=_NOTES, base_velocity=_BASE, profile=profile, metre=(4, 4), tempo_bpm=96,
        bar_length=Fraction(1), phrases=_PHRASES, intensity=1.0, melody=0)


def _velocities(performed: list[HumanisedNote], voice: int) -> list[int]:
    return [n.velocity for n in performed if n.voice == voice]


def check_each_voice_takes_its_own_profile() -> None:
    performed, _articulation = _run({0: _FLUTE, 1: _HARPSICHORD})
    flute: list[int] = _velocities(performed, 0)
    harpsichord: list[int] = _velocities(performed, 1)
    assert all(_HARPSICHORD_WINDOW[0] <= v <= _HARPSICHORD_WINDOW[1] for v in harpsichord)
    assert all(_FLUTE_WINDOW[0] <= v <= _FLUTE_WINDOW[1] for v in flute)
    assert any(not _HARPSICHORD_WINDOW[0] <= v <= _HARPSICHORD_WINDOW[1] for v in flute), (
        f"the flute voice never left the harpsichord's window: {flute}")


def check_the_flute_relief_is_absent_under_the_harpsichord_profile() -> None:
    # The falsifier of the check above: shaped by the harpsichord's profile, the same melody stays
    # inside the harpsichord window -- so leaving it proves the flute profile reached voice 0.
    performed, _articulation = _run(_HARPSICHORD)
    assert all(_HARPSICHORD_WINDOW[0] <= v <= _HARPSICHORD_WINDOW[1]
               for v in _velocities(performed, 0))


def check_one_profile_as_a_mapping_is_the_single_profile_pass() -> None:
    assert _run({0: _HARPSICHORD, 1: _HARPSICHORD}) == _run(_HARPSICHORD)


def check_profiles_on_two_tempo_arches_are_refused() -> None:
    slow: HumanisationProfile = replace(
        _HARPSICHORD, name="harpsichord_slow",
        timing=replace(_HARPSICHORD.timing, rubato_max_decel=0.5))
    with pytest.raises(AssertionError, match="ensemble tempo"):
        _run({0: _FLUTE, 1: slow})


def check_a_mapping_missing_a_sounding_voice_is_refused() -> None:
    with pytest.raises(AssertionError, match="give every sounding voice a profile"):
        _run({0: _FLUTE})


@pytest.mark.parametrize("style", ["baroque", "cantabile"])
def check_flute_and_harpsichord_share_one_tempo(style: str) -> None:
    groups = profile_groups(
        {0: a_profile(instrument="flute_concert", style=style),
         1: a_profile(instrument="harpsichord", style=style),
         2: a_profile(instrument="harpsichord", style=style)}, {0, 1, 2})
    assert [sorted(voices) for _profile, voices in groups] == [[0], [1, 2]]


def check_a_consort_of_different_instruments_derives_one_spec_per_voice() -> None:
    got = _effective_humanise_profile(profiles=("flute_concert", "harpsichord", "harpsichord"),
                                      profile="harpsichord/cantabile")
    assert got == ("flute_concert/cantabile", "harpsichord/cantabile", "harpsichord/cantabile")


def _sidecar(profile: object) -> dict:
    return {
        "profile": profile, "metre": [4, 4], "tempo_bpm": 96, "bar_length": [1, 1],
        "home_key": "C", "base_velocity": {"0": 84, "1": 72},
        "phrases": [[0.0, 2.0, True]], "thematic_spans": [],
        "notes": [{"pitch": n.pitch, "onset": [n.onset.numerator, n.onset.denominator],
                   "duration": [n.duration.numerator, n.duration.denominator],
                   "voice": n.voice} for n in _NOTES],
    }


def check_the_sidecar_replays_a_per_voice_profile() -> None:
    events, _articulation = humanise_events_and_articulation_from_sidecar(
        _sidecar(["flute_concert/baroque", "harpsichord/baroque"]), 1.0, formation=_DUO)
    direct, _ = _run({0: _FLUTE, 1: _HARPSICHORD})
    assert [(e.pitch, e.onset, e.duration, e.channel, e.velocity) for e in events] == [
        (n.pitch, n.onset, n.duration, n.voice, n.velocity) for n in direct]


def check_a_per_voice_spec_naming_one_profile_is_refused() -> None:
    with pytest.raises(AssertionError, match="at least two different profiles"):
        humanise_events_and_articulation_from_sidecar(
            _sidecar(["harpsichord/baroque", "harpsichord/baroque"]), 1.0, formation=_DUO)


def check_a_per_voice_spec_mixing_styles_is_refused() -> None:
    with pytest.raises(AssertionError, match="mixes styles"):
        humanise_events_and_articulation_from_sidecar(
            _sidecar(["flute_concert/baroque", "harpsichord/cantabile"]), 1.0, formation=_DUO)
