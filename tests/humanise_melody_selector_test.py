"""The humaniser's MELODY is a part named by selector, resolved on the piece's formation (the parts core's K9b;
docs/Tier3_Design/nvoice_parts.md S8.1): the style's `melody:` key, an owner selector, never a voice number.

Must-reject first (E007): a style that states no `melody:`, one whose value is not an owner selector, an
instrument file that states it (it is the style's alone), per-voice profiles that disagree on it, a melody that is
no part index, and a replay handed no formation. Then the resolution and the readers: the selector resolves on the
formation (`first_in_order` the first part, `foundation` the last), and the analysis marks and prefers the part it
is handed -- falsifiable with a melody that is not voice 0.
"""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import HUMANISATION_PROFILES_DIR
from common.constants_texture import OWNER_SELECTOR_FIRST_IN_ORDER, OWNER_SELECTOR_FOUNDATION, OWNER_SELECTORS
from common.formation_binding import load_default_formation, load_default_profiles
from common.formation_load import load_formation
from common.testing.dto_builders import a_note
from common.testing.service_builders import a_profile
from driver import humanise_events_and_articulation_from_sidecar
from humanisation import humanise, profile as profile_module
from humanisation.analysis import PerfNote, PhraseSpan
from humanisation.analysis_melodic_voice import analyze_voice
from humanisation.analysis_phrase import analyze_phrases
from humanisation.profile import load_profile
from humanisation.voice_profiles import melody_selector

_STYLES: Path = HUMANISATION_PROFILES_DIR.parent / "styles"


def _library(tmp: Path, *, instrument: str, style: str) -> None:
    """A humanisation data root holding one instrument file and one style file of the given text."""
    (tmp / "instruments").mkdir()
    (tmp / "styles").mkdir()
    (tmp / "instruments" / "probe.yaml").write_text(instrument, encoding="utf-8")
    (tmp / "styles" / "probe.yaml").write_text(style, encoding="utf-8")


# --- must-reject ----------------------------------------------------------------------------------------


def check_a_style_that_states_no_melody_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _library(tmp_path, instrument="dynamics: {velocity_min: 40}\n", style="dynamics: {metric_weight_range: 6}\n")
    monkeypatch.setattr(profile_module, "_DATA_DIR", tmp_path)
    with pytest.raises(AssertionError, match="must state `melody:`"):
        load_profile(instrument="probe", style="probe")


def check_a_melody_that_is_no_owner_selector_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _library(tmp_path, instrument="dynamics: {velocity_min: 40}\n", style="melody: voice_0\n")
    monkeypatch.setattr(profile_module, "_DATA_DIR", tmp_path)
    with pytest.raises(AssertionError, match="not an owner selector"):
        load_profile(instrument="probe", style="probe")


def check_a_melody_stated_in_an_instrument_file_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _library(tmp_path, instrument=f"melody: {OWNER_SELECTOR_FOUNDATION}\n",
             style=f"melody: {OWNER_SELECTOR_FIRST_IN_ORDER}\n")
    monkeypatch.setattr(profile_module, "_DATA_DIR", tmp_path)
    with pytest.raises(AssertionError, match="is the STYLE's"):
        load_profile(instrument="probe", style="probe")


def check_the_fixture_library_itself_loads(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The falsifier of the three refusals above: the same library, well formed, loads."""
    _library(tmp_path, instrument="dynamics: {velocity_min: 40}\n", style=f"melody: {OWNER_SELECTOR_FOUNDATION}\n")
    monkeypatch.setattr(profile_module, "_DATA_DIR", tmp_path)
    assert load_profile(instrument="probe", style="probe").melody == OWNER_SELECTOR_FOUNDATION


def check_per_voice_profiles_disagreeing_on_the_melody_are_refused() -> None:
    sung = a_profile()
    with pytest.raises(AssertionError, match="one part sings"):
        melody_selector({0: sung, 1: replace(sung, melody=OWNER_SELECTOR_FOUNDATION)})


def check_a_melody_that_is_no_part_index_is_refused() -> None:
    notes = [a_note(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0)]
    for melody in (-1, True):
        with pytest.raises(AssertionError, match="part index"):
            humanise(notes=notes, base_velocity={0: 72}, profile=a_profile(), metre=(4, 4), tempo_bpm=96,
                     bar_length=Fraction(1), phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)],
                     melody=melody)


def check_a_replay_handed_no_formation_is_refused() -> None:
    sidecar: dict = {"profile": "x/baroque", "notes": []}
    with pytest.raises(AssertionError, match="resolves the melody part on the piece's formation"):
        humanise_events_and_articulation_from_sidecar(sidecar, 0.0, formation=None)  # type: ignore[arg-type]


# --- the shipped styles and the resolution ---------------------------------------------------------------


@pytest.mark.parametrize("style", sorted(p.stem for p in _STYLES.glob("*.yaml")))
def check_every_shipped_style_names_its_melody_by_selector(style: str) -> None:
    assert load_profile(instrument=load_default_profiles()[0], style=style).melody in OWNER_SELECTORS


def check_the_selector_resolves_on_the_formation() -> None:
    """`first_in_order` is the formation's first part, `foundation` its last -- on every formation, so a trio's
    foundation is part 2 and the default keyboard's is part 1."""
    first = a_profile()
    foundation = replace(first, melody=OWNER_SELECTOR_FOUNDATION)
    assert load_default_formation().select(melody_selector(replace(first, melody=OWNER_SELECTOR_FIRST_IN_ORDER))) == 0
    assert load_default_formation().select(melody_selector(foundation)) == 1
    assert load_formation("trio_3").select(melody_selector({0: foundation, 1: foundation, 2: foundation})) == 2


# --- the readers take the resolved part ------------------------------------------------------------------


def _perf(pitch: int, onset: float, voice: int, index: int) -> PerfNote:
    return PerfNote(index=index, pitch=pitch, onset=onset, duration=0.25, voice=voice, velocity=72,
                    is_thematic=False)


# Voice 1 (listed first) peaks on its second note, at 0.25; voice 0 plays higher throughout and peaks at 0.0.
_NOTES: list[PerfNote] = [_perf(60, 0.0, 1, 0), _perf(64, 0.25, 1, 1), _perf(84, 0.0, 0, 2), _perf(83, 0.25, 0, 3)]
_SPAN: list[PhraseSpan] = [PhraseSpan(start=0.0, end=0.5, is_cadential=True)]


def check_the_voice_analysis_marks_the_part_it_is_handed() -> None:
    assert [c.is_melody for c in analyze_voice(_NOTES, 1)] == [True, True, False, False]
    assert [c.is_melody for c in analyze_voice(_NOTES, 0)] == [False, False, True, True]


def check_the_phrase_peak_prefers_the_part_it_is_handed() -> None:
    """FALSIFIABLE: with voice 1 the melody the phrase peaks on ITS highest note (onset 0.25), though voice 0 is
    higher; with voice 0 the melody it peaks on voice 0's (onset 0.0)."""
    to_peak = {n.index: c.distance_to_peak for n, c in zip(_NOTES, analyze_phrases(_NOTES, _SPAN, 1))}
    assert to_peak[1] == 0.0 and to_peak[0] < 0.0
    to_peak = {n.index: c.distance_to_peak for n, c in zip(_NOTES, analyze_phrases(_NOTES, _SPAN, 0))}
    assert to_peak[2] == 0.0 and to_peak[1] > 0.0
