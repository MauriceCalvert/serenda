"""#0104 fixtures: the humanise re-render must carry the scored per-voice GM
programs, not silently fall back to the harpsichord.

Before the fix the lab intensity-slider re-render (`rehumanise_wav`) called
`_write_mid` with no `programs=`, so a recorder consort (program 74) played
back as a harpsichord (program 6). The fix persists the programs in the
humanise sidecar (`build_humanise_sidecar`) and threads them back through
`programs_from_sidecar` -> `_write_mid` — exactly the two calls these fixtures
compose. The deterministic humanise replay and the FluidSynth render are
orthogonal to the timbre bug and are not exercised here.
"""

from fractions import Fraction
from pathlib import Path

import mido

from common.constants import MIDI_PROGRAM_HARPSICHORD
from driver import programs_from_sidecar
from exordium.exordium_writer import _Event, _write_mid


def _events() -> list[_Event]:
    return [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=67,
               channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=55,
               channel=1, velocity=76),
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=43,
               channel=2, velocity=72),
    ]


def _programs_in(path: Path) -> dict[int, int]:
    mid = mido.MidiFile(str(path))
    return {
        m.channel: m.program
        for t in mid.tracks for m in t if m.type == "program_change"
    }


def check_programs_from_sidecar_coerces_json_string_keys() -> None:
    """The sidecar stores JSON-string voice keys; the reader must coerce them
    back to int indices so they line up with the event channels."""
    got = programs_from_sidecar({"programs": {"0": 74, "1": 74, "2": 74}})
    assert got == {0: 74, 1: 74, 2: 74}, got


def check_consort_sidecar_re_render_carries_recorder_program(
    tmp_path: Path,
) -> None:
    """A consort sidecar re-render must stamp program 74 on every channel —
    the bug: today's path dropped programs and emitted 6. This composes the
    same reader + writer calls `rehumanise_wav` makes."""
    sidecar: dict = {"programs": {"0": 74, "1": 74, "2": 74}}
    path: Path = tmp_path / "rehum_consort.mid"
    _write_mid(
        events=_events(), metre=(4, 4), home_key="C", path=path,
        tempo_bpm=96, programs=programs_from_sidecar(sidecar),
    )
    assert _programs_in(path) == {0: 74, 1: 74, 2: 74}, _programs_in(path)


def check_sidecar_without_programs_falls_back_to_harpsichord(
    tmp_path: Path,
) -> None:
    """A sidecar predating the field (no `programs` key) yields None, so the
    re-render keeps the harpsichord default — no regression for old runs, and
    a keyboard sidecar (whose program IS 6) is byte-identical either way."""
    assert programs_from_sidecar({"metre": [4, 4]}) is None
    path: Path = tmp_path / "rehum_old.mid"
    _write_mid(
        events=_events(), metre=(4, 4), home_key="C", path=path,
        tempo_bpm=96, programs=programs_from_sidecar({"metre": [4, 4]}),
    )
    assert _programs_in(path) == {
        0: MIDI_PROGRAM_HARPSICHORD,
        1: MIDI_PROGRAM_HARPSICHORD,
        2: MIDI_PROGRAM_HARPSICHORD,
    }, _programs_in(path)
